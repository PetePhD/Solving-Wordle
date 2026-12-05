"""Reproduce the visual grammar of the eight 2022 Wordle exports for any sample."""

from string import ascii_uppercase

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch
from matplotlib.ticker import MaxNLocator

from wordle_analysis import PARTS

# Solid fills sampled from the author's exported PNGs.
VOWEL, CONSONANT, BOTH = "#5a86c2", "#dd974b", "#d3b959"
CATEGORIES = ["#3573a1", "#e0802e", "#3f953b", "#be363f", "#9467bd"]
NUMBER_NAMES = ["Zero", "One", "Two", "Three", "Four", "Five"]


def sheet(title, subtitle, note=None):
    fig = plt.figure(figsize=(16, 9), dpi=100, facecolor="white")
    fig.text(.009, .993, title, va="top", fontsize=19, weight="bold", color="#191919")
    fig.text(.010, .954, subtitle, va="top", fontsize=14, color="#242424")
    if note:
        fig.text(.010, .009, note, va="bottom", fontsize=10.5, color="#555555")
    return fig


def frame(ax, grid_axis):
    ax.set_facecolor("white")
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color("#151515")
        spine.set_linewidth(.85)
    ax.tick_params(labelsize=12, colors="#111111", length=3, width=.7)
    ax.grid(visible=True, axis=grid_axis, color="#888888", linewidth=.8, linestyle=(0, (1, 6)))
    ax.set_axisbelow(False)


def sample_description(sample):
    if "start" not in sample:
        return f'the original list of {sample["n"]:,} words'
    return f'{sample["n"]:,} published puzzles, {sample["start"]} to {sample["end"]}'


def letter_color(letter):
    if letter in "AEIOU":
        return VOWEL
    return BOTH if letter == "Y" else CONSONANT


def letter_key(ax):
    handles = [Patch(facecolor=color, edgecolor=color, label=name)
               for name, color in [("Vowel", VOWEL), ("Consonant", CONSONANT), ("Both (Y)", BOTH)]]
    ax.legend(handles=handles, loc="upper right", framealpha=1, fontsize=12)


def bar_letters(ax, letters, counts):
    x = np.arange(len(letters))
    colors = [letter_color(c) for c in letters]
    ax.bar(x, [counts[c] for c in letters], width=.78, color=colors, edgecolor=colors, linewidth=.8)
    ax.set_xticks(x, labels=letters)
    ax.set_xlim(-.5, len(x) - .5)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=8, integer=True))
    frame(ax, "y")


def letter_frequency(base, sample):
    counts = sample["letters"]
    ranked = sorted(ascii_uppercase, key=lambda c: (-counts[c], c))
    fig = sheet("Wordle Solutions: Letter Frequency", f"Frequency of letters in {sample_description(sample)}. Each occupied square counts once.")
    ax = fig.add_axes([.054, .040, .940, .847])
    bar_letters(ax, ranked, counts)
    ax.set_title("Letter Frequency in the Selected Answers", fontsize=13, weight="bold", pad=5)
    ax.set_ylabel("Letter Frequency", fontsize=14)
    letter_key(ax)
    return fig


def percent_axis(ax, levels, labels, ylabel=""):
    ax.set_xlim(0, 100)
    ax.set_xticks(range(0, 101, 20))
    ax.set_yticks(levels, labels=labels)
    ax.set_ylim(-.5, len(levels) - .5)
    ax.set_xlabel("Percentage of Answers", fontsize=14)
    ax.set_ylabel(ylabel, fontsize=14)
    frame(ax, "x")


def count_label(ax, pct, y, count, sample):
    unit = "Puzzle" if "start" in sample else "Word"
    if count != 1:
        unit += "s"
    near_end = pct > 90
    x = pct - 1 if near_end else pct + 1.1
    ax.text(x, y, f"{count:,}\n{unit}", fontsize=12, weight="bold", va="center",
            ha="right" if near_end else "left", linespacing=1.05, color="#171717")


def vowel_counts(base, sample):
    fig = sheet("Wordle Solutions: Number of Vowels in Each Word",
                f"Share of answers with a given number of vowels in {sample_description(sample)}.",
                "NOTE: The gold series includes every written Y. The original 2022 figure included Y only when it functioned as a vowel.")
    ax = fig.add_axes([.059, .089, .924, .824])
    levels = np.arange(6)
    for key, label, color, offset in [("vowels", "A, E, I, O, U", VOWEL, .20),
                                      ("vowels_y", "A, E, I, O, U, & Y", BOTH, -.20)]:
        counts = [sample[key][int(k)] for k in levels]
        rates = 100 * np.array(counts) / sample["n"]
        ax.barh(levels + offset, rates, height=.39, color=color, edgecolor=color, label=label)
        for y, rate, count in zip(levels + offset, rates, counts):
            count_label(ax, rate, y, count, sample)
    percent_axis(ax, levels, NUMBER_NAMES, "Number of Vowels")
    ax.legend(loc="upper right", fontsize=12, framealpha=1)
    return fig


