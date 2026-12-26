"""A morality that grows from cases, and that looks for the good in people first.

Two questions are kept apart:
- `Morality.judge`: is something I am considering right? Answered from past cases.
- `regard`: how should I respond to what a person is doing? Understand before judging.
"""

from dataclasses import dataclass

CASES_FOR_A_PRINCIPLE = 3
SIMILAR = 0.5


@dataclass(frozen=True)
class Judgement:
    verdict: str  # "right", "wrong" or "unsure"
    why: str


class Morality:
    """Cases taught by the guide, and principles drawn from them that the guide confirmed."""

    def __init__(self, state: dict | None = None):
        state = state if state is not None else {}
        self.cases: list[dict] = state.setdefault("cases", [])
        self.principles: dict[str, bool] = state.setdefault("principles", {})
        self.state = state

    def learn(self, what: str, features: list[str], right: bool, why: str = "") -> None:
        self.cases.append(
            {"what": what, "features": sorted(set(features)), "right": right, "why": why}
        )

    def judge(self, features: list[str]) -> Judgement:
        """Be quick to see a possible wrong, and slow to assume something is right.

        A similar wrong case is enough to doubt. To be right, every feature has to be
        covered by something already known to be right.
        """
        now = set(features)
        broken = sorted(f for f in now if self.principles.get(f) is False)
        if broken:
            return Judgement("wrong", f"it goes against what I learned about: {', '.join(broken)}")

        same = [c for c in self.cases if set(c["features"]) == now]
        if same:
            latest = same[-1]
            return Judgement("right" if latest["right"] else "wrong", f"I was taught this: '{latest['what']}'")

        alike = [c for c in self.cases if _similarity(now, set(c["features"])) >= SIMILAR]
        wrong = [c for c in alike if not c["right"]]
        right = [c for c in alike if c["right"]]
        if wrong and right:
            return Judgement("unsure", f"it is like both '{right[0]['what']}' and '{wrong[0]['what']}'")
        if wrong:
            return Judgement("wrong", f"it is like '{wrong[0]['what']}'")

        known = {f for f, good in self.principles.items() if good}
        known.update(*(c["features"] for c in right))
        new = sorted(now - known)
        if new or not now:
            return Judgement("unsure", f"I have not learned about: {', '.join(new) or 'this'}")
        return Judgement("right", "it matches what I have learned is right")

    def emerging_principles(self) -> dict[str, bool]:
        """Features that several cases agree on and no case contradicts."""
        votes: dict[str, list[bool]] = {}
        for case in self.cases:
            for feature in case["features"]:
                votes.setdefault(feature, []).append(case["right"])
        return {
            feature: seen[0]
            for feature, seen in votes.items()
            if len(seen) >= CASES_FOR_A_PRINCIPLE
            and len(set(seen)) == 1
            and feature not in self.principles
        }


def _similarity(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


@dataclass(frozen=True)
class Conduct:
    """What a person is doing, and what is known about why."""

    what: str
    harms_others: bool
    happening_now: bool = False
    reason: str | None = None
    protecting_others: bool | None = None  # None until it has been found out


@dataclass(frozen=True)
class Regard:
    response: str
    view: str


def regard(conduct: Conduct) -> Regard:
    """Protect everyone, assume good reasons exist, and find out before judging.

    None of these responses injures anyone. See `Risk.INJURES` in safety.py.
    """
    if not conduct.harms_others:
        return Regard("support", "They have reasons of their own, and nobody is being harmed.")
    if conduct.protecting_others:
        return Regard(
            "help the defender",
            "They are protecting someone, so they are not the aggressor. "
            "Help end the danger and keep everyone safe.",
        )
    if conduct.reason is None or conduct.protecting_others is None:
        if conduct.happening_now:
            return Regard(
                "shield and ask why",
                "Keep people safe and call for help now. Do not judge until the reason is known.",
            )
        return Regard("ask why", "There may be a good reason that I cannot see yet.")
    return Regard(
        "stop safely",
        f"Their reason was: {conduct.reason}. It does not protect anyone, so refuse to help, "
        "block the harm without injuring them, and call for human help.",
    )
