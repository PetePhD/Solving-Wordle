import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

from wordle_analysis import REUSE_START, endgame_experiment, feedback, load_study, opening_experiment, original_answers, profile, read_history


class StudyTest(unittest.TestCase):
    def test_feedback_uses_each_answer_letter_once(self):
        self.assertEqual(feedback("EERIE", "TEPEE"), "12002")
        self.assertEqual(feedback("LEVEL", "BELLE"), "12011")
        self.assertEqual(feedback("RAISE", "RAISE"), "22222")

    def test_first_guess_groups_match_the_article(self):
        words = original_answers()
        guesses = opening_experiment(words)
        self.assertEqual(guesses["ROATE"]["00000"], {"answers": 195, "repeated": 90})
        for patterns in guesses.values():
            self.assertEqual(sum(v["answers"] for v in patterns.values()), len(words))
            self.assertEqual(sum(v["repeated"] for v in patterns.values()), 749)

    def test_fixed_opening_finishes_the_pinned_pool_in_six(self):
        _, history = load_study()
        sizes, unresolved, example = endgame_experiment(original_answers() + [p.word for p in history])
        self.assertEqual(sizes, {1: 2128, 2: 112, 3: 12, 4: 3})
        self.assertEqual(unresolved, 0)
        self.assertCountEqual(example, ["ALLOT", "ALOFT", "ATOLL", "FLOAT"])
        self.assertEqual(feedback("ALLOT", "ALOFT"), "22012")

    def test_repeated_letters_and_partners_have_different_units(self):
        s = profile(["TEPEE", "TEPEE", "SLEEP"], {})
        self.assertEqual(s["n"], 3)
        self.assertEqual(s["distinct"], 2)
        self.assertEqual(s["letters"]["E"], 8)
        self.assertEqual(s["extra"]["E"], 5)
        self.assertEqual(s["repeat_presence"]["E"], 3)
        self.assertEqual(s["presence"]["E"], 3)
        self.assertEqual(s["pairs"]["P"]["E"], 3)
        self.assertEqual(s["pairs"]["E"]["E"], 0)

    def test_missing_tags_and_vowel_conventions(self):
        tags = {"GLYPH": {"Noun": "1", "Verb": "0", "Adjective": "0", "Adverb": ""}}
        s = profile(["GLYPH", "TRYST"], tags)
        self.assertEqual(s["known"]["Noun"], 1)
        self.assertEqual(s["known"]["Adverb"], 0)
        self.assertEqual(s["vowels"][0], 2)
        self.assertEqual(s["vowels_y"][1], 2)

    def test_archive_order_gaps_and_dates(self):
        source = {"last_update": "2021-06-20", "played_count": 2, "played": {"1": "CIGAR", "0": "CIGAR"}}
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "history.json"
            path.write_text(json.dumps(source))
            records = read_history(path)
            self.assertEqual([r.reused for r in records], [False, True])
            self.assertEqual(records[-1].day, date(2021, 6, 20))
            for change in ({"last_update": "2021-06-21"}, {"played": {"0": "CIGAR", "2": "REBUT"}},
                           {"played_count": 3}, {"played": {"0": "CIGAR", "1": "BAD!"}}):
                with self.subTest(change=change), self.assertRaises(ValueError):
                    path.write_text(json.dumps(source | change))
                    read_history(path)

    def test_historical_samples_and_original_results(self):
        study, history = load_study()
        self.assertEqual(study["original"]["unique"][5], 1566)
        self.assertEqual(study["original"]["known"]["Adverb"], 2313)
        self.assertEqual(next(p.day for p in history if p.reused), REUSE_START)
        self.assertEqual(sum(study[k]["n"] for k in ("early", "edited", "reuse")), len(history))
        self.assertEqual(study["all"]["reused"], len(history) - study["all"]["distinct"])
        self.assertGreater(study["reuse"]["reused"], 0)
        self.assertGreater(study["all"]["outside"], 0)
        for s in study.values():
            self.assertEqual(sum(s["letters"].values()), 5 * s["n"])
            self.assertTrue(all(sum(slot.values()) == s["n"] for slot in s["slots"]))


if __name__ == "__main__":
    unittest.main()
