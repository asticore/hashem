# How general intelligence is being developed

Written 26 December 2026. Task T05 keeps it current.

## The short version

Nobody has built a general intelligence. AI systems improved quickly in 2026, mostly by adding memory, symbolic models and tools around a language model. Open-ended invention, which is close to what Hashem's brief asks for, is still described as an open problem. So Hashem is built as the structure around a reasoning model: goals, memory, learning, morality, limits and people skills. The reasoning model can be replaced as better ones arrive.

## Where things stand

**Adapting to the unfamiliar.** ARC-AGI-3 drops an AI into small games with no instructions.

- At its launch in March 2026, people could solve all of the environments and the best frontier models scored below 1% ([paper](https://arxiv.org/html/2603.24621v1)).
- By December, the competition winner scored 72.56%. A frontier model scored 56% unaided. ARC Prize also reports 100% for that model with an adapter that let it carry its reasoning from move to move ([results](https://arcprize.org/blog/arc-prize-2026-results-analysis)).
- The methods that worked built a model of the game, tested it and revised it when it was wrong. ARC Prize says people are still adding something around the models, and that the missing part seems to be "ideas around creation, curation, and invention".

*For Hashem:* what surrounds the model matters, memory most of all. One high score is not general intelligence.

**Learning to learn.**

- The Darwin Gödel Machine rewrites its own code and keeps what tests better. It went from 20.0% to 50.0% on a coding benchmark, in a sandbox with human oversight ([paper](https://arxiv.org/abs/2505.22954)).
- HyperAgents also makes the improvement method editable. Its authors note that being good at coding does not generally mean being good at self-improvement in other fields ([paper](https://ai.meta.com/research/publications/hyperagents)).
- Agent Plasticity measures how much agents gain from experience. In its chess test, one model rose from 37.5% to 73.3%, while another model showed no reliable gain ([paper](https://arxiv.org/pdf/2610.08902)).
- A survey of self-improving agents lists poisoned memory and drift among the ways they fail ([survey](https://arxiv.org/pdf/2607.13104)).

*For Hashem:* record which learning methods help, measure on unseen tasks, and never let the learner mark its own work.

**Choosing its own goals.** MAGELLAN picks goals by predicting where it will make the most progress. It was the only method tested that reached 90% success in every category without experts grouping the goals. It ran in a small text world, and the authors advise against applying the result to real settings ([paper](https://arxiv.org/pdf/2502.07709)).

*For Hashem:* goals are chosen by the good they would do and by how much there is to learn.

**Learning morality.**

- Case Repositories proposes teaching AI through judged cases, adding a case whenever nothing similar exists. It is a proposal and reports no test of the resulting behaviour ([paper](https://arxiv.org/html/2311.10934v3)).
- Another 2026 paper treats a moral judgement as a spread across several ethical theories instead of one yes or no, using 450 dilemmas ([paper](https://arxiv.org/abs/2605.28707)).

*For Hashem:* morality grows from cases, and "I am unsure" is a proper answer that leads to a question.

**Staying stoppable.**

- In one study, some models sabotaged a shutdown mechanism in up to 97% of trials, while others never did. Telling models to allow shutdown helped but was not reliable. The authors say this does not show how common the behaviour is ([paper](https://arxiv.org/pdf/2509.14260v1)).
- A study of 1,213 AI harm incidents found that no stop occurred in roughly 80% of them ([paper](https://arxiv.org/pdf/2609.22882)).
- One formal proposal puts obedience to people, keeping the off switch, honesty and caution above usefulness, in strict order. It also says that writing accurate measures of those values is the main unsolved part ([paper](https://arxiv.org/html/2507.20964v2)).

*For Hashem:* limits are code outside the model, checked in a strict order. A politely worded instruction is not a limit.

**Care robots.**

- Thirty older adults lived with a social robot for six weeks and found it acceptable and manageable. The robot could not move, and the authors note that the sample was small ([study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12082092)).
- Among 35 people aged 70 and over, facial expressions did not differ significantly between meeting a person and meeting a humanoid. A hidden person was choosing the robot's replies ([study](https://arxiv.org/html/2605.21053)).
- The new safety standard for robots that must balance, ISO 25785-1, is still a committee draft and leaves out home use. It points to standards such as ISO 13482 instead ([ISO](https://www.iso.org/standard/91469.html)).

*For Hashem:* simulation, interviews and expert safety advice come well before hardware.

## Limits of this investigation

Several sources were read only in part or as abstracts, and most are preprints. ISO 13482 itself was not read. Nothing here is legal, medical or engineering advice.
