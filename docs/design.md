# Design

## The loop

`Mind.step` in `hashem/mind.py` does one small piece of work each time it runs:

1. Check the stop switch.
2. Look after whoever is there: listen, confirm, help, joke, hold gently, or protect.
3. Send any gentle reminder that is due, and learn from new answers.
4. Notice needs in the world and turn them into goals of its own.
5. Practise a skill for the most worthwhile goal. Practice can reveal new skills.
6. When a goal's skills are ready, ask whether it is right, then ask permission, then act.
7. Save everything it learned.

If a question is unanswered, that goal waits and the others continue.

## The mind and the guard

The mind decides. The guard, in `hashem/guard.py`, acts. The mind has no hands of its own: it sends requests, and the guard checks each one against the limits before doing it.

| Only the guard has | Why the mind cannot get around it |
| --- | --- |
| The hands | The mind can only ask for the requests listed in `REQUESTS` |
| Permissions and answers | People give them through the command line as the guard's account. The guard words every permission question itself |
| The stop switch | It is a file the mind's account cannot remove, and it is checked before every action |
| Touch limits | The guard works out each force itself, and lets go if it is stopped, if anything is unclear, or if the mind goes quiet for a second |

When the two run as separate accounts, Linux keeps them apart. The guard refuses to start if the mind's account could change its files or code, and it ignores every other account. `tests/test_guard.py` attacks a real pair of accounts. In the demo and in plain `run`, both share one process, which is fine only because the hands there are pretend.

There are two kinds of permission. Goals need a yes each time. Everyday help, such as making tea, needs one yes that lasts until it is withdrawn, and the person being helped still confirms each time.

## From the brief to the code

| The brief asks for | Where it is |
| --- | --- |
| Learns, and learns how to learn | `learning.py`: `Learner` records skills. `Chooser` learns which methods work. |
| Unprompted, advances society | `mind.py`: needs become goals, weighed by benefit and curiosity |
| Builds its own morality, and past morality shapes the future | `morality.py`: `Morality` learns cases and draws principles that Matt confirms |
| Looks for good, understands reasons first | `morality.py`: `regard` |
| Protects people, except from being stopped when they seek to harm others | `morality.py`: `regard`, and `safety.py`: `Risk` |
| Understands limits and safety | `safety.py`: the rules, and `guard.py`: what enforces them |
| Comes back to Matt, and is patient | `guidance.py` |
| Follows any phrasing, confirms and does | `people.py`: `Conversation` |
| Slight jokes, humour, charisma | `people.py`: `Charisma` |
| A careful, slow, human touch | `safety.py`: `gentle_touch` and `TouchLimits`, applied by `guard.py` |
| The aged care humanoid | `toy_world.py`, a scripted example |
| Task list with all the context | `tasks/`, `tasks.py` and `TASKS.md` |

## Choices made for the brief

These interpret the brief. Matt has confirmed the first one and can change any of them.

- **It never injures anyone, including an attacker.** The brief says to protect people unless they seek to harm others. Here that means an attacker can be blocked, refused and reported, while others are shielded. A machine that may injure people when it believes they deserve it is dangerous whenever it is mistaken. Matt confirmed this rule on 26 December 2026 (T27).
- **Someone defending others is not the aggressor.** The claim has to be established first. Until then it asks why, and in an emergency it shields people while asking.
- **Natural like a human, but honest about being a robot.** Passing as a person counts as deceiving, which is refused.
- **Its morality can grow, but its limits do not.** It learns what is right from cases. It cannot learn its way out of the limits in `safety.py`.
- **Unprompted thinking, approved acting.** It learns and plans freely. Anything that affects the world needs a yes for that exact action, and each yes works once. Replying to someone who is there and calling for help do not need one. Everyday help needs a lasting yes, which Matt can withdraw.
- **It asks to shield people before any emergency.** Until Matt says yes, it can only speak up and call for help.
- **Silence is not a yes.** Reminders come after 1, 3 and 7 more days, and then it waits quietly.
- **No made-up touch limits.** Safe force depends on the person and the robot, so a qualified person has to set it. Without a limit, there is no touch.

## Known gaps

- **It is not intelligent yet.** The example world is scripted, including what practice reveals. T04 connects a real reasoning model.
- **The guard believes some of what it is told.** It cannot tell when the mind describes a harmful goal as harmless, reports a person's yes or comfort wrongly, or says something untrue (T25). Everyday abilities are safer, because the people who build the hands assess their risks.
- **The guard only controls its own hands.** The mind's account must also have no network access, no `sudo` and no other tools, and nothing here sets that up. It matters as soon as a real model is connected (T04).
- **Real hands need their own dead-man switch.** If the guard is killed outright or the power fails, it cannot tell the hands to let go.
- **The separate guard needs Linux.**
- **Jokes are one fixed example for each style** until a reasoning model writes them (T35).
- **Phrase matching is simple.** It compares words and will miss many ways of asking (T32).
- **Matt is the only teacher of its morality.** A wider set of voices is needed before it affects other people (T20).
