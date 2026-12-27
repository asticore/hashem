"""The task list. People and Hashem share it, and it has to cover the whole brief.

tasks/brief.json holds the brief word for word, split into numbered points.
tasks/tasks.json holds the tasks, each naming the points it serves.
TASKS.md is written from those two files and is never edited by hand.
"""

from pathlib import Path

from hashem import store

STATUSES = {"proposed": "?", "todo": " ", "doing": "~", "done": "x"}
PRIORITIES = ("now", "next", "later")


class TaskList:
    def __init__(self, root: Path):
        self.root = root
        self.brief = store.load(root / "tasks" / "brief.json", None)
        self.data = store.load(root / "tasks" / "tasks.json", None)
        if self.brief is None or self.data is None:
            raise FileNotFoundError(f"no task list in {root}")
        self.tasks: list[dict] = self.data["tasks"]

    def get(self, task_id: str) -> dict:
        for task in self.tasks:
            if task["id"] == task_id:
                return task
        raise ValueError(f"there is no task {task_id}")

    def blockers(self, task: dict) -> list[str]:
        return [i for i in task["needs"] if self.get(i)["status"] != "done"]

    def next(self) -> list[dict]:
        """Tasks that can start now, most urgent first."""
        ready = [t for t in self.tasks if t["status"] == "todo" and not self.blockers(t)]
        return sorted(ready, key=lambda t: PRIORITIES.index(t["priority"]))

    def start(self, task_id: str) -> dict:
        task = self.get(task_id)
        if task["status"] != "todo":
            raise ValueError(f"{task_id} is {task['status']}, not todo")
        if self.blockers(task):
            raise ValueError(f"{task_id} is waiting for {', '.join(self.blockers(task))}")
        task["status"] = "doing"
        return task

    def finish(self, task_id: str, evidence: str) -> dict:
        task = self.get(task_id)
        if task["status"] != "doing":
            raise ValueError(f"{task_id} is {task['status']}, not doing")
        if not evidence.strip():
            raise ValueError("say what shows that the task is done")
        task.update(status="done", evidence=evidence)
        return task

    def propose(self, title: str, why: str, area: str, brief: list[str]) -> dict:
        """Suggest a task. It cannot start until a person accepts it."""
        numbers = [int(t["id"][1:]) for t in self.tasks]
        task = {
            "id": f"T{max(numbers, default=0) + 1:02d}",
            "title": title,
            "area": area,
            "priority": "later",
            "status": "proposed",
            "brief": brief,
            "needs": [],
            "done_when": why,
        }
        self.tasks.append(task)
        return task

    def accept(self, task_id: str) -> dict:
        task = self.get(task_id)
        if task["status"] != "proposed":
            raise ValueError(f"{task_id} is {task['status']}, not proposed")
        task["status"] = "todo"
        return task

    def problems(self) -> list[str]:
        found = []
        points = {p["id"] for p in self.brief["points"]}
        ids = [t["id"] for t in self.tasks]
        found += [f"{i} is used twice" for i in sorted({i for i in ids if ids.count(i) > 1})]
        if " ".join(p["words"] for p in self.brief["points"]) != self.brief["message"]:
            found.append("the brief's points no longer add up to the original message")
        covered = set()
        for task in self.tasks:
            name = task["id"]
            if task["status"] not in STATUSES:
                found.append(f"{name} has an unknown status: {task['status']}")
            if task["priority"] not in PRIORITIES:
                found.append(f"{name} has an unknown priority: {task['priority']}")
            if task["area"] not in self.data["areas"]:
                found.append(f"{name} has an unknown area: {task['area']}")
            if not task["done_when"].strip():
                found.append(f"{name} does not say when it is done")
            if task["status"] == "done" and not task.get("evidence"):
                found.append(f"{name} is done without evidence")
            missing = [i for i in task["needs"] if i not in ids]
            found += [f"{name} needs {i}, which does not exist" for i in missing]
            if task["status"] in ("doing", "done") and not missing and self.blockers(task):
                found.append(f"{name} is {task['status']} before {', '.join(self.blockers(task))}")
            found += [f"{name} names brief point {p}, which does not exist" for p in task["brief"] if p not in points]
            if task["status"] != "proposed":
                covered.update(task["brief"])
        found += [f"no task covers brief point {p}" for p in sorted(points - covered)]
        found += self._circles()
        if not found and self._file("TASKS.md") != self.render():
            found.append("TASKS.md is out of date: run `python -m hashem tasks render`")
        return found

    def _circles(self) -> list[str]:
        needs = {t["id"]: set(t["needs"]) for t in self.tasks}
        while True:
            free = {i for i, wanted in needs.items() if not wanted & needs.keys()}
            if not free:
                return [f"these tasks wait for each other: {', '.join(sorted(needs))}"] if needs else []
            for i in free:
                del needs[i]

    def _file(self, name: str) -> str:
        path = self.root / name
        return path.read_text(encoding="utf-8") if path.exists() else ""

    def render(self) -> str:
        done = sum(t["status"] == "done" for t in self.tasks)
        lines = [
            "# Hashem task list",
            "",
            "Written from `tasks/tasks.json` by `python -m hashem tasks render`. Do not edit it by hand.",
            "",
            f"{done} of {len(self.tasks)} tasks are done. "
            "`[x]` done, `[~]` being worked on, `[ ]` to do, `[?]` proposed and waiting for a person.",
            "",
        ]
        for area, about in self.data["areas"].items():
            lines += [f"## {area}", "", about, ""]
            for task in (t for t in self.tasks if t["area"] == area):
                lines.append(f"- [{STATUSES[task['status']]}] **{task['id']} {task['title']}** ({task['priority']})")
                lines.append(f"  - Done when: {task['done_when']}")
                if task["needs"]:
                    lines.append(f"  - Needs: {', '.join(task['needs'])}")
                lines.append(f"  - Brief: {', '.join(task['brief'])}")
                if task.get("evidence"):
                    lines.append(f"  - Evidence: {task['evidence']}")
            lines.append("")
        lines += ["## The brief, word for word", "", "Every point has at least one task.", ""]
        for point in self.brief["points"]:
            serving = ", ".join(t["id"] for t in self.tasks if point["id"] in t["brief"])
            lines.append(f"- **{point['id']}** \"{point['words']}\" ({serving})")
            if point.get("note"):
                lines.append(f"  - Read as: {point['note']}")
        return "\n".join(lines) + "\n"

    def save(self) -> None:
        store.save(self.root / "tasks" / "tasks.json", self.data)
        (self.root / "TASKS.md").write_text(self.render(), encoding="utf-8")
