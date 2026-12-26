"""Saving and loading state as JSON."""

import json
import os
from pathlib import Path


def load(path: Path, default):
    """Return the saved value. A damaged file raises, because guessing would lose memory."""
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, value) -> None:
    """Write through a temporary file, so a crash cannot leave half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(temporary, path)
