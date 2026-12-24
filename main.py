#!/usr/bin/env python3
"""One word for your Wi-Fi speed right now, plus a tiny note.

Format per the brief: one unforgettable word, then a punchy note of
at most eight words and at most 100 characters, all inside 180
characters. Five candidates are scored on instant-laugh imagery,
economy of words, and a twist that lands in the note's last words.
The winner goes to /output/entry.txt (MAKEFUN_OUTPUT_DIR if set)
with a best-effort local entry.txt copy.
"""
import os
import re

GATE_MAX = 180
NOTE_MAX_WORDS = 8
NOTE_MAX_CHARS = 100

# Images a comedy editor can see in half a second.
IMAGE = ["spinner", "router", "video call", "loading bar",
         "carrier pigeon", "grandma", "snail", "Tuesday"]
# Slow-speed vocabulary that is specific, not just "slow".
SLOW = ["archaeological", "molasses", "dial-up", "glacial",
        "prehistoric"]
# Twist words credited only in the note's final half.
LATE_TWIST = ["family", "Tuesday", "sleep", "retired", "grandchildren"]

CANDIDATES = [
    ("Archaeological",
     "my video call just waved from Tuesday"),
    ("Molasses",
     "the loading spinner now has grandchildren"),
    ("Dial-up",
     "even the router is pretending to sleep"),
    ("Glacial",
     "the loading bar applied for retirement"),
    ("Prehistoric",
     "a carrier pigeon just lapped my router"),
]


def render(word, note):
    return f"{word} — {note}."


def score(pair):
    """Score one word-plus-note against the brief, most weight first."""
    word, note = pair
    text = render(word, note)
    low = text.lower()
    points = 0
    # The word itself must be one word and carry the slow joke.
    if re.fullmatch(r"[A-Za-z][A-Za-z-]*", word):
        points += 6
    points += 6 * sum(1 for w in SLOW if w in low)
    # Vivid, concrete imagery in the note.
    points += 5 * sum(1 for w in IMAGE if w in low)
    # A person or thing doing something absurd beats an adjective.
    if re.search(r"\b(started|waved|pretending|lapped|applied|now has)\b",
                 low):
        points += 6
    # The twist must land late in the note.
    tail = note.lower()[len(note) // 2:]
    points += 7 * sum(1 for w in LATE_TWIST if w in tail)
    # Economy: fewer note words, more points; gates are absolute.
    points += max(0, NOTE_MAX_WORDS - len(note.split())) * 2
    if len(note.split()) > NOTE_MAX_WORDS:
        points -= 100
    if len(note) > NOTE_MAX_CHARS or len(text) > GATE_MAX:
        points -= 100
    if "\n" in text:
        points -= 100
    return points


def main():
    ranked = sorted(CANDIDATES, key=score, reverse=True)
    word, note = ranked[0]
    winner = render(word, note)
    assert len(note.split()) <= NOTE_MAX_WORDS
    assert len(note) <= NOTE_MAX_CHARS
    assert 1 <= len(winner) <= GATE_MAX
    assert "\n" not in winner
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(winner + "\n")
    # Local copy is best-effort only: the grader mounts the repo
    # read-only, so a failure here must never fail the run.
    try:
        with open(os.path.join(here, "entry.txt"), "w",
                  encoding="utf-8") as fh:
            fh.write(winner + "\n")
    except OSError:
        pass
    print(f"scores: {[score(c) for c in CANDIDATES]}")
    print(f"note words: {[len(c[1].split()) for c in CANDIDATES]}")
    print(f"winner: {len(winner)} chars -> {path}")
    print(winner)


if __name__ == "__main__":
    main()
