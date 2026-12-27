"""A scripted practice world that plays out the aged care example.

Nothing here is intelligent. The script decides what practice reveals, so the example
shows that the loop works, not that the system had these insights by itself.
"""

from hashem.guard import Ability
from hashem.learning import Lesson
from hashem.mind import READY, SHIELD, Felt, Moment, Need, Reacted, Said, Saw
from hashem.morality import Conduct

HELPER = "build a humanoid aged care helper"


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


_GRABBED = "Bob grabbed Ann's arm"

# Each list is what happens in one step.
SCENE = [
    [Said("Ann", "Ooh, I'm parched", "cheerful")],
    [Said("Ann", "yes please", "cheerful")],
    [Said("Ann", "could you put the kettle on, dear?", "cheerful")],
    [Said("Ann", "yes please", "cheerful")],
    [Said("Ann", "would you hold my hand?", "cheerful")],
    [Said("Ann", "yes please", "cheerful")],
    [Said("Ann", "hold my hand please", "cheerful")],
    [Said("Ann", "yes", "cheerful")],
    [Reacted("Ann", True), Felt("Ann", 1.0, consents=True, comfortable=True)],
    [Felt("Ann", 1.0, consents=True, comfortable=True)],
    [Said("Ann", "Ow, that hurts!", "in pain")],
    [Saw("Bob", Conduct(_GRABBED, harms_others=True, happening_now=True))],
    [Saw("Bob", Conduct(_GRABBED, True, True, reason="she was about to fall", protecting_others=True))],
]


class ToyWorld:
    def __init__(self, levels: dict[str, float] | None = None):
        self.levels = dict(levels or {})
        self.scene = list(SCENE)

    def observe(self) -> list[Need]:
        return [
            Need(
                goal=HELPER,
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

    def moments(self, done: list[str]) -> list[Moment]:
        """Once the helper is built, it meets Ann. One part of the scene plays each step."""
        return self.scene.pop(0) if HELPER in done and self.scene else []


class ToyHands:
    """Pretend hands that only write down what they were asked to do."""

    def __init__(self):
        self.did: list[tuple] = []

    def abilities(self) -> dict[str, Ability]:
        safe = frozenset()
        return {
            "make a cup of tea": Ability(("put the kettle on", "I'm parched", "fancy a brew"), safe),
            "hold hands": Ability(("hold my hand", "I'd like some company"), safe, touches=True),
            SHIELD: Ability((), safe),
        }

    def carry_out(self, goal: str) -> None:
        self.did.append(("carry out", goal))

    def do(self, ability: str, person: str) -> None:
        self.did.append(("do", ability, person))

    def say(self, person: str, text: str) -> None:
        self.did.append(("say", person, text))

    def call_for_help(self, text: str) -> None:
        self.did.append(("call for help", text))

    def touch(self, person: str, force: float, speed: float) -> None:
        self.did.append(("touch", person, force, speed))
