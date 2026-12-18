# Additions: the tests rerun with the death record as it stood

Offered for the replication package of *The Coupled World* (Chapters 17 to 20, Appendix C). Copy `code/*.py` into `code/`, `panels/*.csv` into `panels/`, and `outputs/*.txt` into `outputs/`. Every script runs from the package root as `python3 code/<name>.py`. Two shipped files were corrected on December 18, 2026, `panels/borders.csv` and `code/two_more_equations.py` (see the last section of `README.md`); nothing else shipped is changed.

## Why

UCDP enters a fighting pair (dyad) in its event record once the pair has reached 25 deaths in a calendar year, and then records the pair's earlier events as well. Release 26.1 therefore shows small death counts before a pair's first 25-death year that no release of the time contained. A forecast test that reads those counts uses later knowledge.

## The rule

Let first25(p) be the first calendar year in which pair p has 25 or more deaths. For a predictor year t, the deaths of pair p in every year up to t count only if first25(p) is at most t. Deaths go to the country in which each event took place, as in the UCDP Country-Year file.

Checked in `build_realtime_inputs.py`:
- event sums by country of the event reproduce the Country-Year file in 7,132 of 7,132 country-years and the shipped `panel2.csv` in 6,766 of 6,766;
- first25 is the pair's first active year in the UCDP Dyadic Dataset 26.1 (from 1946); for the 405 pairs first active from 1989 it equals the first 25-death year of the event sums in 405 of 405;
- of the 92 cases in which the rule keeps a pair out of a release of 2017 to 2025, the release as published lacks the pair in 91.

## Versions (argument of the yearly scripts)

| Version | Death inputs |
|---|---|
| `recorded` | release 26.1 for every row: the shipped panel; reproduces the shipped scripts |
| `dyadic` | the rule, first25 from the Dyadic Dataset (primary) |
| `strict` | the rule, first25 from the shipped pair panel, which starts in 1989 |
| `lenient` | as strict; pairs with deaths in 1989 or 1990 count as established from the start |
| `vintage` | predictor years 2015 to 2024 from the GED release whose last data year is the predictor year (5.0, 17.1, ..., 25.1); the dyadic rule before 2015, when no global event release existed |
| `snapshot` | as vintage; fitting rows all from the one release at the end of the fitting period (windows 3 and 4) |

Monthly scripts take `recorded`, `month` (a pair or actor counts from the month its deaths within a calendar year reach 25; primary) or `year` (from January of its first 25-death year; lenient).

## Scripts

| Script | Needs | Does | Recorded output |
|---|---|---|---|
| `build_realtime_inputs.py` | UCDP downloads (below) | checks the rule; writes `panels/pair_country_year.csv` and `panels/deaths_by_release.csv` | `build_realtime_inputs_output.txt` |
| `build_realtime_monthly_inputs.py` | UCDP downloads | writes `panels/monthly_panel_ucdp.csv` (the UCDP columns and covariates of the monthly panel), `panels/pre_entry_events.csv`, `panels/pair_month.csv` | `build_realtime_monthly_inputs_output.txt` |
| `realtime_lib.py`, `realtime_monthly_lib.py` | shipped panels | libraries: death inputs as known in each predictor year or month | |
| `realtime_table_19_1.py` | shipped panels | the three regressions of Table 19.1 under every version, by window, with bootstrap intervals; the at-risk rows before test onsets whose inputs change | `realtime_table_19_1_output.txt` |
| `state_estimators_realtime.py` | shipped panels (PyTorch for the GRU) | `state_estimators.py` with the death record as released; `VERSION=<version>` | `state_estimators_realtime_<version>_output.txt` |
| `estimator_ranking_realtime.py <version>` | shipped panels | the four-window ranking of Table C.5 with intervals for the gains and for the loss against release 26.1 | `estimator_ranking_realtime_<version>_output.txt` |
| `realtime_inputs_check.py` | shipped panels | rule-based counts against the releases as published, predictor years 2015 to 2024 | `realtime_inputs_check_output.txt` |
| `realtime_candidate_check.py` | shipped panels | the last window with the Candidate Events counts of 2021 to 2024 | `realtime_candidate_check_output.txt` |
| `realtime_shipped_scripts.py [versions]` | shipped panels | runs seven shipped scripts unchanged on a copy of the package with only the death inputs replaced; prints the lines that differ; counts new conflicts that follow a zero-death year | `realtime_shipped_scripts_output.txt`, `realtime_<script>_<version>.txt` |
| `silence_realtime.py` | shipped panels | Table C.1 in release 26.1 and in the record as it stood | `silence_realtime_output.txt` |
| `ladders_realtime.py` | shipped panels | Table 18.1 and the yearly escalation ladder | `ladders_realtime_output.txt` |
| `monthly_observer_realtime.py <rule>` | shipped panels | the four UCDP-only rows of `monthly_observer.py` (Table 19.2) | `monthly_observer_realtime_<rule>_output.txt` |
| `precursor_ranking_realtime.py <rule>`, `precursor_pathways_realtime.py <rule>` | shipped panels | the shipped scripts with deaths as released; the rows that need ACLED, food prices or displacement are not comparable | `precursor_*_realtime_<rule>_output.txt` |
| `within_country_realtime.py <rule>` | shipped panels; part B reads the two GED event files | Table C.6 | `within_country_realtime_<rule>_output.txt` |
| `arms_equation_check.py` | shipped panels | leave-one-out, Kuwait 1991, median and Huber regressions, and the fit as it was before the border list and its reading were corrected | `arms_equation_check_output.txt` |
| `onset_coding_check.py` | the two UCDP onset files and the Country-Year file in `data/` | the panel's onsets against UCDP's onset dataset on unduplicated country-years | `onset_coding_check_output.txt` |

