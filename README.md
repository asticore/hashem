# Hashem

A framework for an AI that sets its own goals, learns how to learn, builds its morality from experience, and stays kind, patient and stoppable.

This is a starting structure, not a general intelligence. The example world is scripted. The next steps are to use the people skills in the main loop (T48), move the safety limits out of its reach (T22), and then connect a real reasoning model (T04).

## Try it

It needs Python 3.11 or later and nothing else.

```sh
python -m hashem demo              # the aged care example, start to finish
python -m hashem run --steps 5     # let it work and remember
python -m hashem questions         # what it wants to ask you
python -m hashem answer 1 yes "It helps people and is honest."
python -m hashem stop              # only a person can turn it back on, with `resume`
python -m unittest discover -s tests
```

## The task list

[TASKS.md](TASKS.md) holds every task, and the original brief word for word with the tasks that serve each part.

```sh
python -m hashem tasks next                    # what can start now
python -m hashem tasks start T48
python -m hashem tasks finish T48 "what shows it is done"
python -m hashem tasks propose "Title" --done-when "..." --area "Learning" --brief B04
python -m hashem tasks accept T50              # proposed tasks need a person's yes
python -m hashem tasks check                   # fails if any part of the brief has no task
```

## Read more

- [How general intelligence is being developed](docs/investigation.md)
- [Design, choices and known gaps](docs/design.md)
