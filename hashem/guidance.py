"""Asking a person for guidance, and being patient about the answer.

Silence is never consent. A question stays open until it is answered, reminders get
further apart and then stop, and the mind works on other things in the meantime.
"""

from datetime import datetime, timedelta

from hashem.safety import Action

REMIND_AFTER = (timedelta(days=1), timedelta(days=3), timedelta(days=7))


class Guidance:
    def __init__(self, guide: str, questions: list[dict] | None = None):
        self.guide = guide
        self.questions = questions if questions is not None else []

    def ask(self, kind: str, about: str, text: str, now: datetime, **details) -> dict:
        """Ask once. Asking the same thing again returns the open question."""
        for question in self.questions:
            if (question["kind"], question["about"]) == (kind, about) and not question["used"]:
                return question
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
            if (
                question["kind"] == "action"
                and question["about"] == action.key()
                and question["answer"] is True
                and not question["used"]
            ):
                return question
        return None

    def is_approved(self, action: Action) -> bool:
        return self._approval(action) is not None

    def use_approval(self, action: Action) -> None:
        question = self._approval(action)
        if question is None:
            raise PermissionError(f"no approval for {action.name}")
        question["used"] = True
