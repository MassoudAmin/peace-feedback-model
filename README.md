# The Coupled World: code and data

This repository goes with S. Massoud Amin, *The Coupled World: How Failures Travel, and What Keeps Systems Working* (manuscript, 2026). Find your chapter here. The two calculators run in a browser, with nothing to install.

| Chapters | What is here | Where | Start with |
|---|---|---|---|
| 12, Markets in the Loop | The loop between public debt and interest: calculator, U.S. record 1948 to 2025, test on eighteen countries | [`debt_interest_loop`](debt_interest_loop) | [the calculator](https://massoudamin.github.io/peace-feedback-model/debt_interest_loop/), or `python debt_interest_loop/us_loop.py` |
| 24, Scoring the Couplings | Calculator and scored matrices for deciding what to work on first | [`chapter24`](chapter24) | [the calculator](https://massoudamin.github.io/peace-feedback-model/chapter24/) |
| 17 to 20, the peace model | Forecast test, simulation, laboratory game, and derived panels | `code`, `panels`, `outputs` | `python code/table_11_2_from_panels.py`, then `python code/peace_simulation.py` and `python code/peace_game.py` |
| 19, 21, 22, 26 | What a record cannot show: what is missed between readings, wars between distant states, the chance of being too late, and a reserve spread along a pipe | [`what_a_record_cannot_show`](what_a_record_cannot_show) | `python what_a_record_cannot_show/run_all.py` |
| 8, 10, 12, 17 to 21, 23, 25, 26, Conclusion | Clear figures: a chart above each table of numbers, four new figures, eight earlier figures redrawn, and the lines set above twenty-three older charts, each with its finding stated above the picture; with a table of the kinds of chart and who first drew each | [`clear_figures`](clear_figures) | `python clear_figures/run_all.py` |
| 20, 21, 25, Appendix D | The margin map: every limit of a system as one point, five levels, and a page that draws it | [`margin_map`](margin_map) | [the map](https://massoudamin.github.io/peace-feedback-model/margin_map/), or `python margin_map/run_all.py` |
| 7, 8, 17, Appendix D | Romeo and Juliet, three worked examples: a letter with no acknowledgment, two people and a delay, a third person, and two houses | [`romeo_and_juliet_examples`](romeo_and_juliet_examples) | `python romeo_and_juliet_examples/run_all.py` |
| 7, 8, 13, 15, 19, 22, 23, 25 | The checks behind the theorems and worked numbers | [`book_checks`](book_checks) | `python book_checks/code/loop_gain_interval.py` |
| I, 5, 14, 18, 21, 26, Conclusion | Seven figures added on December 24, 2026: the routes through the book, the school battery, the monitor and the harm window, the scores by five-year block, the outage record, the map of the results, and the book on one page | [`figures_added_december_24`](figures_added_december_24) | `python figures_added_december_24/run_all.py` |

To run the scripts: Python 3, then `pip install -r requirements.txt`. Run them from the top folder of this repository. The state that goes with the manuscript of December 29, 2026 is the branch `book-2026-12-29`; [`REPLICATION.md`](REPLICATION.md) records it.

The rest of this file is the guide to the peace model.

# Peace as a Coupled Feedback System: replication package

Version 3.0, November 12, 2026; additions and one correction of December 18, 2026; one script, a license, and the folders `chapter24` and `debt_interest_loop` added December 21, 2026; the folder `what_a_record_cannot_show` added December 22, 2026, the folders `romeo_and_juliet_examples`, `margin_map`, and `clear_figures` added December 23, 2026, and the folder `figures_added_december_24` and one check added December 24, 2026 (last five sections). Companion to Chapter 11 and Appendix D of S. Massoud Amin, *The Coupled World* (manuscript, 2026), and to the paper "The Feedback Dynamics of Peace: Loops, Thresholds, and Conflict Onset" (manuscript, November 2026).

Additions of December 18, 2026 (two Version 3.0 files, `panels/borders.csv` and `code/two_more_equations.py`, were corrected the same day; see the last section): the tests rerun with the death record as it stood in each year (`README_additions.md`) and the scripts behind the numbers added to the book in December (`book_checks/README.md`). Both go with the manuscript of December 18, 2026, in which the peace model is Chapters 17 to 20 and Appendix C. The table and figure numbers in the rest of this file are those of the November manuscript; the section "Table and figure numbers" below gives the December numbers.

Everything in the peace-model package is public. The derived panels are shipped, so the yearly results can be checked without downloading any source data. The remaining results need the public source files listed in `data/README.md`.

## Layout

```
code/      Python scripts (run from the repository root)
panels/    derived country-year, pair-year, and survey panels
outputs/   recorded output of the runs reported in the book
figures/   figures of the paper and the book
data/      empty; put the downloaded source files here (see data/README.md)
book_checks/   added December 18, 2026: scripts, recorded outputs, and two derived records
               for the numbers added to the book (see book_checks/README.md)
chapter24/     added December 21, 2026: the calculator, data, and scripts for Chapter 24,
               Scoring the Couplings (see chapter24/README.md)
debt_interest_loop/   added December 21, 2026: the calculator, data, and scripts for the section
               of Chapter 12 on public debt and interest (see debt_interest_loop/README.md)
what_a_record_cannot_show/   added December 22, 2026: scripts and recorded output for the tests of
               Chapters 19, 21, 22, and 26 (see what_a_record_cannot_show/README.md)
romeo_and_juliet_examples/   added December 23, 2026: scripts, figures, and recorded output for the worked
               examples of Chapters 7, 8, and 17 and project D.16 (see romeo_and_juliet_examples/README.md)
margin_map/   added December 23, 2026: the margin map of Chapter 21 as a page, its equations, checks,
               and Figure 21.9 (see margin_map/README.md)
clear_figures/   added December 23, 2026: the charts set above fourteen tables, Figures 10.1, 23.1, 25.1,
               and Concl.1, eight earlier figures redrawn, and the kinds of chart (see clear_figures/README.md)
```

Three files describe the package: this file (the Version 3.0 scripts), `README_additions.md` (the eighteen real-time scripts added to `code/`, with six panels in `panels/` and their recorded outputs in `outputs/`), and `book_checks/README.md` (thirty-five scripts, with a table that leads from each number in the book to its script and output; `book_checks/TESTED.md` records the test of each).

## Start here: results that run from the shipped panels

```
pip install -r requirements.txt
python3 code/table_11_2_from_panels.py
python3 code/robustness_checks.py
python3 code/trust_pair_from_panels.py
python3 code/trust_forecast_check.py
python3 code/peace_game.py
python3 code/state_estimators.py
python3 code/estimator_ranking.py
python3 code/train_test_gap_check.py  # under a minute
python3 code/monthly_panel.py      # needs the source files listed in data/README.md
python3 code/monthly_observer.py   # about twenty minutes
python3 code/precursor_ranking.py  # about one minute
python3 code/precursor_pathways.py # about six minutes
python3 code/within_country.py     # about three minutes
python3 code/peace_simulation.py   # about fifteen seconds, no data needed
python3 code/reserve_trust_test.py  # about three minutes
python3 code/fig4.py
```

| Script | Reads | Reproduces in the book |
|---|---|---|
| `table_11_2_from_panels.py` | `panels/panel2.csv` | Table 11.2; Table D.2; the held-out checks of Chapter 11 and Appendix D (base rate, Brier score, calibration by thirds, top-tenth capture, bootstrap by country, permutation test, escalation baseline) | 
| `robustness_checks.py` | `panels/panel2.csv` | four checks on Table 11.2: the five models on one common test sample, an unpenalized refit in statsmodels, the test AUC with each held-out onset removed in turn, and the fitting period ended in 2018, 2019, 2020, or 2021 (Appendix D) |
| `trust_pair_from_panels.py` | `panels/panel2.csv`, `wvs7_country_measures_weighted.csv`, `pair_year_panel.csv` | Tables D.11 and D.12 (formerly 11.3 and 11.4); the trust rank correlation of Figure 11.3; the pair escalation ladder, pair escalation AUC, and reciprocity coefficients |
| `trust_forecast_check.py` | `panels/panel2.csv`, `wvs7_country_measures_weighted.csv` | the held-out check of Chapter 11 on whether trust and its product with rule of law improve the yearly onset forecast |
| `peace_game.py` | none | the laboratory game of Chapter 11 and Appendix D (Table D.6), run with simulated teams; illustrative coefficients, no data files |
| `peace_simulation.py` | none | simulates the reduced model on each side of the four stability conditions, sweeps trust against two analytic thresholds, and tests the conditions and a reserve balance over 3,000 parameter sets; coefficients are illustrative (Figure 11.5; paper Figure 7; Appendix D). Writes `outputs/peace_simulation_series.npz`, from which the figure is drawn |
| `behavior_reproduction.py` | panel2 | simulates 500 panels from the fitted violence equation in four forms (the state-space model of `state_estimators.py`, fitted on 1991-2020, a form with separate dynamics for quiet and active years, a hidden-regime form, and a form joining the two) and compares twelve statistics with the record, in the fit period and in the held-out years 2021-2024 (paper Section 6.12; Supporting Information Table S8) |
| `identifiability_test.py` | none | simulates the reduced model with known coefficients and estimates them from four sets of measurements (record alone; with enforcement effort; with a fear series; with both arms series) at three levels of transparency; synthetic data, illustrative coefficients (paper Section 8.4; Supporting Information S5) |
| `two_more_equations.py` | panel2, panel4, borders | fits the arms equation (military spending against land neighbors' spending) and the reserve equation (reserves against military spending and violence) on 1991-2020 with country constants and resampled intervals, and checks both on held-out changes 2021-2024 (paper Section 6.6; Supporting Information S5) |
| `coupled_system.py` | panel2, panel4 (monthly_panel for the last block) | joins the violence, arms, and reserve equations as one linear system with country constants, fitted on 1991-2020; reports the nine coefficients with resampled intervals, the eigenvalues and their bounds, the loop gain, a permutation test of the cross terms, held-out error against the uncoupled form one year ahead and as a free run from 2020, and the persistence of monthly deaths by lag (paper Sections 6.1 and 6.12; Supporting Information S5) |
| `reserve_trust_test.py` | `panels/monthly_panel.csv`, `panels/panel4.csv`, `panels/wvs7_country_measures_weighted.csv`, `panels/wvs7_regions.csv`, `panels/fiscal_space.csv` | tests on the record the pattern the simulation predicts (more onsets where containment capacity is low and reserves are thin), by trust and reserves, by rule of law and reserves, and by region, for each kind of violence, with foreign-exchange reserves and with four measures of fiscal room; the pattern is not found (Chapter 11; Appendix D; paper Section 6.12) |
| `state_estimators.py` | `panels/panel2.csv` | sixteen state estimators for the violence state (Kalman, extended, unscented and Tobit Kalman filters, particle filter, hidden Markov model, Markov chain, hurdle model, gradient boosting, random forest, feed-forward, radial-basis-function, wavelet + RBF, recurrent high-order, echo state and gated recurrent networks), their ensemble, three logistic baselines, and a known-truth test, for one test window (the gated recurrent network needs PyTorch and is skipped without it) |
| `estimator_ranking.py` | `panels/panel2.csv` | runs `state_estimators.py` on four rolling test windows and ranks the estimators (Table D.8, Figure D.2) |
| `monthly_panel.py` | UCDP GED 26.1 and Candidate Events (January-September 2026), ACLED weekly aggregates, World Bank Real Time Food Prices, `panels/panel2.csv` | builds the country-month panel `panels/monthly_panel.csv`, January 1989 to September 2026 (the panel is not shipped: it contains counts derived from ACLED, whose terms govern redistribution) |
| `monthly_observer.py` | `panels/monthly_panel.csv` | a monthly Tobit Kalman filter with one, three and six sensors, three logistic regressions and gradient boosting, on four rolling test windows and horizons of 3, 6 and 12 months (Table D.9; Chapter 15, open problem 11) |
| `precursor_ranking.py` | `panels/monthly_panel.csv`, `panels/panel2.csv`, `panels/tone_all.csv` | ranks ten groups of precursors by their out-of-sample gain over conflict history, with bootstrap intervals, and tests whether the fitted relation changes over time (Table D.13; Appendix D) |
| `precursor_pathways.py` | `panels/monthly_panel.csv`, `panels/panel2.csv`, `panels/borders.csv`, `panels/country_size.csv`, `data/iom_dtm_admin0.csv` | tests five ways to raise the forecast: deaths in countries across a land border, IOM displacement counts, country size, gradient boosting, and input selection inside the fitting years; adds the neighbour input to the regression of Table D.9 at 3, 6 and 12 months (Tables D.13 and D.9; Appendix D) |
| `within_country.py` | `panels/monthly_panel.csv`, `panels/borders.csv`, the two UCDP GED event files | runs the forecast for each UCDP kind of violence (state-based, non-state, one-sided) by country, and for provinces (first-level administrative areas) with the three kinds summed (Table D.10) |
| `fig4.py` | `panels/testwars_rank.csv`, `rank2026.csv` | the test-war ranks and the 2026 ranking |
| `fig2.py`, `fig_loops.py`, `peace_eq2.py` | nothing | the control-loop, causal-loop, and equation-sheet figures (the equation sheet carries the paper's numbering; the book numbers the same conditions (11.1) to (11.5)) |

Their recorded output is in `outputs/`.

## Results that need the source files

| Script | Source files (see `data/README.md`) | Writes | Reported in the book |
|---|---|---|---|
| `fit1.py` | UCDP country-year, FAO index, SIPRI | `panels/panel.csv` | onset and escalation models with food and military terms |
| `fit3.py` | `panels/panel.csv`, V-Dem, UCDP/PRIO | `panels/panel2.csv` | Table 11.2 (the original fit) |
| `fit2.py` | UCDP GED, FAO index | prints | Table 11.1, country-month columns; the count of eleven silent onsets in nineteen |
| `pair.py` | UCDP GED, UCDP Dyadic | `panels/pair_year_panel.csv` | Table 11.1, pair-month columns; pair escalation; reciprocity; the interstate subset |
| `trust.py` | WVS wave 7, UCDP GED, `panels/panel2.csv` | `panels/wvs7_country_measures_weighted.csv`, `wvs7_regions.csv` | Tables D.11 and D.12; Figures D.3 and 11.3; the regional test |
| `loops4.py` | World Bank indicators, UCDP GED, `adjacency.csv`, `panels/panel2.csv` | `panels/panel_loops.csv` | youth share, contagion, population growth, drought |
| `food.py`, `food2.py`, `food3.py` | WFP prices, World Bank inflation, UCDP GED | `panels/staple_chg.csv`, `panel3.csv` | food-price tests |
| `res.py` | World Bank reserves, `panels/panel3.csv` | `panels/panel4.csv` | reserves and the buffer interaction |
| `tone.py`, `tone2.py` | ICEWS, UCDP GED, `panels/panel4.csv` | `panels/tone_all.csv`, `panel5.csv` | press-hostility tests |
| `predict.py` | `panels/panel2.csv`, UCDP, V-Dem | `panels/testwars_rank.csv`, `rank2026.csv` | test-war ranks and the 2026 ranking |
| `silence_sensitivity.py` | UCDP GED | prints | Table D.1 |
| `ucdp_family_tests.py` | UCDP Peace Agreement, External Support, MIC, DECO, Battle-Related Deaths, Dyadic; `panels/panel2.csv` | `outputs/out_*.csv` | Table D.4 |
| `ucdp_family_tests2.py` | UCDP Conflict Termination, Onset, Conflict Issues, Battle-Related Deaths, Dyadic; `panels/panel2.csv` | `outputs/out_*.csv` | Table D.4; the check of the panel's onset coding |
| `acled_second_record.py` | UCDP GED, ACLED weekly aggregates | prints; one csv | Table D.5 |

Run order for a full rebuild of the panels: `fit1`, `fit3`, `food`, `food2`, `food3`, `res`, `tone`, `tone2`, `fit2`, `predict`, `pair`, `trust`, `loops4`. The last four scripts in the table take optional arguments and default to the files in `data/`: `silence_sensitivity.py [GED csv]`, `ucdp_family_tests.py [data directory] [repository root]`, `ucdp_family_tests2.py [data directory] [repository root]`, `acled_second_record.py [GED csv] [ACLED folder]`.

No fitted model objects are stored. Each script refits when it is run.

## What has been checked, and what has not

On November 10, 2026, in a fresh environment, every script was compiled, and the scripts that run from the shipped panels were run. They reproduce Table 11.2 exactly, Table D.2 to within 0.01, and the counts of Tables D.11 and D.12. The scripts that need source files were run on those files when the results were first produced (September and October 2026), and their recorded output is in `outputs/`. For this release the input file names in those scripts were made uniform and matched to `data/README.md`; they have not been rerun against the source files since that change. A rebuild of the panels from the source files by a second party is the independent test that remains.

## Added December 18, 2026

The added files are already in place. The copy steps at the top of `README_additions.md` and under "How to add this to the repository" in `book_checks/README.md` describe how they were put here and need no action.

To try them from the repository root, with no download:

```
pip install -r requirements.txt
python3 code/realtime_inputs_check.py        # under a minute
python3 code/silence_realtime.py
python3 code/realtime_table_19_1.py          # about six minutes
pip install networkx                          # used by three scripts in book_checks; not in requirements.txt
python3 book_checks/code/delay_limit.py
```

Each prints its results; the recorded output of `code/<name>.py` is `outputs/<name>_output.txt`, and that of `book_checks/code/<name>.py` is `book_checks/outputs/<name>_output.txt`. Arguments, run times, and the downloads that some scripts need are listed in the two README files. PyTorch is optional: the gated recurrent network is skipped without it.

On December 18, 2026, on a fresh copy of this repository, every script in `code/` and `book_checks/code/` compiled, and `code/realtime_inputs_check.py`, `code/silence_realtime.py` and `book_checks/code/delay_limit.py` reproduced their recorded outputs line for line.

Notes:

- The SHA-256 values of the UCDP files used by `book_checks` are in `book_checks/README.md`; those of the 2026 Candidate Events file, the ACLED aggregates, the IOM file and the fiscal space workbook are in `data/README.md`. The remaining downloads have no recorded value.
- `README_additions.md`, under "What the shipped scripts need changed", lists four known points in the Version 3.0 files. One is corrected: the border merge in `two_more_equations.py`, with the border list (last section). The other three (`ucdp_family_tests2.py` block F, the binning in `fit2.py`, and the DECO workbook note for `data/README.md`) are left as released; the added script `onset_coding_check.py` gives the corrected count for the first.

## Table and figure numbers

The tables elsewhere in this file use the numbers of the November manuscript (Chapter 11, Appendix D). In the manuscript of December 18, 2026 the same material is in Chapters 17 to 20 and Appendix C. The correspondence, matched by caption:

| November manuscript | December manuscript |
|---|---|
| Chapter 11 | Chapters 17 to 20 |
| Appendix D | Appendix C |
| Table 11.1 | Table 18.1 |
| Table 11.2 | Table 18.2 |
| Table D.1 | Table C.1 |
| Table D.2 | Table C.2 |
| Table D.4 | Table C.3 |
| Table D.5 | Table 18.5 |
| Table D.6 | Table 20.4 |
| Table D.8 | Table C.5 |
| Table D.9 | Table 19.2 |
| Table D.10 | Table C.6 |
| Tables D.11 and D.12 | Tables 18.3 and 18.4 |
| Table D.13 | Table 19.3 |
| Figure 11.3 | Figure 18.1 |
| Figure 11.5 | Figure 17.4 |
| Figure D.2 | Figure 19.2 |

Equation numbers (11.1) to (11.5), Figure D.3, and "Chapter 15, open problem 11" are also November numbers.

## Definitions

Yearly: each row is a country-year. Predictors use that year or earlier, and the outcome is the following year. Models are fitted on rows 1991–2020 and tested on rows 2021–2024, whose outcomes are the onsets of 2022–2025. A war onset is a country-year with at least 1,000 state-based battle deaths after two years below that level; a conflict onset uses 25 deaths.

Monthly (`fit2.py`): the first month with at least 25 state-based battle deaths after twenty-four months each below 25, followed by at least 1,000 deaths within twelve months. Only UCDP GED state-based events (`type_of_violence == 1`) are counted, and a month with no event is entered as zero. `silence_sensitivity.py` recomputes the count of onsets preceded by six months with no recorded deaths under other definitions.

## Forecast on record

`panels/rank2026.csv` is the model's ranking for 2026, made from 2025 data on September 24, 2026, before any 2026 figures were available. Score it against UCDP's 2026 release.

## Added in version 2.7

`panels/borders.csv` lists 312 pairs of countries that share a land border (320 until the correction of December 18, 2026, described in the last section), and `panels/country_size.csv` gives one population and one area per country. Both come from the country list of the `countryinfo` Python package, version 1.0.1, with Kosovo added by hand. `data/iom_dtm_admin0.csv` is not shipped. To build it, download the IOM Displacement Tracking Matrix file (admin 0 to 2, from the DTM API), keep the rows with `adminLevel` 0, and sum `numPresentIdpInd` by `admin0Name`, `yearReportingDate`, `monthReportingDate` and `reportingDate` into a column `idp`. Without the file `precursor_pathways.py` skips the displacement test.

## Added in version 2.9

`panels/fiscal_space.csv` holds four indicators (government debt and fiscal balance as shares of GDP, government debt as a share of average tax revenues, and the sovereign rating) for the panel countries, 1990 to 2024, taken from the World Bank Cross-Country Database of Fiscal Space, Fall 2026 version (https://www.worldbank.org/en/research/brief/fiscal-space). Cite: Kose, M. A., S. Kurlat, F. Ohnsorge, and N. Sugawara. 2022. "A Cross-Country Database of Fiscal Space." Journal of International Money and Finance 128: 102682.

## Corrected on December 18, 2026

**The border list.** Eight pairs were removed from `panels/borders.csv` because they are not land borders between the two countries' main territories today: Afghanistan and India (a claim), Albania and Serbia (they meet only along Kosovo, which the list carries separately), Bhutan and Myanmar, Chad and South Sudan, Cyprus and the United Kingdom (the base areas), France and Suriname (French Guiana), India and Sri Lanka, Iran and Kuwait. The list now has 312 pairs. For the countries of the panel it agrees pair for pair with the `borders` field of the open countries dataset of M. Le Doze (https://github.com/mledoze/countries, read December 18, 2026). The list is one present-day list for all years; it does not follow the border changes of 1989 to 2011.

**The arms equation.** `two_more_equations.py` read the first column of the list as the country and the second as its neighbors, so each country was given only the neighbors that follow it in the alphabet. It now reads the list in both directions, as `precursor_pathways.py` and `within_country.py` always did. It also prints the arms equation without Kuwait, whose 1991 row (military spending of 117 percent of GDP) decides the fit on all country-years. The reserve equation is unchanged to the last printed digit. Without Kuwait: 3,554 country-years, 141 countries, restraint 0.270 (-0.004 to 0.520), reaction to neighbors +0.034 (-0.048 to +0.121). Before the correction the same line read 0.263 (-0.046 to 0.524) and +0.002 (-0.057 to +0.079) on 2,642 country-years; `arms_equation_check.py`, step 7, reproduces that reading.

**Outputs rerun on the corrected list:** `two_more_equations_output.txt`, `arms_equation_check_output.txt`, `realtime_two_more_equations_<version>.txt`, `precursor_pathways_realtime_<rule>_output.txt`, `within_country_realtime_<rule>_output.txt`, and in `book_checks/outputs/` `lead_time_and_neighbors_output.txt`, `lead_time_and_neighbors.json` and `neighbors_check_output.txt`. Only the lines that use neighbors change.

**Not rerun.** `precursor_pathways_output.txt` and `within_country_output.txt` need `panels/monthly_panel.csv` with its ACLED columns, which is not shipped. Their lines that use neighbors' deaths are those of the 320-pair list; the same lines on the corrected list, for the UCDP inputs, are in `precursor_pathways_realtime_recorded_output.txt` and `within_country_realtime_recorded_output.txt`. `loops4.py` reads `data/adjacency.csv`, a border list that was never shipped, so its contagion row could not be checked against the corrected list.

## Added December 21, 2026

`code/train_test_gap_check.py` reads `panels/panel2.csv` and gives the figures behind the account, in Chapter 18, of why the test AUC is above the training AUC in every row of Table 18.2: the AUC of each fitted model on its own training rows by five-year block, the training years 2006-2020 beside the test years, the difference between them with an interval from 2,000 resamples of countries, and the onsets that had a conflict year since 1946. Its recorded output is `outputs/train_test_gap_check_output.txt`.

In the manuscript of December 21, 2026, the peace model is still in Chapters 17 to 20 and Appendix C. A chapter was added before the last two, so the open problems are now in Chapter 26.

The folder `chapter24` belongs to that added chapter, Scoring the Couplings. It has a calculator that runs in a web browser (`chapter24/index.html`, online at https://massoudamin.github.io/peace-feedback-model/chapter24/), the scored matrices, the script that reproduces the chapter's numbers, and the check of the 2005 scores against the record (`chapter24/BENCHMARK.md`). It has its own `README.md`, `LICENSE`, and `CREDITS.md`.

The folder `debt_interest_loop` belongs to Chapter 12. It has a calculator that runs in a web browser (`debt_interest_loop/index.html`, online at https://massoudamin.github.io/peace-feedback-model/debt_interest_loop/), the U.S. record, and two scripts that print the numbers of the section "The loop between public debt and interest." The eighteen-country test needs one free download with its own license (`debt_interest_loop/CREDITS.md`).

## Added December 22, 2026

The folder `what_a_record_cannot_show` belongs to Chapters 19, 21, 22, and 26 of the manuscript of December 22, 2026. It asks what a record misses between two readings and inside a year, which ties carry a war to distant states, what chance a system has of being too late, and how a reserve spread along a pipe can run out at its end while most of it is still there. `python what_a_record_cannot_show/run_all.py` runs the scripts that need no download and compares each number with the recorded output; `get_data.py` in the same folder fetches the public data for the rest. It has its own `README.md`, `LICENSE`, `CREDITS.md`, and `requirements.txt`.

One of its scripts, `peace_continuous_time.py`, reads the panels of this repository and compares the yearly and monthly forecasts of Chapters 18 and 19 with continuous-time forms of the same models.

## Added December 23, 2026

The folder `romeo_and_juliet_examples` belongs to the worked examples of Chapters 7, 8, and 17 and to project D.16 in Appendix D of the manuscript of December 23, 2026. It uses one story, Shakespeare's *Romeo and Juliet*, for a message with no acknowledgment, two people who see each other late, a third person who makes the three impossible to forecast far ahead, and two houses under a rule. `python romeo_and_juliet_examples/run_all.py` prints every number of the examples, compares each with the recorded output, and draws Figures 7.4, 8.3, 8.4, and 17.5. It needs no data. It has its own `README.md`, `LICENSE`, and `requirements.txt`.

The Chapter 17 example reads its coefficients from `code/peace_simulation.py`.

The folder `margin_map` belongs to the section "A map of the margins" in Chapter 21, to Chapters 20 and 25, and to project D.17. Every limit of a system is drawn as one point: across is how far the limit is, and up is how far the system will move toward it before a remedy takes effect. Five levels give the chance of being too late, and each has a response. `margin_map/index.html` draws the map for any list of limits in a web browser (online at https://massoudamin.github.io/peace-feedback-model/margin_map/). `python margin_map/run_all.py` runs the checks against the book and against simulation and draws Figure 21.9 from the Lake Mead record. It has its own `README.md`, `LICENSE`, and `requirements.txt`.

The folder `clear_figures` belongs to the manuscript of December 23, 2026 (version 57). Every chart in it carries two lines above the picture: the finding in a sentence, and how to read the chart. It draws a chart above each of fourteen tables of numbers from the numbers of the table, four new figures (10.1, 23.1, 25.1, and Concl.1), and eight earlier figures again (12.4, 17.5, 18.1, 18.2, 19.2, 20.1, 25.2, and 26.3). The charts above the tables are of common kinds, bar charts and line charts first, and the folder’s `README.md` lists each kind, what it shows, and who first drew it. `older_charts.py` holds the two lines set above twenty-three older charts of the book. In that version the figures of Chapters 23 and 25 moved up by one number, because a figure was added in front of them. `python clear_figures/run_all.py` draws them all and compares the printed numbers with the recorded output. It has its own `README.md`, `LICENSE`, and `requirements.txt`.

## Added December 24, 2026

The manuscript of December 24, 2026 has 532 pages. The peace model is still in Chapters 17 to 20 and Appendix C, and the open problems are still in Chapter 26.

`book_checks/code/drift_between_retrainings.py` checks Proposition 13.1, which is new in that manuscript. The proposition extends Theorem 13.1 to a relation that drifts and a model that is fitted again at intervals. The script runs about 45,000 loops with random gains, drifts, and intervals against the largest error the assumptions allow, and prints the numbers of the chapter's example. No run passed either bound. Its recorded output is `book_checks/outputs/drift_between_retrainings_output.txt`.

The folder `figures_added_december_24` draws seven figures that are new in that manuscript: Figure I.5 (the routes through the book), Figure 5.3 (one battery on two time scales), Figure 14.2 (the monitor and the harm window), Figure 18.3 (the scores by five-year block, read from `outputs/train_test_gap_check_output.txt`), Figure 21.6 (the outage record), Figure 26.1 (the map of the theorems), and Figure Concl.2 (the book on one page). `python figures_added_december_24/run_all.py` draws all seven. Three other new figures, 3.3, 4.3, and 5.1, are drawn from the data of other organizations and are not in this repository; their captions in the book give the sources.

Figure numbers that changed. The margin map is Figure 21.9 and the chance of being too late is Figure 21.8. The share of the time that had passed before anyone saw the trouble was Figure 26.2 and is now Figure 26.3, because the map of the theorems is Figure 26.1. The picture files keep their names, `fig_21_8.png` and `fig_26_2.png`. The table that `book_checks/README.md` calls Table 25.3 is Table 26.3.

Appendix A now gives the proofs in the order of the chapters, and the lemmas and results stated only there are numbered A.1 to A.11 in that order. Theorem A.11, which `what_a_record_cannot_show` uses, keeps its number.

Part (b) of Proposition 13.1 now states its assumption on the first fitting: its data contain the state at which the loop starts. The script has started every run of part (b) that way, so its output is unchanged. The Introduction of the book now states its question in one sentence, and the Conclusion says how much of the question the book answered.

## License

The code in this repository is released under the MIT License (`LICENSE`). The folders `chapter24`, `debt_interest_loop`, `what_a_record_cannot_show`, `romeo_and_juliet_examples`, `margin_map`, and `clear_figures` carry their own notes on data and on what the license does not grant. The source datasets belong to their providers and are used under their terms, and the MIT License does not cover the data in `panels/` (`data/README.md` lists the sources and the terms). The derived panels are shared so that the reported results can be checked.

## Added December 28, 2026

The manuscript of December 28, 2026 has 533 pages. Four things are new in it, and their checks are in `book_checks` (see the last section of `book_checks/README.md`).

- The Introduction defines its two words. Systems are coupled when the operation of one can influence that of another. They are interdependent when these dependencies are reciprocal, directly or through a network of systems.
- Proposition 7.3 extends the results of Chapter 7 to a network divided at its cut nodes, so that two blocks can share a node with no bridge between them. `p5_cutvertex.py`, `case118_blocks.py`, and `p7_certificate.py` reproduce its tests.
- Chapter 8 has an epidemic example for Theorem 8.3: `epidemic_ring_example.py`.
- Theorem 13.3 extends Theorem 13.1 to several loops whose learned models affect one another: `p6_network_gain.py`.

Figure 26.1, the map of the results, now lists Proposition 7.3 and Theorem 13.3, and `figures_added_december_24/fig_26_1.py` draws it that way. The journal papers on these results have their own repository, `coupled-safety-theorems`.

Theorem 13.1 is now called "a loop that stays close to its data" in the manuscript, because the theorem bounds the distance from the ideal path and the state can lie outside the data. Figure 26.1 and `figures_added_december_24/fig_26_1.py` carry the new name. Chapter 7 now states the certificate on the finer division as three marking steps, with its proof in Appendix A; `book_checks/code/p7_certificate.py` runs those steps.

## Added December 29, 2026

The final copy of the manuscript is dated December 29, 2026. It has the draft cover and a note on the cover in front, and 533 numbered pages. Chapters 7, 8, and 13 and Appendix A now credit earlier work by name: Sadraddini and Belta (2016, 2019), Meyer, Girard, and Witrant (2016), and Saoud and Arcak (2024) for the two halves of Theorem 8.3; Guo and his colleagues (2021a) for the direct-current case of Proposition 7.3; Saoud, Girard, and Fribourg (2021) for contracts; Birkhoff and Diaz (1956) and Desoer and Wu (1974) for Lemma A.7; and Dashkovskiy, Rüffer, and Wirth (2007) for the condition of Theorem 13.3. Figure 26.1 lists three of these, and `figures_added_december_24/fig_26_1.py` draws it that way. No script or result changed.

Later the same day the manuscript was revised once more, with the same page count. Theorem 26.1 now states the assumption on admissible actions that its proof uses, and Theorem 8.3 states it in full. Chapter 26 says how the twenty cases of Table 26.1 were chosen, and Appendix B describes a test of the three conditions across sectors that includes near misses and systems that came through; nobody has run that test. The third column of Table 26.2 is now headed "Less developed, as I read the field." No script or result changed.

**A fixed state for this manuscript.** The branch `book-2026-12-29` keeps the state of this repository that goes with the December 29 manuscript. [`REPLICATION.md`](REPLICATION.md) gives the commit, the software versions, and the scripts that were run again on that date with their results; `CHECKSUMS.sha256` has a checksum for every script, panel, and output; `requirements-2026-12-29.txt` has the versions used. Nobody outside this project has yet rerun the package.
