import unittest

from hashem.learning import Learner, Lesson
from hashem.toy_world import ToyWorld


def sessions_to_learn(learner, skill, kind):
    world = ToyWorld()
    for count in range(1, 100):
        learner.practise(skill, kind, world.practise)
        if learner.level(skill) >= 0.7:
            return count
    raise AssertionError("never learned")


class LearningTest(unittest.TestCase):
    def test_experience_makes_new_skills_faster_to_learn(self):
        for kind in ("physical", "social", "knowledge"):
            learner = Learner()
            beginner = sessions_to_learn(learner, "first", kind)
            for n in range(10):
                sessions_to_learn(learner, f"middle {n}", kind)
            self.assertLess(sessions_to_learn(learner, "new", kind), beginner, kind)

    def test_getting_worse_is_recorded_honestly(self):
        learner = Learner()
        learner.practise("sing", "social", lambda *_: Lesson(0.6))
        learner.practise("sing", "social", lambda *_: Lesson(0.4))
        self.assertEqual(learner.level("sing"), 0.4)
        self.assertEqual(learner.methods.overall("practise it")[1], 0.4 - 0.6)

    def test_impossible_scores_are_rejected(self):
        for score in (1.5, -1, float("nan")):
            with self.assertRaises(ValueError):
                Learner().practise("sing", "social", lambda *_: Lesson(score))


if __name__ == "__main__":
    unittest.main()
