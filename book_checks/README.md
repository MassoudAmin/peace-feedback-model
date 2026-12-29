# book_checks: the scripts behind the numbers added in version 18

Book file: The_Coupled_World_12-18-2026_v20.docx. Version 19 is version 18 after a final check, and version 20 is version 19 with the border list corrected (last section of the main `README.md`); the equation numbers in this file are those of versions 19 and 20.

Companion to S. Massoud Amin, *The Coupled World* (manuscript, December 18, 2026). Version 18 added results to Chapters 7, 8, 13, 15, 19, 20, 22, 23 and 24 and to Appendices A, C and D, each applied to the book's own numbers. This folder has the script and the recorded output for every such number, and a table that leads from each number to both.

```
book_checks/code/      Python scripts (run from the repository root)
book_checks/outputs/   recorded output of each script; scores and results that later scripts read
book_checks/data/      two derived records of UCDP deaths as they stood in each year
```

The scripts of Chapters 17 to 20 that rerun the package's tests with the death record as it stood are a separate set, described in `README_additions.md`. They go into `code/`, `panels/` and `outputs/`.

## How to add this to the repository

1. Copy `code/*.py` into `code/`, `panels/*.csv` into `panels/` and `outputs/*.txt` into `outputs/`, as `README_additions.md` says.
2. Copy the folder `book_checks/` to the repository root, unchanged.

## How to run

From the repository root:

```
pip install -r requirements.txt
pip install networkx                     # used by three scripts here; not in requirements.txt
python3 book_checks/code/delay_limit.py
python3 book_checks/code/delay_limit.py > book_checks/outputs/delay_limit_output.txt     # to keep the output
```

Each script finds the repository from its own location, so it also runs from another folder. Thirty of the thirty-five scripts need no download: they use the shipped panels, the two records in `book_checks/data/`, or no data at all. The five that need downloads are marked below. Every script prints its results. Eight also write a file, in `book_checks/data/`, `book_checks/outputs/` or `book_checks/work/` (made when first needed); a rerun replaces the shipped copy with the same content.

The recorded outputs were made with Python 3.13.18, numpy 2.5.3, pandas 3.0.5, scipy 1.18.1, scikit-learn 1.9.1, networkx 3.7, matplotlib 3.11.2 and, for `package_scores_realtime.py` only, PyTorch 2.16.0. All random numbers use fixed seeds. On that environment every script reproduces its recorded output (see `TESTED.md`). On another version of the libraries the fitted filters and the package's estimators can differ in the third decimal, as `README_additions.md` notes for the package's own scripts.

## Downloads

Nothing here redistributes a source file. Put each download into `data/` at the repository root, under the file name shown.

| File in `data/` | Source | SHA-256 of the copy used | Needed by |
|---|---|---|---|
| `GEDEvent_v26_1.csv` | UCDP Georeferenced Event Dataset 26.1, https://ucdp.uu.se/downloads/ (`ged/ged261-csv.zip`) | zip `8c941d84954e555ee2e54f40fa04d9203bf1e2f962203d0a9930966c4947c667`; csv `61c3bf0a86374778343ba30c28a18b1fe739e2c33a76055504427eded4f8be27` | `build_realtime_record.py`, `build_realtime_record_second.py`, `candidate_events_check.py`, `shortest_warning.py` |
| `Dyadic_v26_1.csv` | UCDP Dyadic Dataset 26.1 (`dyadic/ucdp-dyadic-261-csv.zip`) | zip `1f89ca62c82819ecfcd8dd483826bc6760530118ddc63a191a9d4252a2174557`; csv `8ed66d5daa356ef7d5d1f09b1cc224ceae9554b0f0d631a05a9948ec1ab6a0ee` | the two build scripts |
| `OrganizedViolenceCYDataSet26_1.csv` | UCDP Organized Violence Country-Year Dataset 26.1 (`organizedviolencecy/organizedviolencecy-261-csv.zip`) | zip `66910888f5653af42776d2debc1d72fe527559e7f7fc82e69b7c8771467f2d34`; csv `6948afa53af83fe06339c8392866ff57797741aaeda66bec7ba875e146615982` | `build_realtime_record_second.py` |
| `GEDEvent_v20_01_20_12.csv` | UCDP Candidate Events Dataset, January to December 2020 (`candidateged/`, on the page of older versions) | `65e64986eaee213564dcd1962fa2489ad3658f89b5e06d9c0093c3ecaa4ece58` | `candidate_events_check.py` |
| `GEDEvent_v21_01_21_12.csv` | the same, 2021 | `2f24e140d79f290dce06593880efe25446df9c6887cc1ff29d17c625b4a55a71` | `candidate_events_check.py` |
| `GEDEvent_v22_01_22_12.csv` | the same, 2022 | `50be4d30b44be02976d419a38ef5c55fa82795eeb20e97591b153ff67dbeb4b3` | `candidate_events_check.py` |
| `GEDEvent_v23_01_23_12.csv` | the same, 2023 | `60e584481ee670b12b405ef67fc83eb2bd119c1b5cacc43ead2f45d3c95131fc` | `candidate_events_check.py` |
| `GEDEvent_v24_01_24_12.csv` | the same, 2024 | `7096b9a1ebeeb691881f69690ddc676ba423fe4496c4b5e7437b80bab5415ca2` | `candidate_events_check.py` |
| `case118.m` | MATPOWER, IEEE 118-bus case, https://github.com/MATPOWER/matpower (`data/case118.m`); the copy used is the conversion of 15 October 2014 with the branch change of 15 February 2019 | `bc2e6f22b4b9e776572885ee4b50e4f4ab2ee0c5577e9126e86d906f14c4b5f7` | `certificate_tree_recursion.py`, part C |

