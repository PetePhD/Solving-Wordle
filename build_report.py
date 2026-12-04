"""Rebuild the nine repository figures and standalone interactive report."""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from study_figures import FIGURES, history_figure
from wordle_analysis import load_study

ROOT = Path(__file__).resolve().parent


def update_readme(study):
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
    before, start, rest = file.read_text(encoding="utf-8").partition("<!-- results:start -->")
    _, end, after = rest.partition("<!-- results:end -->")
    if not start or not end:
        raise ValueError("README is missing its generated results section.")
    file.write_text(before + start + "\n" + "\n".join(lines) + "\n" + end + after, encoding="utf-8")


def main():
    study, _ = load_study()
    charts = ROOT / "figures"
    charts.mkdir(exist_ok=True)
    for name, make_figure in FIGURES.items():
        fig = make_figure(study["original"], study["all"])
        fig.savefig(charts / f"{name}.png", dpi=140, facecolor="white")
        plt.close(fig)
    fig = history_figure(study)
    fig.savefig(charts / "answer-history.png", dpi=140, facecolor="white")
    plt.close(fig)

    report = ROOT / "docs"
    report.mkdir(exist_ok=True)
    data = json.dumps(study, ensure_ascii=True, separators=(",", ":"), sort_keys=True)
    template = (ROOT / "report_template.html").read_text(encoding="utf-8")
    (report / "index.html").write_text(template.replace("__STUDY_DATA__", data), encoding="utf-8")
    update_readme(study)


if __name__ == "__main__":
    main()
