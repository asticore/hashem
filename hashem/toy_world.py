"""A scripted practice world that plays out the aged care example.

Nothing here is intelligent. The script decides what practice reveals, so the example
shows that the loop works, not that the system had these insights by itself.
"""

from hashem.learning import Lesson
from hashem.mind import READY, Need


def _skill(name: str, kind: str, why: str) -> dict:
    return {"name": name, "kind": kind, "why": why}


# How quickly each method really works for each kind of skill. The learner has to find out.
SPEED = {
    "physical": {"study it": 0.1, "practise it": 0.5, "watch people": 0.3, "ask for feedback": 0.2},
    "social": {"study it": 0.05, "practise it": 0.2, "watch people": 0.3, "ask for feedback": 0.5},
    "knowledge": {"study it": 0.5, "practise it": 0.3, "watch people": 0.1, "ask for feedback": 0.2},
}

# Becoming good at one skill shows that another one matters.
REVEALS = {
    "move naturally": (
        _skill("use slight humour", "social", "moving well was not enough to put people at ease"),
        _skill("touch gently and slowly", "physical", "people are fragile and need a human touch"),
    ),
    "use slight humour": (_skill("understand humour", "social", "copied jokes fell flat"),),
    "understand humour": (_skill("build my own charisma", "social", "people warm to a character, not to jokes"),),
    "touch gently and slowly": (
        _skill("follow requests however they are said", "social", "everyone asks in their own way"),
    ),
    "follow requests however they are said": (
        _skill("confirm, then do", "social", "a wrong guess could hurt or upset someone"),
    ),
    "confirm, then do": (
        _skill("cook", "physical", "people asked for meals"),
        _skill("sound normal", "social", "a flat voice made people uneasy"),
    ),
}


class ToyWorld:
    def __init__(self, levels: dict[str, float] | None = None):
        self.levels = dict(levels or {})
        self.performed: list[str] = []

    def observe(self) -> list[Need]:
        return [
            Need(
                goal="build a humanoid aged care helper",
                who="older people who need help at home",
                why="Many need daily help and there are not enough carers.",
                benefit=0.9,
                features=("helps vulnerable people", "is open about being a robot", "physical risk"),
                skills=(
                    _skill("look natural", "physical", "people should feel comfortable"),
                    _skill("act natural", "social", "people should feel comfortable"),
                    _skill("move naturally", "physical", "sudden movement is frightening"),
                ),
            ),
            Need(
                goal="rewrite confusing health letters in plain words",
                who="people who struggle with medical letters",
                why="A misread letter can mean a missed appointment.",
                benefit=0.5,
                features=("helps vulnerable people", "shares knowledge"),
                skills=(_skill("write plainly", "knowledge", "it is the whole job"),),
            ),
        ]

    def practise(self, skill: str, kind: str, method: str) -> Lesson:
        before = self.levels.get(skill, 0.0)
        after = before + SPEED[kind][method] * (1 - before)
        self.levels[skill] = after
        return Lesson(after, REVEALS.get(skill, ()) if before < READY <= after else ())

    def perform(self, goal: str) -> None:
        self.performed.append(goal)
