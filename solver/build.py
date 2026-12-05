"""Build and replay the normal-mode minimax trees, and verify the four-turn certificate."""

import argparse
from base64 import b64encode
from collections import Counter, defaultdict
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from wordle_analysis import DATA, FIXED_OPENING, feedback, original_answers, read_history

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "solver"
GUESSES = DATA / "allowed_guesses.txt"
CERTIFICATE = SOURCE / "four-turn-witnesses.txt"
POLICIES = ROOT / "docs" / "study" / "strategies"


def answer_pools():
    original = set(original_answers())
    expanded = original.union(p.word for p in read_history(DATA / "played_5.json"))
    return {"original": sorted(original), "expanded": sorted(expanded)}


def fixed_strategy(answers):
    """Stop scripted probing as soon as the answer is known. Break final ties alphabetically."""
    paths = []

    def visit(state, path):
        if len(state) == 1 or len(path) >= len(FIXED_OPENING):
            guess = state[0]
        else:
            guess = FIXED_OPENING[len(path)]
        moves = [*path, guess]
        groups = defaultdict(list)
        for answer in state:
            if guess == answer:
                paths.append(moves)
            else:
                groups[feedback(guess, answer)].append(answer)
        for child in groups.values():
            visit(child, moves)

    visit(sorted(answers), [])
    return paths


def replay(paths, words, legal):
    """Independently score every path. Identical clue histories must prescribe the same move."""
    decisions = {}
    finals = set()
    for path in paths:
        answer = path[-1]
        if answer in finals or answer in path[:-1] or any(guess not in legal for guess in path):
            raise ValueError(f"Invalid solve path: {path}")
        finals.add(answer)
        history = ()
        for guess in path:
            if decisions.setdefault(history, guess) != guess:
                raise ValueError(f"Different guesses after the same feedback: {history}")
            history += (feedback(guess, answer),)
    if finals != set(words):
        raise ValueError("The policy must solve each answer exactly once.")
    return Counter(map(len, paths))


def summarize(counts):
    total = sum(counts.values())
    return {"turns": [counts[i] for i in range(1, 7)], "worst": max(counts),
            "mean": sum(n * count for n, count in counts.items()) / total}


def compile_engine(folder):
    binary = folder / "wordle-engine"
    run(["c++", "-O3", "-std=c++17", str(SOURCE / "engine.cpp"), "-o", str(binary)], check=True)
    return binary


def build_solver(*, discover=False, check=False):
    pools = answer_pools()
    guesses = sorted(GUESSES.read_text().upper().split())
    legal = set(guesses)
    if len(guesses) != len(legal) or not set(pools["expanded"]) <= legal:
        raise ValueError("Both pools need to be playable using the same distinct guess list.")
    policy_data = {}
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        engine = compile_engine(folder)
        for name, words in pools.items():
            (folder / name).write_text("\n".join(words) + "\n")

        proof_command = [engine, GUESSES, folder / "original"]
        cert = CERTIFICATE
        if discover:
            cert = folder / "witnesses.txt"
            with cert.open("w") as output:
                run([*proof_command, "--prove-four"], stdout=output, check=True)
        verification = run([*proof_command, "--verify-four", cert], check=True, text=True, stdout=-1)
        replies = {g: int(p) for g, p in (row.split() for row in verification.stdout.splitlines())}
        if replies.keys() != legal:
            raise ValueError("The proof must refute every possible opening guess.")
        witnesses = cert.read_text().splitlines()
        publications = {}
        for name, words in pools.items():
            search = run([engine, GUESSES, folder / name, "--tree", "5"], check=True, text=True, stdout=-1)
            paths = sorted((line.split() for line in search.stdout.splitlines()), key=lambda path: path[-1])
            fixed = sorted(fixed_strategy(words), key=lambda path: path[-1])
            counts = replay(paths, words, legal)
            baseline = replay(fixed, words, legal)
            if max(counts) != 5 or max(baseline) > 6:
                raise ValueError("Recheck the article's turn guarantees for these dictionaries.")
            policy = "\n".join(" ".join(path) for path in paths)
            publications[POLICIES / f"{name}.txt"] = policy + "\n"
            policy_data[name] = {
                "lines": {"optimal": policy, "fixed": "\n".join(" ".join(path) for path in fixed)},
                "summary": {"optimal": summarize(counts), "fixed": summarize(baseline)},
            }
        if discover:
            publications[CERTIFICATE] = cert.read_text()
        for destination, content in publications.items():
            if check:
                if destination.read_text() != content:
                    raise ValueError(f"Published artifact differs from the rebuilt result: {destination.name}")
            else:
                destination.parent.mkdir(exist_ok=True, parents=True)
                destination.write_text(content)
    return {
        "pools": policy_data,
        "proof": {
            "guesses": " ".join(guesses), "witnesses": "\n".join(witnesses),
            "replies": b64encode(bytes(replies[g] for g in guesses)).decode("ascii"),
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--discover", action="store_true", help="rediscover the lower bound from the word lists")
    parser.add_argument("--check", action="store_true", help="compare results with the checked-in files")
    args = parser.parse_args()
    results = build_solver(discover=args.discover, check=args.check)
    for pool, data in results["pools"].items():
        print(pool, data["summary"])
