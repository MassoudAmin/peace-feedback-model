# Clear figures

Code and data for the charts added to *The Coupled World* by S. Massoud Amin in the manuscript of December 23, 2026 (version 57), for eight earlier figures redrawn in the same way, and for the two lines set above twenty-three older charts.

## The rule

A reader should get the point of a chart in a few seconds, before reading the text around it. So every chart here carries two lines above the picture:

1. **The finding, in a sentence.** For example: "Deaths in neighboring countries add the most to a forecast built on conflict history."
2. **How to read it, in one line.** What a mark is, and which direction is better.

Three habits follow from the same aim.

- A common kind of chart comes first: a bar chart, a line chart, a table with shaded cells. A less common kind is used only where it shows the point better, and then the gray line says which kind it is.
- Numbers that a reader compares sit on one shared scale. The eye reads position and length on a common scale more accurately than it reads a column of digits.
- Each chart shows what the number is compared with: zero, a coin toss, the limit, or the other group.
- Marks differ in shape as well as in color, so the charts still read when printed in black and white.

The table stays in the book under its chart. The chart gives the point, and the table gives the numbers.

## The kinds of chart, and who first drew each

This is Table I.2 of the book, with the charts of this folder in the last column. A dash means that no single originator is known.

| Kind | What it shows | First drawn by | Used here for |
|---|---|---|---|
| Line chart | A line follows one quantity from left to right, most often through time. Where the line climbs, the quantity is growing. | William Playfair, 1786 | Table 19.6 |
| Bar chart | One bar for each item. A longer bar is a larger number. | William Playfair, 1786 | Tables 8.2, 18.1, 18.2, 18.5, 19.1, 19.2, 19.4, 19.5, 21.2; Figures 18.2, 26.2, Concl.1 |
| Bars on two sides of zero | A line in the middle marks zero. Bars on one side are gains, and bars on the other side are losses. | A form of the bar chart | Tables 12.1, 19.3 |
| Scatter plot | Each dot is one case, placed by two numbers: one read across and one read up. If the dots rise toward the right, the two numbers go together. | John Herschel, 1833 | Figures 12.4, 18.1 |
| Dot chart | One row for each item, with a dot where a bar would end. It is used when the scale does not start at zero, where the length of a bar would mislead. | William Cleveland, 1984 | Table 26.1; Figure 19.2 |
| Heat map | A table with a shade in each cell. A darker cell is a larger number, so the pattern shows before any number is read. | Toussaint Loua, 1873 | Table 20.4 |
| Count picture | One small square for each case. The eye counts squares in place of reading a percent. | Otto Neurath and colleagues, Vienna, 1925 to 1934 | Figure 23.1 |
| Small multiples | The same small chart drawn several times side by side, with one thing changed each time. | The term is Edward Tufte's, 1983 | Figure 25.2 |
| Timeline | Events set along a line of time in the order they happened. A bar on the line shows how long something lasted. | Joseph Priestley, 1765 | Figures 17.5, 25.1 |
| Logarithmic scale | Equal steps along the axis multiply the number by the same amount, most often by ten: 1, 10, 100, 1,000. A second and a year can then fit on one line. | — | Table 26.1; Figures 10.1, 18.1 |
| Range line or band | A thin line through a bar shows a range in place of one number: where the true value probably lies. When the range of a gain includes zero, the gain could be chance. | — | Tables 12.1, 19.3, 19.4; Figure 19.2 |
| Scorecard | Each item is placed under the strongest evidence found for it, and a bottom row counts the items in each column. | — | Figure 20.1 |

Sources for the credits:

