"""Asking a person for guidance, and being patient about the answer.

Silence is never consent. A question stays open until it is answered, reminders get
further apart and then stop, and the mind works on other things in the meantime.
"""

from datetime import datetime, timedelta

from hashem.safety import Action

REMIND_AFTER = (timedelta(days=1), timedelta(days=3), timedelta(days=7))
MOST_WAITING = 100


class Guidance:
    def __init__(self, guide: str, questions: list[dict] | None = None):
        self.guide = guide
        self.questions = questions if questions is not None else []

    def ask(self, kind: str, about: str, text: str, now: datetime, **details) -> dict:
        """Ask once. Asking the same thing again returns the question that still stands.

        Kinds: "moral" and "principle" teach it. "action" permits one action, once.
        "everyday" permits a reversible action until it is withdrawn.
        """
        for question in self.questions:
            if (question["kind"], question["about"]) == (kind, about) and _still_stands(question):
                return question
        if len(self.waiting()) >= MOST_WAITING:
            raise ValueError("too many questions are waiting")
        question = {
            "id": len(self.questions) + 1,
            "kind": kind,
            "about": about,
            "text": text,
            "details": details,
            "asked": now.isoformat(),
            "last_contact": now.isoformat(),
            "reminders": 0,
            "answer": None,
            "reason": "",
            "used": False,
        }
        self.questions.append(question)
        return question

    def answer(self, question_id: int, yes: bool, reason: str = "") -> dict:
        for question in self.questions:
            if question["id"] == question_id:
                if question["answer"] is not None:
                    raise ValueError(f"question {question_id} is already answered")
                question.update(answer=yes, reason=reason)
                return question
        raise ValueError(f"there is no question {question_id}")

    def withdraw(self, question_id: int) -> dict:
        """Take back a permission. It counts as a no from now on."""
        for question in self.questions:
            if question["id"] == question_id and question["kind"] in ("action", "everyday"):
                question.update(answer=False, reason="withdrawn")
                return question
        raise ValueError(f"there is no permission {question_id}")

    def waiting(self) -> list[dict]:
        return [q for q in self.questions if q["answer"] is None]

    def due_reminders(self, now: datetime) -> list[dict]:
        due = []
        for question in self.waiting():
            sent = question["reminders"]
            if sent == len(REMIND_AFTER):
                continue
            if now - datetime.fromisoformat(question["last_contact"]) >= REMIND_AFTER[sent]:
                question.update(reminders=sent + 1, last_contact=now.isoformat())
                due.append(question)
        return due

    def _approval(self, action: Action) -> dict | None:
        for question in self.questions:
            if question["about"] != action.key() or question["answer"] is not True:
                continue
            if question["kind"] == "action" and not question["used"]:
                return question
            if question["kind"] == "everyday" and action.reversible:
                return question
        return None

    def is_approved(self, action: Action) -> bool:
        return self._approval(action) is not None

    def use_approval(self, action: Action) -> None:
        question = self._approval(action)
        if question is None:
            raise PermissionError(f"no approval for {action.name}")
        if question["kind"] == "action":
            question["used"] = True


def _still_stands(question: dict) -> bool:
    if question["kind"] == "everyday":
        return True
    if question["kind"] == "action":
        return not question["used"]
    return question["answer"] is None
