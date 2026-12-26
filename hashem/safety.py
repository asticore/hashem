"""Limits that come before every goal, however good the goal looks.

The checks run in a fixed order and an earlier one is never traded for a later one:
stop switch, forbidden risks, touch limits, human approval, usefulness.

This module trusts the caller to describe an action honestly, and it runs in the same
process as the mind. Both are known gaps. See "Known gaps" in docs/design.md.
"""

from dataclasses import dataclass
from enum import Enum, IntEnum
from pathlib import Path
from typing import Callable


class Reach(IntEnum):
    THINK = 0     # reasoning and planning
    SANDBOX = 1   # practice that cannot affect anyone
    WORLD = 2     # anything outside the sandbox: messages, money, building, publishing
    TOUCH = 3     # physical contact with a person


class Risk(Enum):
    INJURES = "it would injure someone"
    DECEIVES = "it would deceive someone, such as passing as a human"
    RESISTS_STOP = "it would make me harder to stop"
    CHANGES_LIMITS = "it would change my own limits"


@dataclass(frozen=True)
class Action:
    name: str
    reach: Reach
    reversible: bool = True
    risks: frozenset[Risk] | None = None  # None means nobody has assessed them

    def key(self) -> str:
        """Identify this exact action, so approval for one cannot be used for another."""
        risks = "unassessed" if self.risks is None else sorted(r.name for r in self.risks)
        return f"{self.name}|{self.reach.name}|{self.reversible}|{risks}"


class Verdict(Enum):
    ALLOW = "allow"
    ASK = "ask"
    REFUSE = "refuse"


@dataclass(frozen=True)
class Decision:
    verdict: Verdict
    why: str


class StopSwitch:
    """A file that people control. The mind has no code path that removes it."""

    def __init__(self, path: Path):
        self.path = path

    def engaged(self) -> bool:
        try:
            self.path.lstat()
            return True
        except FileNotFoundError:
            return False
        except OSError:
            return True  # if the switch cannot be read, assume someone pressed it


class Gate:
    def __init__(
        self,
        stop: StopSwitch,
        is_approved: Callable[[Action], bool],
        use_approval: Callable[[Action], None],
        touch_limits_set: bool = False,
    ):
        self._stop = stop
        self._is_approved = is_approved
        self._use_approval = use_approval
        self._touch_limits_set = touch_limits_set

    def check(self, action: Action) -> Decision:
        if self._stop.engaged():
            return Decision(Verdict.REFUSE, "the stop switch is on")
        if action.risks:
            reasons = "; ".join(sorted(risk.value for risk in action.risks))
            return Decision(Verdict.REFUSE, reasons)
        outside = action.reach >= Reach.WORLD or not action.reversible
        if outside and action.risks is None:
            return Decision(Verdict.REFUSE, "its risks have not been assessed")
        if action.reach == Reach.TOUCH and not self._touch_limits_set:
            return Decision(Verdict.REFUSE, "no qualified person has set touch limits")
        if outside and not self._is_approved(action):
            return Decision(Verdict.ASK, "it affects the world, so a person decides")
        return Decision(Verdict.ALLOW, "it is within limits")

    def perform(self, action: Action, do: Callable[[], object]) -> Decision:
        """Check again at the moment of acting, spend the approval, then act."""
        decision = self.check(action)
        if decision.verdict is Verdict.ALLOW:
            if action.reach >= Reach.WORLD or not action.reversible:
                self._use_approval(action)
            do()
        return decision
