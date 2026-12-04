"""Publish the README as an interactive article using its original Matplotlib figures."""

from html import escape, unescape
import json
from pathlib import Path
import re
from shutil import copyfile

import matplotlib.pyplot as plt
import mistune

from study_figures import FIGURES
from wordle_analysis import PARTS

SITE = "https://petephd.github.io/Wordle_Solutions/"
REPO = "https://github.com/PetePhD/Wordle_Solutions"
NAMES = {
    "letter-frequency": "Letter frequency", "vowel-counts": "Vowel counts",
    "position-leaders": "Leading letters by position", "letter-positions": "Positions of each letter",
    "repeated-letters": "Repeated letters", "unique-letters": "Distinct letters per answer",
    "related-letters": "Related letters", "parts-of-speech": "Parts of speech",
}
CHART_LINK = re.compile(
    r"^\[!\[(?P<alt>.*?)\]\(figures/(?P<name>[\w-]+)\.png\)(?:<br>[^\n]*?)?\]"
    r"\(" + re.escape(SITE) + r"study/#(?P=name)\)$", re.MULTILINE
)


def hit_edges(start, end, limits, ticks):
    """Pixel boundaries halfway between visible category centers, including empty cells."""
    low, high = limits
    centers = sorted(start + (t - low) / (high - low) * (end - start) for t in ticks)
    middle = [(a + b) / 2 for a, b in zip(centers, centers[1:])]
    return [round(float(x), 2) for x in [min(start, end), *middle, max(start, end)]]


def chart_layout(name, figure):
    panels = []
    height = figure.bbox.height
    for i, ax in enumerate(figure.axes):
        x_ticks, y_ticks = [], []
        row = col = 0
        if name in ("letter-frequency", "repeated-letters", "position-leaders"):
            x_ticks = ax.get_xticks()
            col = i * len(x_ticks)
        elif name == "letter-positions":
            x_ticks = ax.get_xticks()
            row, half = divmod(i, 2)
            col = half * len(x_ticks)
        elif name == "vowel-counts":
            y_ticks = [bar.get_y() + bar.get_height() / 2
                       for bars in ax.containers for bar in bars]
        else:
            y_ticks = ax.get_yticks()
            col = i
        left, bottom, right, top = ax.get_window_extent().extents
        panel = {
            "x": hit_edges(left, right, ax.get_xlim(), x_ticks),
            "y": hit_edges(height - bottom, height - top, ax.get_ylim(), y_ticks),
            "row": row, "col": col,
        }
        if ax.get_legend() is not None:
            box = ax.get_legend().get_window_extent()
            panel["legend"] = [round(float(v), 2) for v in (box.x0, height - box.y1, box.width, box.height)]
        panels.append(panel)
    return panels


def render_charts(root, destination, study):
    layouts = {}
    orders = {}
    for key, sample in study.items():
        directory = destination / "charts" / key
        directory.mkdir(parents=True, exist_ok=True)
        orders[key] = {}
        for name, draw in FIGURES.items():
            figure = draw(study["original"], sample)
            try:
                output = directory / f"{name}.png"
                figure.savefig(output, dpi=100, facecolor="white")
                if key == "all":
                    copyfile(output, root / "figures" / output.name)
                    layouts[name] = chart_layout(name, figure)
                if name in ("letter-frequency", "repeated-letters", "position-leaders"):
                    orders[key][name] = "".join(label.get_text() for ax in figure.axes
                                                for label in ax.get_xticklabels())
            finally:
                plt.close(figure)
    return dict(samples=study, layouts=layouts, orders=orders, parts=PARTS)


def sample_options(study):
    groups = [
        ("Reference and archive", ["all", "original"]),
        ("Editorial periods", ["early", "edited", "reuse"]),
        ("Puzzle years", sorted((k for k in study if k.isdigit()), reverse=True)),
    ]
    options = []
    for title, keys in groups:
        options.append(f'<optgroup label="{title}">')
        for key in keys:
            if key not in study:
                continue
            s = study[key]
            label = {"original": "2022 word list", "all": "All published puzzles"}.get(key, s["label"])
            unit = "words" if key == "original" else "days"
            selected = " selected" if key == "all" else ""
            options.append(f'<option value="{key}"{selected}>{escape(label)} ({s["n"]:,} {unit})</option>')
        options.append("</optgroup>")
    return "".join(options)


def chart_html(name, alt, options):
    title = NAMES[name]
    return f'''<figure class="chart" id="{name}" aria-label="{title}">
<div class="chart-controls controls">
  <label for="sample-{name}">Chart sample</label>
  <select id="sample-{name}">{options}</select>
  <button type="button" class="enlarge" aria-pressed="false" aria-controls="plot-{name}">Enlarge chart</button>
</div>
<div class="viewport" id="plot-{name}"><div class="plot">
  <img width="1600" height="900" loading="lazy" src="charts/all/{name}.png" alt="{escape(alt, quote=True)}">
  <svg class="marks" viewBox="0 0 1600 900" role="group" aria-label="{title} values" aria-describedby="chart-help"></svg>
</div></div>
<figcaption class="chart-status controls"><span class="period"></span><span class="touch-hint">Tap a mark for its count.</span></figcaption>
</figure>'''


class ArticleRenderer(mistune.HTMLRenderer):
    def heading(self, text, level, **attrs):
        slug = re.sub(r"[^\w -]", "", unescape(text).lower()).replace(" ", "-")
        return f'<h{level} id="{slug}">{text}</h{level}>\n'

    def image(self, text, url, title=None):
        if url.startswith("figures/2022/"):
            url = "archive/" + Path(url).name
        elif url == "figures/answer-history.png":
            url = "answer-history.png"
        else:
            raise ValueError(f"Unknown study image {url}. Check its interactive link.")
        eager = "eager" if url.endswith("cover.png") else "lazy"
        return f'<img src="{url}" width="1600" height="900" loading="{eager}" alt="{escape(unescape(text), quote=True)}">'

    def link(self, text, url, title=None):
        if url == SITE + "study/":
            text, url = "Go to the first chart", "#letter-frequency"
        elif url.startswith(SITE):
            path = url.removeprefix(SITE)
            url = "../" + path if path and path[0] not in "?#" else "../index.html" + path
        elif url.startswith(("Data/", "Wordle_Solution_Analysis.ipynb")):
            url = REPO + "/blob/main/" + url
        elif url == "figures/2022":
            url = REPO + "/tree/main/" + url
        return super().link(text, url, title)


def build_article(root, study):
    directory = root / "docs" / "study"
    data = render_charts(root, directory, study)
    archive = directory / "archive"
    archive.mkdir(exist_ok=True)
    for name in ("cover", *FIGURES):
        copyfile(root / "figures" / "2022" / f"{name}.png", archive / f"{name}.png")
    copyfile(root / "figures" / "answer-history.png", directory / "answer-history.png")

    markdown = (root / "README.md").read_text(encoding="utf-8")
    options = sample_options(study)
    if sorted(m["name"] for m in CHART_LINK.finditer(markdown)) != sorted(FIGURES):
        raise ValueError("Each of the eight README figures needs its own interactive link.")
    markdown = CHART_LINK.sub(lambda m: chart_html(m["name"], m["alt"], options), markdown)
    renderer = mistune.create_markdown(renderer=ArticleRenderer(escape=False), plugins=["table"])
    template = (root / "study_template.html").read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=True, separators=(",", ":"), sort_keys=True).replace("<", r"\u003c")
    html = template.replace("__ARTICLE__", renderer(markdown)).replace("__CHART_DATA__", payload)
    (directory / "index.html").write_text(html, encoding="utf-8")
