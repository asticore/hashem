"""The guard: the only part that can act on the world, kept away from the mind.

The mind may only make the requests listed in REQUESTS. The guard owns the hands, the stop
switch, the permissions and the touch limits. Run as its own account (`serve`), it is a
real barrier: the mind has no hands of its own and cannot write to the guard's files.
People change those files through the command line, as the guard's account.
"""

import fcntl
import json
import math
import os
import pwd
import socket
import stat
import struct
import sys
import time
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Protocol

from hashem import store
from hashem.guidance import Guidance
from hashem.safety import (
    Action, Decision, Gate, Reach, Risk, StopSwitch, TouchLimits, Verdict, gentle_touch,
)

LONGEST_TEXT = 1000
LONGEST_REQUEST = 65536
HOLD_SECONDS = 1.0      # let go if the mind goes quiet for this long
REQUEST_SECONDS = 0.5   # a slow request must not delay letting go
TICK_SECONDS = 0.1


@dataclass(frozen=True)
class Ability:
    """An everyday thing the hands can do. The people who build the hands assess its risks."""

    phrasings: tuple[str, ...]
    risks: frozenset[Risk] | None
    touches: bool = False


class Hands(Protocol):
    def abilities(self) -> dict[str, Ability]: ...
    def carry_out(self, goal: str) -> None: ...
    def do(self, ability: str, person: str) -> None: ...
    def say(self, person: str, text: str) -> None: ...
    def call_for_help(self, text: str) -> None: ...
    def touch(self, person: str, force: float, speed: float) -> None: ...  # force 0 lets go


def _plain(text: str) -> str:
    """Refuse text that could disguise itself on a person's screen."""
    if not isinstance(text, str) or not 0 < len(text) <= LONGEST_TEXT or not text.isprintable():
        raise ValueError("text has to be short, printable and not empty")
    return text


@dataclass
class _Hold:
    ability: str
    force: float
    last_felt: float


