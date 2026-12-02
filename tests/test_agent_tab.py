"""Agent Demo tab: steps through offline, and the live guardrail blocks a made-up quote."""
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "src/dashboard/app.py"


def click(app, key, times=1):
    for _ in range(times):
        app.button(key=key).click().run(timeout=30)
        assert not app.exception, app.exception
    return app


def text(app):
    return "\n".join(m.value for m in app.markdown)


class AgentTabTests(unittest.TestCase):
    def setUp(self):
        self.app = AppTest.from_file(str(APP)).run(timeout=30)

    def test_plan_replay_runs_every_tool(self):
        click(self.app, "agent_plan_step_next", 5)
        steps = [e.label for e in self.app.expander if e.label.startswith("Step")]
        self.assertEqual(len(steps), 4)
        self.assertFalse(any('"error"' in j.value for j in self.app.json))
        self.assertIn("the agent answered", text(self.app))

    def test_real_label_passes_and_made_up_quote_is_held(self):
        click(self.app, "agent_label_step_next", 4)
        self.assertTrue(any("counts as D2" in s.value for s in self.app.success))
        self.app.checkbox(key="agent_tamper").check().run(timeout=30)
        self.assertTrue(any("quote not found" in e.value for e in self.app.error))
        self.assertIn("never reaches the score", text(self.app))

    def test_every_example_matches_the_saved_guardrail_result(self):
        click(self.app, "agent_label_step_next", 4)
        for choice, want in (("Citigroup: only talks about AI", "counts as N"),
                             ("BNY Mellon: held for a person", "0.62 below 0.70")):
            self.app.selectbox(key="agent_example").select(choice).run(timeout=30)
            self.assertFalse(self.app.exception)
            self.assertTrue(any(want in b.value for b in [*self.app.success, *self.app.error]), choice)


if __name__ == "__main__":
    unittest.main()
