# Wordle Solutions Analysis

**How closely do the words Wordle actually publishes resemble its original 2,315 possible answers?** The original project studied letters, vowels, positions, repetition and parts of speech. This edition tests those patterns against dated puzzle history, with a reproducible Python notebook and an interactive visual report.

[Read the analysis notebook](Wordle_Solution_Analysis.ipynb) · [Download the interactive report](docs/index.html?raw=true) · [Data and sources](Data/README.md)

Open the downloaded HTML file in a browser. Choose a period or year, then select a letter to compare its position and its most common partners with the original list. The report works offline. The running notebook also has controls for comparing all eight original analyses.

![Share of puzzle days containing repeated letters, words outside the original list and reused answers across three historical periods](figures/answer-history.png)

## What changed in Wordle?

The original data represent a historical list of candidate answers. On **November 7, 2022**, the New York Times introduced editorial selection. The list of allowed *guesses* is larger than the list used to select daily answers. From **February 2, 2026**, previously played answers could return. The history therefore preserves one observation per puzzle day, including repeat appearances. [NYT editorial announcement](https://www.nytimes.com/2022/11/07/crosswords/wordle-editor.html) · [Gameplay newsletter statement](https://www.tomsguide.com/gaming/wordle-just-confirmed-major-change-for-next-week-and-its-controversial) · [Pinned historical archive](Data/README.md)

<!-- results:start -->
The snapshot covers **1,994 puzzle days** from 2021-06-19 through 2026-12-03. **85** of those days used a word outside the original list.

| Sample | Words or days | With a repeated letter | Outside original list | Previously played answer |
| --- | ---: | ---: | ---: | ---: |
| Original word list | 2,315 | 749 (32.4%) | — | — |
| Before the dedicated editor | 506 | 158 (31.2%) | 0 (0.0%) | 0 (0.0%) |
| Editorial selection before reuse | 1,183 | 351 (29.7%) | 31 (2.6%) | 0 (0.0%) |
| Answer reuse period | 305 | 111 (36.4%) | 54 (17.7%) | 32 (10.5%) |
<!-- results:end -->

A **repeated letter** appears more than once within a word, as E does in TEPEE. A **previously played answer** appeared on an earlier puzzle day. Its earlier appearance may fall outside the selected period. These are descriptive comparisons across differently sized samples. They measure what was published, and a shift between periods alone cannot establish an editorial preference.

## Eight ways to look at the words

The notebook and figures use the same counting functions. All paired charts below compare the original word list with all recorded puzzle days. The notebook lets you change that sample.

**1. Letter frequency.** E leads both overall samples. Each occupied position contributes one count, so a word containing three Es contributes three. The explorer also shows how the interpretation changes when the denominator is the number of occurrences of a particular letter.

![Overall letter shares in the original dictionary and played puzzles, sorted by original frequency](figures/letter-frequency.png)

**2. Vowel frequency.** Two vowels are the most common outcome in the original list under either spelling convention used here. The notebook counts A/E/I/O/U and offers a second count including every Y. The original per-word phonetic Y annotations were unavailable.

**3. Top letters in each position.** S leads the first slot in both overall samples. The five small charts show which letters most often occupy each slot across the recorded puzzle days.

**4. Most common positions for each letter.** This heatmap changes the denominator. A column answers “of all the copies of this letter, how many land in each slot?” Each populated column sums to 100%.

![Heatmap showing the distribution of each letter’s occurrences across five slots in played puzzles](figures/letter-positions.png)

**5. Commonly repeated letters.** E contributes the most extra copies in the original list. Here TEPEE contributes two extra Es. Rates are expressed per 100 words or puzzle days.

**6. Unique letter count.** The original list has 1,566 words with five different letters (67.6%) and 749 with at least one repeat (32.4%). This counts words, while the previous figure counts extra copies.

**7. Related letters.** All 29 original answers containing Q also contain U. Reversing that question gives a different percentage. Each cell counts whether a partner letter appears at least once in a word.

**8. Parts of speech.** The original annotations identify 74.7% as nouns, 45.8% as verbs and 26.4% as adjectives. Categories overlap. When studying published puzzles, each category uses only rows with a known annotation for that category.

<details>
<summary>View the other six figures</summary>

![Vowel-count distributions with and without Y](figures/vowel-counts.png)

![Five leading letters at each position in the played sample](figures/position-leaders.png)

![Extra copies per hundred answers for commonly repeated letters](figures/repeated-letters.png)

![Distribution of distinct letter counts](figures/unique-letters.png)

![Conditional co-occurrence of all letter pairs, indexed by given letter](figures/related-letters.png)

![Parts of speech among answers with available annotations](figures/parts-of-speech.png)

</details>

## Reproduce the analysis

Run these commands from a checkout with Python 3.11 or newer.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python build_report.py
python -m unittest discover -s tests
python -m jupyter lab Wordle_Solution_Analysis.ipynb
```

The build regenerates the README results table, the nine PNGs in `figures/` and the self-contained report in `docs/index.html` from the checked-in data. All processing runs locally. The notebook documents the measures and lets readers select samples and charts. [Original 2022 article by Peter Nooteboom](https://medium.com/@PeterPhd/wordle-33b03657a133)
