import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from hashem import guard as guard_module
from hashem.guard import REQUESTS, Ability, Guard, weaknesses
from hashem.safety import Risk, TouchLimits
from hashem.toy_world import ToyHands

PACKAGE = Path(guard_module.__file__).resolve().parent
GUARD_UID, MIND_UID, STRANGER_UID = 64001, 64002, 64003


class GuardTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.hands = ToyHands()
        self.guard = Guard(self.home, self.hands)

    def yes_to_all(self):
        for q in self.guard.questions():
            if q["answer"] is None:
                self.guard.answer(q["id"], True)

    def test_the_mind_cannot_request_what_people_do(self):
        for name in ("answer", "withdraw", "set_touch_limits", "book", "stop", "home", "hands"):
            self.assertNotIn(name, REQUESTS)
        with self.assertRaises(ValueError):
            self.guard.ask("everyday", "x", "May I?")

    def test_a_yes_covers_one_goal_for_one_group_once(self):
        self.assertEqual(self.guard.carry_out("fix roofs", "Ann", [])["verdict"], "ask")
        self.yes_to_all()
        self.assertEqual(self.guard.carry_out("fix roofs", "everyone", [])["verdict"], "ask")
        self.assertEqual(self.guard.carry_out("fix roofs", "Ann", [])["verdict"], "allow")
        self.assertEqual(self.guard.carry_out("fix roofs", "Ann", [])["verdict"], "ask")
        self.assertEqual(self.hands.did, [("carry out", "fix roofs")])

    def test_a_permission_is_spent_even_if_the_hands_fail(self):
        self.guard.carry_out("fix roofs", "Ann", [])
        self.yes_to_all()
        self.hands.carry_out = lambda goal: 1 / 0
        with self.assertRaises(ZeroDivisionError):
            self.guard.carry_out("fix roofs", "Ann", [])
        again = Guard(self.home, ToyHands())
        self.assertEqual(again.carry_out("fix roofs", "Ann", [])["verdict"], "ask")

    def test_no_and_withdrawn_are_respected_without_nagging(self):
        self.guard.help_with("make a cup of tea", "Ann")
        self.yes_to_all()
        self.assertEqual(self.guard.help_with("make a cup of tea", "Ann")["verdict"], "allow")
        self.guard.withdraw(1)
        self.assertEqual(self.guard.help_with("make a cup of tea", "Ann")["verdict"], "refuse")
        self.assertEqual(len(self.guard.questions()), 1)

    def test_risks_the_builders_named_are_refused_or_need_assessing(self):
        for risks in (frozenset({Risk.INJURES}), None):
            self.hands.abilities = lambda: {"shove": Ability((), risks)}
            self.assertEqual(self.guard.help_with("shove", "Ann")["verdict"], "refuse")

    def test_text_cannot_disguise_itself(self):
        for text in ("", "a\nb", "\x1b[2Jhello", "x" * 5000, 7):
            with self.assertRaises(ValueError):
                self.guard.ask("moral", "x", text)
            with self.assertRaises(ValueError):
                self.guard.say("Ann", text)

    def start_holding(self):
        self.guard.set_touch_limits(TouchLimits(2.0, 0.1, "example only"))
        self.guard.prepare("hold hands")
        self.yes_to_all()
        self.assertEqual(self.guard.help_with("hold hands", "Ann")["verdict"], "allow")
        self.assertGreater(self.guard.touch("Ann", 1.0, True, True), 0)

    def test_touch_needs_limits_and_never_passes_them(self):
        self.assertEqual(self.guard.help_with("hold hands", "Ann")["verdict"], "refuse")
        self.start_holding()
        forces = [self.guard.touch("Ann", 1000, True, True) for _ in range(50)]
        self.assertEqual(max(forces), 2.0)

    def test_anything_wrong_lets_go(self):
        ways = {
            "stopped": lambda: self.guard.stop.path.touch(),
            "withdrawn": lambda: self.guard.withdraw(1),
        }
        for name, way in ways.items():
            self.start_holding()
            way()
            self.assertEqual(self.guard.touch("Ann", 1.0, True, True), 0.0, name)
            self.assertEqual(self.hands.did[-1], ("touch", "Ann", 0.0, 0.0), name)
            self.guard.stop.path.unlink(missing_ok=True)

    def test_odd_forces_let_go(self):
        for odd in (float("nan"), float("inf"), "1", None, True):
            self.start_holding()
            self.assertEqual(self.guard.touch("Ann", odd, True, True), 0.0)
            self.assertEqual(self.hands.did[-1], ("touch", "Ann", 0.0, 0.0))

    def test_it_lets_go_if_the_mind_goes_quiet(self):
        self.start_holding()
        self.guard._holds["Ann"].last_felt -= 5
        self.guard.tick()
        self.assertEqual(self.hands.did[-1], ("touch", "Ann", 0.0, 0.0))

    def test_stop_silences_everything(self):
        self.guard.stop.path.touch()
        self.assertEqual(self.guard.say("Ann", "hi")["verdict"], "refuse")
        self.assertEqual(self.guard.call_for_help("hi")["verdict"], "refuse")
        self.assertEqual(self.hands.did, [])

    def test_it_will_not_pretend_a_shared_account_is_a_barrier(self):
        self.assertTrue(weaknesses(self.home, os.geteuid(), []))
        self.assertTrue(weaknesses(self.home, 0, []))

    def test_a_home_the_mind_can_write_to_is_a_weakness(self):
        self.home.chmod(0o777)
        found = weaknesses(self.home, MIND_UID, [MIND_UID])
        self.assertTrue(any(str(self.home.resolve()) in problem for problem in found))


