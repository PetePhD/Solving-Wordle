import json
from pathlib import Path
import re
import unittest

from wordle_analysis import load_study


ROOT = Path(__file__).resolve().parents[1]
ARTICLE = ROOT / "docs" / "study"
SHAPES = {"letter-frequency": (1, 26), "vowel-counts": (12, 1), "position-leaders": (1, 25),
          "letter-positions": (13, 10), "repeated-letters": (1, 26), "unique-letters": (5, 1),
          "related-letters": (26, 26), "parts-of-speech": (4, 1)}


class InteractiveArticleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = (ARTICLE / "index.html").read_text()
        cls.data = json.loads(re.search(r'<script type="application/json" id="chart-data">(.*?)</script>',
                                       cls.page, re.DOTALL)[1])

    def test_each_preview_opens_its_matching_complete_grid(self):
        readme = (ROOT / "README.md").read_text()
        for name, (rows, cols) in SHAPES.items():
            with self.subTest(chart=name):
                self.assertIn(f"study/#{name})", readme)
                self.assertIn(f'<figure class="chart" id="{name}"', self.page)
                cells = []
                for panel in self.data["layouts"][name]:
                    for axis, size in (("x", 1600), ("y", 900)):
                        edges = panel[axis]
                        self.assertEqual(edges, sorted(set(edges)))
                        self.assertTrue(0 <= edges[0] < edges[-1] <= size)
                    cells.extend((panel["row"] + y, panel["col"] + x)
                                 for y in range(len(panel["y"]) - 1) for x in range(len(panel["x"]) - 1))
                self.assertCountEqual(cells, [(y, x) for y in range(rows) for x in range(cols)])
                for source, published in ((ROOT / "figures" / f"{name}.png", ARTICLE / "charts" / "all" / f"{name}.png"),
                                          (ROOT / "figures" / "2022" / f"{name}.png", ARTICLE / "archive" / f"{name}.png")):
                    self.assertEqual(source.read_bytes(), published.read_bytes())

    def test_published_samples_match_the_counts_and_visible_order(self):
        study, _ = load_study()
        self.assertEqual(self.data["samples"], json.loads(json.dumps(study)))
        for key, sample in study.items():
            with self.subTest(sample=key):
                actual = self.data["orders"][key]
                def ranked(counts):
                    return "".join(sorted("ABCDEFGHIJKLMNOPQRSTUVWXYZ", key=lambda c: (-counts[c], c)))
                self.assertEqual(actual["letter-frequency"], ranked(sample["letters"]))
                self.assertEqual(actual["repeated-letters"], ranked(sample["extra"]))
                self.assertEqual(actual["position-leaders"], "".join(ranked(slot)[:5] for slot in sample["slots"]))
                self.assertEqual({p.stem for p in (ARTICLE / "charts" / key).glob("*.png")}, set(SHAPES))


if __name__ == "__main__":
    unittest.main()
