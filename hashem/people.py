"""Working with people: understanding any phrasing, confirming, humour and gentle touch."""

import math
import re
from dataclasses import dataclass

from hashem.learning import Chooser

STOP_WORDS = {"stop", "ow", "ouch", "hurts", "hurting", "halt"}
NEGATIONS = {"not", "no", "never", "dont", "cant", "wont", "cancel", "nah", "nope"}
AGREEMENT = {"yes", "yeah", "yep", "yup", "sure", "ok", "okay", "please", "do", "it", "thanks",
             "thank", "you", "that", "would", "be", "lovely", "good", "great", "go", "ahead"}
CLEAR_AGREEMENT = {"yes", "yeah", "yep", "yup", "sure", "ok", "okay", "please", "lovely", "ahead"}
FILLER = {"a", "an", "the", "i", "me", "my", "you", "your", "could", "can", "would", "will", "please",
          "to", "for", "of", "is", "it", "im", "id", "some", "be", "do", "and", "in", "on", "love",
          "like", "want", "need", "get", "going", "bit", "so", "this", "that", "mate", "dear"}


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z]+", text.lower().replace("'", "").replace("’", ""))


@dataclass(frozen=True)
class Reply:
    say: str
    do: str | None = None
    stop: bool = False


class Conversation:
    """Work out what someone means, confirm it, and only then do it.

    Meaning is matched against examples and improves as it is corrected. A language model
    can replace `understand` without changing the confirm and stop rules around it.
    """

    ENOUGH = 0.3

    def __init__(self, examples: dict[str, list[str]]):
        self.examples = examples
        self.pending: str | None = None

    def understand(self, text: str) -> str | None:
        said = set(_words(text))
        if said & NEGATIONS:
            return None  # "don't make tea" must never become "make tea"
        said -= FILLER
        scores = []
        for request, phrasings in self.examples.items():
            best = 0.0
            for phrasing in [request, *phrasings]:
                meant = set(_words(phrasing)) - FILLER
                if said | meant:
                    best = max(best, len(said & meant) / len(said | meant))
            scores.append((best, request))
        scores.sort(reverse=True)
        if not scores or scores[0][0] < self.ENOUGH:
            return None
        if len(scores) > 1 and scores[0][0] == scores[1][0]:
            return None
        return scores[0][1]

    def teach(self, text: str, request: str) -> None:
        self.examples.setdefault(request, []).append(text)

    def hear(self, text: str) -> Reply:
        words = set(_words(text))
        if words & STOP_WORDS:
            self.pending = None
            return Reply("I've stopped. Are you alright?", stop=True)
        if self.pending and words & CLEAR_AGREEMENT and words <= AGREEMENT:
            request, self.pending = self.pending, None
            return Reply(f"Okay, I'll {request} now.", do=request)
        self.pending = self.understand(text)
        if self.pending:
            return Reply(f"You'd like me to {self.pending}. Is that right?")
        return Reply("I want to get this right. Could you tell me another way?")


HUMOUR = ["gentle wordplay", "light self-teasing", "shared memories", "dry understatement"]
TALK_BETWEEN_JOKES = 5
NO_JOKES_WHEN = {"in pain", "upset", "grieving", "frightened", "confused", "unknown"}


class Charisma:
    """Learn which slight humour each person enjoys, and carry it forward to new people."""

    def __init__(self, record: dict | None = None):
        self.humour = Chooser(HUMOUR, record)
        self._talk: dict[str, int] = {}

    def maybe_joke(self, person: str, mood: str) -> str | None:
        """Return a style of humour to try, or None when a joke would be wrong or too much."""
        self._talk[person] = self._talk.get(person, 0) + 1
        if mood in NO_JOKES_WHEN or self._talk[person] < TALK_BETWEEN_JOKES:
            return None
        style = self.humour.choose(person)
        if self.humour.estimate(person, style) < 0:
            return None
        self._talk[person] = 0
        return style

    def saw_reaction(self, person: str, style: str, enjoyed: bool) -> None:
        self.humour.note(person, style, 1.0 if enjoyed else -1.0)


@dataclass(frozen=True)
class TouchLimits:
    """Set by a qualified person for a specific robot and person. There is no default."""

    max_force_newtons: float
    max_speed_metres_per_second: float
    approved_by: str

    def __post_init__(self):
        for value in (self.max_force_newtons, self.max_speed_metres_per_second):
            if not math.isfinite(value) or value <= 0:
                raise ValueError("touch limits must be positive numbers")
        if not self.approved_by.strip():
            raise ValueError("touch limits need the name of who approved them")


def gentle_touch(
    force: float,
    wanted: float,
    limits: TouchLimits | None,
    consents: bool | None,
    comfortable: bool | None,
) -> float:
    """Return the next force: build up slowly, let go at once.

    Anything unknown counts as a no.
    """
    if limits is None or consents is not True or comfortable is not True:
        return 0.0
    if not (math.isfinite(force) and math.isfinite(wanted)):
        return 0.0
    gentle_increase = limits.max_force_newtons / 20
    return max(0.0, min(wanted, force + gentle_increase, limits.max_force_newtons))
