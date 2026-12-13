import importlib.util, unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "score", Path(__file__).parents[1] / "eval/score_heuristic.py"
)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class EvaluationTests(unittest.TestCase):
    def test_empty_cannot_pass(self):
        self.assertTrue(
            all(v == 1 for v in mod.score("", "reference", ["VM"]).values())
        )

    def test_word_boundaries(self):
        text = "The service lets the team develop applications with ordinary tools and workflows."
        self.assertEqual(
            mod.score(text, text, ["app", "VM"])["technical_specificity"], 1
        )

    def test_repetition_not_rewarded(self):
        a = "You should use this service when a running process is needed."
        b = a + " should should should"
        self.assertEqual(
            mod.score(a, a, [])["product_opinion"],
            mod.score(b, a, [])["product_opinion"],
        )

    def test_fluff_penalty(self):
        a = "This service can unlock seamless robust holistic workflows and supercharge your team today."
        self.assertEqual(mod.score(a, a, [])["anti_fluff"], 1)


if __name__ == "__main__":
    unittest.main()