- M. Friendly and H. Wainer, *A History of Data Visualization and Graphic Communication*, Harvard University Press, 2021: the line chart, the bar chart, and the timeline.
- M. Friendly and D. Denis, "The Early Origins and Development of the Scatterplot," *Journal of the History of the Behavioral Sciences* 41 (2): 103-130, 2005. https://doi.org/10.1002/jhbs.20078
- L. Wilkinson and M. Friendly, "The History of the Cluster Heat Map," *The American Statistician* 63 (2): 179-184, 2009. https://doi.org/10.1198/tas.2009.0033
- W. S. Cleveland, "Graphical Methods for Data Presentation: Full Scale Breaks, Dot Charts, and Multibased Logging," *The American Statistician* 38 (4): 270-280, 1984. https://doi.org/10.1080/00031305.1984.10483224
- O. Neurath, *International Picture Language: The First Rules of Isotype*, Kegan Paul, London, 1936: one symbol stands for a fixed count.
- G. Gigerenzer and U. Hoffrage, "How to Improve Bayesian Reasoning without Instruction: Frequency Formats," *Psychological Review* 102 (4): 684-704, 1995: people work out a chance correctly far more often when they are given counts of cases than when they are given probabilities.
- E. R. Tufte, *The Visual Display of Quantitative Information*, Graphics Press, 1983: small multiples.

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
| Figures 18.2 and 25.2 | `older_charts.py` | In the script: the four shares of Table 18.4, and equation (25.4) of the book |
| The two lines above Figures 2.3 to 2.6, 8.2 to 8.4, 9.2, 9.3, 11.2, 12.2, 12.3, 16.2, 16.4, 17.4, 19.3 to 19.5, 21.5, 21.7, 22.4, 22.5, and 23.2 | `older_charts.py` | `HEADS` in the script holds the lines. The pictures are in the book. |

`clear.py` holds the one function that writes the two lines above a chart. In `older_charts.py`, `band()` sets the same two lines above a picture that is already drawn: put a copy of the picture in a folder `book_pictures/`, with the file name `fig_<chapter>_<number>.png`, and run the script. The margin map, Figure 21.8, is drawn in `../margin_map`.

Figure 12.4 is drawn only when `cases.csv` is present, and its picture is not kept in `fig/`, because the underlying record has its own license (`../debt_interest_loop/CREDITS.md`).

## What was checked

- Every number on a chart is read from the table it sits above, or printed by the script and compared with the book: 62 countries and a rank correlation of -0.32 for Figure 18.1; 216 cases and average rises of 10.0 and 8.4 points for Figure 12.4; scores of 0.878 and 0.856 for Figure 19.2; counts of 3, 5, 1, and 2 for Figure 20.1.
- The twenty rows of the chart of times for Table 26.1 use only the times that table gives. A dot is a stated time. A bar spans the unit when the table gives only a unit, such as "hours". Where the table gives no time for the correction, the chart prints the table's own words.
- Figure 23.1 uses round numbers chosen for teaching: an event on 10 of 10,000 nights, and a signal that sounds on 9 of those and on 200 quiet nights.
- The bar lengths in Figure Concl.1 are for illustration.
- Figure 25.2 is computed from equation (25.4): with the report current, the results are 5, 7.5, 8.75 for K = 0.5, a swing between 0 and 20 for K = 2, and with the report one period old and K = 1 the cycle 10, 20, 20, 10, 0, 0. The script stops if any of these differs.
- Each line set above an older chart repeats a number or a statement that the figure or its caption already gives.

## Earlier drawings

Figures 17.5, 20.1, and 26.2 were first drawn in `../romeo_and_juliet_examples` and `../what_a_record_cannot_show`, Figure 19.2 in `../book_checks`, and Figure 12.4 in `../debt_interest_loop`. Those scripts and pictures are kept as they were. They show the same numbers without the two lines above the picture.

## Tested

December 23, 2026. This repository was cloned into an empty folder and a new environment was made with `pip install -r requirements.txt`: Python 3.13.18, numpy 2.5.5, matplotlib 3.11.2, pandas 3.1.2, scipy 1.18.1, and pillow 13.0.0, on Linux with two processor cores.

- `charts_of_tables.py`, `redrawn_figures.py`, and `older_charts.py` printed the same numbers as the recorded output.
- All 25 pictures were drawn again, and every point of each matched the file in `fig/`. Those files are the ones set in the manuscript. The lettering is in Liberation Serif when the machine has that typeface.
- Figure 12.4 was drawn separately with `cases.csv` in place: 216 cases, with average rises of 10.0 and 8.4 points.
- `band()` was run on the 23 older pictures of the manuscript, and each headed picture matched the one set in the book.

## Workshops and consulting

Energy Policy & Security Associates (EPS Associates) is available for workshops and in-house work that apply these methods to an organization's own systems and records. The author's proprietary tools for that work are not in this folder and are not covered by its license. They are available under license.

Contact: https://eps-associates.com

## License and citation

The code is free to use, change, and share, including in commercial work, under the MIT license in `LICENSE`. Keep the copyright notice. The license grants no rights in the proprietary tools, in the name EPS Associates, or in the text and figures of the book.

To cite: M. Amin, *The Coupled World* (manuscript, 2026).
