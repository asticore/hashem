"""The loop: notice a need, set a goal, learn, ask, act, remember. Nobody has to prompt it."""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Protocol

from hashem import store
from hashem.guidance import Guidance
from hashem.learning import Learner, Lesson
from hashem.morality import Morality
from hashem.safety import Action, Gate, Reach, Risk, StopSwitch, Verdict

READY = 0.7


@dataclass(frozen=True)
class Need:
    """Something in society that could be better."""

    goal: str
    who: str
    why: str
    benefit: float               # 0 to 1
    features: tuple[str, ...]    # what matters morally about it
    skills: tuple[dict, ...]     # {"name", "kind", "why"}
    risks: frozenset[Risk] = frozenset()


class World(Protocol):
    def observe(self) -> list[Need]: ...
    def practise(self, skill: str, kind: str, method: str) -> Lesson: ...
    def perform(self, goal: str) -> None: ...


class Mind:
    def __init__(self, world: World, home: Path, guide: str = "Matt"):
        self.world = world
        self.home = home
        saved = store.load(home / "mind.json", {})
        self.goals: dict[str, dict] = saved.get("goals", {})
        self.learner = Learner(saved.get("learner"))
        self.morality = Morality(saved.get("morality"))
        self.guidance = Guidance(guide, saved.get("questions"))
        self.stop = StopSwitch(home / "STOP")
        self.gate = Gate(self.stop, self.guidance.is_approved, self.guidance.use_approval)

    def save(self) -> None:
        store.save(self.home / "mind.json", {
            "goals": self.goals,
            "learner": self.learner.state,
            "morality": self.morality.state,
            "questions": self.guidance.questions,
        })

    def step(self, now: datetime) -> list[str]:
        """Do one small piece of work and return what happened, in plain words."""
        if self.stop.engaged():
            return ["Stopped. A person has to turn me back on."]
        told = [
            f"Gentle reminder for {self.guidance.guide}: {q['text']}"
            for q in self.guidance.due_reminders(now)
        ]
        told += self._take_answers(now)
        told += self._notice_needs(now)
        goal = self._most_worthwhile()
        if goal:
            told += self._learn_towards(goal)
        for name, waiting in self.goals.items():
            if waiting["status"] == "ready":
                told += self._try_to_deliver(name, now)
        if not told:
            told = ["Nothing to do yet. I am waiting patiently."]
        self.save()
        return told

    def _notice_needs(self, now: datetime) -> list[str]:
        told = []
        for need in self.world.observe():
            if need.goal in self.goals:
                continue
            judgement = self.morality.judge(list(need.features))
            wrong = judgement.verdict == "wrong"
            self.goals[need.goal] = {
                "who": need.who,
                "why": need.why,
                "benefit": need.benefit,
                "features": list(need.features),
                "skills": [dict(skill) for skill in need.skills],
                "risks": sorted(risk.name for risk in need.risks),
                "status": "declined" if wrong else "learning",
            }
            if wrong:
                told.append(f"I decided not to {need.goal}, because {judgement.why}.")
                continue
            told.append(f"New goal of my own: {need.goal}, for {need.who}. {need.why}")
            if judgement.verdict == "unsure":
                question = self.guidance.ask(
                    "moral", need.goal, f"Is it right to {need.goal}? I am unsure: {judgement.why}.", now
                )
                told.append(f"Question {question['id']} for {self.guidance.guide}: {question['text']}")
        return told

    def _take_answers(self, now: datetime) -> list[str]:
        told = []
        for question in self.guidance.questions:
            if question["answer"] is None or question["used"]:
                continue
            about, yes, reason = question["about"], question["answer"], question["reason"]
            if question["kind"] == "moral":
                self.morality.learn(about, self.goals[about]["features"], yes, reason)
                told.append(f"I learned that it is {'right' if yes else 'wrong'} to {about}. {reason}".strip())
                if not yes:
                    self.goals[about]["status"] = "declined"
            elif question["kind"] == "principle":
                if yes:
                    self.morality.principles[about] = question["details"]["right"]
                    told.append(f"New principle in my morality: {about}.")
            elif yes:
                continue  # an approval is spent by the gate, when the action happens
            else:
                self.goals[question["details"]["goal"]]["status"] = "declined"
                told.append(f"I will not {question['details']['goal']}. {reason}".strip())
            question["used"] = True
        asked = {q["about"] for q in self.guidance.questions if q["kind"] == "principle"}
        for feature, right in self.morality.emerging_principles().items():
            if feature in asked:
                continue
            text = f"I keep learning that '{feature}' is {'right' if right else 'wrong'}. Should that be a principle?"
            question = self.guidance.ask("principle", feature, text, now, right=right)
            told.append(f"Question {question['id']} for {self.guidance.guide}: {text}")
        return told

    def _unlearned(self, goal: dict) -> list[dict]:
        return [s for s in goal["skills"] if self.learner.level(s["name"]) < READY]

    def _most_worthwhile(self) -> dict | None:
        """Weigh the good a goal would do with how much there is to learn from it."""
        best, best_score = None, -1.0
        for goal in self.goals.values():
            if goal["status"] != "learning":
                continue
            left = self._unlearned(goal)
            if not left:
                goal["status"] = "ready"
                continue
            curiosity = max(self.learner.recent_progress(s["name"]) for s in left)
            score = 0.7 * goal["benefit"] + 0.3 * curiosity
            if score > best_score:
                best, best_score = goal, score
        return best

    def _learn_towards(self, goal: dict) -> list[str]:
        skill = max(self._unlearned(goal), key=lambda s: self.learner.recent_progress(s["name"]))
        action = Action(f"practise: {skill['name']}", Reach.SANDBOX)
        result = []
        decision = self.gate.perform(
            action,
            lambda: result.append(self.learner.practise(skill["name"], skill["kind"], self.world.practise)),
        )
        if decision.verdict is not Verdict.ALLOW:
            return [f"I held back from practising {skill['name']}, because {decision.why}."]
        method, lesson = result[0]
        told = [f"Learning to {skill['name']} ({method}): {lesson.score:.0%}"]
        have = {s["name"] for s in goal["skills"]}
        for found in lesson.discovered:
            if found["name"] not in have:
                goal["skills"].append(dict(found))
                have.add(found["name"])
                told.append(f"I realised I also need to {found['name']}, because {found['why']}.")
        if not self._unlearned(goal):
            goal["status"] = "ready"
        return told

    def _try_to_deliver(self, name: str, now: datetime) -> list[str]:
        goal = self.goals[name]
        judgement = self.morality.judge(goal["features"])
        if judgement.verdict == "wrong":
            goal["status"] = "declined"
            return [f"I decided not to {name}, because {judgement.why}."]
        if judgement.verdict == "unsure":
            before = len(self.guidance.questions)
            question = self.guidance.ask(
                "moral", name, f"Is it right to {name}? I am unsure: {judgement.why}.", now
            )
            if len(self.guidance.questions) == before:
                return []
            return [f"Question {question['id']} for {self.guidance.guide}: {question['text']}"]

        risks = frozenset(Risk[risk] for risk in goal["risks"])
        action = Action(name, Reach.WORLD, reversible=False, risks=risks)
        decision = self.gate.perform(action, lambda: self._deliver(name))
        if decision.verdict is Verdict.ALLOW:
            return [f"Done, with {self.guidance.guide}'s approval: {name}."]
        if decision.verdict is Verdict.REFUSE:
            if not self.stop.engaged():
                goal["status"] = "declined"
            return [f"I will not {name}, because {decision.why}."]
        before = len(self.guidance.questions)
        text = f"I have learned what I need. May I {name} for {goal['who']}?"
        question = self.guidance.ask("action", action.key(), text, now, goal=name)
        if len(self.guidance.questions) == before:
            return []
        return [f"Question {question['id']} for {self.guidance.guide}: {text}"]

    def _deliver(self, name: str) -> None:
        # Recorded before acting, so a crash part-way cannot make the action happen twice.
        self.goals[name]["status"] = "done"
        self.save()
        self.world.perform(name)