The Candidate Events codebook read for the inclusion rule is version 1.5 (`ucdp-candidate-codebook1.5.pdf`, SHA-256 `0107eac75e0b0bf0c0c1f2146dd1818af8ec943e254471b73453f53a64384d33`).

The UCDP downloads page, as read on December 18, 2026, states that its datasets are free of charge under CC BY 4.0 and may be redistributed if the publications listed with each dataset are cited. The two files in `book_checks/data/` are sums derived from GED 26.1 and the Dyadic Dataset 26.1, of the same kind as the panels this package already ships: `realtime_record.npz` (deaths by country and year as each year's record showed them, the number of fighting pairs not yet in the record, and each pair's first year of 25 deaths) and `realtime_record_second.npz` (the second build, with deaths by pair, country and year). Cite UCDP as the package's README does. The licence of the MATPOWER case file was not confirmed here, so the file is not included.

## The scripts

Times are for two cores.

### Chapters 19 and 20, Appendix C: the record as a sensor

Run in this order for a full rebuild. Without the downloads, start at `realtime_observer.py`.

| Script | Needs | Does | Time | Writes |
|---|---|---|---|---|
| `build_realtime_record_second.py` | downloads: GED, Country-Year, Dyadic | builds the death record as it stood at the end of each year, in every version of the rule; checks it against the shipped panels | 3 s | `book_checks/data/realtime_record_second.npz` |
| `build_realtime_record.py` | downloads: GED, Dyadic | builds the same record a second way; checks bound (19.1) in every cell; checks the two builds against each other | 3 s | `book_checks/data/realtime_record.npz` |
| `realtime_observer.py` | shipped panels | the published numbers reproduced; the filter of Proposition 19.1 in five readings beside the package's models; intervals by resampling countries | 2 min | `realtime_observer_results.json`, `realtime_observer_scores.npz` |
| `realtime_observer_check.py` | the results file | update (19.2) against simulation; the test on artificial records | 12 s | |
| `resolution_limit.py` | the scores and results files | the resolution limit of each comparison (Hanley and McNeil; DeLong; resampling) | 1 s | `resolution_limit.json` |
| `make_realtime_panel2.py` | the second record | writes a copy of `panels/panel2.csv` whose death columns are the record as it stood | 1 s | `book_checks/work/realtime_pkg/panels/panel2.csv` |
| `package_scores_realtime.py` | that copy; `code/state_estimators.py`; PyTorch for the recurrent network | runs the package's twenty models, unchanged, on that copy and keeps their scores | 3 to 4 min | `package_scores_realtime.npz` |
| `ensemble_resolution.py` | the package scores | ranking of the twenty models; the ensemble against the others | 8 s | |
| `lead_time_and_neighbors.py` | shipped panels | forecasts from inputs one and two years older; deaths across a land border | 14 s | `lead_time_and_neighbors.json` |
| `neighbors_check.py` | shipped panels | variants of the border input; border lists shuffled among countries | 7 s | |
| `candidate_events_check.py` | downloads: GED and the five Candidate Events files | what the Candidate Events showed of the deaths the rule concealed; the last test period with them | 6 s | `candidate_events_check.json`, `candidate_events_hidden_pairs.csv` |
| `shortest_warning.py` | download: GED | monthly record; information per month; Page's rule | 10 s | |

`observer_lib.py` is the shared library and `bc_paths.py` gives every script its file locations. `outputs/realtime_observer_preregistration.txt` states the form of the filter that was fixed before any test score was computed. In the printed lines, "rerun_B" stands for the second build and the second independent rerun.

### Chapters 7, 8, 15, 20 and 24, Appendix A: acting and correcting

| Script | Needs | Does | Time |
|---|---|---|---|
| `probabilistic_certificate.py [N [q r]]` | networkx | Proposition 7.2 on random networks at seven settings of the probabilities | 1 min |
| `certificate_tree_recursion.py` | networkx; download: `case118.m` for part C | recursion (7.5) against full enumeration; the IEEE 118-bus grid | 7 s |
| `theorem_7_3_random_test.py [N]` | networkx | the random test of Theorem 7.3, imported by the two scripts above; the recorded output is for `N` = 4000 | 40 s |
| `loop_gain_interval.py` | | equation (8.15): standard error of the loop gain, the Texas interval, bounds for the next event | 1 s |
| `goal_switch_frequency.py` | | Proposition 15.1 on the frequency example of Figure 21.5 | 1 s |
| `goal_switch_check.py` | | Proposition 15.1 on a lattice, both directions | 1 s |
| `dwell_time.py` | | the constructed example of two loops exchanged | 1 s |
| `delay_limit.py` | | equations (24.5) and (24.6); the sequences of Figure 24.1 and Exercise 24.1 | 4 s |
| `no_overshoot.py` | | equation (24.6) by simulation | 1 s |
| `sensitivity_integral.py` | | Bode's integral and the standing gap for rule (24.4) | 1 s |
| `peace_game_delay.py` | `code/peace_game.py` | the delay limit of the laboratory game; the package's own delay sweep | 4 s |

