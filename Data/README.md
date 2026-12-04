# Data and provenance

| File | Unit | Origin and interpretation |
| --- | --- | --- |
| [valid_solutions.csv](valid_solutions.csv) | One distinct five-letter word | The 2,315-word answer list used in the original 2022 notebook. The original author also linked the [Wordle Valid Words dataset](https://www.kaggle.com/datasets/bcruise/wordle-valid-words). |
| [Letters.csv](Letters.csv) | One letter | Original classifications of letters as vowels, consonants, or both. The current vowel comparison explicitly counts A/E/I/O/U and then all occurrences of Y under a second spelling convention. |
| [POSsolutions.csv](POSsolutions.csv) | One word from the original list | Original noun, verb, adjective and adverb indicators. The original notebook cites Vocabulary.com and Merriam-Webster. A word may carry multiple tags. Two adverb cells are blank. Each percentage uses the available labels for its own category. |
| [played_5.json](played_5.json) | One published puzzle number | Unmodified CC0 archive from [John Foland’s historical Wordle project](https://github.com/johnfoland/nyt-wordle-played). Puzzle 0 corresponds to 2021-06-19. |

The archived JSON is pinned to [revision 894be7f](https://github.com/johnfoland/nyt-wordle-played/blob/894be7f4fc0da4a090850ca555359a9f9bd1daa1/played_5.json) under its [CC0 dedication](https://github.com/johnfoland/nyt-wordle-played/blob/894be7f4fc0da4a090850ca555359a9f9bd1daa1/LICENSE). Its SHA-256 digest is `b10ccac7e4c2df6544d51e67b419e0ecbecd45777ccf28ad65c26b8058a9ee63`. It covers game numbers 0–1993 through 2026-12-03. The loader checks consecutive numbers, valid five-letter words, the reported count and the last date. Each puzzle number has one recorded answer.

The November 7, 2022 boundary follows the [NYT announcement of editorial selection](https://www.nytimes.com/2022/11/07/crosswords/wordle-editor.html). February 2, 2026 is the start of answer reuse announced in the January 28 Gameplay newsletter and the date of the first reused word in this snapshot. [Newsletter statement reproduced by Tom's Guide](https://www.tomsguide.com/gaming/wordle-just-confirmed-major-change-for-next-week-and-its-controversial)

The eight 2022 chart exports and their cover preserve the original results. The new letter-pair figure counts each partner once per answer. Its diagonal gives the share of answers containing the selected letter that have at least two copies of it. The 2022 vowel figure used per-word judgments about Y. The new figures compare two reproducible spelling rules. [Original figure exports](../figures/2022)

To refresh the study, take a dated upstream revision covering completed puzzles, replace `played_5.json`, and record its revision, digest and coverage here. Update the pinned archive link in the report template and run `python build_report.py` and the tests from the repository root. Run all notebook cells and save to refresh its embedded figures and data tables. The original CSVs stay available for comparisons across snapshots.
