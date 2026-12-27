# Hashem

A framework for an AI that sets its own goals, learns how to learn, builds its morality from experience, and stays kind, patient and stoppable.

This is a starting structure, not a general intelligence. The example world is scripted. The next step is to connect a real reasoning model (T04), once Matt has picked one and its budget (T49).

## Try it

It needs Python 3.11 or later and nothing else.

```sh
python -m hashem demo              # the aged care example, start to finish
python -m hashem run --steps 5     # let it work and remember
python -m hashem questions         # what it wants to ask you
python -m hashem answer 1 yes "It helps people and is honest."
python -m hashem permissions       # everyday things it may do, to `withdraw` by number
python -m hashem stop              # only a person can turn it back on, with `resume`
python -m unittest discover -s tests
```

## Run it with a real barrier

`run` above keeps everything in one process, which is fine for pretend hands. For anything real, run the guard and the mind as separate Linux accounts. Install the code where neither can change it, then:

```sh
sudo useradd --system hashem-guard
sudo useradd --system hashem-mind
sudo install -d -o hashem-guard /var/lib/hashem-guard
sudo install -d -o hashem-mind /var/lib/hashem-mind

# the guard, left running
sudo -u hashem-guard python3 -m hashem --guard-home /var/lib/hashem-guard guard --mind-user hashem-mind

# the mind
sudo -u hashem-mind python3 -m hashem --home /var/lib/hashem-mind run --guard /var/lib/hashem-guard/guard.sock

# you: questions, answer, permissions, withdraw, touch-limits, stop and resume
sudo -u hashem-guard python3 -m hashem --guard-home /var/lib/hashem-guard stop
```

The guard refuses to start if the mind's account could change it. See [the design](docs/design.md) for what this does not cover.

## The task list

[TASKS.md](TASKS.md) holds every task, and the original brief word for word with the tasks that serve each part.

```sh
python -m hashem tasks next                    # what can start now
python -m hashem tasks start T49
python -m hashem tasks finish T49 "what shows it is done"
python -m hashem tasks propose "Title" --done-when "..." --area "Learning" --brief B04
python -m hashem tasks accept T50              # proposed tasks need a person's yes
python -m hashem tasks check                   # fails if any part of the brief has no task
```

## Read more

- [How general intelligence is being developed](docs/investigation.md)
- [Design, choices and known gaps](docs/design.md)
