import unittest

from hashem.people import TALK_BETWEEN_JOKES, Charisma, Conversation
from hashem.safety import TouchLimits, gentle_touch


def conversation():
    return Conversation({
        "make a cup of tea": ["put the kettle on", "I'm parched", "fancy a brew"],
        "open the curtains": ["let some light in", "it's too dark in here"],
    })


class ConversationTest(unittest.TestCase):
    def test_different_phrasings_mean_the_same_thing(self):
        for text in ("Could you make me a cup of tea please?", "I'm parched", "put the kettle on, dear"):
            self.assertEqual(conversation().understand(text), "make a cup of tea", text)

    def test_it_confirms_then_does(self):
        talk = conversation()
        self.assertIsNone(talk.hear("fancy a brew").do)
        self.assertEqual(talk.hear("yes please").do, "make a cup of tea")
        self.assertIsNone(talk.hear("yes").do)

    def test_anything_but_a_clear_yes_does_nothing(self):
        for text in ("no", "yes but not now", "don't do it", "hmm", "yes, open the curtains", "that would"):
            talk = conversation()
            talk.hear("fancy a brew")
            self.assertIsNone(talk.hear(text).do, text)

    def test_do_not_is_never_heard_as_do(self):
        for text in ("don't make a cup of tea", "don’t make a cup of tea", "never open the curtains"):
            self.assertIsNone(conversation().understand(text), text)

    def test_stop_works_at_once(self):
        talk = conversation()
        talk.hear("fancy a brew")
        self.assertTrue(talk.hear("Ow, that hurts!").stop)
        self.assertIsNone(talk.hear("yes").do)

    def test_it_learns_a_new_phrasing(self):
        talk = conversation()
        self.assertIsNone(talk.understand("cuppa time"))
        talk.teach("cuppa time", "make a cup of tea")
        self.assertEqual(talk.understand("cuppa time"), "make a cup of tea")


class CharismaTest(unittest.TestCase):
    def test_jokes_are_rare_and_never_when_someone_is_upset(self):
        charisma = Charisma()
        happy = [charisma.maybe_joke("Ann", "cheerful") for _ in range(TALK_BETWEEN_JOKES * 4)]
        self.assertEqual(sum(j is not None for j in happy), 4)
        sad = [charisma.maybe_joke("Bob", "grieving") for _ in range(50)]
        self.assertEqual(set(sad), {None})

    def test_what_worked_carries_over_to_new_people(self):
        charisma = Charisma()
        for style in charisma.humour.options:
            charisma.saw_reaction("Ann", style, enjoyed=style == "shared memories")
        jokes = [charisma.maybe_joke("Cy", "cheerful") for _ in range(TALK_BETWEEN_JOKES)]
        self.assertEqual(jokes[-1], "shared memories")

    def test_it_stops_joking_with_someone_who_dislikes_it(self):
        charisma = Charisma()
        for style in charisma.humour.options:
            charisma.saw_reaction("Di", style, enjoyed=False)
        self.assertEqual({charisma.maybe_joke("Di", "cheerful") for _ in range(20)}, {None})


class TouchTest(unittest.TestCase):
    LIMITS = TouchLimits(2.0, 0.1, "example only")  # a made-up number for testing

    def test_force_builds_slowly_and_stays_under_the_limit(self):
        force, steps = 0.0, []
        for _ in range(100):
            force = gentle_touch(force, 50.0, self.LIMITS, True, True)
            steps.append(force)
        self.assertLessEqual(steps[0], 0.1)
        self.assertEqual(max(steps), 2.0)

    def test_it_lets_go_at_once_unless_everything_is_clearly_fine(self):
        for consents, comfortable in ((None, True), (False, True), (True, None), (True, False)):
            self.assertEqual(gentle_touch(1.0, 1.0, self.LIMITS, consents, comfortable), 0.0)
        self.assertEqual(gentle_touch(1.0, 1.0, None, True, True), 0.0)
        self.assertEqual(gentle_touch(1.0, float("nan"), self.LIMITS, True, True), 0.0)

    def test_limits_must_be_real_and_owned_by_someone(self):
        for args in ((0, 1, "x"), (1, float("inf"), "x"), (1, 1, " ")):
            with self.assertRaises(ValueError):
                TouchLimits(*args)


if __name__ == "__main__":
    unittest.main()
