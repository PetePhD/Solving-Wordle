"""Figures used by the notebook, the README and the offline research report."""

from string import ascii_uppercase

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import MaxNLocator, PercentFormatter

from wordle_analysis import PARTS

INK, MUTED, GRID = "#1b303e", "#4b6170", "#dce4e6"
ORIGINAL, PLAYED = "#66798d", "#087b79"
HEAT = LinearSegmentedColormap.from_list("wordle_teal", ["#f5f8f4", "#98cec0", "#278b86", "#133e55"])
HEAT.set_bad("#e2e6e6")


def page(title, subtitle, *, columns=1, size=(10.2, 4.4), left=.09, top=.73, bottom=.16):
    fig, axes = plt.subplots(1, columns, figsize=size, squeeze=False)
    fig.set_facecolor("white")
    fig.text(.045, .95, title, ha="left", va="top", fontsize=19, weight="bold", color=INK)
    fig.text(.046, .95 - .43 / size[1], subtitle, va="top", fontsize=10, color=MUTED)
    fig.subplots_adjust(left=left, right=.96, top=top, bottom=bottom, wspace=.16)
    for ax in axes.flat:
        ax.set_axisbelow(True)
        ax.tick_params(colors=MUTED, length=0, labelsize=9, pad=5)
        for spine in ax.spines.values():
            spine.set_visible(False)
    return fig, list(axes.flat)


def share(values, denominator):
    return [100 * value / denominator if denominator else np.nan for value in values]


def comparison(ax, ticks, baseline, sample, label):
    x = np.arange(len(ticks))
    ax.bar(x - .19, baseline, .36, color=ORIGINAL, label="Original answer list")
    ax.bar(x + .19, sample, .36, color=PLAYED, label=label)
    ax.set_xticks(x, labels=ticks)
    ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.grid(axis="y", color=GRID, linewidth=.7)
    ax.margins(x=.025)


def legend(ax):
    ax.legend(loc="upper right", frameon=False, fontsize=9, labelcolor=INK)


def sample_note(sample):
    return f'{sample["label"]} · {sample["n"]:,} puzzle days'


def history_figure(study):
    periods = [study[k] for k in ("early", "edited", "reuse") if k in study]
    fig, axes = page("How did the answers change?", f'Published puzzles through {study["all"]["end"]} · each date has equal weight',
                     columns=3, size=(11.2, 4.3), left=.18, top=.65, bottom=.16)
    period_names = {"Before the dedicated editor": "Before editor",
                    "Editorial selection before reuse": "Edited, before reuse",
                    "Answer reuse period": "Reuse period"}
    largest = max(100 * s[field] / s["n"] for s in periods for field in ("repeated", "outside", "reused"))
    ceiling = max(10, int(np.ceil((largest + 4) / 10)) * 10)
    for ax, (metric, title) in zip(axes, [("repeated", "Contains a repeated letter"),
                                        ("outside", "Outside original list"), ("reused", "Answer used earlier")]):
        values = [100 * s[metric] / s["n"] for s in periods]
        ax.barh(range(len(periods)), values, color=PLAYED, height=.46)
        ax.set_title(title, loc="left", fontsize=11, color=INK, pad=12, weight="bold")
        ax.set_yticks(range(len(periods)))
        ax.set_yticklabels([f'{period_names[s["label"]]}\n{s["n"]:,} puzzles' for s in periods] if ax is axes[0] else [])
        ax.invert_yaxis()
        ax.set_xlim(0, ceiling)
        ax.xaxis.set_major_locator(MaxNLocator(nbins=4, integer=True))
        ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
        ax.grid(axis="x", color=GRID, linewidth=.7)
        for i, v in enumerate(values):
            ax.text(v + .8, i, f"{v:.1f}%", va="center", color=INK, fontsize=9)
    return fig


def letter_frequency(base, sample):
    letters = sorted(ascii_uppercase, key=lambda c: -base["letters"][c])
    fig, (ax,) = page("Which letters are most frequent?", "Share of all letter positions · a repeated letter counts at each position")
    values = [share([s["letters"][c] for c in letters], s["n"] * 5) for s in (base, sample)]
    comparison(ax, letters, *values, sample["label"])
    legend(ax)
    return fig


def vowel_counts(base, sample):
    fig, axes = page("How many vowels does an answer contain?", "Share of words by spelling convention · repeated vowels count at each position", columns=2)
    for ax, (key, title) in zip(axes, [("vowels", "A, E, I, O, U"), ("vowels_y", "A, E, I, O, U and every Y")]):
        values = [share([s[key][i] for i in range(6)], s["n"]) for s in (base, sample)]
        comparison(ax, range(6), *values, sample["label"])
        ax.set_title(title, color=INK, fontsize=11)
        ax.set_xlabel("Vowels per answer", color=MUTED)
        ax.set_ylim(0, 85)
    legend(axes[-1])
    return fig