def position_leaders(base, sample):
    fig = sheet("Wordle Solutions: Top Positional Letter Frequency",
                f"Top five letters in each position in {sample_description(sample)}. Colors identify vowels, consonants and Y.")
    axes = fig.subplots(1, 5, sharey=True)
    fig.subplots_adjust(left=.047, right=.994, top=.886, bottom=.039, wspace=.07)
    for i, (ax, slot) in enumerate(zip(axes, sample["slots"])):
        ranked = sorted(ascii_uppercase, key=lambda c: (-slot[c], c))[:5]
        bar_letters(ax, ranked, slot)
        ax.set_title(f"Position {i + 1}", fontsize=13, weight="bold", pad=5)
        ax.tick_params(axis="y", length=3 if i == 0 else 0)
    axes[0].set_ylabel("Letter Frequency", fontsize=14)
    letter_key(axes[-1])
    return fig


def squares(ax, x, y, rates, area):
    # Marker area uses a shared percentage scale. Color spans the range within each letter strip.
    if np.isfinite(rates).any():
        ax.scatter(x, y, s=area * rates, c=rates, cmap="RdBu", marker="s", linewidths=.5, zorder=3)


def letter_positions(base, sample):
    fig = sheet("Common Wordle Letter Positions",
                f"Where each letter falls in {sample_description(sample)}. Larger squares mark higher shares.",
                "NOTE: Each letter’s five shares sum to 100%. Within a strip, red marks the least common positions and blue the most common.")
    axes = fig.subplots(13, 2)
    fig.subplots_adjust(left=.022, right=.992, top=.889, bottom=.044, wspace=.060, hspace=.31)
    positions = np.arange(1, 6)
    for i, letter in enumerate(ascii_uppercase):
        row, column = i % 13, i // 13
        ax = axes[row, column]
        total = sample["letters"][letter]
        if total:
            rates = np.array([slot[letter] * 100 / total for slot in sample["slots"]])
            squares(ax, positions, np.zeros(5), rates, 8.4)
        ax.set_xlim(.8, 5.2)
        ax.set_ylim(-1, 1)
        ax.set_xticks(positions)
        ax.xaxis.tick_top()
        ax.set_yticks([])
        ax.set_ylabel(letter, rotation=0, va="center", labelpad=10, fontsize=12, weight="bold")
        frame(ax, "x")
        ax.tick_params(length=0, labeltop=row == 0, pad=3)
    return fig


def repeated_letters(base, sample):
    counts = sample["extra"]
    ranked = sorted(ascii_uppercase, key=lambda c: (-counts[c], c))
    fig = sheet("Commonly Repeated Wordle Letters",
                f"Extra copies of each letter within a single answer in {sample_description(sample)}.",
                "NOTE: Each appearance after the first counts as a repeat. The three E’s in TEPEE contribute two repeats.")
    ax = fig.add_axes([.049, .072, .943, .841])
    bar_letters(ax, ranked, counts)
    ax.set_ylabel("Number of Repeats", fontsize=14)
    letter_key(ax)
    return fig


def unique_letters(base, sample):
    fig = sheet("Wordle Solutions: Unique Letters in Each Word",
                f"Share with each number of distinct letters in {sample_description(sample)}. GLOOM has four distinct letters.")
    ax = fig.add_axes([.058, .068, .926, .842])
    for i in range(1, 6):
        count = sample["unique"][i]
        rate = count * 100 / sample["n"]
        color = CATEGORIES[5 - i]
        ax.barh(i - 1, rate, height=.79, color=color, edgecolor=color)
        count_label(ax, rate, i - 1, count, sample)
    percent_axis(ax, range(5), NUMBER_NAMES[1:], "Number of Unique Letters")
    return fig


def related_letters(base, sample):
    fig = sheet("Related Wordle Letters",
                f"Given a letter across the top, which letters appear with it? Larger squares mark higher shares in {sample_description(sample)}.",
                "NOTE: Size shows the share of answers containing the given letter. Color ranks partners within each column. The diagonal measures a second copy.")
    axes = fig.subplots(1, 26)
    fig.subplots_adjust(left=.022, right=.992, top=.890, bottom=.049, wspace=.29)
    rows = np.arange(26)
    for i, (ax, given) in enumerate(zip(axes, ascii_uppercase)):
        eligible = sample["presence"][given]
        if eligible:
            counts = [sample["repeat_presence"][given] if partner == given else sample["pairs"][given][partner]
                      for partner in ascii_uppercase]
            squares(ax, np.zeros(26), rows, np.array(counts) * 100 / eligible, 4.)
        ax.set_xlim(-1, 1)
        ax.set_ylim(26.2, -1.2)
        ax.set_xticks([])
        ax.set_yticks(rows, labels=list(ascii_uppercase))
        ax.set_title(given, fontsize=12, weight="bold", pad=5)
        frame(ax, "y")
        ax.tick_params(length=0, labelleft=i == 0, labelsize=11, pad=3)
    return fig


