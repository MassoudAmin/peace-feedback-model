# Clear figures

Code and data for the charts added to *The Coupled World* by S. Massoud Amin in the manuscript of December 23, 2026 (version 55), and for six earlier figures redrawn in the same way.

## The rule

A reader should get the point of a chart in a few seconds, before reading the text around it. So every chart here carries two lines above the picture:

1. **The finding, in a sentence.** For example: "Deaths next door add the most to what conflict history already tells."
2. **How to read it, in one line.** What a mark is, and which direction is better.

Three habits follow from the same aim.

- Numbers that a reader compares sit on one shared scale, as dots or bars. The eye reads position on a common scale more accurately than it reads a column of digits.
- Each chart shows what the number is compared with: zero, a coin toss, the limit, or the other group.
- Marks differ in shape as well as in color, so the charts still read when printed in black and white.

The table stays in the book under its chart. The chart gives the point, and the table gives the numbers.

## What the kinds of chart are called

| Kind | What it shows | Used for |
|---|---|---|
| Dot plot | One number for each row, as a dot on a shared scale | Tables 18.1, 18.2, 19.1, 19.5, 20.4, 21.2; Figure 19.2 |
| Dot plot with an interval (forest plot) | A number and the range that chance alone could give | Tables 12.1, 19.3, 19.4 |
| Range bar with a marker | A span of scores and one score set apart | Table 19.2 |
| Bar chart | Sizes side by side | Tables 8.2, 18.5; Figure 26.2 |
| Line chart | How a quantity changes along an ordered scale | Table 19.6 |
| Scatter plot | Two measures for each case, one dot each | Figures 12.4, 18.1 |
| Timeline | What happened, in order | Figures 17.5, 25.1 |
| Clock chart | How fast two things moved, on one logarithmic scale of time | Table 26.1; Figure 10.1 |
| Icon array | A count shown as that many squares | Figure 23.1 |
| Scorecard | Each item placed under the strongest evidence for it | Figure 20.1 |

## Start here

You need Python 3.11 or later. From this folder:

```
pip install -r requirements.txt
python run_all.py
```

That draws every chart into `fig/` and compares what the scripts print with the recorded output. It takes about half a minute.

## Which file draws what

| In the book | Script | Data |
|---|---|---|
| The chart above Tables 8.2, 12.1, 18.1, 18.2, 18.5, 19.1 to 19.6, 20.4, 21.2, and 26.1 | `charts_of_tables.py` | `tables.json`: the numbers of those tables as printed |
| Figures 10.1, 23.1, 25.1, and Concl.1 | `charts_of_tables.py` | In the script, from the text of the chapters |
| Figure 18.1 | `redrawn_figures.py` | `../panels/wvs7_country_measures_weighted.csv`, `../panels/panel.csv` |
| Figure 19.2 | `redrawn_figures.py` | `../outputs/estimator_ranking_realtime_dyadic_output.txt` |
| Figures 17.5, 20.1, and 26.2 | `redrawn_figures.py` | In the script, as in the folders that first drew them |
| Figure 12.4 | `redrawn_figures.py` | `../debt_interest_loop/out/cases.csv`, which `eighteen_countries.py` in that folder writes after its one download |

`clear.py` holds the one function that writes the two lines above a chart. The margin map, Figure 21.8, is drawn in `../margin_map`.

Figure 12.4 is drawn only when `cases.csv` is present, and its picture is not kept in `fig/`, because the underlying record has its own license (`../debt_interest_loop/CREDITS.md`).

## What was checked

- Every number on a chart is read from the table it sits above, or printed by the script and compared with the book: 62 countries and a rank correlation of -0.32 for Figure 18.1; 216 cases and average rises of 10.0 and 8.4 points for Figure 12.4; scores of 0.878 and 0.856 for Figure 19.2; counts of 3, 5, 1, and 2 for Figure 20.1.
- The twenty rows of the clock chart for Table 26.1 use only the times that table gives. A dot is a stated time. A bar spans the unit when the table gives only a unit, such as "hours". Where the table gives no time for the correction, the chart prints the table's own words.
- Figure 23.1 uses round numbers chosen for teaching: an event on 10 of 10,000 nights, and a signal that sounds on 9 of those and on 200 quiet nights.
- The bar lengths in Figure Concl.1 are for illustration.

## Earlier drawings

Figures 17.5, 20.1, and 26.2 were first drawn in `../romeo_and_juliet_examples` and `../what_a_record_cannot_show`, Figure 19.2 in `../book_checks`, and Figure 12.4 in `../debt_interest_loop`. Those scripts and pictures are kept as they were. They show the same numbers without the two lines above the picture.

## Tested

December 23, 2026. This repository was cloned into an empty folder and a new environment was made with `pip install -r requirements.txt`: Python 3.13.18, numpy 2.5.5, matplotlib 3.11.2, pandas 3.1.2, and scipy 1.18.1, on Linux with two processor cores.

- `charts_of_tables.py` and `redrawn_figures.py` printed the same numbers as the recorded output.
- All 23 pictures were drawn again, and every point of each matched the file in `fig/`. Those files are the ones set in the manuscript. The lettering is in Liberation Serif when the machine has that typeface.
- Figure 12.4 was drawn separately with `cases.csv` in place: 216 cases, with average rises of 10.0 and 8.4 points.

## Workshops and consulting

Energy Policy & Security Associates (EPS Associates) is available for workshops and in-house work that apply these methods to an organization's own systems and records. The author's proprietary tools for that work are not in this folder and are not covered by its license. They are available under license.

Contact: https://eps-associates.com

## License and citation

The code is free to use, change, and share, including in commercial work, under the MIT license in `LICENSE`. Keep the copyright notice. The license grants no rights in the proprietary tools, in the name EPS Associates, or in the text and figures of the book.

To cite: M. Amin, *The Coupled World* (manuscript, 2026).
