"""Check that streaming export retains a nonzero LoRA update."""

import importlib.util
import tempfile
import unittest
from pathlib import Path
import mlx.core as mx
import mlx.nn as nn
from mlx_lm.tuner.lora import LoRALinear

spec = importlib.util.spec_from_file_location(
    "exporter", Path(__file__).parents[1] / "finetune/export_fused.py"
)
exporter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exporter)


class TinyModule(nn.Module):
    def __init__(self):
        super().__init__()
        self.proj = LoRALinear.from_base(
            nn.QuantizedLinear(64, 64, bits=4), r=4, scale=2, dropout=0
        )
        self.norm = nn.RMSNorm(64)
        self.embedding = nn.QuantizedEmbedding(64, 64, bits=4)


class ExportTests(unittest.TestCase):
    def test_fused_weights_and_complete_names(self):
        model = TinyModule()
        model.proj.lora_b = mx.ones_like(model.proj.lora_b) * 0.1
        with tempfile.TemporaryDirectory() as directory:
            mapping = exporter.export_modules(model, directory)
            weights = {}
            for filename in set(mapping.values()):
                weights.update(mx.load(str(Path(directory) / filename)))
            self.assertEqual(
                set(weights),
                {"proj.weight", "proj.bias", "norm.weight", "embedding.weight"},
            )
            expected = model.proj.fuse(dequantize=True).weight.astype(mx.float16)
            self.assertTrue(mx.allclose(weights["proj.weight"], expected).item())
