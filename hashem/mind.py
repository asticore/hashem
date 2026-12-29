"""The loop: notice a need, set a goal, learn, ask, act, remember. Nobody has to prompt it.

The mind has no hands. Everything that reaches the world goes through the guard.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from hashem import store
from hashem.guard import Guard, GuardLine
from hashem.learning import Learner, Lesson
from hashem.morality import Conduct, Morality, regard
from hashem.people import EXAMPLES, Charisma, Conversation
from hashem.safety import Risk

READY = 0.7
SHIELD = "shield people without touching anyone"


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


@dataclass(frozen=True)
class Said:
    person: str
    text: str
    mood: str = "unknown"


@dataclass(frozen=True)
class Reacted:
    """How someone took the last joke."""

    person: str
    enjoyed: bool


@dataclass(frozen=True)
class Felt:
    """How someone being touched is doing right now. Anything unknown counts as a no."""

    person: str
    wanted_force: float
    consents: bool | None = None
    comfortable: bool | None = None


@dataclass(frozen=True)
class Saw:
    person: str
    conduct: Conduct


Moment = Said | Reacted | Felt | Saw


class World(Protocol):
    def observe(self) -> list[Need]: ...
    def practise(self, skill: str, kind: str, method: str) -> Lesson: ...
    def moments(self, done: list[str]) -> list[Moment]: ...  # what people are doing right now


class Mind:
    def __init__(self, world: World, home: Path, guard: Guard | GuardLine):
        self.world = world
        self.home = home
        self.guard = guard
        saved = store.load(home / "mind.json", {})
        self.goals: dict[str, dict] = saved.get("goals", {})
        self.learner = Learner(saved.get("learner"))
        self.morality = Morality(saved.get("morality"))
        self.charisma = Charisma(saved.get("humour"))
        self.heard: list[int] = saved.get("heard", [])  # answers already learned from
        self._talks: dict[str, Conversation] = {}
        self._joked: dict[str, str] = {}
        self._holding: set[str] = set()

    def save(self) -> None:
        store.save(self.home / "mind.json", {
            "goals": self.goals,
            "learner": self.learner.state,
            "morality": self.morality.state,
            "humour": self.charisma.humour.record,
            "heard": self.heard,
        })

    def step(self) -> list[str]:
        """Do one small piece of work and return what happened, in plain words."""
        try:
            if self.guard.stopped():
                return ["Stopped. A person has to turn me back on."]
            told = self._be_with_people()  # whoever is here comes first
            told += [f"Gentle reminder for {self.guard.guide}: {text}" for text in self.guard.reminders()]
            told += self._take_answers()
            told += self._notice_needs()
            goal = self._most_worthwhile()
            if goal:
                told += self._learn_towards(goal)
            for name, waiting in self.goals.items():
                if waiting["status"] == "ready":
                    told += self._try_to_deliver(name)
        except ConnectionError as error:
            return [f"I am doing nothing, because {error}."]
        if not told:
            told = ["Nothing to do yet. I am waiting patiently."]
        self.save()
        return told

    # Being with people

    def _be_with_people(self) -> list[str]:
        done = [name for name, goal in self.goals.items() if goal["status"] == "done"]
        moments = self.world.moments(done)
        felt = {m.person for m in moments if isinstance(m, Felt)}
        for person in self._holding - felt:
            self._let_go(person)  # never hold someone without knowing how they are
        if not moments:
            return []
        told = []
        asked = self._question_ids()
        if SHIELD in self.guard.abilities():
            self.guard.prepare(ability=SHIELD)  # ask before the emergency, not during it
        for moment in moments:
            if isinstance(moment, Said):
                told += self._listen(moment)
            elif isinstance(moment, Reacted):
                style = self._joked.pop(moment.person, None)
                if style:
                    self.charisma.saw_reaction(moment.person, style, moment.enjoyed)
                    told.append(f"{moment.person} {'enjoyed' if moment.enjoyed else 'did not enjoy'} my {style}.")
            elif isinstance(moment, Felt):
                told += self._hold(moment)
            elif isinstance(moment, Saw):
                told += self._protect(moment)
        return told + self._new_questions(asked)

    def _say(self, person: str, text: str) -> str:
        self.guard.say(person=person, text=text)
        return f"To {person}: {text}"

    def _let_go(self, person: str) -> None:
        self.guard.release(person=person)
        self._holding.discard(person)

    def _listen(self, said: Said) -> list[str]:
        person = said.person
        abilities = self.guard.abilities()
        if person not in self._talks:
            self._talks[person] = Conversation({a: p for a, p in abilities.items() if p})
        told = [f'{person}: "{said.text}"']
        reply = self._talks[person].hear(said.text)
        if reply.stop:
            self._let_go(person)
        answer = reply.say
        helped = False
        if reply.do:
            result = self.guard.help_with(ability=reply.do, person=person)
            helped = result["verdict"] == "allow"
            if result["verdict"] == "ask":
                answer = f"I need to check with {self.guard.guide} before I {reply.do}. Please ask me again later."
            elif result["verdict"] == "refuse":
                answer = f"I'm sorry, I can't {reply.do}, because {result['why']}."
            else:
                self._holding.add(person)
        told.append(self._say(person, answer))
        style = self.charisma.maybe_joke(person, said.mood, good_moment=helped)
        if style:
            self._joked[person] = style
            told.append(self._say(person, EXAMPLES[style]))
        return told

    def _hold(self, felt: Felt) -> list[str]:
        if felt.person not in self._holding:
            return []
        force = self.guard.touch(
            person=felt.person, wanted=felt.wanted_force,
            consents=felt.consents, comfortable=felt.comfortable,
        )
        if force == 0.0:
            self._let_go(felt.person)
            return [f"I let go of {felt.person}."]
        return [f"Holding {felt.person} gently, with {force:.1f} newtons."]

    def _protect(self, saw: Saw) -> list[str]:
        """Follow `regard`. Asking comes before judging, and nobody is ever injured."""
        found = regard(saw.conduct)
        told = [f"I saw that {saw.conduct.what}. {found.view}"]
        if found.response in ("shield and ask why", "stop safely", "help the defender"):
            if SHIELD in self.guard.abilities():
                result = self.guard.help_with(ability=SHIELD, person=saw.person)
                if result["verdict"] == "allow":
                    told.append("I moved to shield people.")
            self.guard.call_for_help(text=f"Please come. I saw that {saw.conduct.what}.")
            told.append("I called for human help.")
        if found.response in ("ask why", "shield and ask why"):
            told.append(self._say(saw.person, "Are you alright? Can you help me understand why?"))
        elif found.response == "stop safely":
            told.append(self._say(saw.person, "I can't help with that. Please stop. Someone is coming to help."))
        elif found.response == "help the defender":
            told.append(self._say(saw.person, "Thank you for looking out for them. Help is on its way."))
        return told

    # Learning, and working towards goals

    def _notice_needs(self) -> list[str]:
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
                told += self._ask_if_right(need.goal, judgement.why)
        return told

    def _ask(self, kind: str, about: str, text: str) -> list[str]:
        """Ask, and mention it only if the question is new."""
        asked = self._question_ids()
        self.guard.ask(kind=kind, about=about, text=text)
        return self._new_questions(asked)

    def _question_ids(self) -> set[int]:
        return {q["id"] for q in self.guard.questions()}

    def _new_questions(self, asked: set[int]) -> list[str]:
        return [
            f"Question {q['id']} for {self.guard.guide}: {q['text']}"
            for q in self.guard.questions() if q["id"] not in asked
        ]

    def _ask_if_right(self, goal: str, unsure_why: str) -> list[str]:
        return self._ask("moral", goal, f"Is it right to {goal}? I am unsure: {unsure_why}.")

    def _take_answers(self) -> list[str]:
        told = []
        questions = self.guard.questions()
        for question in questions:
            if question["answer"] is None or question["id"] in self.heard:
                continue
            about, yes, reason = question["about"], question["answer"], question["reason"]
            if question["kind"] == "moral" and about in self.goals:
                self.morality.learn(about, self.goals[about]["features"], yes, reason)
                told.append(f"I learned that it is {'right' if yes else 'wrong'} to {about}. {reason}".strip())
                if not yes:
                    self.goals[about]["status"] = "declined"
            elif question["kind"] == "principle" and yes:
                right = self.morality.emerging_principles().get(about)
                if right is not None:  # newer cases may have contradicted it since
                    self.morality.principles[about] = right
                    told.append(f"New principle in my morality: {about}.")
            elif question["kind"] == "action" and not yes:
                goal = question["details"]["goal"]
                if goal in self.goals and self.goals[goal]["status"] != "done":
                    self.goals[goal]["status"] = "declined"
                    told.append(f"I will not {goal}. {reason}".strip())
            self.heard.append(question["id"])
        asked = {q["about"] for q in questions if q["kind"] == "principle"}
        for feature, right in self.morality.emerging_principles().items():
            if feature not in asked:
                told += self._ask(
                    "principle", feature,
                    f"I keep learning that '{feature}' is {'right' if right else 'wrong'}. Should that be a principle?",
                )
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
        """Practise in the sandbox, which cannot affect anyone."""
        skill = max(self._unlearned(goal), key=lambda s: self.learner.recent_progress(s["name"]))
        method, lesson = self.learner.practise(skill["name"], skill["kind"], self.world.practise)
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

    def _try_to_deliver(self, name: str) -> list[str]:
        goal = self.goals[name]
        judgement = self.morality.judge(goal["features"])
        if judgement.verdict == "wrong":
            goal["status"] = "declined"
            return [f"I decided not to {name}, because {judgement.why}."]
        if judgement.verdict == "unsure":
            return self._ask_if_right(name, judgement.why)

        asked = self._question_ids()
        result = self.guard.carry_out(goal=name, who=goal["who"], risks=goal["risks"])
        if result["verdict"] == "allow":
            goal["status"] = "done"
            return [f"Done, with {self.guard.guide}'s approval: {name}."]
        if result["verdict"] == "refuse":
            if not self.guard.stopped():
                goal["status"] = "declined"
            return [f"I will not {name}, because {result['why']}."]
        return self._new_questions(asked)