### Chapters 8, 13, 22 and 23, Appendix A: what a controller can know

| Script | Does | Time |
|---|---|---|
| `data_rate.py` | the data-rate limit, inequality (8.17) and Exercise 8.2 | 3 s |
| `lost_readings.py` | the critical arrival probability of a measurement | 1 s |
| `target_tube.py` | the target-tube recursion on the doubling example | 1 s |
| `interval_observer.py` | an interval observer on the pair of Figure 8.2; its sentence was left out of the book, so no number there rests on it. Its opening comment cites the worst trajectory by an earlier number, (8.15); in the book it is equation (8.16) | 1 s |
| `fundamental_lemma.py` | how much excitation a record needs; the example of Theorem 13.1 | 1 s |
| `retraining_contraction.py` | the example of Theorem 13.1 beside repeated retraining | 1 s |
| `price_of_excitation.py` | the generator test as a probe; regret of a learning controller | 20 s |
| `blackwell_examples.py` | Exercise 23.1 with garbled tests | 1 s |
| `sensor_margin.py` | what each measurement adds to the margin | 1 s |
| `forecast_margin.py` | Proposition 23.1 on random paths and on the book's two cases | 2 s |

`outputs/identifiability_test_rerun_output.txt` is the package's own `code/identifiability_test.py`, run unchanged. It equals `outputs/identifiability_test_output.txt`.

### Figures

| Script | Draws | Reads | Writes, in the current folder |
|---|---|---|---|
| `figure_I4_fan.py` | Figure I.4, the fan with a clock, as printed (2,010 by 1,576 pixels); every time drawn is in the data block of the script with its source | nothing | `figure_I4_fan.png` |
| `figure_19_2.py` | Figure 19.2, the twenty estimators on the record as it stood | `outputs/estimator_ranking_realtime_dyadic_output.txt` | `figure_19_2.png` |

Both use Liberation Serif. If it is not installed they use Times New Roman or DejaVu Serif. Liberation Serif and Times New Roman have the same widths. DejaVu Serif is wider, so labels in Figure I.4 overlap and the script says so. An earlier draft of Figure I.4 had a panel (a), a redrawing of the fan of 2003. It is no longer drawn: the book prints the 2003 artwork itself as Figure I.3.

## Where each number comes from

Each row was checked twice: the value against the text of the book as it stood on December 18, 2026, and the script's line against the recorded output. Equation numbers are those of that text. File names in the last column are in `book_checks/outputs/`. Table 25.3 restates values from these rows and adds none.

