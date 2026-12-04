"""Descriptive statistics for the original Wordle list and dated puzzle history."""

import csv
import json
import re
from collections import Counter
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from string import ascii_uppercase

DATA = Path(__file__).resolve().parent / "Data"
FIRST_GAME = date(2021, 6, 19)
EDITOR_START = date(2022, 11, 7)
REUSE_START = date(2026, 2, 2)
PARTS = ("Noun", "Verb", "Adjective", "Adverb")
PERIODS = {
    "original": "Original answer list",
    "all": "All played puzzles",
    "early": "Before the dedicated editor",
    "edited": "Editorial selection before reuse",
    "reuse": "Answer reuse period",
}


@dataclass(frozen=True)
class Puzzle:
    day: date
    word: str
    reused: bool


def read_csv(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def checked_word(value):
    if not re.fullmatch(r"[a-zA-Z]{5}", value):
        raise ValueError(f"Invalid five-letter word: {value!r}")
    return value.upper()


def read_history(path):
    source = json.loads(path.read_text(encoding="utf-8"))
    played = source["played"]
    if not played or source["played_count"] != len(played):
        raise ValueError("The archive count does not match its game numbers.")
    seen = set()
    records = []
    for number in range(len(played)):
        if str(number) not in played:
            raise ValueError(f"Archive is missing game {number}.")
        word = checked_word(played[str(number)])
        records.append(Puzzle(FIRST_GAME + timedelta(days=number), word, word in seen))
        seen.add(word)
    if records[-1].day != date.fromisoformat(source["last_update"]):
        raise ValueError("The archive date does not match the final game number.")
    return records


def profile(words, tags):
    """Count each input row once. Repeated answers in a dated sample retain their weight."""
    slots = [Counter() for _ in range(5)]
    letters, presence, repeats = Counter(), Counter(), Counter()
    pairs = {letter: Counter() for letter in ascii_uppercase}
    unique, vowels, vowels_y = Counter(), Counter(), Counter()
    tagged, known = Counter(), Counter()
    for word in words:
        counts = Counter(word)
        letters.update(word)
        presence.update(counts.keys())
        unique[len(counts)] += 1
        vowels[sum(c in "AEIOU" for c in word)] += 1
        vowels_y[sum(c in "AEIOUY" for c in word)] += 1
        for i, letter in enumerate(word):
            slots[i][letter] += 1
        for letter, count in counts.items():
            repeats[letter] += count - 1
            pairs[letter].update(counts.keys() - {letter})
        if word in tags:
            for label in PARTS:
                value = tags[word][label]
                if value in ("0", "1"):
                    known[label] += 1
                    tagged[label] += int(value)
    return {
        "n": len(words), "distinct": len(set(words)),
        "repeated": len(words) - unique[5],
        "letters": letters, "presence": presence, "slots": slots,
        "extra": repeats, "pairs": pairs, "unique": unique,
        "vowels": vowels, "vowels_y": vowels_y, "tagged": tagged, "known": known,
    }


def load_study():
    original = [checked_word(row["word"]) for row in read_csv("valid_solutions.csv")]
    if len(original) != len(set(original)) or not original:
        raise ValueError("The original answer list must contain unique words.")
    original_set = set(original)
    tags = {checked_word(row["word"]): row for row in read_csv("POSsolutions.csv")}
    history = read_history(DATA / "played_5.json")
    cohorts = {
        "all": history,
        "early": [p for p in history if p.day < EDITOR_START],
        "edited": [p for p in history if EDITOR_START <= p.day < REUSE_START],
        "reuse": [p for p in history if p.day >= REUSE_START],
    }
    for year in sorted({p.day.year for p in history}):
        cohorts[str(year)] = [p for p in history if p.day.year == year]
    data = {"original": dict(profile(original, tags), label=PERIODS["original"])}
    for key, puzzles in cohorts.items():
        if puzzles:
            words = [p.word for p in puzzles]
            data[key] = dict(profile(words, tags), label=PERIODS.get(key, key),
                             start=puzzles[0].day.isoformat(), end=puzzles[-1].day.isoformat(),
                             reused=sum(p.reused for p in puzzles),
                             outside=sum(word not in original_set for word in words))
    return data, history