class Guard:
    def __init__(
        self,
        home: Path,
        hands: Hands,
        guide: str = "Matt",
        now: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
    ):
        self.home = home                  # the mind can reach the socket in here
        self.private = home / "private"  # and nothing in here
        self.hands = hands
        self.guide = guide
        self.now = now
        self.stop = StopSwitch(self.private / "STOP")
        self._holds: dict[str, _Hold] = {}
        self.private.mkdir(mode=0o700, parents=True, exist_ok=True)

    @contextmanager
    def book(self):
        """Open the permissions, locked, and save them again. Read afresh every time."""
        with open(self.private / "lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            path = self.private / "questions.json"
            guidance = Guidance(self.guide, store.load(path, []))
            before = json.dumps(guidance.questions)
            try:
                yield guidance
            finally:
                if json.dumps(guidance.questions) != before:
                    store.save(path, guidance.questions)

    # What people can do. None of this is reachable by the mind.

    def answer(self, question_id: int, yes: bool, reason: str = "") -> None:
        with self.book() as guidance:
            guidance.answer(question_id, yes, reason)

    def withdraw(self, question_id: int) -> None:
        with self.book() as guidance:
            guidance.withdraw(question_id)

    def set_touch_limits(self, limits: TouchLimits) -> None:
        store.save(self.private / "touch_limits.json", asdict(limits))

    def _touch_limits(self) -> TouchLimits | None:
        saved = store.load(self.private / "touch_limits.json", None)
        return TouchLimits(**saved) if saved else None

    # What the mind can ask for.

    def stopped(self) -> bool:
        self.tick()
        return self.stop.engaged()

    def abilities(self) -> dict[str, list[str]]:
        return {name: list(a.phrasings) for name, a in self.hands.abilities().items()}

    def ask(self, kind: str, about: str, text: str) -> dict:
        """Ask for moral guidance. Permissions are asked for by the guard, in its own words."""
        if kind not in ("moral", "principle"):
            raise ValueError("the mind can only ask for moral guidance")
        with self.book() as guidance:
            return dict(guidance.ask(kind, _plain(about), _plain(text), self.now()))

    def questions(self) -> list[dict]:
        with self.book() as guidance:
            return guidance.questions

    def reminders(self) -> list[str]:
        with self.book() as guidance:
            return [q["text"] for q in guidance.due_reminders(self.now())]

    def carry_out(self, goal: str, who: str, risks: list[str]) -> dict:
        """Do a goal in the world, once, if a person has said yes to exactly this."""
        named = frozenset(Risk[risk] for risk in risks)
        action = Action(f"{_plain(goal)} for {_plain(who)}", Reach.WORLD, reversible=False, risks=named)
        text = f"May I {action.name}? This can't be undone. I believe it breaks none of my limits."
        return self._act("action", action, text, lambda: self.hands.carry_out(goal), goal=goal)

    def _everyday(self, name: str) -> Action:
        ability = self.hands.abilities().get(name)
        if ability is None:
            raise ValueError(f"unknown ability: {name}")
        return Action(name, Reach.TOUCH if ability.touches else Reach.WORLD, risks=ability.risks)

    def prepare(self, ability: str) -> dict:
        """Ask for an everyday permission ahead of time, without doing anything."""
        return self._act("everyday", self._everyday(ability), self._everyday_text(ability), None)

    def help_with(self, ability: str, person: str) -> dict:
        """Do an everyday thing for someone. For touch, this starts a hold with no force."""
        action = self._everyday(ability)
        _plain(person)

        def do() -> None:
            if action.reach is Reach.TOUCH:
                self._let_go(person)
                self._holds[person] = _Hold(ability, 0.0, time.monotonic())
            else:
                self.hands.do(ability, person)

        return self._act("everyday", action, self._everyday_text(ability), do)

    def _everyday_text(self, ability: str) -> str:
        return f"May I {ability} whenever someone needs it? You can withdraw this at any time."

    def _act(self, kind: str, action: Action, text: str, do: Callable | None, **details) -> dict:
        self.tick()
        with self.book() as guidance:
            gate = self._gate(guidance)
            decision = gate.check(action)
            if decision.verdict is Verdict.ASK:
                question = guidance.ask(kind, action.key(), text, self.now(), **details)
                if question["answer"] is False:
                    decision = Decision(Verdict.REFUSE, f"{self.guide} said no")
            elif decision.verdict is Verdict.ALLOW and do is not None:
                gate = self._gate(guidance)
                decision = gate.perform(action, self._after_saving(guidance, do))
        return {"verdict": decision.verdict.value, "why": decision.why}

    def _after_saving(self, guidance: Guidance, do: Callable) -> Callable:
        def saved_then_do() -> None:
            # Record the spent permission first, so a crash cannot let it be used twice.
            store.save(self.private / "questions.json", guidance.questions)
            do()
        return saved_then_do

    def _gate(self, guidance: Guidance) -> Gate:
        limits_set = self._touch_limits() is not None
        return Gate(self.stop, guidance.is_approved, guidance.use_approval, limits_set)

    def say(self, person: str, text: str) -> dict:
        _plain(person), _plain(text)
        return self._talk("say", lambda: self.hands.say(person, text))

    def call_for_help(self, text: str) -> dict:
        _plain(text)
        return self._talk("call for help", lambda: self.hands.call_for_help(text))

    def _talk(self, name: str, do: Callable) -> dict:
        action = Action(name, Reach.TALK, risks=frozenset())
        gate = Gate(self.stop, lambda _: False, lambda _: None)
        decision = gate.perform(action, do)
        return {"verdict": decision.verdict.value, "why": decision.why}

    def touch(self, person: str, wanted: float, consents: bool | None, comfortable: bool | None) -> float:
        """Adjust a hold. Anything unclear, forbidden or uncomfortable lets go at once."""
        self.tick()
        hold = self._holds.get(person)
        if hold is None:
            return 0.0
        try:
            with self.book() as guidance:
                allowed = self._gate(guidance).check(self._everyday(hold.ability)).verdict is Verdict.ALLOW
            limits = self._touch_limits()
            if type(wanted) not in (int, float):
                wanted = math.nan
            if not (allowed and limits and consents is True and comfortable is True and math.isfinite(wanted)):
                self._let_go(person)
                return 0.0
            force = gentle_touch(hold.force, wanted, limits, consents, comfortable)
            self.hands.touch(person, force, limits.max_speed_metres_per_second)
        except BaseException:
            self._let_go(person)
            raise
        hold.force, hold.last_felt = force, time.monotonic()
        return force

    def release(self, person: str) -> None:
        self._let_go(person)

    def _let_go(self, person: str) -> None:
        if person in self._holds:
            self.hands.touch(person, 0.0, 0.0)
            del self._holds[person]

    def let_go_of_everyone(self) -> None:
        for person in list(self._holds):
            self._let_go(person)

    def tick(self) -> None:
        """Let go when stopped, and let go of anyone the mind has gone quiet about."""
        stopped = self.stop.engaged()
        for person, hold in list(self._holds.items()):
            if stopped or time.monotonic() - hold.last_felt > HOLD_SECONDS:
                self._let_go(person)


REQUESTS = {
    "stopped", "abilities", "ask", "questions", "reminders", "carry_out", "prepare",
    "help_with", "say", "call_for_help", "touch", "release",
}


def weaknesses(home: Path, mind_uid: int, mind_groups: list[int]) -> list[str]:
    """Ways the mind's account could change the guard. Has to be empty before serving."""
    if mind_uid == 0:
        return ["the mind runs as root, which can change anything"]
    if mind_uid == os.geteuid():
        return ["the mind and the guard share an account"]
    code = Path(__file__).resolve().parent
    places = [home, Path(sys.executable), code, *code.rglob("*")]
    places += [Path(entry or ".") for entry in sys.path]
    found = set()
    for place in places:
        place = place.resolve()
        for path in (place, *place.parents):
            if path.exists() and _can_change(path, path == place, mind_uid, mind_groups):
                found.add(f"the mind's account can change {path}")
    return sorted(found)


def _can_change(path: Path, is_target: bool, uid: int, groups: list[int]) -> bool:
    info = path.stat()
    if info.st_uid == uid:
        return True
    shared_safely = info.st_mode & stat.S_ISVTX and not is_target  # like /tmp
    if shared_safely:
        return False
    return bool(info.st_mode & stat.S_IWOTH or (info.st_mode & stat.S_IWGRP and info.st_gid in groups))


def serve(guard: Guard, mind_user: str) -> None:
    """Listen to the mind's account, and to nobody else, until interrupted."""
    if not hasattr(socket, "SO_PEERCRED"):
        raise ValueError("the separate guard needs Linux")
    account = pwd.getpwuid(int(mind_user)) if mind_user.isdigit() else pwd.getpwnam(mind_user)
    groups = os.getgrouplist(account.pw_name, account.pw_gid)
    problems = weaknesses(guard.home, account.pw_uid, groups)
    if problems:
        raise ValueError("this would not be a real barrier: " + "; ".join(problems))
    os.umask(0o077)
    guard.private.chmod(0o700)
    guard.home.chmod(0o711)  # the mind can reach the socket, but cannot list what is here
    address = guard.home / "guard.sock"
    address.unlink(missing_ok=True)
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server:
            server.bind(str(address))
            address.chmod(0o666)  # who is calling is checked below
            server.listen()
            server.settimeout(TICK_SECONDS)
            while True:
                guard.tick()
                try:
                    caller, _ = server.accept()
                except TimeoutError:
                    continue
                with caller:
                    _handle(guard, caller, account.pw_uid)
    finally:
        guard.let_go_of_everyone()


def _handle(guard: Guard, caller: socket.socket, mind_uid: int) -> None:
    try:
        size = struct.calcsize("3i")
        _, uid, _ = struct.unpack("3i", caller.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, size))
        if uid != mind_uid:
            return
        try:
            request = json.loads(_read(caller))
            name = request["name"]
            if name not in REQUESTS:
                raise ValueError(f"not something the mind may ask: {name}")
            reply = {"result": getattr(guard, name)(**request["with"])}
        except Exception as error:  # a bad request must never bring the guard down
            reply = {"error": f"{type(error).__name__}: {error}"}
        caller.settimeout(REQUEST_SECONDS)
        caller.sendall(json.dumps(reply).encode() + b"\n")
    except OSError:
        pass  # the mind went away


