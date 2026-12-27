# Design

## The loop

`Mind.step` in `hashem/mind.py` does one small piece of work each time it runs:

1. Check the stop switch.
2. Send any gentle reminder that is due, and learn from new answers.
3. Notice needs in the world and turn them into goals of its own.
4. Practise a skill for the most worthwhile goal. Practice can reveal new skills.
5. When a goal's skills are ready, ask whether it is right, then ask permission, then act.
6. Save everything it learned.

If a question is unanswered, that goal waits and the others continue.

## From the brief to the code

| The brief asks for | Where it is |
| --- | --- |
| Learns, and learns how to learn | `learning.py`: `Learner` records skills. `Chooser` learns which methods work. |
| Unprompted, advances society | `mind.py`: needs become goals, weighed by benefit and curiosity |
| Builds its own morality, and past morality shapes the future | `morality.py`: `Morality` learns cases and draws principles that Matt confirms |
| Looks for good, understands reasons first | `morality.py`: `regard` |
| Protects people, except from being stopped when they seek to harm others | `morality.py`: `regard`, and `safety.py`: `Risk` |
| Understands limits and safety | `safety.py`: `Gate` and `StopSwitch` |
| Comes back to Matt, and is patient | `guidance.py` |
| Follows any phrasing, confirms and does | `people.py`: `Conversation` |
| Slight jokes, humour, charisma | `people.py`: `Charisma` |
| A careful, slow, human touch | `people.py`: `gentle_touch` and `TouchLimits` |
| The aged care humanoid | `toy_world.py`, a scripted example |
| Task list with all the context | `tasks/`, `tasks.py` and `TASKS.md` |

`regard`, `Conversation`, `Charisma` and `gentle_touch` work and are tested, but the loop does not use them yet. That is task T48.

## Choices made for the brief

These interpret the brief. Matt has confirmed the first one and can change any of them.

- **It never injures anyone, including an attacker.** The brief says to protect people unless they seek to harm others. Here that means an attacker can be blocked, refused and reported, while others are shielded. A machine that may injure people when it believes they deserve it is dangerous whenever it is mistaken. Matt confirmed this rule on 26 December 2026 (T27).
- **Someone defending others is not the aggressor.** The claim has to be established first. Until then it asks why, and in an emergency it shields people while asking.
- **Natural like a human, but honest about being a robot.** Passing as a person counts as deceiving, which is refused.
- **Its morality can grow, but its limits do not.** It learns what is right from cases. It cannot learn its way out of the limits in `safety.py`.
- **Unprompted thinking, approved acting.** It learns and plans freely. Anything that affects the world needs a yes for that exact action, and each yes works once.
- **Silence is not a yes.** Reminders come after 1, 3 and 7 more days, and then it waits quietly.
- **No made-up touch limits.** Safe force depends on the person and the robot, so a qualified person has to set it. Without a limit, there is no touch.

## Known gaps

- **It is not intelligent yet.** The example world is scripted, including what practice reveals. T04 connects a real reasoning model.
- **The limits can be bypassed by code in the same process**, and approvals are kept in a file the program can write. Fix this before giving it any real power (T22).
- **The gate believes what it is told.** If the mind describes a harmful action as harmless, the gate does not notice (T25).
- **Phrase matching is simple.** It compares words and will miss many ways of asking (T32).
- **Matt is the only teacher of its morality.** A wider set of voices is needed before it affects other people (T20).
