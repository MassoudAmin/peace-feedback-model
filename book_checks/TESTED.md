# What was tested

December 18, 2026. Linux, two cores. Python 3.13.18, numpy 2.5.3, pandas 3.0.5, scipy 1.18.1, scikit-learn 1.9.1, statsmodels 0.15.0, networkx 3.7, matplotlib 3.11.2, PyTorch 2.16.0.

## The test

1. A fresh copy of the package was made from commit 3a61f79, tracked files only.
2. The scripts, panels and outputs of `README_additions.md` were copied into `code/`, `panels/` and `outputs/`, and `book_checks/` was copied to the root.
3. The downloads of `book_checks/README.md` were put into `data/`. They are the copies the recorded outputs were made from; their SHA-256 values are the ones in the README.
4. Every script was run from the root as `python3 book_checks/code/<name>.py`, in the order of the README. The printed output was compared with the recorded output line by line, and each file a script writes was compared with the shipped file value by value.

## Result

All 35 scripts ran to the end, in full. None was shortened, and none printed a warning or an error.

| Script | Seconds | Against the recorded output |
|---|---|---|
| `build_realtime_record_second.py` | 3 | output identical; the record written is equal in all 20 arrays |
| `build_realtime_record.py` | 3 | output identical; the record written is equal in all 8 arrays |
| `realtime_observer.py` | 101 | output identical; results file identical; scores equal (largest difference 0) |
| `realtime_observer_check.py` | 12 | output identical |
| `resolution_limit.py` | 1 | output identical; results file identical |
| `make_realtime_panel2.py` | 1 | the panel written is byte for byte the one used for the recorded scores; its one-line output was recorded in this run |
| `package_scores_realtime.py` | 158; 247 in a second run beside another job | run twice; output identical; scores of the twenty models equal within 2e-16 |
| `ensemble_resolution.py` | 8 | output identical, on the shipped scores and again on the scores made in this run |
| `lead_time_and_neighbors.py` | 14 | output identical; results file identical |
| `neighbors_check.py` | 7 | output identical |
| `candidate_events_check.py` | 6 | output identical; results file and list of concealed pairs identical |
| `shortest_warning.py` | 10 | output identical |
| `probabilistic_certificate.py` | 55 | output identical |
| `certificate_tree_recursion.py` | 7 | output identical |
| `theorem_7_3_random_test.py` | 38 | run with 4000: 3,971 cascades, 0, 683 and 1,901 violations for the three constructions, as first found; output recorded in this run |
| `loop_gain_interval.py` | 1 | output identical |
| `goal_switch_frequency.py` | 1 | output identical |
| `goal_switch_check.py` | 1 | output identical |
| `dwell_time.py` | 1 | output identical |
| `delay_limit.py` | 4 | output identical |
| `no_overshoot.py` | 1 | output identical |
| `sensitivity_integral.py` | 1 | output identical |
| `peace_game_delay.py` | 4 | output identical |
| `data_rate.py` | 3 | output identical |
| `lost_readings.py` | 1 | output identical |
| `target_tube.py` | 1 | output identical |
| `interval_observer.py` | 1 | output identical |
| `fundamental_lemma.py` | 1 | output identical |
| `retraining_contraction.py` | 1 | output identical |
| `price_of_excitation.py` | 20 | output identical |
| `blackwell_examples.py` | 1 | output identical |
| `sensor_margin.py` | 1 | output identical |
| `forecast_margin.py` | 2 | output identical |
| `figure_I4_fan.py` | 2 | image equal to the figure in the book in every pixel (2,010 by 1,576) |
| `figure_19_2.py` | 2 | image equal to the figure in the book in every pixel (3,600 by 3,000) |

"Output identical" means every printed line is the same. Three recorded outputs (`forecast_margin`, `probabilistic_certificate`, `identifiability_test_rerun`) end with four lines from the shell's `time` command; apart from those lines they are identical.

The package's own `code/identifiability_test.py`, run unchanged in the same copy, gives `identifiability_test_rerun_output.txt` and also the package's `outputs/identifiability_test_output.txt`, line for line.

Five scripts were run again from another folder (`resolution_limit`, `neighbors_check`, `make_realtime_panel2`, `delay_limit`, `peace_game_delay`). Their output is the same.

With Liberation Serif hidden from matplotlib, both figure scripts run and write their images in DejaVu Serif. `figure_I4_fan.py` then reports 32 labels that overlap or touch the edge, as expected from the wider font. The case with Times New Roman installed was not tested.

## What depends on a seed or on where an optimizer stops

Every random draw uses a fixed seed, so a rerun in this environment gives the same digits. These results would move in their last digits with another seed or another version of numpy, scipy or scikit-learn:

- intervals from resampling countries (10,000 draws, seed 20261218): `realtime_observer`, `lead_time_and_neighbors`, `candidate_events_check`, `ensemble_resolution`;
- Monte Carlo checks: `realtime_observer_check`, `shortest_warning` (Page's rule and the interval of the information per month), `neighbors_check` (200 shuffles), `loop_gain_interval`, `lost_readings`, `price_of_excitation`, `forecast_margin`, `goal_switch_check`, `probabilistic_certificate`, `certificate_tree_recursion`, `theorem_7_3_random_test`, `data_rate`, `dwell_time`, `blackwell_examples`;
- fits that end where L-BFGS-B stops: the filters of `realtime_observer`, `candidate_events_check` and `lead_time_and_neighbors`, and the logistic regressions in the same scripts and in `neighbors_check`;
- `package_scores_realtime` runs the package's sixteen estimators. `README_additions.md` reports that another environment moved the particle filter and the recurrent network in the third decimal and three top-tenth counts by one to three onsets.

No other environment was tried.

## The table of the README

The table has 112 rows. For each row a program checked that the value stands in the text added to the book since version 17, as it stood on December 18, 2026, and that the cited line stands in the recorded output (131 strings in the book, 183 in the outputs; none missing). The 52 numbers in the cells of Table 25.3 all occur in those rows, apart from chapter, figure and equation numbers. Ten further items have no script and are listed under the table. Equation numbers follow that text: in Chapter 8 the standard error of the loop gain is (8.15), the worst trajectory (8.16) and the data-rate inequality (8.17), and the display of Proposition 23.1 has no number.

## What was changed in the scripts

File names, the places files are read from and written to, and the usage lines in the opening comments. No formula, parameter, seed or printed text was changed. Twenty of the thirty-six scripts are copies with a new file name and nothing else. `figure_I4_fan.py` has three further changes, listed below, which the final check of the book asked for.

| Working name | Name here | Lines | Lines changed |
|---|---|---|---|
| `olib.py` | `observer_lib.py` | 284 | 2 replaced by 2 |
| `o1_build.py` | `build_realtime_record.py` | 100 | 7 replaced by 11 |
| `c1_build_inputs.py` | `build_realtime_record_second.py` | 153 | 8 replaced by 11 |
| `c1_make_diag_panel.py` | `make_realtime_panel2.py` | 16 | 3 replaced by 8 |
| `o2_observer.py` | `realtime_observer.py` | 165 | 9 replaced by 11 |
| `o3_check.py` | `realtime_observer_check.py` | 88 | 4 replaced by 6 |
| `o4_resolution.py` | `resolution_limit.py` | 95 | 6 replaced by 9 |
| `o5_pkg_scores.py` | `package_scores_realtime.py` | 27 | 6 replaced by 12 |
| `o6_candidate.py` | `candidate_events_check.py` | 130 | 7 replaced by 9 |
| `o7_lead_neighbors.py` | `lead_time_and_neighbors.py` | 99 | 5 replaced by 7 |
| `o7b_neighbors_check.py` | `neighbors_check.py` | 40 | 4 replaced by 5 |
| `o8_warning.py` | `shortest_warning.py` | 114 | 4 replaced by 6 |
| `o9_ensemble.py` | `ensemble_resolution.py` | 43 | 4 replaced by 6 |
| `c1_dwell_time.py` | `dwell_time.py` | 29 | none |
| `c1_goal_switch_check.py` | `goal_switch_check.py` | 87 | none |
| `c1_goal_switch_frequency.py` | `goal_switch_frequency.py` | 47 | none |
| `c2_bode_imp.py` | `sensitivity_integral.py` | 44 | none |
| `c2_delay_bound.py` | `delay_limit.py` | 73 | none |
| `c2_no_overshoot.py` | `no_overshoot.py` | 17 | none |
| `c2_peace_game_delay.py` | `peace_game_delay.py` | 65 | 3 replaced by 5 |
| `t73_random_orig.py` | `theorem_7_3_random_test.py` | 273 | none |
| `c4_prob_certificate.py` | `probabilistic_certificate.py` | 190 | 3 replaced by 3 |
| `c4_tree_recursion.py` | `certificate_tree_recursion.py` | 119 | 5 replaced by 7 |
| `c5_loop_gain_interval.py` | `loop_gain_interval.py` | 57 | none |
| `s1_blackwell.py` | `blackwell_examples.py` | 96 | none |
| `s2_datarate.py` | `data_rate.py` | 126 | none |
| `s3_intermittent.py` | `lost_readings.py` | 48 | none |
| `s4_targettube.py` | `target_tube.py` | 55 | none |
| `s5_interval.py` | `interval_observer.py` | 50 | none |
| `s6_fundamental.py` | `fundamental_lemma.py` | 82 | none |
| `s7_probe.py` | `price_of_excitation.py` | 88 | none |
| `s8_performative.py` | `retraining_contraction.py` | 47 | none |
| `s9_sensor.py` | `sensor_margin.py` | 70 | none |
| `s10_forecast.py` | `forecast_margin.py` | 78 | none |
| `draw_clock.py` | `figure_I4_fan.py` | 353 | 16 replaced by 29 |
| `draw.py` | `figure_19_2.py` | 33 | 3 replaced by 5 |

The changes, by kind:

- `bc_paths.py` is new. It gives the repository root, `data/`, `book_checks/data/`, `book_checks/outputs/` and `book_checks/work/` from the location of the script.
- The thirteen scripts that took every file location as an argument now use those locations when no argument is given. With arguments they behave as before.
- Downloads are read from `data/` under the names of `data/README.md`, in place of the layout of the working folders. Files written by one script and read by another carry the new names.
- `package_scores_realtime.py` used to be started inside a hand-made copy of the package. It now changes into `book_checks/work/realtime_pkg/` itself, and `make_realtime_panel2.py` creates that folder.
- `peace_game_delay.py` and `certificate_tree_recursion.py` take `code/` and `data/case118.m` when no argument is given.
- The two figure scripts write to the current folder. Each has one added statement that picks Liberation Serif, Times New Roman or DejaVu Serif, whichever is found first. That is the one change that is not a path. With Liberation Serif installed the images are unchanged in every pixel.
- `figure_I4_fan.py`, further: its opening comment now describes Figure I.4 and says that panel (a) of the earlier draft is no longer drawn; four source comments now cite the right one of the two reports of DeBlasio and colleagues (2004a is the Great Lakes Region report, 2004b the New York City report, as in the book's References); and after drawing the page the script cuts it to the drawing and adds the margins, so that the file it writes is the figure as printed. No drawing command was changed, and the image equals the figure in the book in every pixel.
- Old file names in comments were replaced by the new ones. Printed lines were left alone, so "rerun_B" still appears in three of them.

Left as it was: the opening comment of `interval_observer.py`, which cites the worst trajectory as (8.15). The book now numbers that equation (8.16).

Not included: two earlier scripts of the checks of Theorems 7.1 to 7.4 (`net_orig.py`, `ieee118_orig.py`), which no number of version 18 uses and of which the second reads a folder that no longer exists; the programs that wrote the edits into the manuscript; the text of the Candidate Events codebook; every downloaded file.

## What was changed in the recorded outputs

They are the outputs the numbers of version 18 were read from, under new names. Four lines that print a file location were rewritten to the new location, as the scripts now print them:

- `build_realtime_record_output.txt`, last line;
- `build_realtime_record_second_output.txt`, the line that begins "written";
- `realtime_observer_output.txt`, last line;
- `package_scores_realtime_output.txt`, last line.

Two outputs did not exist and were recorded in this test: `make_realtime_panel2_output.txt` and `theorem_7_3_random_test_output.txt`.

In the first part of this bundle one line was changed: line 51 of `outputs/arms_equation_check_output.txt`, a warning from statsmodels, began with the folder of the machine it ran on and now begins with `code/arms_equation_check.py`. Everything else in that part is byte for byte as it was made.

## Not tested

- A clone from GitHub. The copy came from a local clone at commit 3a61f79.
- A fresh download from UCDP or MATPOWER. The files used were the working copies, with the SHA-256 values listed in the README.
- Windows and macOS; other versions of Python and the libraries.
- The scripts of `README_additions.md`, beyond five that were run in the same copy as a check that the two parts work side by side: `realtime_inputs_check.py`, `realtime_candidate_check.py`, `silence_realtime.py` and `ladders_realtime.py` give their recorded outputs line for line; `arms_equation_check.py` (nine minutes) gives every result line of its recorded output, with its two warning lines on the error stream.

## After the border list was corrected (December 18, 2026)

Eight pairs were removed from `panels/borders.csv` (last section of the main `README.md`). The two scripts here that read the list, `lead_time_and_neighbors.py` and `neighbors_check.py`, were run again in the same environment, and their recorded outputs and `lead_time_and_neighbors.json` are the new ones. No other script in this folder reads the list, and their outputs are unchanged.

## Added December 24, 2026

`code/drift_between_retrainings.py` was run twice from the repository root with Python 3.13.18. It uses the standard library only. Both runs gave `outputs/drift_between_retrainings_output.txt` line for line. The four values it supplies to the book were compared by hand with the text of Chapter 13 and Appendix A as it stood on December 24, 2026. Nothing else in this folder was run again.

## Added December 28, 2026

`code/epidemic_ring_example.py`, `code/p5_cutvertex.py`, `code/p6_network_gain.py`, `code/p7_certificate.py`, and `code/case118_blocks.py` were run from the repository root with Python 3 on December 28, 2026, and their printed results are the recorded outputs. The values they supply to the book were compared by hand with Chapters 7, 8, and 13 and Appendix A of the manuscript of that date. `p7_certificate.py` and `case118_blocks.py` take a few minutes each. Nothing else in this folder was run again.
