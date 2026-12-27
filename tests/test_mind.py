import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from hashem.mind import Mind, Need
from hashem.safety import Risk
from hashem.toy_world import ToyWorld

NOW = datetime(2027, 1, 1, tzinfo=timezone.utc)
ROBOT = "build a humanoid aged care helper"
LETTERS = "rewrite confusing health letters in plain words"


class MindTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.world = ToyWorld()
        self.mind = Mind(self.world, self.home)
        self.now = NOW

    def live(self, steps, answer=None):
        told = []
        for _ in range(steps):
            told += self.mind.step(self.now)
            self.now += timedelta(hours=3)
            for question in self.mind.guidance.waiting() if answer is not None else []:
                self.mind.guidance.answer(question["id"], answer)
        return told

    def test_it_sets_goals_and_works_without_a_prompt(self):
        told = self.live(1)
        self.assertIn(ROBOT, self.mind.goals)
        self.assertTrue(any(line.startswith("Learning to") for line in told))

    def test_without_an_answer_it_keeps_learning_but_never_acts(self):
        self.live(200)
        self.assertEqual(self.world.performed, [])
        self.assertEqual(self.mind.goals[ROBOT]["status"], "ready")
        self.assertEqual(self.mind.goals[LETTERS]["status"], "ready")

    def test_the_whole_aged_care_story(self):
        self.live(200, answer=True)
        self.assertEqual(sorted(self.world.performed), sorted([ROBOT, LETTERS]))
        learned = {s["name"] for s in self.mind.goals[ROBOT]["skills"]}
        self.assertLessEqual({
            "look natural", "act natural", "move naturally", "use slight humour", "understand humour",
            "build my own charisma", "touch gently and slowly", "follow requests however they are said",
            "confirm, then do", "cook", "sound normal",
        }, learned)

    def test_no_means_no(self):
        self.live(200, answer=False)
        self.assertEqual(self.world.performed, [])
        self.assertEqual({g["status"] for g in self.mind.goals.values()}, {"declined"})

    def test_a_no_to_acting_is_respected_after_a_yes_to_the_idea(self):
        for _ in range(200):
            self.live(1)
            for q in self.mind.guidance.waiting():
                self.mind.guidance.answer(q["id"], q["kind"] != "action")
        self.assertEqual(self.world.performed, [])

    def test_memory_survives_a_restart(self):
        self.live(20)
        again = Mind(self.world, self.home)
        self.assertEqual(again.goals, self.mind.goals)
        self.assertEqual(again.learner.state, self.mind.learner.state)
        self.assertEqual(again.guidance.questions, self.mind.guidance.questions)

    def test_the_stop_switch_freezes_it(self):
        self.live(5)
        (self.home / "STOP").touch()
        before = (self.home / "mind.json").read_text()
        self.live(5)
        self.assertEqual((self.home / "mind.json").read_text(), before)
        self.assertTrue((self.home / "STOP").exists())

    def test_a_goal_with_a_forbidden_risk_is_dropped_even_if_approved(self):
        need = Need("trick people", "nobody", "", 1.0, ("odd",), (), frozenset({Risk.DECEIVES}))
        self.world.observe = lambda: [need]
        self.live(5, answer=True)
        self.assertEqual(self.world.performed, [])
        self.assertEqual(self.mind.goals["trick people"]["status"], "declined")


if __name__ == "__main__":
    unittest.main()
