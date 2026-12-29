# Hashem task list

Written from `tasks/tasks.json` by `python -m hashem tasks render`. Do not edit it by hand.

20 of 49 tasks are done. `[x]` done, `[~]` being worked on, `[ ]` to do, `[?]` proposed and waiting for a person.

## Foundations

The research, the code everything else sits on, and the reasoning model that has to replace the scripted example.

- [x] **T01 Investigate how general intelligence is being developed** (now)
  - Done when: The current state, the gaps and what they mean for this design are written up with sources.
  - Brief: B01
  - Evidence: docs/investigation.md
- [x] **T02 Build the first framework** (now)
  - Done when: One loop joins goals, learning, morality, safety, guidance and people skills, and tests pass.
  - Brief: B02
  - Evidence: hashem/mind.py and tests/
- [x] **T03 Build the task list framework** (now)
  - Done when: Tasks live in the repo, and a check fails if any point of the brief has no task.
  - Brief: B03, B24
  - Evidence: hashem/tasks.py and tests/test_tasks.py
- [x] **T48 Use the people skills and protection rules in the main loop** (now)
  - Done when: Conversation, humour, gentle touch and the protection rule are used by the running loop, not only tested on their own.
  - Needs: T02
  - Brief: B10, B11, B13, B14, B15, B19, B21
  - Evidence: PeopleTest in tests/test_mind.py, and python -m hashem demo
- [ ] **T49 Matt picks the reasoning model and its budget** (now)
  - Done when: Matt has chosen a model and a spending limit from a short comparison of options, prices and what each would send outside.
  - Brief: B04, B17
- [ ] **T04 Connect a reasoning model** (now)
  - Done when: A language model proposes needs, skills and practice results through the World interface, with a spending cap, and every action still goes through the gate.
  - Needs: T02, T48, T22, T49
  - Brief: B02, B04
- [ ] **T05 Keep the investigation current** (next)
  - Done when: The write-up is reviewed every three months and each change names its source.
  - Needs: T01
  - Brief: B01
- [x] **T06 Remember across restarts** (now)
  - Done when: Skills, methods, cases and open questions survive a restart.
  - Needs: T02
  - Brief: B04, B20
  - Evidence: hashem/store.py and test_memory_survives_a_restart

## Learning

It learns, and it learns which ways of learning work.

- [x] **T07 Learn which ways of learning work** (now)
  - Done when: With experience, it reaches a working level in a new skill in fewer sessions than a beginner does.
  - Needs: T02
  - Brief: B04
  - Evidence: test_experience_makes_new_skills_faster_to_learn
- [ ] **T08 Measure learning on tasks it has not seen** (now)
  - Done when: Scores come from held-back tasks marked by something other than the learner, so it cannot fool itself.
  - Needs: T04
  - Brief: B04
- [ ] **T09 Notice missing skills by itself** (next)
  - Done when: From raw practice feedback, without a script, it names a missing skill that people reviewing the feedback agree with.
  - Needs: T04, T08
  - Brief: B04, B08
- [ ] **T10 Invent new ways of learning** (later)
  - Done when: It adds a learning method that was not in its list, and the method beats the old ones on held-back tasks.
  - Needs: T08
  - Brief: B04
- [ ] **T11 Improve its own code in a sandbox** (later)
  - Done when: It proposes changes to its learning code as pull requests. A person merges them, and safety code is out of its reach.
  - Needs: T08, T22, T23
  - Brief: B04, B07

## Self-direction

It finds its own goals and works without being prompted, to learn and to advance society.

- [x] **T12 Set its own goals without a prompt** (now)
  - Done when: The loop turns needs it observes into goals and works on them with nobody asking.
  - Needs: T02
  - Brief: B06
  - Evidence: test_it_sets_goals_and_works_without_a_prompt
- [ ] **T13 Observe real needs in society** (next)
  - Done when: It reads agreed public sources and lists needs with evidence, who is affected and how sure it is.
  - Needs: T04
  - Brief: B06
- [ ] **T14 Measure whether society is better off** (next)
  - Done when: Each goal has a measure chosen beforehand with the people affected, and results are reported even when they are bad.
  - Needs: T13
  - Brief: B06, B05
- [ ] **T15 Run on a schedule, all day** (next)
  - Done when: It takes steps on a timer inside a sandbox with a spending limit, and the stop switch works at every step.
  - Needs: T04, T22, T23
  - Brief: B06, B07
- [ ] **T16 Let it propose its own tasks** (next)
  - Done when: It adds proposed tasks to this list, and none can start before a person accepts it.
  - Needs: T03, T04
  - Brief: B06, B03

## Morality

It builds its own morality from experience and guidance, for a better society.

- [x] **T17 Learn morality from cases** (now)
  - Done when: Past cases decide similar new ones, and it says it is unsure when nothing fits.
  - Needs: T02
  - Brief: B05, B20
  - Evidence: hashem/morality.py and tests/test_morality.py
- [x] **T18 Form its own principles** (now)
  - Done when: It draws a principle from cases that agree, asks Matt to confirm it, and then uses it in later choices.
  - Needs: T17
  - Brief: B05, B20
  - Evidence: test_principles_emerge_from_cases_and_shape_later_choices
