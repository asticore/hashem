import shutil
import tempfile
import unittest
from pathlib import Path

from hashem.tasks import TaskList

REPO = Path(__file__).resolve().parent.parent


class TaskListTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        shutil.copytree(REPO / "tasks", self.root / "tasks")
        shutil.copy(REPO / "TASKS.md", self.root)
        self.tasks = TaskList(self.root)

    def test_the_real_list_is_sound_and_covers_the_whole_brief(self):
        self.assertEqual(TaskList(REPO).problems(), [])

    def test_losing_part_of_the_brief_is_noticed(self):
        for task in self.tasks.tasks:
            task["brief"] = [p for p in task["brief"] if p != "B18"]
        self.assertIn("no task covers brief point B18", self.tasks.problems())

    def test_changing_the_brief_is_noticed(self):
        self.tasks.brief["points"][0]["words"] = "something else"
        self.assertTrue(any("original message" in p for p in self.tasks.problems()))

    def test_circles_and_missing_tasks_are_noticed(self):
        self.tasks.get("T04")["needs"] = ["T08"]
        self.assertTrue(any("wait for each other" in p for p in self.tasks.problems()))
        self.tasks.get("T04")["needs"] = ["T99"]
        self.assertIn("T04 needs T99, which does not exist", self.tasks.problems())

    def test_a_task_goes_from_start_to_finish(self):
        ready = self.tasks.next()[0]["id"]
        self.tasks.start(ready)
        with self.assertRaises(ValueError):
            self.tasks.finish(ready, " ")
        self.tasks.finish(ready, "a test")
        self.tasks.save()
        self.assertEqual(TaskList(self.root).problems(), [])

    def test_blocked_and_proposed_tasks_cannot_start(self):
        with self.assertRaises(ValueError):
            self.tasks.start("T47")
        task = self.tasks.propose("New idea", "It works", "Learning", ["B04"])
        with self.assertRaises(ValueError):
            self.tasks.start(task["id"])
        self.tasks.accept(task["id"])
        self.tasks.start(task["id"])


if __name__ == "__main__":
    unittest.main()