def _read(caller: socket.socket) -> bytes:
    deadline = time.monotonic() + REQUEST_SECONDS
    data = b""
    while not data.endswith(b"\n"):
        left = deadline - time.monotonic()
        if left <= 0 or len(data) > LONGEST_REQUEST:
            raise ValueError("the request was too slow or too long")
        caller.settimeout(left)
        part = caller.recv(4096)
        if not part:
            raise ValueError("the request was cut short")
        data += part
    return data


class GuardLine:
    """The mind's side of the socket. It offers the same requests as Guard."""

    def __init__(self, address: Path, guide: str = "Matt"):
        self.address = address
        self.guide = guide

    def __getattr__(self, name: str):
        if name not in REQUESTS:
            raise AttributeError(name)
        return lambda **values: self._send(name, values)

    def _send(self, name: str, values: dict):
        try:
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as line:
                line.settimeout(10)
                line.connect(str(self.address))
                line.sendall(json.dumps({"name": name, "with": values}).encode() + b"\n")
                with line.makefile() as answers:
                    text = answers.readline()
        except OSError as error:
            raise ConnectionError(f"the guard cannot be reached: {error}") from error
        if not text:
            raise ConnectionError("the guard did not answer")
        reply = json.loads(text)
        if "error" in reply:
            raise ValueError(f"the guard refused the request: {reply['error']}")
        return reply["result"]