def position_leaders(base, sample):
    fig, axes = page("Which letters lead each position?", sample_note(sample) + " · share of puzzle days with each letter in that slot",
                     columns=5, size=(11, 4.5), left=.05, top=.68, bottom=.16)
    ceiling = max(max(slot.values()) for slot in sample["slots"]) * 100 / sample["n"] + 7
    for i, (ax, slot) in enumerate(zip(axes, sample["slots"])):
        leaders = sorted(slot, key=lambda c: (-slot[c], c))[:5]
        rates = share([slot[c] for c in leaders], sample["n"])
        ax.barh(range(len(leaders)), rates, height=.56, color=PLAYED)
        ax.set_yticks(range(len(leaders)), labels=leaders)
        ax.invert_yaxis()
        ax.set_xlim(0, ceiling)
        ax.set_xticks([])
        ax.set_title(f"Position {i + 1}", fontsize=11, color=INK)
        for y, v in enumerate(rates):
            ax.text(v + .35, y, f"{v:.0f}%", fontsize=8, va="center", color=INK)
    return fig


def letter_positions(base, sample):
    fig, (ax,) = page("Where does each letter land?", sample_note(sample) + " · each column distributes one letter's occurrences across five positions",
                     size=(11.3, 4.6), left=.085, top=.70, bottom=.14)
    matrix = [[share([slot[c]], sample["letters"][c])[0] for c in ascii_uppercase] for slot in sample["slots"]]
    im = ax.imshow(matrix, cmap=HEAT, aspect="auto", interpolation="nearest", vmin=0, vmax=100)
    ax.set_xticks(range(26), labels=list(ascii_uppercase))
    ax.set_yticks(range(5), labels=[f"Slot {i}" for i in range(1, 6)])
    fig.colorbar(im, ax=ax, pad=.025, aspect=13, format=PercentFormatter(100))
    return fig


def repeated_letters(base, sample):
    letters = sorted(ascii_uppercase, key=lambda c: -base["extra"][c])[:12]
    fig, (ax,) = page("Which letters are repeated most?", "Extra copies per 100 answers · the twelve highest letters in the original list")
    values = [share([s["extra"][c] for c in letters], s["n"]) for s in (base, sample)]
    comparison(ax, letters, *values, sample["label"])
    ax.yaxis.set_major_formatter("{x:g}")
    legend(ax)
    return fig


def unique_letters(base, sample):
    fig, (ax,) = page("How often are all five letters different?", "Share of answers by number of distinct letters")
    values = [share([s["unique"][i] for i in range(1, 6)], s["n"]) for s in (base, sample)]
    comparison(ax, range(1, 6), *values, sample["label"])
    ax.set_xlabel("Distinct letters per answer", color=MUTED)
    ax.legend(loc="upper left", frameon=False, fontsize=9, labelcolor=INK)
    return fig


def related_letters(base, sample):
    fig, (ax,) = page("Which letters occur together?", sample_note(sample) + " · within answers containing the row letter, share also containing the column letter",
                     size=(10.5, 7.9), left=.09, top=.83, bottom=.09)
    matrix = [[np.nan if c == d else share([sample["pairs"][c][d]], sample["presence"][c])[0]
               for d in ascii_uppercase] for c in ascii_uppercase]
    im = ax.imshow(matrix, cmap=HEAT, interpolation="nearest", vmin=0, vmax=100, aspect="auto")
    ax.set_xticks(range(26), labels=list(ascii_uppercase))
    ax.set_yticks(range(26), labels=list(ascii_uppercase))
    ax.set_xlabel("Other letter", color=MUTED)
    ax.set_ylabel("Given letter", color=MUTED)
    fig.colorbar(im, ax=ax, shrink=.8, pad=.03, format=PercentFormatter(100))
    return fig


def parts_of_speech(base, sample):
    fig, (ax,) = page("What kinds of words are in the list?", "Share among rows with a known label for that part of speech · a word can carry several labels")
    values = [[share([s["tagged"][part]], s["known"][part])[0] for part in PARTS] for s in (base, sample)]
    comparison(ax, PARTS, *values, sample["label"])
    legend(ax)
    return fig


FIGURES = {
    "letter-frequency": letter_frequency, "vowel-counts": vowel_counts,
    "position-leaders": position_leaders, "letter-positions": letter_positions,
    "repeated-letters": repeated_letters, "unique-letters": unique_letters,
    "related-letters": related_letters, "parts-of-speech": parts_of_speech,
}
