"""Shuffled rotation that survives restarts and edits to the painting list."""
import json
import os
import random


def load(path):
    """Return the saved state, or a fresh one if it is missing, damaged or in
    the old format (which stored list positions instead of filenames)."""
    try:
        with open(path) as f:
            state = json.load(f)
        queue, known = state["queue"], state["known"]
        if all(isinstance(name, str) for name in queue + known):
            return {"queue": queue, "known": known}
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return {"queue": [], "known": []}


def save(path, state):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(state, f)
    os.replace(tmp, path)


def next_file(state, files):
    """Pop the next filename to show, updating `state` in place.

    Every painting is shown once before any repeats. Paintings removed from
    the config are dropped, and new ones are shuffled into the current round.
    """
    queue = [name for name in state["queue"] if name in files]
    new = [name for name in files if name not in state["known"]]
    if new:
        queue += [name for name in new if name not in queue]
        random.shuffle(queue)
    if not queue:
        queue = list(files)
        random.shuffle(queue)
    current = queue.pop(0)
    state["queue"] = queue
    state["known"] = list(files)
    return current
