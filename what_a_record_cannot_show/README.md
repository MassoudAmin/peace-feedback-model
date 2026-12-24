# What a record cannot show

Code and recorded results for the tests in Chapters 19, 21, 22, and 26 and Appendix A of *The Coupled World* by S. Massoud Amin (manuscript, December 2026).

## The question

How much of the time we think we have left has already been consumed by our inability to see what is happening?

A record is read once a minute, once a month, or once a year. Things happen between the readings. A total can hide the place that will run out first. The scripts here measure how much is missed, on public data: a house, a power grid, reservoirs, a gas failure in Rhode Island, and two centuries of disputes between states.

## Start here

You need Python 3.11 or later. From this folder:

```
pip install -r requirements.txt
python run_all.py
```

That runs the six scripts that need no download, in about two minutes, and compares every number with the output recorded for the book.

To run the rest, fetch the public data first:

```
python get_data.py
python run_all.py all
```

`get_data.py` downloads about 80 MB from the original sources, at the versions used for the book, and checks each file. One file unpacks to 133 MB. The full run takes about 35 minutes on two processor cores. The data and the working files take about 300 MB together, and you can delete them afterward.

## Which script gives which result

Each script has its recorded output beside it, in `<name>_output.txt`.

| In the book | Script | Data |
|---|---|---|
| Wars between distant states: how many, and who fought | `distant/distant_wars.py` | war |
| The same section: which pairs of states will see force used next year | `distant/dyad_forecast.py`, then `distant/pair_rank.py` for one pair | war |
| Table 19.4, who joins a war | `distant/joiners.py` | war |
| Table 19.5, seven identifiers | `distant/hybrid.py`, `distant/identifier.py` | written by `dyad_forecast.py` |
| Equation (19.4), Richardson's line | `arms/richardson.py` | war |
| The chance of war within five years, 1880 to 2002 | `arms/five_years.py`, `arms/warning.py` | war |
| Table 19.6, the house, with the effect of a delay in the response, and equation (19.6) on its record | `household_sampling.py` | household |
| Table 19.6, the grid, and equations (19.5) and (19.6) on its record | `frequency_test.py` | frequency |
| What a yearly record cannot tell: the yearly forecast as a logistic model and as a continuous-time hazard (part A), and three monthly tests | `peace_continuous_time.py` | `../panels` |
| Lake Mead in July 2022 | `mead_clock.py`, `checks.py` | `mead.csv` |
| Table 21.2, nineteen reservoirs and regions | `reservoir_test.py` | reservoirs |
| Table 21.1, the worked example of Corollary 21.1, band (19.7), the example of Theorem A.11, Table 26.4 | `worked_numbers.py` | none |
| Aquidneck Island, equations (22.13) and (22.14) | `rhode/pipe_test.py` | `rhode/` |
| The 160-kilometer pipe and 300 random pipes, Proposition 22.1 | `pipe_reserve.py` | none |
| Attempts to break Propositions 19.2 and 21.2 and Theorems 19.1 and 21.1, and the case in which the bound of Theorem 21.1 is exact | `stress.py`, `checks.py` | none |
| Figures 19.3 to 19.5, 20.1, 21.8, 22.4, 22.5, and 26.3 | `figures.py` | outputs of the scripts above |

`rhode/digitize.py` is the record of how the Aquidneck Island curves were read. It needs four enlarged pictures of Figure 7 of the federal report, which are not included because the chart came from the pipeline company. The curves it produced are in `rhode/rhode_curves.csv`, and nothing else depends on it.

## What the results do not say

- The forecasts of conflict rank pairs of states by risk. They give no date, no cause, and no judgment about who is right. A high rank is wrong far more often than it is right. Do not use them alone for a decision about a country.
- Before 1914 the five-year forecast ranks pairs of states little better than chance (AUC 0.56 for 1880 to 1913). It does better after 1945.
- For the reservoirs, counting how often the level fell that far in the past did better than the formula in most series. Count first.
- The curves for Aquidneck Island were read from a printed chart, with an error of a few pounds per square inch.
- The scripts test the theorems on many cases. The proofs are in Appendix A of the book.

## Tested

December 22, 2026. This repository was cloned into an empty folder and a new environment was made with `pip install -r requirements.txt`: Python 3.13.18, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0, statsmodels 0.15.0, matplotlib 3.11.2, pyreadr 0.5.9. Then `python get_data.py` and `python run_all.py all` were run.

- All 19 scripts printed the same numbers as the output recorded for the book, 5,308 numbers in all, and `figures.py` drew the eight figures.
- The recorded output was made with pandas 3.0.5, numpy 2.5.3, and scikit-learn 1.9.1, so the results are the same under both sets of versions.
- With pandas 3.1, one line of `code/realtime_monthly_lib.py` stopped when a selection was empty. It was corrected the same day, and no result changed.
- The household file came from the second address in `get_data.py`. The first address, the UCI archive, could not be reached from the test machine and was not tested. The file matched its checksum.

`run_all.py` compares numbers to within one unit in the last printed digit. If a script reports a difference on your machine, the two outputs are in `run/` and beside the script.

## Workshops and consulting

Energy Policy & Security Associates (EPS Associates) is available for workshops and in-house work that apply these methods to an organization's own systems and records. The author's proprietary tools for that work are not in this folder and are not covered by its license. They are available under license.

Contact: https://eps-associates.com

## License and citation

The code is free to use, change, and share, including in commercial work, under the MIT license in `LICENSE`. Keep the copyright notice. The data keep the terms of their providers (`CREDITS.md`). The license grants no rights in the proprietary tools, in the name EPS Associates, or in the text and figures of the book.

To cite: M. Amin, *The Coupled World* (manuscript, 2026), Chapters 19, 21, 22, and 26.
