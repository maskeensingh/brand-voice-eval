import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

spec = importlib.util.spec_from_file_location(
    "download", Path(__file__).parents[1] / "finetune/download_model.py"
)
download = importlib.util.module_from_spec(spec)
spec.loader.exec_module(download)


class DownloadTests(unittest.TestCase):
    def exercise(self, corrupt=False):
        data = b"0123456789abcdef"
        checksum = hashlib.sha256(data).hexdigest()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cache = root / "cache"
            partdir = root / "finetune/output/base-download"
            partdir.mkdir(parents=True)
            (partdir / "model.part").write_bytes(data[:4] + bytes(12))
            (partdir / "ranges.json").write_text(
                json.dumps({"sha256": checksum, "size": 16, "completed": [0]})
            )
            snapshot = (
                cache
                / ("models--" + download.MODEL.replace("/", "--"))
                / "snapshots"
                / download.REVISION
            )
            snapshot.mkdir(parents=True)
            for name in ["config.json", "tokenizer.json", "tokenizer_config.json"]:
                (snapshot / name).write_text("{}")
            requested = []

            def get(url, headers, **kwargs):
                self.assertTrue(kwargs["stream"])
                start, end = map(int, headers["Range"][6:].split("-"))
                requested.append(start)
                response = MagicMock()
                response.__enter__.return_value = response
                response.status_code = 206
                response.headers = {"Content-Range": f"bytes {start}-{end}/16"}
                response.iter_content.return_value = [
                    b"x" * (end - start + 1) if corrupt else data[start : end + 1]
                ]
                return response

            with patch.multiple(
                download, ROOT=root, SHA256=checksum, SIZE=16, CHUNK=4
            ), patch.dict("os.environ", {"HF_HUB_CACHE": str(cache)}), patch.object(
                download.requests, "get", side_effect=get
            ):
                if corrupt:
                    with self.assertRaisesRegex(RuntimeError, "SHA256 mismatch"):
                        download.main()
                    self.assertFalse((snapshot / "model.safetensors").exists())
                else:
                    download.main()
                    self.assertEqual(
                        (snapshot / "model.safetensors").read_bytes(), data
                    )
                self.assertNotIn(0, requested)
                self.assertEqual(set(requested), {4, 8, 12})

    def test_resume_skips_saved_ranges(self):
        self.exercise()

    def test_checksum_failure_never_installs_model(self):
        self.exercise(corrupt=True)
