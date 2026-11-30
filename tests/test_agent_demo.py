"""Tests for the demo script (#140). Offline: the saved labels of the 76-firm run, or the mock provider.

Run from the repo root:  python3 -m unittest tests.test_agent_demo -v
"""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from src.agent import config

config.PROVIDER = "mock"                       # never call DeepSeek from tests
config.CACHE_DIR = Path(tempfile.mkdtemp()) / "llm"

from src.agent import demo  # noqa: E402


def run(args):
    before = config.PASSAGES
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            rc = demo.main(args)
    finally:
        config.PASSAGES = before
    return rc, out.getvalue()


class DemoTests(unittest.TestCase):
    def test_four_steps_from_the_saved_labels(self):
        rc, text = run(["--saved", "--no-pause"])
        self.assertEqual(rc, 0)
        for step in ("STEP 1", "STEP 2", "STEP 3", "STEP 4"):
            self.assertIn(step, text)
        self.assertIn("approximately 7 million utilizations", text)       # the use passage and its quote
        self.assertIn("D2 = specific use", text)
        self.assertIn("N = no own use (talk)", text)
        self.assertIn("NEEDS_REVIEW  (confidence 0.62 below 0.70)", text)  # the held label
        self.assertIn("Person's decision", text)
        self.assertIn("label saved by the full run", text)                 # says where the label comes from
        self.assertIn("ai-adoption-index.streamlit.app", text)

    def test_score_matches_the_published_score(self):
        _, text = run(["--saved", "--no-pause"])
        scores = demo.read_csv(demo.SECTOR / "agent_scores_reviewed.csv")
        want = next(r["ai_use_score"] for r in scores
                    if r["ticker"] == demo.SCORE_FIRM and r["fiscal_year"] == demo.SCORE_YEAR)
        self.assertIn(f"/ 33 x 100 = AI Use Score {want}", text)

    def test_mock_mode_shows_saved_labels_not_mock_ones(self):
        rc, text = run(["--no-pause"])                 # provider is mock here
        self.assertEqual(rc, 0)
        self.assertIn("label saved by the full run", text)
        self.assertNotIn("mock", text)

    def test_example_passages_exist(self):
        rows = {r["passage_id"] for r in demo.read_csv(demo.PASSAGES)}
        self.assertLessEqual({demo.USE_ID, demo.TALK_ID, demo.HELD_ID}, rows)

    def test_label_your_own_sentence(self):
        rc, text = run(["--text", "We deployed an AI assistant that answered 3 million client questions in 2025.",
                        "--company", "Acme Bank"])
        self.assertEqual(rc, 0)
        self.assertIn("Acme Bank", text)
        self.assertIn("Guardrail:", text)


if __name__ == "__main__":
    unittest.main()
