"""Learning skills, and learning which ways of learning work.

`Chooser` is the "learns how to learn" part. It records how much each method helped,
keeps that record per kind of situation, and starts a new kind from what worked overall.
"""

import math
from dataclasses import dataclass


class Chooser:
    """Pick the option that has helped most, while still trying the others sometimes."""

    EXPLORE = 0.1
    SHARED_WEIGHT = 1.0

    def __init__(self, options: list[str], record: dict | None = None):
        self.options = options
        self.record = record if record is not None else {}

    def note(self, situation: str, option: str, benefit: float) -> None:
        if option not in self.options:
            raise ValueError(f"unknown option: {option}")
        seen = self.record.setdefault(situation, {}).setdefault(option, [0, 0.0])
        seen[0] += 1
        seen[1] += benefit

    def overall(self, option: str) -> tuple[int, float]:
        """How often an option was used anywhere, and its average benefit."""
        rows = [r[option] for r in self.record.values() if option in r]
        count = sum(row[0] for row in rows)
        return count, (sum(row[1] for row in rows) / count if count else 0.0)

    def estimate(self, situation: str, option: str) -> float:
        """Average benefit here, leaning on the overall average while evidence is thin."""
        count, total = self.record.get(situation, {}).get(option, (0, 0.0))
        _, shared = self.overall(option)
        return (total + self.SHARED_WEIGHT * shared) / (count + self.SHARED_WEIGHT)

    def choose(self, situation: str) -> str:
        untried = [o for o in self.options if self.overall(o)[0] == 0]
        if untried:
            return untried[0]
        here = self.record.get(situation, {})
        tries = sum(row[0] for row in here.values())

        def score(option: str) -> float:
            count = here.get(option, (0, 0.0))[0]
            curiosity = self.EXPLORE * math.sqrt(math.log(tries + 1) / (count + 1))
            return self.estimate(situation, option) + curiosity

        return max(self.options, key=score)


METHODS = ["study it", "practise it", "watch people", "ask for feedback"]


@dataclass(frozen=True)
class Lesson:
    """What one practice session showed. The world measures the score, not the learner."""

    score: float
    discovered: tuple[dict, ...] = ()  # new skills that turn out to matter


class Learner:
    def __init__(self, state: dict | None = None):
        state = state if state is not None else {}
        self.skills: dict = state.setdefault("skills", {})
        self.methods = Chooser(METHODS, state.setdefault("methods", {}))
        self.state = state

    def level(self, skill: str) -> float:
        return self.skills[skill]["scores"][-1] if skill in self.skills else 0.0

    def recent_progress(self, skill: str) -> float:
        """How fast this skill is improving. Unknown skills are the most interesting."""
        scores = [0.0, *self.skills.get(skill, {"scores": []})["scores"]][-3:]
        if len(scores) < 2:
            return 1.0
        return max(0.0, (scores[-1] - scores[0]) / (len(scores) - 1))

    def practise(self, skill: str, kind: str, attempt) -> tuple[str, Lesson]:
        method = self.methods.choose(kind)
        before = self.level(skill)
        lesson = attempt(skill, kind, method)
        if not 0.0 <= lesson.score <= 1.0:
            raise ValueError(f"score out of range: {lesson.score}")
        self.skills.setdefault(skill, {"kind": kind, "scores": []})["scores"].append(lesson.score)
        self.methods.note(kind, method, lesson.score - before)
        return method, lesson
