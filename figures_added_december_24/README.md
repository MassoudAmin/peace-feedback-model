# Seven figures added on December 24, 2026

Companion to S. Massoud Amin, *The Coupled World* (manuscript, December 24, 2026). Each script draws one figure as it is printed in the book, 1,950 pixels wide. The pictures are in `fig/`.

| Figure | What it shows | Script | Where its numbers come from |
|---|---|---|---|
| I.5 | Twelve routes through the book, by the reader's purpose | `fig_I_5.py` | The section "The order of reading" and Table I.3 |
| 5.3 | One battery on two time scales: a school battery through an outage, and the hand-off from battery to engine | `fig_5_3.py` | Equations (5.2) and (5.3) and the numbers of Chapter 5 |
| 14.2 | The worked problem of Chapter 14 on one time axis: the monitor's 35 seconds against a harm window of 20 | `fig_14_2.py` | The problem and its solution |
| 18.3 | Why the test scores are above the training scores: AUC by five-year block of the training years, and on the test years | `fig_18_3.py` | `../outputs/train_test_gap_check_output.txt` |
| 21.6 | The outage record in the United States: counts of large outages, and hours without power with and without major event days | `fig_21_6.py` | The counts printed in Chapter 21; Table 11.1 of the Electric Power Annual of the U.S. Energy Information Administration |
| 26.1 | A map of the theorems, propositions, and lemmas, the earlier work each family builds on, and the open problems each leaves | `fig_26_1.py` | The text of the book |
| Concl.2 | The book on one page: earlier work it builds on, its six contributions, the author's other books, and five of the open problems | `fig_Concl_2.py` | The text of the book |

## How to run

```
pip install matplotlib
python figures_added_december_24/run_all.py
```

The scripts use Liberation Serif. If it is not installed they use DejaVu Serif, and the line breaks in Figures 26.1 and Concl.2 may then differ from the printed figure. On the machine where they were made (Python 3.13.18, matplotlib 3.11.2, Liberation Serif), each script gives the picture in `fig/` pixel for pixel.

## What is not here

Figures 3.3, 4.3, and 5.1 are also new in that manuscript. They are drawn from the data of the U.S. Energy Information Administration, the Maddison Project, Ember, and the Edison Electric Institute, and those data are not copied into this repository. The captions in the book give the sources.

## License

The code is under the MIT license of the repository (`../LICENSE`). The license grants no rights in the text and figures of the book.
