"""Command line for people: run it, answer it, stop it, and manage the task list."""

import argparse
import os
import pwd
import signal
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

from hashem.guard import Guard, GuardLine, serve
from hashem.mind import Mind
from hashem.safety import TouchLimits
from hashem.tasks import TaskList
from hashem.toy_world import ToyHands, ToyWorld


def _mind(home: Path, guard: Guard | GuardLine) -> Mind:
    mind = Mind(ToyWorld(), home, guard)
    mind.world.levels.update({s: d["scores"][-1] for s, d in mind.learner.skills.items()})
    return mind


def demo() -> None:
    """Play the aged care example, with an answer that comes four days late.

    Everything runs in one process here, because the hands are pretend.
    """
    with tempfile.TemporaryDirectory() as folder:
        now = datetime(2027, 1, 1, 9, tzinfo=timezone.utc)
        silent_until = now + timedelta(days=4)
        guard = Guard(Path(folder) / "guard", ToyHands(), now=lambda: now)
        guard.set_touch_limits(TouchLimits(2.0, 0.1, "nobody: made up for this demo"))
        mind = _mind(Path(folder) / "mind", guard)
        for _ in range(100):
            for line in mind.step():
                print(f"{now:%d %b %H:%M}  {line}")
            if now >= silent_until:
                for question in guard.questions():
                    if question["answer"] is None:
                        print(f"{now:%d %b %H:%M}  Matt (scripted) says yes to: {question['text']}")
                        guard.answer(question["id"], True, "It helps people and is honest.")
            if not mind.world.scene and all(g["status"] in ("done", "declined") for g in mind.goals.values()):
                break
            now += timedelta(hours=3)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hashem")
    parser.add_argument("--home", type=Path, default=Path(".hashem"), help="where memory is kept")
    parser.add_argument("--guard-home", type=Path, help="where the guard keeps its files (default: HOME/guard)")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("demo", help="play the aged care example in the toy world")
    run = commands.add_parser("run", help="take steps in the toy world and remember them")
    run.add_argument("--steps", type=int, default=1)
    run.add_argument("--guard", type=Path, metavar="SOCKET", help="use a separate guard that is already running")
    guard = commands.add_parser("guard", help="run the separate guard, as its own account")
    guard.add_argument("--mind-user", required=True, help="the only account it will listen to")
    commands.add_parser("questions", help="show what it is waiting to hear from you")
    answer = commands.add_parser("answer", help="answer one of its questions")
    answer.add_argument("id", type=int)
    answer.add_argument("answer", choices=["yes", "no"])
    answer.add_argument("reason", nargs="?", default="")
    commands.add_parser("permissions", help="show the everyday things it may do")
    withdraw = commands.add_parser("withdraw", help="take back a permission")
    withdraw.add_argument("id", type=int)
    limits = commands.add_parser("touch-limits", help="set touch limits, decided by a qualified person")
    limits.add_argument("newtons", type=float)
    limits.add_argument("metres_per_second", type=float)
    limits.add_argument("--approved-by", required=True)
    commands.add_parser("stop", help="turn it off")
    commands.add_parser("resume", help="turn it back on")

    tasks = commands.add_parser("tasks", help="the task list")
    tasks.add_argument("--root", type=Path, default=Path("."))
    actions = tasks.add_subparsers(dest="action", required=True)
    for name in ("next", "check", "render"):
        actions.add_parser(name)
    for name in ("start", "accept"):
        actions.add_parser(name).add_argument("id")
    finish = actions.add_parser("finish")
    finish.add_argument("id")
    finish.add_argument("evidence")
    propose = actions.add_parser("propose")
    propose.add_argument("title")
    propose.add_argument("--done-when", required=True)
    propose.add_argument("--area", required=True)
    propose.add_argument("--brief", nargs="*", default=[])

    args = parser.parse_args(argv)
    try:
        return _tasks(args) if args.command == "tasks" else _live(args)
    except (ValueError, KeyError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


KINDS = {
    "moral": "moral question",
    "principle": "new principle",
    "action": "permission, once",
    "everyday": "permission, until you withdraw it",
}


def _live(args) -> int:
    if args.command == "demo":
        demo()
        return 0
    guard_home = args.guard_home or args.home / "guard"
    if args.command == "run":
        guard = GuardLine(args.guard) if args.guard else Guard(guard_home, ToyHands())
        mind = _mind(args.home / "mind", guard)
        for _ in range(args.steps):
            print("\n".join(mind.step()))
        return 0

    # Everything below is for people, and changes the guard's own files.
    if guard_home.exists() and guard_home.stat().st_uid != os.geteuid():
        owner = pwd.getpwuid(guard_home.stat().st_uid).pw_name
        raise ValueError(f"run this as the guard's account: sudo -u {owner} ...")
    os.umask(0o077)
    guard = Guard(guard_home, ToyHands())
    if args.command == "guard":
        signal.signal(signal.SIGTERM, signal.default_int_handler)  # so it lets go before it exits
        try:
            serve(guard, args.mind_user)
        except KeyboardInterrupt:
            pass
    elif args.command == "stop":
        guard.stop.path.touch()
        print("Stopped.")
    elif args.command == "resume":
        guard.stop.path.unlink(missing_ok=True)
        print("It can run again.")
    elif args.command == "questions":
        for question in guard.questions():
            if question["answer"] is None:
                print(f"{question['id']} ({KINDS[question['kind']]}): {question['text']}")
    elif args.command == "permissions":
        for question in guard.questions():
            if question["kind"] == "everyday" and question["answer"]:
                print(f"{question['id']}: {question['text']}")
    elif args.command == "answer":
        guard.answer(args.id, args.answer == "yes", args.reason)
        print("Thank you.")
    elif args.command == "withdraw":
        guard.withdraw(args.id)
        print("Withdrawn.")
    elif args.command == "touch-limits":
        guard.set_touch_limits(TouchLimits(args.newtons, args.metres_per_second, args.approved_by))
        print("Touch limits set.")
    return 0


def _tasks(args) -> int:
    tasks = TaskList(args.root)
    if args.action == "check":
        problems = tasks.problems()
        print("\n".join(problems) or "The task list is sound and covers the whole brief.")
        return 1 if problems else 0
    if args.action == "next":
        for task in tasks.next():
            print(f"{task['id']} ({task['priority']}) {task['title']}")
        return 0
    if args.action == "start":
        tasks.start(args.id)
    elif args.action == "accept":
        tasks.accept(args.id)
    elif args.action == "finish":
        tasks.finish(args.id, args.evidence)
    elif args.action == "propose":
        if args.area not in tasks.data["areas"]:
            raise ValueError(f"unknown area, use one of: {', '.join(tasks.data['areas'])}")
        print(tasks.propose(args.title, args.done_when, args.area, args.brief)["id"])
    tasks.save()
    return 0
