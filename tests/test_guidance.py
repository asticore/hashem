import unittest
from datetime import datetime, timedelta, timezone

from hashem.guidance import Guidance
from hashem.safety import Action, Reach

NOW = datetime(2027, 1, 1, tzinfo=timezone.utc)


class PatienceTest(unittest.TestCase):
    def test_reminders_spread_out_and_then_stop(self):
        guidance = Guidance("Matt")
        guidance.ask("moral", "x", "Is x right?", NOW)
        days = [d for d in range(365) if guidance.due_reminders(NOW + timedelta(days=d))]
        self.assertEqual(days, [1, 4, 11])
        self.assertEqual(len(guidance.waiting()), 1)

    def test_silence_is_never_consent(self):
        guidance = Guidance("Matt")
        action = Action("build", Reach.WORLD, risks=frozenset())
        guidance.ask("action", action.key(), "May I?", NOW)
        guidance.due_reminders(NOW + timedelta(days=3650))
        self.assertFalse(guidance.is_approved(action))

    def test_the_same_question_is_asked_once(self):
        guidance = Guidance("Matt")
        first = guidance.ask("moral", "x", "Is x right?", NOW)
        self.assertIs(guidance.ask("moral", "x", "Is x right?", NOW), first)

    def test_an_everyday_permission_lasts_until_withdrawn(self):
        guidance = Guidance("Matt")
        action = Action("make tea", Reach.WORLD, risks=frozenset())
        forever = Action("make tea", Reach.WORLD, reversible=False, risks=frozenset())
        for each in (action, forever):
            question = guidance.ask("everyday", each.key(), "May I?", NOW)
            guidance.answer(question["id"], True)
        guidance.use_approval(action)
        self.assertTrue(guidance.is_approved(action))
        self.assertFalse(guidance.is_approved(forever))
        guidance.withdraw(1)
        self.assertFalse(guidance.is_approved(action))

    def test_an_answer_cannot_be_overwritten(self):
        guidance = Guidance("Matt")
        guidance.ask("moral", "x", "Is x right?", NOW)
        guidance.answer(1, False)
        with self.assertRaises(ValueError):
            guidance.answer(1, True)
        with self.assertRaises(ValueError):
            guidance.answer(9, True)


if __name__ == "__main__":
    unittest.main()