def parts_of_speech(base, sample):
    fig = sheet("Wordle Solutions: Parts of Speech",
                f"Share of labeled answers that qualify for each part of speech in {sample_description(sample)}.",
                "NOTE: Labels come from the original Vocabulary.com and Merriam-Webster annotations. A word can have several labels. Each bar uses its known labels.")
    ax = fig.add_axes([.026, .096, .957, .817])
    for i, part in enumerate(PARTS):
        y = len(PARTS) - 1 - i
        count, known = sample["tagged"][part], sample["known"][part]
        if not known:
            ax.text(1, y, "No labels", va="center", fontsize=12)
            continue
        rate = 100 * count / known
        ax.barh(y, rate, height=.8, color=CATEGORIES[i], edgecolor=CATEGORIES[i])
        count_label(ax, rate, y, count, sample)
    percent_axis(ax, range(len(PARTS)), list(reversed(PARTS)))
    ax.tick_params(axis="y", labelrotation=90)
    for label in ax.get_yticklabels():
        label.set_verticalalignment("center")
    return fig


def history_figure(study):
    fig = sheet("Wordle Answers Across Three Eras",
                f"Share of published puzzle days with each feature, from {study['all']['start']} through {study['all']['end']}.",
                "NOTE: An answer is reused if it appeared on any earlier puzzle day. A repeated letter is an extra copy within the same answer.")
    ax = fig.add_axes([.155, .105, .826, .80])
    fields = ["reused", "outside", "repeated"]
    periods = [("early", "Before editor"), ("edited", "Edited, before reuse"), ("reuse", "Answer reuse period")]
    top = 0
    for i, (key, name) in enumerate(periods):
        if key not in study:
            continue
        s = study[key]
        y = np.arange(3) + (1 - i) * .24
        rates = np.array([100 * s[field] / s["n"] for field in fields])
        top = max(top, rates.max())
        ax.barh(y, rates, height=.22, color=CATEGORIES[i], label=f"{name} ({s['n']:,} days)")
        for y_i, rate, field in zip(y, rates, fields):
            ax.text(rate + .5, y_i, f"{rate:.1f}%  ({s[field]:,})", va="center", fontsize=12, weight="bold")
    ax.set_yticks(range(3), labels=["Used on an earlier day", "Outside original list", "Has a repeated letter"])
    ax.set_xlim(0, max(50, int(np.ceil((top + 8) / 10) * 10)))
    ax.set_ylim(-.55, 2.55)
    ax.set_xlabel("Percentage of Puzzle Days", fontsize=14)
    ax.legend(loc="lower right", framealpha=1, fontsize=12)
    frame(ax, "x")
    return fig


FIGURES = {
    "letter-frequency": letter_frequency, "vowel-counts": vowel_counts,
    "position-leaders": position_leaders, "letter-positions": letter_positions,
    "repeated-letters": repeated_letters, "unique-letters": unique_letters,
    "related-letters": related_letters, "parts-of-speech": parts_of_speech,
}


def strategy_outcomes(policies, sample):
    """Compare solve turns on a common percentage scale and label the raw answer counts."""
    size = sum(policies["optimal"]["turns"])
    fig = sheet("How many turns does each strategy need?",
                f"{sample} ({size:,} distinct answers). Every answer has equal weight.",
                "A game ends on the turn the correct word is entered. Both strategies use normal-mode feedback.")
    ax = fig.add_axes((.065, .13, .92, .76))
    x = np.arange(1, 7)
    for key, shift, color, label in (("optimal", -.19, VOWEL, "Minimax strategy"),
                                     ("fixed", .19, CONSONANT, "Fixed opening")):
        counts = policies[key]["turns"]
        bars = ax.bar(x + shift, np.array(counts) * 100 / size, width=.36, color=color, label=label)
        ax.bar_label(bars, labels=[f"{n:,}" if n else "" for n in counts], padding=4, fontsize=12)
    ax.set(xlabel="Turn on which the answer was entered", ylabel="Percentage of answers",
           xticks=x, ylim=(0, max(max(p["turns"]) for p in policies.values()) * 100 / size + 7))
    ax.legend(loc="upper left", fontsize=12)
    frame(ax, "y")
    return fig
