# Solving Wordle

**An interactive data study by Peter Nooteboom, PhD** · December 2026

What should you guess when you have five squares and six chances? This study starts with the patterns in past answers, then tests how much a first guess can narrow the field. When I first analyzed Wordle in 2022, you could cross a word off after it appeared. Then the very first answer came back. I compared the **2,315 original words** with **1,994 published puzzles** to see where letters land, which ones repeat, and what a first guess can tell you.

[Read the interactive study](https://petephd.github.io/Solving-Wordle/study/) · [Explore the letters](https://petephd.github.io/Solving-Wordle/?period=all) · [Try a first guess](https://petephd.github.io/Solving-Wordle/?opener=ROATE&pattern=00000#opening) · [Read the notebook](Wordle_Solution_Analysis.ipynb)

![The original Wordle Analysis cover, spelled out in green, gray and gold tiles.](figures/2022/cover.png)

## When a familiar answer comes back

Wordle gives everyone a five-letter puzzle each day. A green tile marks an exact match. Yellow means the letter belongs elsewhere. A gray tile means the answer has no further copy of that letter after the green and yellow matches have been accounted for.

The 2022 study counted every word in the original answer list once. A daily puzzle archive lets us ask a different question. What actually made it onto the board? On November 7, 2022, Tracy Bennett became Wordle’s editor. On February 2, 2026, the Times began putting previously played answers back into circulation. Its first choice was CIGAR, the answer to puzzle #0 exactly 1,689 days earlier. [NYT editorial announcement](https://www.nytimes.com/2022/11/07/crosswords/wordle-editor.html) · [NYT Gameplay announcement quoted in Tom’s Guide](https://www.tomsguide.com/gaming/wordle-just-confirmed-major-change-for-next-week-and-its-controversial)

Of the **305 puzzle days** from February 2 through December 3, **32** brought back a previous answer and **54** used a word outside the original list. A player who ruled out either kind of word would have ruled out the solution on **86 days**, more than one day in four. The two groups had no overlap in this snapshot.

![Three eras of daily puzzles. In the answer-reuse period, 36.4% had a repeated letter, 17.7% fell outside the original list and 10.5% had appeared on an earlier day.](figures/answer-history.png)

<details>
<summary>See the counts for each era</summary>

<!-- results:start -->
The snapshot covers **1,994 puzzle days** from 2021-06-19 through 2026-12-03. **85** of those days used a word outside the original list.

| Sample | Words or days | With a repeated letter | Outside original list | Previously played answer |
| --- | ---: | ---: | ---: | ---: |
| Original word list | 2,315 | 749 (32.4%) | — | — |
| Before the dedicated editor | 506 | 158 (31.2%) | 0 (0.0%) | 0 (0.0%) |
| Editorial selection before reuse | 1,183 | 351 (29.7%) | 31 (2.6%) | 0 (0.0%) |
| Answer reuse period | 305 | 111 (36.4%) | 54 (17.7%) | 32 (10.5%) |
<!-- results:end -->

The first period ends November 6, 2022. The second runs from November 7, 2022 through February 1, 2026. The third starts February 2, 2026. A word counts as reused if it appeared on any earlier day in the archive.

</details>

The eight charts open on all published puzzle days. In the interactive study, choosing the 2022 word list, an editorial period, or a calendar year updates all eight charts together. Hover or tap a bar or square for its count, or focus the chart and use the arrow keys. Expand the comparison beneath each chart to see the original 2022 export. The numbers in the text refer to the samples named in each paragraph.

## Which letter is worth testing first?

**E appeared on 937 of the 1,994 boards (47.0%).** Count every square instead and E occupied 1,080 of 9,970 positions (10.8%). Both figures describe the same puzzles. The first tells you how often a guess with one E could light up. The second counts every E, including all three in a word like TEPEE.

E, A and R occupy the top three places in both samples. That gives a reason to try them early. Choosing the word that tells you the most also depends on how those letters divide the possible answers, which we can test in the [opening experiment below](#would-i-still-open-with-roate).

[![Letter frequencies across the daily puzzles. E, A and R lead, with 1,080, 850 and 766 occurrences.](figures/letter-frequency.png)<br>Compare letter frequencies by sample](https://petephd.github.io/Solving-Wordle/study/#letter-frequency)

<details>
<summary>Compare with the original 2022 figure</summary>

![Original 2022 figure for letter frequencies in the 2,315-word answer list.](figures/2022/letter-frequency.png)

</details>

## How many vowels should a guess leave room for?

With A, E, I, O and U counted at every position, **two vowels** was the most common spelling in both samples. It describes **1,339 of 2,315** original words (57.8%) and **1,159 of 1,994** published puzzles (58.1%). Once two vowels are on your board, another consonant is a reasonable way to test more of the word.

Y is an interesting wrinkle. In 2022 I classified Y by its role in each word and counted **1,519** two-vowel words. The archived chart preserves that result. The original word-by-word judgments are unavailable, so the new gold bars count every written Y. Under that convention **1,516** original words and **1,291** published puzzles have exactly two vowels.

[![Blue and gold horizontal bars compare vowel counts with and without Y. Two vowels occur on 1,159 puzzle days with A, E, I, O and U, rising to 1,291 when every Y counts.](figures/vowel-counts.png)<br>Explore the vowel counts by sample](https://petephd.github.io/Solving-Wordle/study/#vowel-counts)

<details>
<summary>Compare with the original 2022 figure</summary>

![Original 2022 figure for vowel counts in the 2,315-word answer list.](figures/2022/vowel-counts.png)

</details>

## S opens more answers than any other letter

**S** started 300 published puzzles. **E** finished 395. Between them, the most common second letter changed from A in the original list to O in the archive. The margin was just seven puzzle days, **254 O’s to 247 A’s**. The rank changed more visibly than the frequency did.

Read each panel as a separate question about one square. The blue bars show how strongly vowels cluster in the middle. Gold marks Y, which appears among the five leaders only in the last square.

[![The five leading letters in each slot of the daily archive. S, O, A, E and E lead the respective positions.](figures/position-leaders.png)<br>Compare the leaders in each position by sample](https://petephd.github.io/Solving-Wordle/study/#position-leaders)

<details>
<summary>Compare with the original 2022 figure</summary>

![Original 2022 figure for position leaders in the 2,315-word answer list.](figures/2022/position-leaders.png)

</details>

## Where would you move a yellow Y?

Across the archive, **14.3% of answers ended in Y**. Start from the Y’s themselves and **285 of 331 occurrences (86.1%)** landed in that last square. The same 285 endings answer two different questions.

Now suppose your guess has a single Y, in the second square, and it turns yellow. Set the other four tiles aside. **315** historical boards contain Y and have a different letter in the second square. **285 of them (90.5%)** end in Y. That’s a good place to try it if your other clues allow it.

Find a letter along the left edge of either panel and follow its row across the five squares. Larger squares mean more occurrences in that position. In the explorer, switch between the two denominators to see the difference for yourself. [Explore Y across the five positions](https://petephd.github.io/Solving-Wordle/?period=all&letter=Y&measure=occurrences#positions-title)

[![Two columns of letter strips show five positions each. Larger blue squares mark the fifth slot for Y and the first slot for Q.](figures/letter-positions.png)<br>Explore where each letter lands by sample](https://petephd.github.io/Solving-Wordle/study/#letter-positions)

<details>
<summary>Compare with the original 2022 figure</summary>

![Original 2022 figure for letter positions in the 2,315-word answer list.](figures/2022/letter-positions.png)

</details>

## If a letter repeats, which one is it likely to be?

E leads again. It contributed **177 extra copies** across the original list and **143** across the daily archive. O came second in each. L was the most frequently repeated consonant in both. Each copy after the first counts here, so TEPEE contributes two extra E’s.

[![Extra copies of each letter in the daily archive. E contributes 143 repeats, O contributes 69 and L contributes 63.](figures/repeated-letters.png)<br>Compare the repeated letters by sample](https://petephd.github.io/Solving-Wordle/study/#repeated-letters)

<details>
<summary>Compare with the original 2022 figure</summary>

![Original 2022 figure for repeated letters in the 2,315-word answer list.](figures/2022/repeated-letters.png)

</details>

## Five gray tiles can change the odds of a repeat

Before you guess, **749 of 2,315 original words (32.4%)** contain at least one repeated letter. The other **1,566 (67.6%)** use five different letters. Repeats showed up on **620 of 1,994 published boards (31.1%)**. A word with three E’s contributes just one board to this count.

[![Horizontal bars show 1,374 published puzzles with five distinct letters, 577 with four and 43 with three.](figures/unique-letters.png)<br>Explore the distinct-letter counts by sample](https://petephd.github.io/Solving-Wordle/study/#unique-letters)

<details>
<summary>Compare with the original 2022 figure</summary>

![Original 2022 figure for unique letter counts in the 2,315-word answer list.](figures/2022/unique-letters.png)

</details>

**Try it here.** Imagine opening with **ROATE** and getting five gray tiles. Would a repeated letter now be more or less common among the original answers that still fit?

<details>
<summary>Reveal what those five gray tiles tell you</summary>

**More common.** Cross out every original word containing R, O, A, T or E. That leaves **195 candidates**, and **90 of them (46.2%)** repeat a letter. Nearly half the surviving words have a repeat, up from roughly one in three before the guess. A row without a single yellow or green tile still changed what you should consider next.

Change one tile and see how many words survive. [Try another feedback pattern](https://petephd.github.io/Solving-Wordle/?opener=ROATE&pattern=00000#opening)

</details>

## A Q tells you more about U than a U tells you about Q

All **28** published puzzles containing Q also contained U. Reverse the question and just **28 of 389** puzzles containing U also had Q (**7.2%**). The original list showed the same asymmetry. All 29 Q words had U, while only 29 of 457 U words had Q.

In the figure, start with the letter you already know **across the top**, then read down to a possible partner. Each word counts once per pair, even if a letter repeats. On the diagonal, the square shows how often a word containing that letter also has a second copy. Q is rare enough that a perfect record here rests on a small sample. [Explore the partners of Q](https://petephd.github.io/Solving-Wordle/?period=all&letter=Q#pairs-title)

[![Square matrix of letter pairs. The large blue square at column Q and row U means all 28 Q puzzles also contained U. Reversing the letters gives a much smaller square.](figures/related-letters.png)<br>Inspect the letter pairs by sample](https://petephd.github.io/Solving-Wordle/study/#related-letters)

<details>
<summary>Compare with the original 2022 figure</summary>

![Original 2022 figure for related letters in the 2,315-word answer list.](figures/2022/related-letters.png)

</details>

## A noun and a verb can be the same answer

A word like PLANT can name an object or describe an action. The original annotations gave **1,729** words a noun label, **1,060** a verb label, **611** an adjective label and **110** an adverb label. Those categories can overlap, so adding the bars would count many words twice.

The labels also tell us where the comparison stops. The original vocabulary supplies noun and verb labels for **1,909** of the 1,994 published puzzles. Among those labeled days, **75.5%** could be nouns and **48.3%** could be verbs. The 85 days outside the old list have no original annotations. Their parts of speech are still open for study.

[![Horizontal bars show 1,441 published puzzles tagged as nouns, 922 as verbs, 497 as adjectives and 94 as adverbs. Categories overlap.](figures/parts-of-speech.png)<br>Compare the parts of speech by sample](https://petephd.github.io/Solving-Wordle/study/#parts-of-speech)

<details>
<summary>Compare with the original 2022 figure</summary>

![Original 2022 figure for parts of speech in the 2,315-word answer list.](figures/2022/parts-of-speech.png)

</details>

## Would I still open with ROATE?

The original study suggested ROATE from its letter frequencies. To test that idea, I played ROATE, its anagram ORATE, and RAISE against every original answer. Answers that produce the same five tile colors remain indistinguishable after that guess. For each possible answer I counted the size of its group, then averaged over all 2,315 answers with equal weight.

<!-- openers:start -->
| First guess | Average candidates left | Largest group left |
| --- | ---: | ---: |
| ROATE | 60.4 | 195 |
| ORATE | 63.9 | 195 |
| RAISE | 61.0 | 168 |
<!-- openers:end -->

Swapping the first two letters in ROATE leaves about **3.5 more candidates** on average. RAISE comes within one candidate of ROATE on average, has a smaller worst case and is itself an original answer. I’d pick **RAISE** if I cared about avoiding a difficult second turn. The experiment measures the first turn only and counts the answer itself in every group. [Try the guesses and compare their feedback](https://petephd.github.io/Solving-Wordle/?opener=RAISE&pattern=00000#opening)

## Can four guesses set up a win in six?

ROATE tests five common letters at once. Turn five can ask something more specific. Suppose the remaining answers are **ALLOT, ALOFT, ATOLL and FLOAT**. All four contain A, L, O and T. The position and repeated-letter charts suggest what to look at next. In ALLOT, the second L gives you a way to tell a word with one L from a word with two. Where those Ls turn green or yellow matters, too.

This group turns up after playing **LEDGE → PAWNS → ROCKY → THUMB**, a fixed opening from Ballpark Figures’ [*I Solved Wordle\**](https://www.youtube.com/watch?v=h-Rusd72W7U). I tested it in normal mode, where each guess can introduce letters regardless of the previous clues. I combined the original list with the archive and counted each distinct answer once.

<!-- endgame:start -->
Four feedback rows identified **2,128 of 2,400 answers** outright. The largest group still had **4** candidates. In every remaining group, guessing any candidate on turn five either won the game or identified the answer for turn six. That guarantee covers this word pool in normal mode.
<!-- endgame:end -->

Try ALLOT on turn five. If the first A and L and the final T are green, the second L is gray, and O is yellow, only **ALOFT** fits. You can enter it on turn six. [Try all four fifth guesses](https://petephd.github.io/Solving-Wordle/study/#turn-five)

## Data and methods

The reference list gives each of 2,315 distinct words one vote. The archive gives each published day one vote, including return appearances. The samples overlap substantially. Their percentages describe these words and dates, and differences between eras alone cannot establish why an editor chose a word. The larger pool of guesses that the game accepts has a different purpose. [Data files, definitions and pinned archive](Data/README.md) · [Analysis notebook](Wordle_Solution_Analysis.ipynb)

<details>
<summary>Reproduce the charts and guessing experiments</summary>

From the repository root, with Python 3.11 or newer, run

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python build_report.py
python -m unittest discover -s tests
python -m jupyter lab Wordle_Solution_Analysis.ipynb
```

The build regenerates the article, its chart images for each sample, the results tables and the letter explorer from the checked-in data. Open `docs/study/index.html` to read the interactive study offline or `docs/index.html` for the letter and first-guess explorer. The notebook includes the per-letter tables and interactive controls for all eight analyses.

</details>

### The 2022 edition

The original cover and all eight chart exports are preserved at their original resolution. They document what the project found when the answer list was still fixed. [Browse the original figures](figures/2022) · [Read the original article](https://medium.com/@PeterPhd/wordle-33b03657a133) · [Peter Nooteboom on LinkedIn](https://www.linkedin.com/in/peter-nooteboom/)