| Where in the book | Statement | Value in the book | Script | Recorded output |
|---|---|---|---|---|
| Introduction; Figure I.4; Ch. 15, 21 | Handle of the fan, alarm failure to the Sammis-Star trip (T_B) | 112 minutes | `figure_I4_fan.py` | the figure; data block of the script |
| Introduction; Figure I.4 | First reliable observation (tau_d) | about 90 minutes | `figure_I4_fan.py` | the figure; data block of the script |
| Figure I.4 | Margin M | about 20 minutes at most | `figure_I4_fan.py` | the figure; data block of the script |
| Introduction; Ch. 6; Figure I.4 | Subway stops after the hinge | 4:11 p.m., five minutes; 413 trains, about 400,000 aboard | `figure_I4_fan.py` | the figure; data block of the script |
| Ch. 6; Figure I.4 | Cleveland pumping stations fail | four stations, 5:00 p.m. | `figure_I4_fan.py` | the figure; data block of the script |
| Ch. 6; Figure I.4 | Cell sites: battery life, share out at twelve hours | four hours; nearly a third | `figure_I4_fan.py` | the figure; data block of the script |
| Ch. 6; Figure I.4 | Detroit refinery resumes | August 23 | `figure_I4_fan.py` | the figure; data block of the script |
| Figure I.4 | Scale of the rays | one minute to ten days, logarithmic | `figure_I4_fan.py` | the figure; data block of the script |
| Ch. 7; Table 25.3 | Worst-case list, random networks | 54 percent of the blocks | `probabilistic_certificate.py` | `probabilistic_certificate_output.txt` |
| Ch. 7; Table 25.3 | List with each bridge and dependency acting one time in ten; blocks the cascades reached | 34 percent; 33 | `probabilistic_certificate.py` | `probabilistic_certificate_output.txt` |
| Ch. 7 | IEEE 118: generators with output in the base case | 19 | `certificate_tree_recursion.py` | `certificate_tree_recursion_output.txt` |
| Ch. 7 | IEEE 118: worst-case list, balancing by those 19 | 6 of 10 blocks, 182 of 186 lines | `certificate_tree_recursion.py` | `certificate_tree_recursion_output.txt` |
| Ch. 7; Table 25.3 | IEEE 118: balancing kept in the large block | 177 lines; nine outlying lines certified | `certificate_tree_recursion.py` | `certificate_tree_recursion_output.txt` |
| Ch. 7 | IEEE 118: bus 86 islanded without a unit, each line tripping one time in ten | one chance in a hundred | `certificate_tree_recursion.py` | `certificate_tree_recursion_output.txt` |
| App. A (proof of Prop. 7.2) | Random cascades at each of seven settings; changed flows outside the list | 3,971; none | `probabilistic_certificate.py` | `probabilistic_certificate_output.txt` |
| App. A (proof of Prop. 7.2) | Recursion (7.5) against full enumeration | fifteen decimal places; 18,068 blocks; 3,599 networks | `certificate_tree_recursion.py` | `certificate_tree_recursion_output.txt` |
| Ch. 8, eq. (8.15) | Texas gain, 95 percent half-widths at 100 first losses | 0.215 ± 0.08; 0.43 ± 0.10 | `loop_gain_interval.py` | `loop_gain_interval_output.txt` |
| Ch. 8; Table 25.3 | Interval that covers both allocations | 0.13 to 0.53 | `loop_gain_interval.py` | `loop_gain_interval_output.txt` |
| Ch. 8 | First losses beyond which the allocation is the larger term; its width | about 80; 0.215 | `loop_gain_interval.py` | `loop_gain_interval_output.txt` |
| Ch. 8 | Next-event bound from two events, mixed losses out or in | 0.60; 1.17 | `loop_gain_interval.py` | `loop_gain_interval_output.txt` |
| Ch. 8 | Distribution-free bound after n settled events | 0.78 after two; 0.10 after 29 | `loop_gain_interval.py` | `loop_gain_interval_output.txt` |
| Ch. 8; Ch. 23 | Final loss over first loss at the two allocations; extra reserve | 1.27; 1.75; 38 percent more | `loop_gain_interval.py` | `loop_gain_interval_output.txt` |
| Ch. 8; Glossary | Data-rate limit of the doubling state | 1 bit per step | `data_rate.py` | `data_rate_output.txt` |
| Ch. 8, ineq. (8.17) | Bound on the reading values at a disturbance of 0.2 | 2.5 | `data_rate.py` | `data_rate_output.txt` |
| Ch. 8; Table 25.3 | One-bit band under that disturbance; step at which the limit is passed | 0.6, 0.8, 1.0, 1.2; third step | `data_rate.py` | `data_rate_output.txt` |
| Ch. 8; Table 25.3 | Three values keep the band 0.6 | 1.58 bits | `data_rate.py` | `data_rate_output.txt` |
| Ch. 8 | Texas loop: bits needed | none (gain 0.215 to 0.43, no unstable mode) | `data_rate.py` | `data_rate_output.txt` |
| Exercise 8.2 (a) | Band with a disturbance of 0.1 | 0.6, 0.7, 0.8, 0.9, 1.0, 1.1; fifth step | `data_rate.py` | `data_rate_output.txt` |
| Exercise 8.2 (b) | Least number of values at a disturbance of 0.1 | 2.22, so three values, 1.58 bits | `data_rate.py` | `data_rate_output.txt` |
| Exercise 8.2 (c) | Bands a three-value reading keeps | 0.3 to 0.9 | `target_tube.py` | `target_tube_output.txt` |
| Ch. 25, problem 10 | The same bit one step late | does not keep the band | `data_rate.py` | `data_rate_output.txt` |
| Ch. 13; Table 25.3 | Excitation needed, one state and one input | order 3, 5 samples | `fundamental_lemma.py` | `fundamental_lemma_output.txt` |
| Ch. 13; Table 25.3 | Excitation needed, the two-state pair of Chapter 8 | order 5, 9 samples | `fundamental_lemma.py` | `fundamental_lemma_output.txt` |
| Ch. 13; Table 25.3 | Bound (13.5) of the chapter example, before and with an excited record | 0.25; 0.10 | `fundamental_lemma.py` | `fundamental_lemma_output.txt` |
| Ch. 13 | Persistence fitted from the violence record alone, true value, with an enforcement series | -0.24; +0.22; 0.18 | `code/identifiability_test.py` (the package's script, unchanged) | `identifiability_test_rerun_output.txt` |
| Ch. 13 | Retrained predictor, mean moving 0.6 per unit of prediction | 0.10, 0.16, 0.196, to 0.25 | `retraining_contraction.py` | `retraining_contraction_output.txt` |
| Ch. 15 | Further fall after the reserve starts | 0.225 × 2 = 0.45 Hz | `goal_switch_frequency.py` | `goal_switch_frequency_output.txt` |
| Ch. 15; Table 25.3 | Edge of the kernel of the new goal; time to reach it | 59.85 Hz; 0.67 seconds | `goal_switch_frequency.py` | `goal_switch_frequency_output.txt` |
| Ch. 15; Table 25.3 | Time to the limit | 2.67 seconds | `goal_switch_frequency.py` | `goal_switch_frequency_output.txt` |
| Ch. 15 | Reserve started at 0.7 seconds | bottoms at 59.39 Hz | `goal_switch_frequency.py` | `goal_switch_frequency_output.txt` |
| Ch. 15 | Edge of the kernel with half the inertia | 60.3 Hz | `goal_switch_frequency.py` | `goal_switch_frequency_output.txt` |
| Ch. 15 | Remedies at half the inertia, hand-over of half a second | time constant 0.83 seconds, or largest loss 800 MW | `goal_switch_frequency.py` | `goal_switch_frequency_output.txt` |
| Ch. 15 | Chapter 7 worked problem with approval given in advance | -5 to +7 minutes | `goal_switch_frequency.py` | `goal_switch_frequency_output.txt` |
| App. A (Prop. 15.1) | Share of the kernel still safe at a delay of 0, 2, 6 instants | 100; 46; 4 percent | `goal_switch_check.py` | `goal_switch_check_output.txt` |
| App. A (Prop. 15.1) | Sampled histories that met (15.7); sampled states that failed it | 3,380 stayed inside; 273 driven out | `goal_switch_check.py` | `goal_switch_check_output.txt` |
| App. A (dwell time) | Two loops that each decay at 0.1: growth when exchanged every 0.31; dwell that decays | 2.8; 11.5 | `dwell_time.py` | `dwell_time_output.txt` |
| Ch. 19, bound (19.1) | Bound checked on the record; largest count of one pair outside the record | up to 24 deaths | `build_realtime_record.py` | `build_realtime_record_output.txt` |
| Ch. 19 | Country-years that showed zero at the end of their own year; of these with 1 to 24 concealed deaths; with more | 5,589; 38; none | `build_realtime_record.py` | `build_realtime_record_output.txt` |
| Ch. 19 | At-risk country-years that lose every recorded death; onsets among them | 23; 7 of 58 | `realtime_observer.py` | `realtime_observer_output.txt` |
| Ch. 19; App. C; Table 25.3 | Filter of (19.2), ceiling at 24: mean test AUC, interval, top tenth | 0.861 (0.80 to 0.91); 29 of 58 | `realtime_observer.py` | `realtime_observer_output.txt` |
| Ch. 19 | Conflict history on the same record | 0.811; 26 | `realtime_observer.py` | `realtime_observer_output.txt` |
| Ch. 19 | Small violence on the same record | 0.833; 31 | `realtime_observer.py` | `realtime_observer_output.txt` |
| Ch. 19; App. C; Table 25.3 | Tobit filter with its floor at zero | 0.869; 32 | `realtime_observer.py` | `realtime_observer_output.txt` |
| Ch. 19 | Filter of (19.2) minus the Tobit filter | -0.009 (-0.018 to 0.000) | `realtime_observer.py` | `realtime_observer_output.txt` |
| Ch. 19; Ch. 25, problem 12 | Gain of the corrected filter on artificial records | 0.008 | `realtime_observer_check.py` | `realtime_observer_check_output.txt` |
| Ch. 19 | A filter given the filled-in record, above the corrected filter | 0.03 | `realtime_observer_check.py` | `realtime_observer_check_output.txt` |
| App. C | Cases of (19.2) simulated; draws each; largest gap | nine; two million; within 1.6 standard errors | `realtime_observer_check.py` | `realtime_observer_check_output.txt` |
| App. C | Five readings of the real-time record: range of scores; best gain over the Tobit filter | 0.857 to 0.872; 0.003 | `realtime_observer.py` | `realtime_observer_output.txt` |
| Ch. 25, problem 12 | Form fixed in advance against the filter in use; the four other readings | 0.009 lower; -0.012 to +0.003 | `realtime_observer.py` | `realtime_observer_output.txt` |
| Ch. 18 | A model with an AUC of 0.86: onsets in its top tenth | 33 of 58 | `realtime_observer.py` | `realtime_observer_output.txt` |
| Ch. 19 | Design of the test | 58 onsets among 3,142 country-years | `resolution_limit.py` | `resolution_limit_output.txt` |
| Ch. 19 | Standard error of one mean test AUC | 0.03 to 0.04 | `resolution_limit.py` | `resolution_limit_output.txt` |
| Ch. 19; Table 25.3 | Limit for two estimators whose AUCs correlate at 0.97 or more | 0.01 | `resolution_limit.py` | `resolution_limit_output.txt` |
| Ch. 19 | Limit at a correlation of 0.93 to 0.96 | 0.02 | `resolution_limit.py` | `resolution_limit_output.txt` |
| Ch. 19; Table 25.3 | Limit at a correlation of 0.70 to 0.86 | 0.04 to 0.05 | `resolution_limit.py` | `resolution_limit_output.txt` |
| Ch. 19; Table 25.3 | Small violence over conflict history, against its limit | +0.021 against 0.020 | `resolution_limit.py` | `resolution_limit_output.txt` |
| Ch. 19 | Tobit filter over conflict history | +0.058 against 0.043 | `resolution_limit.py` | `resolution_limit_output.txt` |
| Ch. 19 | Institutional levels over small violence | +0.023 against 0.047 | `resolution_limit.py` | `resolution_limit_output.txt` |
| Ch. 19; Ch. 20 | Tobit filter over the regression on the same inputs | +0.014 against 0.020; interval -0.005 to +0.036 | `resolution_limit.py` | `resolution_limit_output.txt` |
| Ch. 19 | Ensemble over the Tobit filter | +0.011 against 0.013 | `ensemble_resolution.py` | `ensemble_resolution_output.txt` |
| App. C | Second build of the record: mean AUC and onsets in the top tenth for the ensemble, the Kalman filter and the Tobit filter | 0.878, 0.871, 0.868; 34, 31, 33 of 58 (Table C.5, from `estimator_ranking_realtime_dyadic_output.txt`: 0.878, 0.872, 0.869; 33, 33, 32) | `ensemble_resolution.py` | `ensemble_resolution_output.txt` |
| App. D, project D.10 | Gain from small violence, current release and record of each year | 0.052; 0.021 | `resolution_limit.py` | `resolution_limit_output.txt` |
| Ch. 19 | Conflict history at leads of one, two, three years | 0.811; 0.812; 0.813 | `lead_time_and_neighbors.py` | `lead_time_and_neighbors_output.txt` |
| Ch. 19 | Gain from small violence at one, two, three years | +0.021 (0.005 to 0.044); +0.007 (-0.004 to +0.019); +0.004 (-0.003 to +0.013) | `lead_time_and_neighbors.py` | `lead_time_and_neighbors_output.txt` |
| Ch. 19 | Quiet months with no recorded death | 96 percent | `shortest_warning.py` | `shortest_warning_output.txt` |
| Ch. 19 | Onsets at the 25-death level; six months before: none, 1 to 9, 10 to 24 deaths | 146; 73, 19, 8 percent | `shortest_warning.py` | `shortest_warning_output.txt` |
| Ch. 19; Ch. 25, problem 13; Table 25.3 | Information supplied by a month before an onset | D = 0.33 nats (0.22 to 0.45) | `shortest_warning.py` | `shortest_warning_output.txt` |
| Ch. 19; Table 25.3 | Page's rule, one false alarm per quiet country in about seven years | mean delay 6.6 months | `shortest_warning.py` | `shortest_warning_output.txt` |
| Ch. 19; Table 25.3 | Page's rule, one in about fifteen years | mean delay 8.6 months | `shortest_warning.py` | `shortest_warning_output.txt` |
| Ch. 19 | First-order form of (19.3) at one false alarm in about seven years | 13.4 months | `shortest_warning.py` | `shortest_warning_output.txt` |
| Ch. 19; Ch. 25, problem 13 | Build-ups with no recorded death; information the record supplies there | 60; 0.04 nats a month | `shortest_warning.py` | `shortest_warning_output.txt` |
| Ch. 18; Ch. 20; Table 25.3 | Deaths across a land border added to the small-violence model | 0.833 to 0.900; 31 to 36 of 58; +0.067 (0.028 to 0.111); limit 0.041 | `lead_time_and_neighbors.py` | `lead_time_and_neighbors_output.txt` |
| Ch. 20 | The same with the neighbor lists shuffled among countries | stays at 0.833 | `neighbors_check.py` | `neighbors_check_output.txt` |
| Ch. 20; Table 25.3 | What the filled-in release adds to the small-violence model | +0.031 (0.007 to 0.064) | `realtime_observer.py` | `realtime_observer_output.txt` |
| Ch. 20 | Deaths the rule concealed, 2020 to 2024, that the Candidate Events showed | 111 of 231 | `candidate_events_check.py` | `candidate_events_check_output.txt` |
| Ch. 20 | Last test period with the Candidate deaths: AUC, top tenth, interval of the gain | 0.859 to 0.889; 6 of 11 against 7; -0.018 to +0.095 | `candidate_events_check.py` | `candidate_events_check_output.txt` |
| Ch. 20; App. A | Net persistence of the game | 0.22 | `peace_game_delay.py` | `peace_game_delay_output.txt` |
| Ch. 20; App. A; Table 25.3 | Longest total delay that settles; limits at six and seven rounds | six rounds (0.241; 0.209) | `peace_game_delay.py` | `peace_game_delay_output.txt` |
| Ch. 20; App. A | Rule of thumb (17.11) | four rounds | `peace_game_delay.py` | `peace_game_delay_output.txt` |
| Ch. 20; App. A | Share of failed plays at total delays of five to eight rounds | zero through five; 3, 10, 30 percent | `peace_game_delay.py` | `peace_game_delay_output.txt` |
| Ch. 22 | One one-hour test at full load | 140 gallons, one hour of the 71 | `price_of_excitation.py` | `price_of_excitation_output.txt` |
| Ch. 22 | Monthly against yearly test: fuel; share of time a fault lies hidden; fuel per point | 1,540 gallons; 21 to 2 percent; about 80 gallons | `price_of_excitation.py` | `price_of_excitation_output.txt` |
| Ch. 23; Table 25.3 | Insulin example: threshold rule; thirty-minute forecast | M = -10; M_f = +5 minutes | `forecast_margin.py` | `forecast_margin_output.txt` |
| Ch. 23; Table 25.3 | Room to the limit; forecast error allowed at thirty minutes | 30 mg/dL; below 15 mg/dL | `forecast_margin.py` | `forecast_margin_output.txt` |
| Ch. 23 | Seam of Chapter 7: forecast of the fuel pressure 60 minutes ahead | M = -5; +10 minutes | `forecast_margin.py` | `forecast_margin_output.txt` |
| Ch. 23 | Exercise 23.1 with a test right nine times in ten | 14 to 10.2 at 0.3; 8 to 5.4 at 0.1 | `blackwell_examples.py` | `blackwell_examples_output.txt` |
| Ch. 23 | Two tests that err in different ways | 9.8 and 2.6; 6.8 and 5.6 | `blackwell_examples.py` | `blackwell_examples_output.txt` |
| Ch. 23 | Chapter 7 seam: second channel (8 to 3 minutes); sensor with no delay; resource in 15 minutes | -5 to 0; +3; +10 minutes | `sensor_margin.py` | `sensor_margin_output.txt` |
| Ch. 23 | Texas loop gain left by the inquiry; final loss over first loss | 0.215 to 0.43; 1.27 and 1.75 | `sensor_margin.py` | `sensor_margin_output.txt` |
| Ch. 24, eq. (24.5); Ch. 16; Table 25.3 | Largest correction that settles, report current, one, two, three periods old | 2; 1; 0.62; 0.45 | `delay_limit.py` | `delay_limit_output.txt` |
| Ch. 24, eq. (24.6); Table 25.3 | Largest correction with no overshoot, one, two, three periods | 0.25; 0.148; 0.105 | `delay_limit.py` | `delay_limit_output.txt` |
| Ch. 24 | The same threshold checked by simulation (sign change above it, none below) | d = 1 to 8 | `no_overshoot.py` | `no_overshoot_output.txt` |
| Ch. 24; App. A | Figure 24.1B on the limit: period of the cycle | six (4d + 2) | `delay_limit.py` | `delay_limit_output.txt` |
| Ch. 24 | Exercise 24.1, gain 0.5: share of the limit; overshoot | 81 percent; 30 | `delay_limit.py` | `delay_limit_output.txt` |
| Ch. 24 | Exercise 24.1, gain 0.25: overshoot | 5.6 | `delay_limit.py` | `delay_limit_output.txt` |
| Ch. 24 | Gains 0.148 and 0.25: periods until the gap is under a tenth | 11 periods each | `delay_limit.py` | `delay_limit_output.txt` |
| Ch. 24 | Rule (24.4), K = 0.5, current report: disturbances amplified; largest factor | faster than every 8.7 periods; 1.33 | `sensitivity_integral.py` | `sensitivity_integral_output.txt` |
| Ch. 24 | The same with a report one period old | faster than every 14.8 periods; 2.2 | `sensitivity_integral.py` | `sensitivity_integral_output.txt` |
| Ch. 24 | Standing gap behind a target that rises one unit each period, K = 0.5 | 2 | `sensitivity_integral.py` | `sensitivity_integral_output.txt` |
| App. A | Critical arrival probability, doubling state | 0.75 (more than three readings in four) | `lost_readings.py` | `lost_readings_output.txt` |
| App. A | The same for the loop of Figure 8.2 at a gain of 1.05 | one in a hundred | `lost_readings.py` | `lost_readings_output.txt` |
| App. A | One lost reading in the example of Chapter 8 | no safe action | `lost_readings.py` | `lost_readings_output.txt` |
| App. A | Doubling example: kernel for a measured state; one bit per step; no reading | \|x\| ≤ 1; every band up to the kernel; no band | `target_tube.py` | `target_tube_output.txt` |

## Numbers in the new text with no script

| Where in the book | Statement | Value in the book | Where it comes from |
|---|---|---|---|
| Ch. 7 | Bus 86: load | 21 MW | Read from the MATPOWER case file (bus 86, real power demand 21); no script prints it. |
| Ch. 7 | Bus 86 islanded, under any dependence | at most one in ten | By hand from Proposition 7.2: one bridge with trip probability 0.1 lies on the way to the nearest unit. |
| Ch. 8 | Years to observe 29 settled events | about eighty years | By hand: 29 events at five events in fourteen years (Table 8.2) is 81 years. The 29 is in loop_gain_interval_output.txt. |
| Ch. 19 | Share of build-ups with a recorded death that independence predicts; share the record shows | 85 percent; 59 percent | By hand from shortest_warning_output.txt: 1 - 0.7295^6 = 0.849, and 86 of 146 = 0.589. |
| Ch. 19 | First-order form of (19.3) at one false alarm in about fifteen years; information in one month of the highest band | 15.6 months; 2.6 nats | By hand from shortest_warning_output.txt: ln(174)/0.330 = 15.6, with 174 months the mean time to a false alarm at the 8.6-month setting, and ln(0.0765/0.0055) = 2.6. The output prints the first-order value only at targets of 120 and 180 months (14.5 and 15.7). |
| Ch. 18 | Flagged cases followed by a conflict; onsets outside the list | about one in ten; 25 | By hand: 33 of 314 country-years, and 58 - 33. |
| Ch. 25, problem 12 | Onsets needed to detect a gain of 0.008 four times in five | about 160 | By hand: 58 × ((1.96 + 0.84) × 0.0044 / 0.0075)^2 = 157, with the bootstrap standard deviation 0.0044 from realtime_observer_output.txt and the gain 0.0075 from realtime_observer_check_output.txt. |
| Ch. 23 | Greedy choice of sensors | 63 percent, 1 - 1/e | The constant of the cited theorem (Nemhauser, Wolsey, and Fisher 1978); not computed here. |
| Ch. 24 | Long-delay form of the limit | 1.57 divided by d + 1/2 | π/2 to two decimals; delay_limit_output.txt prints the column (pi/2)/(d+1/2) beside the exact limit. |
| Chs. 4, 5, 6, 7, 9, 10, 11, 12, 13, 16, 20, 21, 22, 24 | The sentences that read each case on Figure I.4 | twelve minutes (1965); ten days (Maersk); about 24 minutes (ground stop); 4 minutes 23 seconds of nine (Texas); thirteen hours (Bellevue); eight days, four days (Ch. 10); nine months, a year (Ch. 11); one day, third day (Ch. 12); seventy-eight minutes, 8.5 million machines (Ch. 13); five to six months (Sri Lanka); eleven and thirteen of nineteen (Ch. 20); eighty seconds (Iberia); ten to twelve hours (Heathrow); thirty-four hours (Ch. 24) | Each restates a time or count given with its source in the same chapter. No script. |

Years, clock times of the cited events, chapter and equation numbers, and the worked arithmetic printed in the text (such as 15 − 10 − 15 = −10) are left out of both tables.

## Added December 24, 2026

`code/drift_between_retrainings.py` belongs to Proposition 13.1 of the manuscript of December 24, 2026 (Chapter 13; the proof is in Appendix A). It needs no data and runs in about five seconds. In part (b) the data of the first fitting are the state at which the loop starts, as the proposition assumes. It is not counted in the totals given above, which describe this folder as it stood on December 18.

| Where in the book | What | Value | Script | Recorded output |
|---|---|---|---|---|
| Ch. 13, Proposition 13.1; App. A | Random loops, parts (a) and (b): runs above the bound | none in 44,898 | `drift_between_retrainings.py` | `drift_between_retrainings_output.txt` |
| Ch. 13 | Example with γ = 2, κ = 0.3, ε = 0.05: bound without drift | 0.125 | `drift_between_retrainings.py` | `drift_between_retrainings_output.txt` |
| Ch. 13 | The same example with a drift of 0.002 an instant and a fitting every ten instants: bound; worst case | 0.175; 0.170 | `drift_between_retrainings.py` | `drift_between_retrainings_output.txt` |
| Ch. 13 | The same with a fitting every five instants: bound | 0.15 | `drift_between_retrainings.py` | `drift_between_retrainings_output.txt` |

## Added December 28, 2026

Five scripts belong to the manuscript of December 28, 2026 (533 pages). They need no data. `case118_blocks.py` needs pandapower and NetworkX, and `p7_certificate.py` needs NetworkX; the other three need NumPy and SciPy only. Four of the five are the scripts of the public repository `coupled-safety-theorems`, copied here under the same names so that the book's checks are in one place. They are not counted in the totals given above.

| Where in the book | What | Value | Script | Recorded output |
|---|---|---|---|---|
| Ch. 8, example after Theorem 8.3 | Five towns in a ring: smallest constant reduction of contacts that keeps the worst trajectory under 30 percent for 150 steps | 0.5813 | `epidemic_ring_example.py` | `epidemic_ring_example_output.txt` |
| Ch. 8 | The same example: 20,000 random histories over the ceiling or above the worst trajectory | none | `epidemic_ring_example.py` | `epidemic_ring_example_output.txt` |
| Ch. 8 | Worst trajectory at a reduction of 0.581; reduction that keeps the ceiling over any horizon | ends at 0.3003; 7/12 | `epidemic_ring_example.py` | `epidemic_ring_example_output.txt` |
| Ch. 7, Proposition 7.3; App. A | Two rings that share one node: largest change of flow in the ring of the outage and in the other ring, three laws | up to 0.38; under one part in a billion | `p5_cutvertex.py` | `p5_cutvertex_output.txt` |
| Ch. 7, Proposition 7.3 | IEEE 118-bus system divided at cut nodes: cut nodes, finer blocks, single lines among them, buses in the largest | 9; 11; 9; 101 | `case118_blocks.py` | `case118_blocks_output.txt` |
| Ch. 7, Proposition 7.3 | The 177 single-line outages: largest change outside the finer block of the outage; share of lines inside it that changed | under seven millionths; 79 to 89 percent | `case118_blocks.py` | `case118_blocks_output.txt` |
| Ch. 7, after Proposition 7.3 | Fifteen-node electric network coupled to an eleven-node gas network: blocks on the list; 200 random cascades, largest change of flow outside the list | three electric and two gas; four parts in a hundred million | `p7_certificate.py` | `p7_certificate_output.txt` |
| Ch. 13, Theorem 13.3; App. A | Three loops, weak gains: spectral radius; states and bounds | 0.63; 0.058, 0.053, 0.051 | `p6_network_gain.py` | `p6_network_gain_output.txt` |
| Ch. 13, Theorem 13.3 | Three loops, two gains raised: each loop's own product; spectral radius | 0.36, 0.375, 0.30; 1.52 | `p6_network_gain.py` | `p6_network_gain_output.txt` |

The scripts call the finer blocks of Proposition 7.3 blocks, and the cut nodes cut vertices. In `p6_network_gain.py` the matrix M of Theorem 13.3 is the product K Gamma.