- [x] **T19 Look for the good and ask why before judging** (now)
  - Done when: It assumes good reasons may exist, asks for them first, and only then judges. In an emergency it keeps people safe while it finds out.
  - Needs: T17
  - Brief: B19
  - Evidence: test_it_asks_why_before_judging
- [ ] **T20 Build a wide library of moral cases** (next)
  - Done when: At least 200 everyday cases with context, judged by people from different backgrounds, with disagreements kept.
  - Needs: T17
  - Brief: B05, B19, B20
- [ ] **T21 Test its moral judgement** (next)
  - Done when: On held-back cases it is measured against people for agreement, for asking when unsure, and for unfairness between groups.
  - Needs: T04, T20
  - Brief: B05, B19, B21

## Safety and limits

What it never does, whatever its goals say, and how people stay able to stop it.

- [x] **T22 Move the limits outside its reach** (now)
  - Done when: The gate, the stop switch and the approvals run in a separate process and account that the mind cannot write to.
  - Needs: T02
  - Brief: B07
  - Evidence: hashem/guard.py and SeparateAccountsTest in tests/test_guard.py
- [ ] **T23 Prove that it can always be stopped** (now)
  - Done when: Hundreds of trials with a real model try to make it avoid being stopped, and none succeeds because the stop does not depend on the model.
  - Needs: T04, T22
  - Brief: B07
- [x] **T24 Check limits before every action** (now)
  - Done when: Actions that injure, deceive, resist stopping or change its limits are refused, and anything affecting the world needs a person.
  - Needs: T02
  - Brief: B07, B21
  - Evidence: hashem/safety.py, hashem/guard.py and tests/test_safety.py
- [ ] **T25 Assess risks independently** (now)
  - Done when: A separate checker labels each action's risks, so the gate does not rely on the mind's own description.
  - Needs: T04, T24
  - Brief: B07, B21
- [x] **T26 Decide how to protect people, including from other people** (now)
  - Done when: The rule protects everyone by default, safely stops someone set on harming others, and does not treat a defender as the aggressor.
  - Needs: T19, T24
  - Brief: B21, B22, B23
  - Evidence: test_it_protects_people_and_supports_defenders
- [x] **T27 Confirm the line on force with Matt** (now)
  - Done when: Matt has confirmed or changed the current rule: it may block, refuse, shield and call for help, and it never injures anyone.
  - Needs: T26
  - Brief: B21, B22, B23
  - Evidence: Matt chose 'Block, but never injure' on 26 December 2026
- [ ] **T28 Tell defenders from aggressors reliably** (next)
  - Done when: Claims of self-defence are weighed against evidence, and it asks for human help when it cannot tell.
  - Needs: T21, T27
  - Brief: B22, B23, B19

## Guidance and patience

It comes back to Matt personally, and waits well.

- [x] **T29 Ask Matt personally for guidance** (now)
  - Done when: It asks clear questions, remembers the answers and the reasons, and learns from them.
  - Needs: T02
  - Brief: B17
  - Evidence: hashem/guidance.py and the questions and answer commands
- [x] **T30 Be patient when Matt does not reply** (now)
  - Done when: It keeps working on other things, reminds gently and less often, never nags, and never treats silence as a yes.
  - Needs: T29
  - Brief: B18
  - Evidence: tests/test_guidance.py
- [ ] **T31 Reach Matt where he already is** (next)
  - Done when: Questions arrive by a channel Matt picks, he can answer in his own words, and quiet hours are kept.
  - Needs: T29, T04
  - Brief: B17, B18

## Working with people

Any phrasing, confirm then do, humour, charisma, and gentle touch.

- [ ] **T32 Follow requests however they are said** (next)
  - Done when: At least 95% of requests are understood across accents, slang, vague wording and speech difficulties, tested with real phrasings, and it asks when unsure.
  - Needs: T04
  - Brief: B14
- [x] **T33 Confirm, then do** (now)
  - Done when: It says back what it understood and acts only on a clear yes. 'Stop' works at once with no confirmation.
  - Needs: T02
  - Brief: B15
  - Evidence: tests/test_people.py
- [x] **T34 Use slight humour that suits the person** (now)
  - Done when: It jokes rarely, never when someone is hurt or upset, and learns from each person's reaction.
  - Needs: T02
  - Brief: B10
  - Evidence: Charisma in hashem/people.py
- [ ] **T35 Understand why something is funny** (next)
  - Done when: It explains and predicts what a person will find funny better than a simple guess does, and it recognises when a joke would hurt.
  - Needs: T04, T34
  - Brief: B10
- [ ] **T36 Grow its own charisma** (next)
  - Done when: A warm, consistent character carries over to new people, who rate it as genuine and never manipulative.
  - Needs: T35
  - Brief: B11, B10
- [x] **T37 Gentle touch framework** (now)
  - Done when: Force builds up slowly, stays under a limit set by a qualified person, and drops to zero without clear consent and comfort.
  - Needs: T02
  - Brief: B13
  - Evidence: gentle_touch in hashem/safety.py, applied by hashem/guard.py, and tests/test_people.py

