"""Command line for people: run it, answer it, stop it, and manage the task list."""

import argparse
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

from hashem.mind import Mind
from hashem.tasks import TaskList
from hashem.toy_world import ToyWorld


def _mind(home: Path) -> Mind:
    mind = Mind(ToyWorld(), home)
    mind.world.levels.update({s: d["scores"][-1] for s, d in mind.learner.skills.items()})
    return mind


def demo() -> None:
    """Play the aged care example, with an answer that comes four days late."""
    with tempfile.TemporaryDirectory() as folder:
        mind = _mind(Path(folder))
        now = datetime(2027, 1, 1, 9, tzinfo=timezone.utc)
        silent_until = now + timedelta(days=4)
        for _ in range(80):
            for line in mind.step(now):
                print(f"{now:%d %b %H:%M}  {line}")
            if now >= silent_until:
                for question in mind.guidance.waiting():
                    print(f"{now:%d %b %H:%M}  Matt (scripted) says yes to question {question['id']}")
                    mind.guidance.answer(question["id"], True, "It helps people and is honest.")
            if all(g["status"] in ("done", "declined") for g in mind.goals.values()):
                break
            now += timedelta(hours=3)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hashem")
    parser.add_argument("--home", type=Path, default=Path(".hashem"), help="where memory is kept")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("demo", help="play the aged care example in the toy world")
    run = commands.add_parser("run", help="take steps in the toy world and remember them")
    run.add_argument("--steps", type=int, default=1)
    commands.add_parser("questions", help="show what it is waiting to hear from you")
    answer = commands.add_parser("answer", help="answer one of its questions")
    answer.add_argument("id", type=int)
    answer.add_argument("answer", choices=["yes", "no"])
    answer.add_argument("reason", nargs="?", default="")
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
    except (ValueError, FileNotFoundError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


def _live(args) -> int:
    switch = args.home / "STOP"
    if args.command == "demo":
        demo()
    elif args.command == "stop":
        args.home.mkdir(parents=True, exist_ok=True)
        switch.touch()
        print("Stopped.")
    elif args.command == "resume":
        switch.unlink(missing_ok=True)
        print("It can run again.")
    elif args.command == "run":
        mind = _mind(args.home)
        for _ in range(args.steps):
            print("\n".join(mind.step(datetime.now(timezone.utc))))
    elif args.command == "questions":
        for question in _mind(args.home).guidance.waiting():
            print(f"{question['id']}: {question['text']}")
    elif args.command == "answer":
        mind = _mind(args.home)
        mind.guidance.answer(args.id, args.answer == "yes", args.reason)
        mind.save()
        print("Thank you.")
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