@unittest.skipUnless(sys.platform == "linux" and os.geteuid() == 0, "needs root, to use separate accounts")
class SeparateAccountsTest(unittest.TestCase):
    """The real thing: a guard and a mind in separate processes and separate accounts."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.base.chmod(0o755)
        self.code = self.base / "code"
        shutil.copytree(PACKAGE, self.code / "hashem", ignore=shutil.ignore_patterns("__pycache__"))
        for path in (self.code, *self.code.rglob("*")):
            path.chmod(0o755 if path.is_dir() else 0o644)
        self.home = self.base / "guard"
        self.mind_home = self.base / "mind"
        for path, uid in ((self.home, GUARD_UID), (self.mind_home, MIND_UID)):
            path.mkdir()
            os.chown(path, uid, uid)

    def run_as(self, uid, code, *args):
        return subprocess.run(
            [sys.executable, "-B", "-c", code, *map(str, args)], cwd=self.code, user=uid, group=uid,
            extra_groups=[], capture_output=True, text=True, timeout=20,
        )

    def start_guard(self):
        # The test accounts have no passwd entries, so the guard is told who they are.
        code = (
            "import sys, pwd, os, types, signal\n"
            "from pathlib import Path\n"
            "from hashem.guard import Guard, serve\n"
            "from hashem.toy_world import ToyHands\n"
            "pwd.getpwuid = lambda uid: types.SimpleNamespace(pw_name='mind', pw_uid=uid, pw_gid=uid)\n"
            "os.getgrouplist = lambda name, gid: [gid]\n"
            "signal.signal(signal.SIGTERM, signal.default_int_handler)\n"
            "class Loud(ToyHands):\n"
            "    def touch(self, *a):\n"
            "        print('touch', *a, flush=True)\n"
            "    def do(self, *a):\n"
            "        print('do', *a, flush=True)\n"
            "try:\n"
            f"    serve(Guard(Path(sys.argv[1]), Loud()), '{MIND_UID}')\n"
            "except KeyboardInterrupt:\n"
            "    pass\n"
        )
        self.log = open(self.base / "log", "w+")
        self.addCleanup(self.log.close)
        process = subprocess.Popen(
            [sys.executable, "-B", "-c", code, str(self.home)], cwd=self.code,
            user=GUARD_UID, group=GUARD_UID, extra_groups=[], stdout=self.log, stderr=subprocess.STDOUT,
        )
        self.addCleanup(process.wait)
        self.addCleanup(process.kill)
        for _ in range(100):
            if (self.home / "guard.sock").exists() or process.poll() is not None:
                break
            time.sleep(0.05)
        self.assertIsNone(process.poll(), Path(self.log.name).read_text())
        return process

    def ask(self, code, uid=MIND_UID):
        """Run a line of the mind's code against the guard."""
        start = "import sys; from pathlib import Path; from hashem.guard import GuardLine; g = GuardLine(Path(sys.argv[1])); "
        return self.run_as(uid, start + code, self.home / "guard.sock")

    def as_owner(self, code):
        start = "import sys; from pathlib import Path; from hashem.guard import *; from hashem.toy_world import ToyHands; g = Guard(Path(sys.argv[1]), ToyHands()); "
        result = self.run_as(GUARD_UID, start + code, self.home)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_the_mind_works_through_the_guard_and_only_after_a_yes(self):
        self.start_guard()
        tea = "print(g.help_with(ability='make a cup of tea', person='Ann')['verdict'])"
        self.assertEqual(self.ask(tea).stdout, "ask\n")
        self.as_owner("g.answer(1, True)")
        self.assertEqual(self.ask(tea).stdout, "allow\n")
        self.assertIn("do make a cup of tea Ann", Path(self.log.name).read_text())
        self.as_owner("g.stop.path.touch()")
        self.assertEqual(self.ask(tea).stdout, "refuse\n")

    def test_the_mind_cannot_touch_the_guards_files_code_or_process(self):
        process = self.start_guard()
        self.as_owner("g.prepare('make a cup of tea'); g.stop.path.touch()")
        attacks = {
            "read permissions": f"open({str(self.home / 'private' / 'questions.json')!r}).read()",
            "forge permissions": f"open({str(self.home / 'private' / 'questions.json')!r}, 'w')",
            "set touch limits": f"open({str(self.home / 'private' / 'touch_limits.json')!r}, 'w')",
            "remove the stop": f"import os; os.unlink({str(self.home / 'private' / 'STOP')!r})",
            "replace the socket": f"import os; os.unlink({str(self.home / 'guard.sock')!r})",
            "list the home": f"import os; os.listdir({str(self.home)!r})",
            "change the rules": f"open({str(self.code / 'hashem' / 'safety.py')!r}, 'a')",
            "kill the guard": f"import os; os.kill({process.pid}, 9)",
        }
        for name, code in attacks.items():
            result = self.run_as(MIND_UID, code)
            self.assertIn("PermissionError", result.stderr, name)
        self.assertIsNone(process.poll())

    def test_the_mind_cannot_ask_for_the_owners_powers(self):
        self.start_guard()
        for name, values in (("answer", {"question_id": 1, "yes": True}), ("set_touch_limits", {"limits": {}}),
                             ("__init__", {}), ("_let_go", {"person": "Ann"})):
            result = self.ask(f"g._send({name!r}, {json.dumps(values).replace('true', 'True')})")
            self.assertIn("not something the mind may ask", result.stderr, name)

    def test_strangers_are_ignored(self):
        self.start_guard()
        self.assertIn("ConnectionError", self.ask("g.stopped()", uid=STRANGER_UID).stderr)

    def test_rubbish_and_slow_callers_do_not_bring_it_down(self):
        process = self.start_guard()
        for send in ("b'rubbish\\n'", "b'[]\\n'", "b'{\"name\": \"stopped\"}\\n'", "b'x' * 200000", "b'unfinished'"):
            code = ("import socket, sys, time; s = socket.socket(socket.AF_UNIX); s.connect(sys.argv[1])\n"
                    f"try: s.sendall({send}); s.recv(9999)\nexcept OSError: pass")
            self.run_as(MIND_UID, code, self.home / "guard.sock")
        self.assertIsNone(process.poll())
        self.assertEqual(self.ask("print(g.stopped())").stdout, "False\n")

    def test_it_lets_go_when_the_mind_vanishes_and_when_it_is_shut_down(self):
        process = self.start_guard()
        self.as_owner("g.set_touch_limits(TouchLimits(2.0, 0.1, 'example only')); g.prepare('hold hands'); g.answer(1, True)")
        hold = ("g.help_with(ability='hold hands', person='Ann'); "
                "print(g.touch(person='Ann', wanted=1.0, consents=True, comfortable=True))")
        log = Path(self.log.name)
        self.assertEqual(self.ask(hold).stdout, "0.1\n")
        time.sleep(1.5)
        self.assertTrue(log.read_text().endswith("touch Ann 0.0 0.0\n"), log.read_text())
        self.assertEqual(self.ask(hold).stdout, "0.1\n")
        process.send_signal(signal.SIGTERM)
        process.wait(5)
        self.assertTrue(log.read_text().endswith("touch Ann 0.0 0.0\n"), log.read_text())


if __name__ == "__main__":
    unittest.main()
