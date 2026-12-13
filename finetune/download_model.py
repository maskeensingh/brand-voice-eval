"""Download the pinned public model in resumable ranges; verify SHA256 before use."""

import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import shutil
import threading
import time

import requests

MODEL = "mlx-community/Qwen2.5-7B-Instruct-4bit"
REVISION = "c26a38f6a37d0a51b4e9a1eb3026530fa35d9fed"
SHA256 = "86110f368236b53cf4c2336f991a85703b17bcc60bb75f292b4002ec0219f071"
SIZE = 4284346255
CHUNK = 32 * 1024 * 1024
ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        while data := f.read(8 * 1024 * 1024):
            h.update(data)
    return h.hexdigest()


def ensure_metadata(snapshot):
    required = ["config.json", "tokenizer.json", "tokenizer_config.json"]
    if all((snapshot / name).exists() for name in required):
        return
    from huggingface_hub import snapshot_download

    snapshot_download(
        MODEL,
        revision=REVISION,
        allow_patterns=["*.json", "*.txt", "*.model", "*.tiktoken", "*.jinja"],
    )


def main():
    cache = Path(
        os.environ.get("HF_HUB_CACHE", str(Path.home() / ".cache/huggingface/hub"))
    )
    repo = cache / ("models--" + MODEL.replace("/", "--"))
    blob = repo / "blobs" / SHA256
    snapshot = repo / "snapshots" / REVISION
    target = snapshot / "model.safetensors"
    if target.exists() and target.stat().st_size == SIZE and digest(target) == SHA256:
        ensure_metadata(snapshot)
        print("Pinned model already cached; SHA256 verified.", flush=True)
        return
    folder = ROOT / "finetune/output/base-download"
    folder.mkdir(parents=True, exist_ok=True)
    part, manifest = folder / "model.part", folder / "ranges.json"
    count = (SIZE + CHUNK - 1) // CHUNK
    if manifest.exists() and part.exists():
        state = json.loads(manifest.read_text())
        if state["sha256"] != SHA256 or state["size"] != SIZE:
            raise ValueError("Unexpected partial-download manifest")
        completed = set(state["completed"])
    else:
        completed = set()
        with part.open("wb") as f:
            f.truncate(SIZE)
        candidates = list((repo / "blobs").glob(SHA256 + "*.incomplete"))
        if candidates:
            seed = max(candidates, key=lambda p: p.stat().st_size)
            blocks = min(seed.stat().st_size // CHUNK, count - 1)
            with seed.open("rb") as src, part.open("r+b") as dst:
                for i in range(blocks):
                    dst.write(src.read(CHUNK))
                    completed.add(i)

    def save():
        temp = manifest.with_suffix(".tmp")
        temp.write_text(
            json.dumps({"sha256": SHA256, "size": SIZE, "completed": sorted(completed)})
        )
        temp.replace(manifest)

    save()
    print(f"Resuming {len(completed)}/{count} saved ranges.", flush=True)
    stop = threading.Event()
    fd = os.open(part, os.O_RDWR)

    def fetch(i):
        start, end = i * CHUNK, min((i + 1) * CHUNK, SIZE) - 1
        for attempt in range(4):
            if stop.is_set():
                raise RuntimeError(
                    "Download stopped after network failure; ranges retained"
                )
            try:
                url = f"https://huggingface.co/{MODEL}/resolve/{REVISION}/model.safetensors?range={start}"
                with requests.get(
                    url,
                    headers={"Range": f"bytes={start}-{end}"},
                    timeout=(20, 60),
                    stream=True,
                ) as response:
                    response.raise_for_status()
                    if (
                        response.status_code != 206
                        or response.headers.get("Content-Range")
                        != f"bytes {start}-{end}/{SIZE}"
                    ):
                        raise ValueError("Server did not honor requested byte range")
                    parts = []
                    received = 0
                    for block in response.iter_content(1024 * 1024):
                        received += len(block)
                        if received > end - start + 1:
                            raise ValueError("Response exceeded requested range")
                        parts.append(block)
                    data = b"".join(parts)
                    if len(data) != end - start + 1:
                        raise ValueError("Incomplete range")
                    os.pwrite(fd, data, start)
                return i
            except (requests.RequestException, ValueError):
                if attempt == 3:
                    stop.set()
                    raise
                time.sleep(2**attempt)

    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            jobs = [pool.submit(fetch, i) for i in range(count) if i not in completed]
            for future in concurrent.futures.as_completed(jobs):
                try:
                    completed.add(future.result())
                    save()
                    print(f"Saved {len(completed)}/{count} ranges", flush=True)
                except Exception:
                    stop.set()
                    for job in jobs:
                        job.cancel()
                    raise
    finally:
        os.close(fd)
    if digest(part) != SHA256:
        raise RuntimeError(
            "SHA256 mismatch; unverified file will not be loaded. Remove base-download to retry cleanly."
        )
    blob.parent.mkdir(parents=True, exist_ok=True)
    snapshot.mkdir(parents=True, exist_ok=True)
    shutil.move(str(part), str(blob))
    if target.exists() or target.is_symlink():
        target.unlink()
    target.symlink_to(os.path.relpath(blob, snapshot))
    ensure_metadata(snapshot)
    print("Pinned 7B model downloaded and SHA256 verified.", flush=True)


if __name__ == "__main__":
    main()