`state_estimators_realtime.py`, `precursor_ranking_realtime.py`, `precursor_pathways_realtime.py` and `within_country_realtime.py` are the shipped scripts with the death inputs replaced and nothing else; a diff against the shipped file shows every changed line. With `recorded` they reproduce the shipped scripts: `state_estimators_realtime.py` to the last printed digit of all sixty-odd output lines, the others in every row that needs only UCDP data.

Run order for a rebuild: `build_realtime_inputs.py`, `build_realtime_monthly_inputs.py`, then any script. Times on two cores: `realtime_table_19_1.py` six minutes; `estimator_ranking_realtime.py` seven minutes of fitting plus ten to twenty for the intervals; `monthly_observer_realtime.py` four to six; `precursor_pathways_realtime.py` six; the rest under three. The recorded ranking outputs for `recorded`, `dyadic` and `vintage` use 2,000 resamples; `strict` uses 500 (`NBOOT=500`); `lenient` and `snapshot` were recorded before the interval blocks were added and hold the ranking table only. `estimator_ranking_realtime.py` keeps its scores in `outputs/realtime_scores_<version>.npz` so that the comparison with release 26.1 does not refit; delete the file to refit.

## Downloads for the two build scripts

From https://ucdp.uu.se/downloads/ into `data/`: `GEDEvent_v26_1.csv` (ged/ged261-csv.zip), `GEDEvent_v26_01_26_09.csv` (candidateged/), `Dyadic_v26_1.csv` (dyadic/ucdp-dyadic-261-csv.zip), `OrganizedViolenceCYDataSet26_1.csv` (organizedviolencecy/organizedviolencecy-261-csv.zip), `NonState_v26_1.csv` and `OneSided_v26_1.csv` (nsos/), and for `onset_coding_check.py` `ucdp-intrastate-conflict-onset-251.csv` and `ucdp-intrastate-country-onset-251.csv` (onset/). Into `data/_downloads/`, as zip files: `ged50-csv.zip`, `ged171-csv.zip`, `ged181-csv.zip`, `ged191-csv.zip`, `ged201-csv.zip`, `ged211-csv.zip`, `ged221-csv.zip`, `ged231-csv.zip`, `ged241-csv.zip`, `ged251-csv.zip` (ged/). `panels/candidate_country_year.csv` was built from `GEDEvent_v20_01_20_12.csv` to `GEDEvent_v24_01_24_12.csv` (candidateged/): state-based deaths of the file's year by country, all events and events flagged Clear. The SHA-256 values of `GEDEvent_v26_1.csv`, `Dyadic_v26_1.csv`, `OrganizedViolenceCYDataSet26_1.csv` and the Candidate Events files of 2020 to 2024 are in `book_checks/README.md`; those of `GEDEvent_v26_01_26_09.csv` are in `data/README.md`; the remaining downloads have no recorded value.

## What the shipped scripts need changed (not changed here, except `two_more_equations.py`)

- `ucdp_family_tests2.py`, block F: the left merge with the conflict-level onset file repeats panel rows (109 for 103 onsets). `onset_coding_check.py` gives the count on unduplicated country-years.
- `two_more_equations.py`: corrected on December 18, 2026. Until then the merge on the first column of `panels/borders.csv` gave a country only the neighbors that follow it in the alphabet, and the list held eight pairs that are not land borders. The script now reads the list in both directions, as `precursor_pathways.py` and `within_country.py` do, and prints the arms equation with and without Kuwait, whose 1991 row (117 percent of GDP) decides the fit on all country-years. See `arms_equation_check.py`.
- `fit2.py`: counts pass through a logarithm and back before they are binned, and a count of 9 returns as 9.000000000000002, so 174 country-months drop out of the 1-9 band of Table 18.1.
- `data/README.md`: the DECO workbook opens once the attribute `synchVertical` in its sheet XML is renamed `syncVertical`.

## Environment of the recorded outputs

Python 3.13.18, numpy 2.5.3, pandas 3.0.5, scipy 1.18.1, scikit-learn 1.9.1, statsmodels 0.15.0, torch 2.16.0. Against the package's recorded outputs this environment differs in the third decimal for the particle filter and the GRU and by one to three onsets in three top-tenth counts of `estimator_ranking_output.txt` (Tobit filter 36 for 37, ensemble 39 for 38, unscented filter 31 for 32).
