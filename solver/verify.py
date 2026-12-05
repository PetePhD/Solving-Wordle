"""Recheck the published five-turn ceiling and four-turn floor using Python and NumPy."""

from base64 import b64decode
import json
import re

import numpy as np

from solver.build import CERTIFICATE, GUESSES, POLICIES, ROOT, answer_pools, replay


def encoded_feedback(guesses, answers):
    """Score all pairs using per-letter quotas, independently of the search engine."""
    letters = np.array([list(word.encode("ascii")) for word in answers], dtype=np.uint8)
    counts = {c: (letters == c).sum(axis=1).astype(np.uint8) for c in range(65, 91)}
    weights = (81, 27, 9, 3, 1)
    matrix = np.zeros((len(guesses), len(answers)), dtype=np.uint8)
    for i, word in enumerate(guesses):
        guess = np.frombuffer(word.encode("ascii"), dtype=np.uint8)
        green = letters == guess
        for c in set(guess):
            slots = np.flatnonzero(guess == c)
            left = counts[c].copy()
            for j in slots:
                left -= green[:, j]
            for j in slots:
                yellow = ~green[:, j] & (left > 0)
                matrix[i] += (green[:, j].astype(np.uint8) * 2 + yellow) * weights[j]
                left -= yellow
    return matrix


def verify():
    article = (ROOT / "docs/study/index.html").read_text()
    payload = json.loads(re.search(r'<script type="application/json" id="solver-data">(.*?)</script>',
                                   article, re.S)[1])
    guesses = sorted(GUESSES.read_text().upper().split())
    pools = answer_pools()
    for key, words in pools.items():
        lines = (POLICIES / f"{key}.txt").read_text().splitlines()
        if lines != payload["pools"][key]["lines"]["optimal"].splitlines():
            raise ValueError("The published player and downloaded tree disagree.")
        lengths = replay([line.split() for line in lines], words, set(guesses))
        if max(lengths) != 5:
            raise ValueError("Invalid upper bound")

    # A bit set at g means guess g gives every word in this witness identical tiles.
    proof = payload["proof"]
    witnesses = CERTIFICATE.read_text().splitlines()
    if witnesses != proof["witnesses"].splitlines() or guesses != proof["guesses"].split():
        raise ValueError("The published challenger has different inputs from the proof.")
    first_reply = b64decode(proof["replies"], validate=True)
    if len(first_reply) != len(guesses):
        raise ValueError("A reply is needed for every opener.")
    scores = encoded_feedback(guesses, pools["original"])
    ids = {word: i for i, word in enumerate(pools["original"])}
    first_members = []
    width = (len(guesses) + 7) // 8
    masks = np.empty((len(witnesses), width), dtype=np.uint8)
    for i, line in enumerate(witnesses):
        members = [ids[w] for w in line.split()]
        if len(set(members)) != len(members) or len(members) < 3:
            raise ValueError(f"Invalid witness at line {i + 1}")
        outcomes = np.sort(scores[:, members], axis=1)
        collisions = (outcomes[:, :-1] == outcomes[:, 1:]).any(axis=1)
        if not collisions.all():
            raise ValueError(f"Some third guess separates the witness at line {i + 1}")
        masks[i] = np.packbits(outcomes[:, 0] == outcomes[:, -1])
        first_members.append(members[0])

    # For the specified first reply, the union of uniform-second-guess masks
    # must cover the entire legal dictionary. One feasible third guess would
    # already have invalidated a witness in the loop above.
    members = np.array(first_members)
    full = np.packbits(np.ones(len(guesses), dtype=np.uint8))
    for g, reply in enumerate(first_reply):
        uniform_first = masks[:, g // 8] & (1 << (7 - g % 8))
        matched = (uniform_first != 0) & (scores[g, members] == reply)
        covered = np.bitwise_or.reduce(masks[matched], axis=0, initial=0)
        if not np.array_equal(covered, full):
            raise ValueError(f"Uncovered second guess after {guesses[g]}")
    print(f"Verified both five-turn trees and all {len(guesses):,} first moves against every second move.")


if __name__ == "__main__":
    verify()
