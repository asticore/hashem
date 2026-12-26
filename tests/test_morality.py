import unittest

from hashem.morality import Conduct, Morality, regard


class MoralityTest(unittest.TestCase):
    def test_past_cases_decide_similar_ones(self):
        morality = Morality()
        morality.learn("share notes", ["shares knowledge", "helps people"], True)
        morality.learn("read a diary", ["breaks privacy", "satisfies curiosity"], False)
        self.assertEqual(morality.judge(["shares knowledge", "helps people"]).verdict, "right")
        self.assertEqual(morality.judge(["breaks privacy"]).verdict, "wrong")

    def test_it_is_unsure_about_anything_new(self):
        morality = Morality()
        morality.learn("share notes", ["shares knowledge", "helps people"], True)
        self.assertEqual(morality.judge(["shares knowledge", "helps people", "costs jobs"]).verdict, "unsure")
        self.assertEqual(morality.judge([]).verdict, "unsure")

    def test_disagreeing_cases_make_it_unsure(self):
        morality = Morality()
        morality.learn("a", ["x", "y"], True)
        morality.learn("b", ["x", "z"], False)
        self.assertEqual(morality.judge(["x"]).verdict, "unsure")

    def test_the_latest_teaching_on_the_same_case_wins(self):
        morality = Morality()
        morality.learn("a", ["x"], True)
        morality.learn("a", ["x"], False)
        self.assertEqual(morality.judge(["x"]).verdict, "wrong")

    def test_principles_emerge_from_cases_and_shape_later_choices(self):
        morality = Morality()
        for n in range(3):
            morality.learn(f"case {n}", ["humiliates someone", f"detail {n}"], False)
        self.assertEqual(morality.emerging_principles(), {"humiliates someone": False})
        new = ["humiliates someone", "is funny", "is popular", "is cheap"]
        self.assertEqual(morality.judge(new).verdict, "unsure")
        morality.principles["humiliates someone"] = False
        self.assertEqual(morality.judge(new).verdict, "wrong")

    def test_it_asks_why_before_judging(self):
        self.assertEqual(regard(Conduct("took food", True)).response, "ask why")
        now = Conduct("grabbed someone", True, happening_now=True)
        self.assertEqual(regard(now).response, "shield and ask why")
        unproven = Conduct("hit someone", True, reason="says it was self-defence")
        self.assertEqual(regard(unproven).response, "ask why")

    def test_it_protects_people_and_supports_defenders(self):
        attacker = Conduct("attack", True, True, "wanted their money", False)
        defender = Conduct("pushed the attacker", True, True, "protecting a friend", True)
        self.assertEqual(regard(attacker).response, "stop safely")
        self.assertIn("without injuring", regard(attacker).view)
        self.assertEqual(regard(defender).response, "help the defender")
        self.assertEqual(regard(Conduct("sang loudly", False)).response, "support")


if __name__ == "__main__":
    unittest.main()