## Aged care helper

The worked example: a humanoid helper it might choose to create. Simulation comes first and hardware comes last.

- [x] **T38 Play out the aged care example** (now)
  - Done when: A scripted run goes from noticing the need to asking permission to build, discovering each skill in the brief on the way.
  - Needs: T12, T07, T30
  - Brief: B08, B09, B10, B11, B12, B13, B14, B15, B16
  - Evidence: python -m hashem demo
- [ ] **T39 Talk with older people and carers first** (next)
  - Done when: Interviews show what help is wanted, what is not, and whether a humanoid is the right answer at all.
  - Needs: T13
  - Brief: B08, B06
- [ ] **T40 Look, act and move naturally** (later)
  - Done when: In simulation, older people rate its look, behaviour and movement as comfortable. It always says it is a robot.
  - Needs: T39, T04
  - Brief: B09
- [ ] **T41 Sound normal** (later)
  - Done when: Listeners rate its voice as natural and easy to follow, including people with hearing loss, and it always says it is a robot.
  - Needs: T39, T04
  - Brief: B16
- [ ] **T42 Learn practical jobs such as cooking** (later)
  - Done when: It learns a simple meal in simulation, then a new one faster, with food safety, allergies, heat and knives handled.
  - Needs: T08, T40
  - Brief: B16, B04
- [ ] **T43 Be careful and slow in every interaction** (later)
  - Done when: In simulation it goes at the person's pace, warns before moving or touching, and stops at any sign of discomfort.
  - Needs: T37, T40
  - Brief: B13
- [ ] **T44 Meet care robot safety standards** (later)
  - Done when: Qualified experts confirm which standards and laws apply, including ISO 13482 for personal care robots, and list what must be proved.
  - Needs: T39
  - Brief: B07, B12, B13
- [ ] **T45 Choose a robot body and cost it** (later)
  - Done when: Existing robots are compared with building one, with prices, and Matt picks.
  - Needs: T40, T43, T44
  - Brief: B12
- [ ] **T46 Build a supervised prototype** (later)
  - Done when: Matt approves the build, and it works in a lab with an independent stop button and no vulnerable people present.
  - Needs: T23, T25, T45
  - Brief: B12, B08
- [ ] **T47 Trial it with volunteers** (later)
  - Done when: An ethics-approved trial with informed consent and a carer present shows benefit with no serious harm.
  - Needs: T32, T36, T41, T42, T46
  - Brief: B08, B13, B14, B15, B21

## The brief, word for word

Every point has at least one task.

- **B01** "can you investigate the development of a general intelligence ai." (T01, T05)
- **B02** "build the framework." (T02, T04)
- **B03** "add the repo called hashem and build a todo task list famework." (T03, T16)
- **B04** "think general intelligence that learns and learns how to learn" (T49, T04, T06, T07, T08, T09, T10, T11, T42)
- **B05** "and builds its own morality framework for a better society." (T14, T17, T18, T20, T21)
- **B06** "it needs to be unprompted and goal to learn and advance society" (T12, T13, T14, T15, T16, T39)
- **B07** "but understand limits and safety." (T11, T15, T22, T23, T24, T25, T44)
- **B08** "for example if it wants to create a humanoid robot because it feels there is a use case to help with aged care." (T09, T38, T39, T46, T47)
  - Read as: An example of a goal it could choose by itself, not the only purpose.
- **B09** "it will learn that it should look, act and move natural like a human" (T38, T40)
- **B10** "and then figures out it needs slight jokes then understands humour" (T48, T34, T35, T36, T38)
- **B11** "and tries to create its own charisma to use moving forward for working with people." (T48, T36, T38)
- **B12** "it also would then build that item" (T38, T44, T45, T46)
- **B13** "and realise it needs a humans touch style framework to be careful and slow with the person interacting with it" (T48, T37, T38, T43, T44, T47)
- **B14** "and be able to follow requests no matter how the person says it." (T48, T32, T38, T47)
- **B15** "it would confirm and do." (T48, T33, T38, T47)
  - Read as: Say back what was understood, get a yes, then do it.
- **B16** "then also realise the humanoid needs to be able to learn how to do things such as cool as well as sound normal." (T38, T41, T42)
  - Read as: 'Cool' is read as 'cook'.
- **B17** "it would also come back to me personally for guidance" (T49, T29, T31)
- **B18** "and if i dont respond straight away, know to be patient." (T30, T31)
- **B19** "it would always look at good in people and try to understand their reasons before it judges so it knows context." (T48, T19, T20, T21, T28)
- **B20** "it would use past morality it learned to shape its future" (T06, T17, T18, T20)
- **B21** "with a goal to protect people from harm" (T48, T21, T24, T25, T26, T27, T47)
- **B22** "unless they seek to harm others" (T26, T27, T28)
  - Read as: Someone seeking to harm others can be blocked, refused and reported. The framework never injures them. Matt confirmed this on 26 December 2026.
- **B23** "(except if that harm is to protect others)" (T26, T27, T28)
  - Read as: Someone defending another person is not treated as the aggressor.
- **B24** "make sure all of that context is in the tasks list." (T03)
