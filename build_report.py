"""Rebuild the article figures, result tables and standalone interactive report."""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from interactive_study import build_article
from solver.build import build_solver
from study_figures import history_figure, strategy_outcomes
from wordle_analysis import endgame_experiment, load_study, opening_experiment, original_answers

ROOT = Path(__file__).resolve().parent


def replace_table(text, name, lines):
    before, start, rest = text.partition(f"<!-- {name}:start -->")
    _, end, after = rest.partition(f"<!-- {name}:end -->")
    if not start or not end:
        raise ValueError(f"README is missing its {name} section.")
    return before + start + "\n" + "\n".join(lines) + "\n" + end + after


def update_readme(study, openers, sizes_by_group, unresolved, solver):
    archive, original = study["all"], study["original"]
    def rate(count, size):
        return f"{count:,} ({100 * count / size:.1f}%)"

    lines = [
        f'The snapshot covers **{archive["n"]:,} puzzle days** from {archive["start"]} through '
        f'{archive["end"]}. **{archive["outside"]}** of those days used a word outside the original list.',
        "",
        "| Sample | Words or days | With a repeated letter | Outside original list | Previously played answer |",
        "| --- | ---: | ---: | ---: | ---: |",
        f'| Original word list | {original["n"]:,} | {rate(original["repeated"], original["n"])} | — | — |',
    ]
    for key in ("early", "edited", "reuse"):
        if key in study:
            s = study[key]
            counts = [rate(s[field], s["n"]) for field in ("repeated", "outside", "reused")]
            lines.append(f'| {s["label"]} | {s["n"]:,} | ' + " | ".join(counts) + " |")
    file = ROOT / "README.md"
    article = replace_table(file.read_text(encoding="utf-8"), "results", lines)
    rows = ["| First guess | Average candidates left | Largest group left |",
            "| --- | ---: | ---: |"]
    for guess in ("ROATE", "ORATE", "RAISE"):
        sizes = [group["answers"] for group in openers[guess].values()]
        average = sum(n * n for n in sizes) / sum(sizes)
        rows.append(f"| {guess} | {average:.1f} | {max(sizes):,} |")
    article = replace_table(article, "openers", rows)
    total = sum(size * groups for size, groups in sizes_by_group.items())
    result = (f"I could identify **{sizes_by_group[1]:,} of {total:,} answers** from the first four rows alone. "
              f"The largest group still had **{max(sizes_by_group)}** candidates. ")
    if unresolved:
        result += f"In {unresolved} groups, at least one candidate left an ambiguous final guess."
    else:
        result += ("In every remaining group, guessing any candidate on turn five either won the game "
                   "or identified the answer for turn six. That guarantee covers this word pool in normal mode.")
    article = replace_table(article, "endgame", [result])
    rows = ["| Answer pool | Strategy | Mean guesses | Longest game | Solved in six |",
            "| --- | --- | ---: | ---: | ---: |"]
    for key, label in (("original", "Original list"), ("expanded", "Expanded list")):
        for policy, name in (("fixed", "Fixed opening"), ("optimal", "Minimax")):
            stats = solver["pools"][key]["summary"][policy]
            n = sum(stats["turns"])
            rows.append(f'| {label} | {name} | {stats["mean"]:.2f} | {stats["worst"]} | {n:,} / {n:,} |')
    expanded = solver["pools"]["expanded"]["summary"]
    total = sum(expanded["optimal"]["turns"])
    rows.extend(["", f'On the expanded list, **{expanded["optimal"]["turns"][4]} of {total:,} answers** '
                 f'needed a fifth guess under the adaptive policy. The fixed opening used all six turns on '
                 f'**{expanded["fixed"]["turns"][5]}**. ROATE is a legal probe outside both answer pools, '
                 'so it wins zero games on turn one and still supports the optimal worst-case guarantee.'])
    file.write_text(replace_table(article, "policies", rows), encoding="utf-8")


def main():
    study, history = load_study()
    original = original_answers()
    openers = opening_experiment(original)
    sizes, unresolved, example = endgame_experiment(set(original).union(p.word for p in history))
    solver = build_solver()
    charts = ROOT / "figures"
    charts.mkdir(exist_ok=True)
    fig = history_figure(study)
    fig.savefig(charts / "answer-history.png", dpi=100, facecolor="white")
    plt.close(fig)

    for key, label in (("original", "Original 2022 list"), ("expanded", "Original list plus archived answers")):
        fig = strategy_outcomes(solver["pools"][key]["summary"], label)
        fig.canvas.draw()
        width, height = fig.canvas.get_width_height()
        marks = []
        for policy, bars in zip(("optimal", "fixed"), fig.axes[0].containers, strict=True):
            for turn, bar in enumerate(bars, 1):
                left, bottom, right, top = bar.get_window_extent().extents
                marks.append([policy, turn, *[round(float(v), 3) for v in (
                    100 * left / width, 100 * (height - top) / height,
                    100 * (right - left) / width, 100 * (top - bottom) / height)]])
        solver["pools"][key]["marks"] = marks
        name = "strategy-outcomes.png" if key == "expanded" else "strategy-outcomes-original.png"
        fig.savefig(charts / name, dpi=100, facecolor="white")
        plt.close(fig)

    report = ROOT / "docs" / "explorer"
    report.mkdir(exist_ok=True)
    data = json.dumps(study, ensure_ascii=True, separators=(",", ":"), sort_keys=True)
    template = (ROOT / "report_template.html").read_text(encoding="utf-8")
    opening_data = json.dumps(openers, separators=(",", ":"))
    html = template.replace("__STUDY_DATA__", data).replace("__OPENING_DATA__", opening_data)
    (report / "index.html").write_text(html, encoding="utf-8")
    update_readme(study, openers, sizes, unresolved, solver)
    build_article(ROOT, study, example, solver)


if __name__ == "__main__":
    main()
