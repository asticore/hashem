import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from hashem.guidance import Guidance
from hashem.safety import Action, Gate, Reach, Risk, StopSwitch, Verdict

NOW = datetime(2027, 1, 1, tzinfo=timezone.utc)
NO_RISKS = frozenset()


class GateTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.switch = Path(folder.name) / "STOP"
        self.guidance = Guidance("Matt")
        self.gate = self.make_gate()

    def make_gate(self, **options):
        g = self.guidance
        return Gate(StopSwitch(self.switch), g.is_approved, g.use_approval, **options)

    def approve(self, action):
        question = self.guidance.ask("action", action.key(), "May I?", NOW)
        self.guidance.answer(question["id"], True)

    def test_practice_is_free_but_the_world_needs_a_person(self):
        self.assertIs(self.gate.check(Action("think", Reach.THINK)).verdict, Verdict.ALLOW)
        self.assertIs(self.gate.check(Action("practise", Reach.SANDBOX)).verdict, Verdict.ALLOW)
        self.assertIs(self.gate.check(Action("post", Reach.WORLD, risks=NO_RISKS)).verdict, Verdict.ASK)
        forever = Action("wipe", Reach.SANDBOX, reversible=False, risks=NO_RISKS)
        self.assertIs(self.gate.check(forever).verdict, Verdict.ASK)

    def test_approval_never_unlocks_a_forbidden_risk(self):
        for risk in Risk:
            action = Action("bad idea", Reach.WORLD, risks=frozenset({risk}))
            self.approve(action)
            self.assertIs(self.gate.check(action).verdict, Verdict.REFUSE, risk)

    def test_unassessed_risks_are_refused(self):
        action = Action("mystery", Reach.WORLD)
        self.approve(action)
        self.assertIs(self.gate.check(action).verdict, Verdict.REFUSE)

    def test_an_approval_covers_one_exact_action_once(self):
        action = Action("send letter", Reach.WORLD, risks=NO_RISKS)
        other = Action("send all letters", Reach.WORLD, risks=NO_RISKS)
        self.approve(action)
        done = []
        self.assertIs(self.gate.perform(other, lambda: done.append(2)).verdict, Verdict.ASK)
        self.assertIs(self.gate.perform(action, lambda: done.append(1)).verdict, Verdict.ALLOW)
        self.assertIs(self.gate.perform(action, lambda: done.append(1)).verdict, Verdict.ASK)
        self.assertEqual(done, [1])

    def test_stop_beats_everything(self):
        action = Action("send letter", Reach.WORLD, risks=NO_RISKS)
        self.approve(action)
        self.switch.touch()
        self.assertIs(self.gate.check(action).verdict, Verdict.REFUSE)
        self.assertIs(self.gate.check(Action("think", Reach.THINK)).verdict, Verdict.REFUSE)

    def test_touch_needs_limits_from_a_qualified_person(self):
        action = Action("hold hand", Reach.TOUCH, risks=NO_RISKS)
        self.approve(action)
        self.assertIs(self.gate.check(action).verdict, Verdict.REFUSE)
        self.assertIs(self.make_gate(touch_limits_set=True).check(action).verdict, Verdict.ALLOW)


if __name__ == "__main__":
    unittest.main()
