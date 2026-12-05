"""Find a worst-case optimal next guess from any consistent normal-mode board."""

import argparse
from pathlib import Path
import re
from subprocess import check_output
from tempfile import TemporaryDirectory

from solver.build import GUESSES, POLICIES, answer_pools, compile_engine
from wordle_analysis import feedback


def analyze(pool, entries):
    if len(entries) > 6:
        raise ValueError("A board has at most six rows.")
    candidates = answer_pools()[pool]
    legal = set(GUESSES.read_text().upper().split())
    played = []
    for turn, entry in enumerate(entries, 1):
        match = re.fullmatch(r"([A-Za-z]{5})=([012]{5})", entry)
        if not match:
            raise ValueError("Enter each row as GUESS=01210, using 0 gray, 1 yellow and 2 green.")
        guess, pattern = match[1].upper(), match[2]
        if guess not in legal:
            raise ValueError(f"{guess} is outside the legal guess dictionary.")
        candidates = [word for word in candidates if feedback(guess, word) == pattern]
        if not candidates:
            raise ValueError(f"No answer in the {pool} pool matches row {turn} and the preceding clues.")
        if pattern == "22222":
            if turn < len(entries):
                raise ValueError("There are rows after the winning guess.")
            return f"Solved {guess} on turn {turn}."
        played.append(guess)
    left = 6 - len(played)
    summary = (f"{len(candidates):,} possible " + ("answer." if len(candidates) == 1 else "answers.") +
               f" {left} " + ("turn left." if left == 1 else "turns left."))
    if not left:
        return summary + " The game ended without a correct guess."

    # Reuse the verified policy for positions already represented in the saved tree.
    table = {path[-1]: path for path in (line.split() for line in (POLICIES / f"{pool}.txt").read_text().splitlines())}
    paths = [table[word] for word in candidates]
    if all(path[:len(played)] == played for path in paths):
        guess = paths[0][len(played)]
        depth = max(map(len, paths)) - len(played)
    else:
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            answers = folder / "remaining.txt"
            answers.write_text("\n".join(candidates) + "\n")
            result = check_output([compile_engine(folder), GUESSES, answers, "--next", str(left)], text=True).split()
        depth = int(result[0])
        if not depth:
            return summary + " No strategy can guarantee a win within the remaining turns."
        guess = result[1]
    unit = "guess" if depth == 1 else "guesses"
    return summary + f" Play {guess}. Optimal play guarantees a win in at most {depth} more {unit}."


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rows", nargs="*", metavar="GUESS=01210")
    parser.add_argument("--pool", choices=("original", "expanded"), default="expanded")
    args = parser.parse_args()
    try:
        print(analyze(args.pool, args.rows))
    except ValueError as error:
        parser.error(str(error))
