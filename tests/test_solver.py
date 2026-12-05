import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import unittest

from solver.build import GUESSES, ROOT, answer_pools, compile_engine, replay
from solver.play import analyze
from solver.verify import encoded_feedback
from wordle_analysis import feedback


class SolverTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.folder = Path(cls.tmp.name)
        cls.engine = compile_engine(cls.folder)

    def test_probe_can_be_essential_and_the_final_submission_costs_a_turn(self):
        answers = ["FIGHT", "LIGHT", "MIGHT", "NIGHT"]
        answer_file = self.folder / "answers"
        answer_file.write_text("\n".join(answers))
        command = [self.engine, answer_file, answer_file]
        self.assertEqual(subprocess.check_output([*command, "--next", "3"], text=True).strip(), "0")
        self.assertEqual(subprocess.check_output([*command, "--next", "4"], text=True).split()[0], "4")
        allowed = self.folder / "allowed"
        legal = answers + ["FLAME"]
        allowed.write_text("\n".join(legal))
        tree = subprocess.check_output([self.engine, allowed, answer_file, "--tree", "2"], text=True)
        paths = [line.split() for line in tree.splitlines()]
        self.assertEqual(replay(paths, answers, legal), {2: 4})
        self.assertTrue(all(path[0] == "FLAME" for path in paths))

    def test_certificate_rejects_a_group_that_a_probe_can_separate(self):
        guesses = self.folder / "example-guesses"
        secrets = self.folder / "example-answers"
        cert = self.folder / "example-proof"
        guesses.write_text("FIGHT LIGHT MIGHT NIGHT FLAME")
        secrets.write_text("FIGHT LIGHT MIGHT NIGHT")
        cert.write_text("FIGHT LIGHT MIGHT NIGHT\n")
        result = subprocess.run([self.engine, guesses, secrets, "--verify-four", cert], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Invalid two-turn witness", result.stderr)

    def test_independent_feedback_matches_repeated_letter_examples(self):
        words = ["EERIE", "TEPEE", "LEVEL", "BELLE", "SISSY", "GLYPH"]
        matrix = encoded_feedback(words, words)
        self.assertEqual(matrix.tolist(), [[int(feedback(g, a), 3) for a in words] for g in words])

    def test_published_trees_and_baselines_are_complete_and_playable(self):
        page = (ROOT / "docs/study/index.html").read_text()
        data = json.loads(re.search(r'<script type="application/json" id="solver-data">(.*?)</script>', page, re.S)[1])
        legal = set(GUESSES.read_text().upper().split())
        for key, words in answer_pools().items():
            pool = data["pools"][key]
            for strategy, limit in (("optimal", 5), ("fixed", 6)):
                paths = [line.split() for line in pool["lines"][strategy].splitlines()]
                counts = replay(paths, words, legal)
                self.assertEqual(max(counts), limit)
                self.assertEqual([counts[i] for i in range(1, 7)], pool["summary"][strategy]["turns"])

    def test_board_tool_handles_solved_impossible_and_off_policy_states(self):
        self.assertIn("Play ROATE", analyze("original", []))
        self.assertIn("195 possible answers", analyze("original", ["ROATE=00000"]))
        self.assertIn("Solved BELLE", analyze("original", ["BELLE=22222"]))
        with self.assertRaises(ValueError):
            analyze("expanded", ["XXXXX=11111"])
        with self.assertRaises(ValueError):
            analyze("original", ["ROATE=22222"])
        with self.assertRaises(ValueError):
            analyze("expanded", ["CIGAR=22222", "RAISE=10110"])
        self.assertIn("No strategy", analyze("original", ["ROATE=00000"] * 5))
        self.assertIn("guarantees a win", analyze("expanded", ["CRANE=00000"]))


if __name__ == "__main__":
    unittest.main()
