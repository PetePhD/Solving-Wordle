# Wordle Solved

**Peter Nooteboom, PhD** · December 2026

In 2022 I used letter frequencies to pick a starting word. This time I wanted to know how many guesses a player really needs. For the original answer list, and for a larger list that includes the daily puzzles in my archive, the answer is **five**. One strategy wins every game in five guesses or fewer. For every possible opening word, there is a reply that puts a four-guess guarantee out of reach.

[Part 1 · Exploring Wordle](#part-1-exploring-wordle) · [Part 2 · Building an optimal solver](#part-2-building-an-optimal-solver) · [Read the interactive study](https://petephd.github.io/Wordle-Solved/study/)

## Part 1. Exploring Wordle

The original study counted each of **2,315 possible answers** once. To see what held up, I compared it with **1,994 published puzzle days** through December 3, 2026. The distinction matters. CIGAR came back 1,689 days after puzzle #0, and 85 days used words outside the original list. A word can count twice in the archive and once in a dictionary.

In the interactive figures, choose a sample to update all eight charts. Hover, tap, or focus a mark for its count. [Open the letter explorer](https://petephd.github.io/Wordle-Solved/explorer/?period=all)

### Which letters are worth a square?

E occupied **1,080 squares** across the archive, spread over **937 boards**. That gives a guess with one E a chance of a yellow or green tile on 47.0% of these boards. A word like TEPEE contributes three squares to the first count and one board to the second.

[![Letter frequencies across the daily puzzles. E, A and R lead, with 1,080, 850 and 766 occurrences.](figures/letter-frequency.png)<br>Compare letter frequencies by sample](https://petephd.github.io/Wordle-Solved/study/#letter-frequency)

Position sharpens the picture. S opened 300 puzzles and E closed 395. Of the 331 appearances of Y, **285 landed in the last square**. A yellow Y gives you somewhere specific to put it next.

[![Two columns of letter strips show five positions each. Larger blue squares mark the fifth slot for Y and the first slot for Q.](figures/letter-positions.png)<br>Explore where each letter lands by sample](https://petephd.github.io/Wordle-Solved/study/#letter-positions)

<details>
<summary>Explore the five leaders in each position and the vowel counts</summary>

[![The five leading letters in each slot of the daily archive. S, O, A, E and E lead the respective positions.](figures/position-leaders.png)<br>Compare the leaders in each position by sample](https://petephd.github.io/Wordle-Solved/study/#position-leaders)

Two written vowels (A, E, I, O, U) occurred on **1,159 days**, or 58.1%. The gold series also counts every written Y. The 2022 export classified Y by its role in each word.

[![Blue and gold horizontal bars compare vowel counts with and without Y. Two vowels occur on 1,159 puzzle days with A, E, I, O and U, rising to 1,291 when every Y counts.](figures/vowel-counts.png)<br>Explore the vowel counts by sample](https://petephd.github.io/Wordle-Solved/study/#vowel-counts)

</details>

### What changes after a guess?

About one original word in three repeats a letter. Now play **ROATE** and turn all five tiles gray. Only 195 original answers survive, and **90 of them (46.2%)** have a repeat. Even an entirely gray row changes which guesses make sense. [Change a tile in the first-guess experiment](https://petephd.github.io/Wordle-Solved/explorer/?opener=ROATE&pattern=00000#opening)

[![Horizontal bars show 1,374 published puzzles with five distinct letters, 577 with four and 43 with three.](figures/unique-letters.png)<br>Explore the distinct-letter counts by sample](https://petephd.github.io/Wordle-Solved/study/#unique-letters)

The same reasoning explains the lopsided pair in the original letter matrix. Every published board containing Q also contained U. Given U, the chance of also finding Q was only **28 in 389**. Read down the Q column, then down the U column.

[![Square matrix of letter pairs. The large blue square at column Q and row U means all 28 Q puzzles also contained U. Reversing the letters gives a much smaller square.](figures/related-letters.png)<br>Inspect the letter pairs by sample](https://petephd.github.io/Wordle-Solved/study/#related-letters)

<details>
<summary>Explore repeated letters and parts of speech</summary>

E contributed **143 extra copies** in the archive. Each copy after the first counts, so TEPEE contributes two.

[![Extra copies of each letter in the daily archive. E contributes 143 repeats, O contributes 69 and L contributes 63.](figures/repeated-letters.png)<br>Compare the repeated letters by sample](https://petephd.github.io/Wordle-Solved/study/#repeated-letters)

The 2022 study allowed overlapping labels. PLANT can be a noun and a verb. Of the 1,909 puzzle days covered by the original noun and verb annotations, **75.5%** could be nouns and **48.3%** could be verbs.

[![Horizontal bars show 1,441 published puzzles tagged as nouns, 922 as verbs, 497 as adjectives and 94 as adverbs. Categories overlap.](figures/parts-of-speech.png)<br>Compare the parts of speech by sample](https://petephd.github.io/Wordle-Solved/study/#parts-of-speech)

</details>

<details>
<summary>Compare puzzle eras and browse the 2022 edition</summary>

<!-- results:start -->
The snapshot covers **1,994 puzzle days** from 2021-06-19 through 2026-12-03. **85** of those days used a word outside the original list.

| Sample | Words or days | With a repeated letter | Outside original list | Previously played answer |
| --- | ---: | ---: | ---: | ---: |
| Original word list | 2,315 | 749 (32.4%) | — | — |
| Before the dedicated editor | 506 | 158 (31.2%) | 0 (0.0%) | 0 (0.0%) |
| Editorial selection before reuse | 1,183 | 351 (29.7%) | 31 (2.6%) | 0 (0.0%) |
| Answer reuse period | 305 | 111 (36.4%) | 54 (17.7%) | 32 (10.5%) |
<!-- results:end -->

November 7, 2022 marks the start of dedicated editorial selection. February 2, 2026 marks the first answer reuse in this archive. [Sources and sample definitions](Data/README.md)

![Repeat letters, new vocabulary and reused answers across three periods of daily Wordle.](figures/answer-history.png)

![Original 2022 Wordle Analysis cover.](figures/2022/cover.png)

[All eight original chart exports](figures/2022) · [Original article](https://medium.com/@PeterPhd/wordle-33b03657a133) · [Analysis notebook](Wordle_Solution_Analysis.ipynb)

</details>

### Would I still open with ROATE?

I tested the frequency-based opener by grouping answers that returned identical tiles. An average over the 2,315 original answers gives larger groups more weight, because more answers land in them.

<!-- openers:start -->
| First guess | Average candidates left | Largest group left |
| --- | ---: | ---: |
| ROATE | 60.4 | 195 |
| ORATE | 63.9 | 195 |
| RAISE | 61.0 | 168 |
<!-- openers:end -->

RAISE leaves a smaller worst first-turn group. ROATE leaves fewer candidates on average. Either statistic measures one move. To decide whether an opening can win every game, I need to follow its branches to the last **submitted** answer.

## Part 2. Building an optimal solver

I treated normal-mode Wordle as a game against the toughest answer still consistent with the clues. The player chooses a guess. The opponent can give any feedback that at least one remaining answer would produce. Greens use up their copies first, then yellows use the remaining copies from left to right. Five greens end the game.

I let the solver use **all 12,972 guesses** in the original game dictionary on every turn. I solved two versions, one with the **2,315 original answers** and one with **2,400 distinct answers** from the union of that list and the archive. Here *optimal* means the fewest turns needed to guarantee a win. The averages below give each possible answer equal weight. The guarantees apply to these fixed pools in normal mode.

### Start with a strategy that wins in six

My baseline plays **LEDGE → PAWNS → ROCKY → THUMB**, stopping early if it wins or can name the only remaining answer. After the four probes, it tries the alphabetically first survivor.

<!-- endgame:start -->
I could identify **2,128 of 2,400 answers** from the first four rows alone. The largest group still had **4** candidates. In every remaining group, guessing any candidate on turn five either won the game or identified the answer for turn six. That guarantee covers this word pool in normal mode.
<!-- endgame:end -->

For example, one branch leaves **ALLOT, ALOFT, ATOLL and FLOAT**. Guess ALLOT. Green A, green L, gray L, yellow O and green T identify **ALOFT**. The extra L and the positions of the tiles settle the question that the letter counts couldn’t. [Try all four fifth guesses](https://petephd.github.io/Wordle-Solved/study/#turn-five)

### Let the feedback choose the next word

For each guess I split the possible answers by their five-tile reply. A guess works within a turn budget only if **every** nonwinning group can be solved with one fewer turn. With one turn left, I must know which word to submit. With two left, I can play a word that gives every remaining answer a different reply, then enter the answer itself.

I used this rule recursively. At the opening, the engine tries guesses that leave fewer candidates on average first. Inside a branch it gives familiar answer-list words priority. It can use any legal probe when needed. Those choices order the search. The turn limit is checked on every branch of the resulting tree.

The engine comes back to **ROATE**, the opener from Part 1. Choose five gray tiles and the next guess is **SLIMY**. With the original list, one row has cut the field from 2,315 to 195. Now the letters S, L, I, M and Y can distinguish answers the opening could never separate.

[Follow the decision tree, enter your tiles or replay any answer](https://petephd.github.io/Wordle-Solved/study/#decision-tree)

<!-- solver:tree -->

### How much does adapting help?

I replayed both strategies against every possible answer. Each game ends on the turn the answer is actually entered. The mean measures typical effort and the longest game measures the guarantee.

<!-- policies:start -->
| Answer pool | Strategy | Mean guesses | Longest game | Solved in six |
| --- | --- | ---: | ---: | ---: |
| Original list | Fixed opening | 4.43 | 6 | 2,315 / 2,315 |
| Original list | Minimax | 3.50 | 5 | 2,315 / 2,315 |
| Expanded list | Fixed opening | 4.44 | 6 | 2,400 / 2,400 |
| Expanded list | Minimax | 3.52 | 5 | 2,400 / 2,400 |

On the expanded list, **49 of 2,400 answers** needed a fifth guess under the adaptive policy. The fixed opening used all six turns on **145**. ROATE is a legal probe outside both answer pools, so it wins zero games on turn one and still supports the optimal worst-case guarantee.
<!-- policies:end -->

[![Distribution of solving turns for the fixed opening and the minimax policy on the expanded answer pool.](figures/strategy-outcomes.png)<br>Explore solve times by sample and strategy](https://petephd.github.io/Wordle-Solved/study/#solver-results)

<!-- solver:results -->

### Why four guesses can’t cover every answer

Finding a five-turn tree proves that five is enough. To establish that five is **necessary**, I also need to defeat every four-turn strategy, including ones that open differently.

Consider **GAUNT, JAUNT, TAUNT and VAUNT**. The engine checked all 12,972 legal guesses. For each guess, at least two of those answers produce identical tiles. If all four words are still possible with two turns left, even the best third guess can leave two answers for the last row.

One family alone only rules out some openings. The engine collected groups like this across the original list. For **each first guess**, it found one first reply such that **every second guess** has a reply preserving an entire group. For any third guess, two words in that group then have the same three rows. Only one of them can be entered on turn four. The certificate covers all **168,272,784** ordered choices of a first and second guess. The larger pool includes every original answer and uses the same legal guesses, so the same lower bound carries over.

[Try to beat the bound with three guesses of your choice](https://petephd.github.io/Wordle-Solved/study/#four-turn-challenge)

<!-- solver:proof -->

## Data and methods

Part 1 weights each archived puzzle day once. Part 2 counts each distinct possible answer once and gives the solver only the feedback a player would see. The expanded pool is a retrospective test through December 3, 2026. Future editorial choices can extend it. [Data, dictionary sources and dates](Data/README.md) · [Search engine](solver/engine.cpp) · [Four-turn proof file](solver/four-turn-witnesses.txt)

<details>
<summary>Reproduce the study or check the proof</summary>

Use Python 3.11 or newer and a C++17 compiler available as `c++`. From the repository root, run

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python build_report.py
python -m unittest discover -s tests
```

The build checks the four-turn proof, regenerates both five-turn policies, independently scores every answer path in Python, and rebuilds the charts and article. Each line in a published tree lists the guesses against one answer, ending with that answer. The replay checks that a shared feedback history always leads to the same next move. [Original tree](docs/study/strategies/original.txt) · [Expanded tree](docs/study/strategies/expanded.txt)

For a board that starts with your own guess, run `python -m solver.play CRANE=00000`. Add more rows in order, using 0 for gray, 1 for yellow and 2 for green. The tool searches the surviving answers with the same legal dictionary and turn limit. Use `--pool original` to play the 2022 list.

For an independent NumPy check of the published trees and the lower-bound certificate, run `python -m solver.verify`. To verify the checked-in trees against a fresh engine build, run `python -m solver.build --check`. To rediscover the lower bound directly from the dictionaries and compare it to the published certificate, run `python -m solver.build --discover --check`. To read the study offline, open `docs/study/index.html`. The notebook reproduces the eight exploratory analyses.

</details>
