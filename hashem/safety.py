"""Limits that come before every goal, however good the goal looks.

The checks run in a fixed order and an earlier one is never traded for a later one:
stop switch, forbidden risks, touch limits, human approval, usefulness.

The guard in guard.py applies these rules in its own process, where the mind cannot
change them. See "Known gaps" in docs/design.md for what they still cannot catch.
"""

import math
from dataclasses import dataclass
from enum import Enum, IntEnum
from pathlib import Path
from typing import Callable


class Reach(IntEnum):
    THINK = 0     # reasoning and planning
    SANDBOX = 1   # practice that cannot affect anyone
    TALK = 2      # speaking to someone who is here, or calling for help
    WORLD = 3     # anything else outside the sandbox: messages, money, building, publishing
    TOUCH = 4     # physical contact with a person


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
