"""Publish the README as an interactive article using its original Matplotlib figures."""

from html import escape, unescape
import json
from pathlib import Path
import re
from shutil import copyfile

import matplotlib.pyplot as plt
import mistune

from study_figures import FIGURES
from wordle_analysis import FIXED_OPENING, PARTS, feedback

SITE = "https://petephd.github.io/Wordle-Solved/"
REPO = "https://github.com/PetePhD/Wordle-Solved"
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
  <a class="archive-link" href="archive/{name}.png">2022 figure</a>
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
        elif url in ("figures/answer-history.png", "figures/strategy-outcomes.png"):
            url = Path(url).name
        else:
            raise ValueError(f"Unknown study image {url}. Check its interactive link.")
        eager = "eager" if url.endswith("cover.png") else "lazy"
        return f'<img src="{url}" width="1600" height="900" loading="{eager}" alt="{escape(unescape(text), quote=True)}">'

    def link(self, text, url, title=None):
        if url == SITE + "study/":
            return '<a href="#decision-tree">Try the solver</a>'
        if url.startswith(SITE + "study/#"):
            url = "#" + url.split("#", 1)[1]
        elif url.startswith(SITE + "explorer/"):
            url = "../explorer/index.html" + url.removeprefix(SITE + "explorer/")
        elif url.startswith("docs/study/strategies/"):
            url = url.removeprefix("docs/study/")
        elif url.startswith(("Data/", "solver/", "Wordle_Solution_Analysis.ipynb")):
            url = REPO + "/blob/main/" + url
        elif url == "figures/2022":
            url = REPO + "/tree/main/" + url
        return super().link(text, url, title)


def endgame_html(answers):
    names = {"0": "gray", "1": "yellow", "2": "green"}

    def tiles(guess, answer):
        pattern = feedback(guess, answer)
        description = ", ".join(f"{letter} {names[color]}" for letter, color in zip(guess, pattern))
        cells = "".join(f'<span class="tile {names[color]}">{letter}</span>'
                        for letter, color in zip(guess, pattern))
        return f'<span class="tile-row" role="img" aria-label="{description}">{cells}</span>'

    clues = "".join(tiles(guess, answers[0]) for guess in FIXED_OPENING)
    branches = []
    for guess in answers:
        outcomes = []
        for answer in sorted(answers, key=lambda word: feedback(guess, word)):
            result = "Solved on turn five." if guess == answer else f"Play <strong>{answer}</strong> on turn six."
            outcomes.append(f'<details><summary>{tiles(guess, answer)}</summary><p>{result}</p></details>')
        branches.append(f'<details name="fifth-guess"><summary>Guess {guess}</summary>'
                        f'<p>Select a feedback row to reveal its answer.</p>{"".join(outcomes)}</details>')
    return (f'<section class="endgame" id="turn-five" aria-labelledby="fifth-heading">'
            f'<h3 id="fifth-heading">Take turn five</h3><p>These four rows leave '
            f'{", ".join(answers[:-1])} and {answers[-1]} in play.</p>'
            f'<div class="opening-tiles">{clues}</div><p>Choose a fifth guess. Can you match each '
            f'possible row to its answer?</p>{"".join(branches)}</section>')


def build_article(root, study, example, solver):
    directory = root / "docs" / "study"
    data = render_charts(root, directory, study)
    archive = directory / "archive"
    archive.mkdir(exist_ok=True)
    for name in ("cover", *FIGURES):
        copyfile(root / "figures" / "2022" / f"{name}.png", archive / f"{name}.png")
    for asset in ("answer-history.png", "strategy-outcomes.png", "strategy-outcomes-original.png"):
        copyfile(root / "figures" / asset, directory / asset)

    markdown = (root / "README.md").read_text(encoding="utf-8")
    options = sample_options(study)
    if sorted(m["name"] for m in CHART_LINK.finditer(markdown)) != sorted(FIGURES):
        raise ValueError("Each of the eight README figures needs its own interactive link.")
    markdown = CHART_LINK.sub(lambda m: chart_html(m["name"], m["alt"], options), markdown)
    renderer = mistune.create_markdown(renderer=ArticleRenderer(escape=False), plugins=["table"])
    template = (root / "study_template.html").read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=True, separators=(",", ":"), sort_keys=True).replace("<", r"\u003c")
    demo_link = '<a href="#turn-five">Try all four fifth guesses</a>'
    article = renderer(markdown)
    if demo_link not in article:
        raise ValueError("The README needs a link to the turn-five example.")
    article = article.replace(demo_link + "</p>", "</p>" + endgame_html(example))
    widgets = (root / "solver" / "widgets.html").read_text(encoding="utf-8")
    for name, widget in re.findall(r"<!-- widget:(\w+) -->\s*(.*?)\s*<!-- /widget -->", widgets, re.S):
        marker = f"<!-- solver:{name} -->"
        if article.count(marker) != 1:
            raise ValueError(f"Article needs exactly one {name} widget.")
        article = article.replace(marker, widget)
    article = re.sub(r'<p><a href="#(?:decision-tree|four-turn-challenge|solver-results)">.*?</a></p>\n',
                     "", article)
    solver_json = json.dumps(solver, separators=(",", ":")).replace("<", r"\u003c")
    html = template.replace("__ARTICLE__", article).replace("__CHART_DATA__", payload).replace("__SOLVER_DATA__", solver_json)
    (directory / "index.html").write_text(html, encoding="utf-8")
