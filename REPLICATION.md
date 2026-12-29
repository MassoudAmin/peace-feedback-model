# Replication record for the manuscript of December 29, 2026

This file fixes the state of the repository that goes with S. Massoud Amin, *The Coupled World: How Failures Travel, and What Keeps Systems Working*, final copy dated December 29, 2026 (a 535-page PDF: the draft cover, a note on the cover, and 533 numbered pages).

## The exact state

- Branch: `book-2026-12-29`. It stays at this state; later work goes on `main`.
- To get it: `git clone https://github.com/MassoudAmin/peace-feedback-model` and then `git checkout book-2026-12-29`, or download https://github.com/MassoudAmin/peace-feedback-model/archive/refs/heads/book-2026-12-29.zip.
- The scripts, panels, and recorded outputs on that branch are those of commit `7fb9cf5` (December 29, 2026). The commits after it add this record and notes in `README.md`, and change no script or result.
- `CHECKSUMS.sha256` has the SHA-256 value of each of the 446 files other than `README.md` and the three files of this record. From the top folder, `sha256sum -c CHECKSUMS.sha256` checks a copy against it.

## Software

`requirements.txt` lists the packages without versions. `requirements-2026-12-29.txt` gives the versions used for the reruns below: Python 3.13.18, numpy 2.4.6, pandas 2.3.3, scipy 1.18.1, scikit-learn 1.9.1, statsmodels 0.15.0, matplotlib 3.11.2, networkx 3.7, openpyxl 3.1.5, pillow 13.0.0. PyTorch, pycountry, and pyreadr were not installed in that run.

The recorded outputs were made on earlier dates. `book_checks/TESTED.md` gives the versions of December 18, 2026 (numpy 2.5.3, pandas 3.0.5, PyTorch 2.16.0), and each folder's README gives its own.

## Scripts run again on December 29, 2026

Each script was run from the top folder of a fresh copy of the tracked files, and what it printed was compared with the recorded output.

| Scripts | Result |
|---|---|
| `what_a_record_cannot_show/run_all.py` (the six scripts that need no download: `worked_numbers`, `checks`, `stress`, `pipe_reserve`, `mead_clock`, `rhode/pipe_test`) | 558 numbers, all the same |
| `book_checks/code/`: `blackwell_examples`, `case118_blocks`, `data_rate`, `delay_limit`, `drift_between_retrainings`, `dwell_time`, `ensemble_resolution`, `epidemic_ring_example`, `goal_switch_check`, `goal_switch_frequency`, `interval_observer`, `lead_time_and_neighbors`, `loop_gain_interval`, `lost_readings`, `make_realtime_panel2`, `neighbors_check`, `no_overshoot`, `p5_cutvertex`, `p6_network_gain`, `p7_certificate`, `peace_game_delay`, `price_of_excitation`, `realtime_observer`, `realtime_observer_check`, `resolution_limit`, `retraining_contraction`, `sensitivity_integral`, `sensor_margin`, `target_tube` | output identical, line for line |
| `book_checks/code/theorem_7_3_random_test.py 4000` | output identical: 3,971 cascades and no violation for the certificate of Theorem 7.3 |
| `book_checks/code/forecast_margin.py`, `probabilistic_certificate.py` | every line the script prints is identical; the recorded files end with four lines of timing from the shell |
| `book_checks/code/fundamental_lemma.py` | identical except one rounding residue: 1.9e-15 in this run, 9.6e-16 in the record |
| `book_checks/code/package_scores_realtime.py` | every estimator's line is identical in all four windows; the ensemble line differs (0.881, 0.888, 0.860, 0.894 against 0.876, 0.889, 0.861, 0.888 in the record) because PyTorch was not installed, so the ensemble left out the recurrent network |
| `code/peace_simulation.py`, `code/peace_game.py`, `code/realtime_inputs_check.py`, `code/identifiability_test.py` | output identical |
| `code/coupled_system.py` | the first 36 lines are identical; the last table, on monthly deaths, needs the UCDP monthly file, which is not shipped |
| `chapter24/chapter24.py`, `chapter24/benchmark.py` | output identical |
| `margin_map/checks.py`, `romeo_and_juliet_examples/book_numbers.py` | output identical |

## Not run again on that date

- Scripts that need a download that is not in the repository: `book_checks/code/build_realtime_record.py`, `build_realtime_record_second.py`, `candidate_events_check.py`, and `shortest_warning.py` (the UCDP Georeferenced Event Dataset, `data/GEDEvent_v26_1.csv`); `certificate_tree_recursion.py` (`data/case118.m`); `code/onset_coding_check.py` (the UCDP onset file). `data/README.md` and `book_checks/README.md` say where to get each file and give the SHA-256 values of the copies used.
- `romeo_and_juliet_examples/scan.py` did not finish within 300 seconds on a machine that was running other jobs.
- The other scripts in `code/`, the folders `debt_interest_loop`, `clear_figures`, and `figures_added_december_24`, and `what_a_record_cannot_show/run_all.py all`. Their recorded outputs are those of the dates given in their README files.

## What this record does not show

These reruns were made inside the project. Nobody outside it has yet rerun the package, and a rerun by someone else is the test that counts. The results of Chapters 17 to 20 are tests of forecasts on years kept out of the fitting. They are conditional frequencies, and none is a causal estimate. The peace model has not been validated as a simulator of the whole system (Chapter 20).

This state has no release tag and no DOI yet. A release made from this branch on GitHub, archived at Zenodo, would give it both.
