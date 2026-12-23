# Romeo and Juliet: three worked examples

Code and recorded results for the worked examples in Chapters 7, 8, and 17 and for project D.16 in Appendix D of *The Coupled World* by S. Massoud Amin (manuscript, December 2026).

## The question

What does a delay do to two systems that respond to each other, and when does a third make them impossible to forecast?

The book uses one story three times, Shakespeare's *Romeo and Juliet*, so that a reader can check each result by hand.

- **A letter (Chapter 7).** A message crosses a seam with no acknowledgment. The sender learns that it failed with 3 of his 42 hours left. The margin of equation (15.2) is negative as the play is written, and positive with slower messengers and one required answer.
- **Two people and a delay (Chapter 8).** Each has a feeling for the other on a scale from -1 (hate) through 0 (indifference) to +1 (love). Each feeling fades when left alone and responds to what is seen of the other, a time T late. When both respond in the same direction, the delay costs time and leaves the outcome as it was. When one corrects against the other, there is a longest delay at which the pair still settles.
- **A third person (Chapter 8).** Add Julio. Each pair alone either settles or runs to an end of the scale. The three together do neither, and two runs that begin 0.001 apart are 0.1 apart by time 19.
- **Two houses (Chapter 17).** The five days of the play are set against the loops and conditions of the peace model: a correction slower than the loop it has to stop, and enforcement multiplied by a trust near zero.

## Start here

You need Python 3.11 or later. From this folder:

```
pip install -r requirements.txt
python run_all.py
```

That prints every number of the three examples, compares each with the output recorded for the book, and draws the four figures into `fig/`. It takes about two minutes.

## Which script gives which result

| In the book | Script | Recorded output |
|---|---|---|
| Chapter 7: the margin of the letter, as written and with an answer required | `book_numbers.py` | `book_numbers_output.txt` |
| Chapter 8: the two cases of the pair, the longest delay for equal and unequal rates, the check of that delay against the characteristic equation | `book_numbers.py` | `book_numbers_output.txt` |
| Chapter 8: the three people, the largest Lyapunov exponent at three step sizes and from two beginnings, and what a better first reading buys | `book_numbers.py` | `book_numbers_output.txt` |
| Chapter 17: condition (17.10) with the coefficients of `../code/peace_simulation.py` | `book_numbers.py` | `book_numbers_output.txt` |
| Figures 7.4, 8.3, 8.4, and 17.5 | `figures.py` | `fig/` |
| Where the teaching values of the three-person example came from | `scan.py` | `scan_output.txt` |

`model.py` holds the equations and is the file to read first. `scan.py` is not needed for anything in the book. It takes about 20 minutes on one processor core, and `python run_all.py scan` runs it with the rest.

## The models

Two people and a delay:

```
dR/dt = -aR R(t) + bR J(t - T)        R: Romeo's feeling for Juliet
dJ/dt = -aJ J(t) + bJ R(t - T)        J: Juliet's feeling for Romeo
```

`aR` and `aJ` are the rates at which a feeling fades when left alone. `bR` and `bJ` are the gains: a positive gain echoes the other person, and a negative gain pulls away. The two people need not be alike. The results depend on two products, `aR aJ` and `bR bJ`.

- Gains of the same sign: the pair settles at indifference when `bR bJ` is below `aR aJ`, at every delay.
- Gains of opposite sign, with `b2` the size of `bR bJ`: with no delay the pair always settles, in a spiral when `4 b2` is above `(aR - aJ)^2`. It settles at every delay when `b2` is at or below `aR aJ`. Otherwise it settles only while the delay is shorter than `model.limit_delay(aR, aJ, b2)`.

A third person:

```
dJR/dt = -JR + 6 (R - L)      JR: Juliet's feeling for Romeo      R: Romeo's feeling for Juliet
dR/dt  = -8 JR
dJL/dt = -JL + 6 (L - R)      JL: Juliet's feeling for Julio      L: Julio's feeling for Juliet
dL/dt  =  6 JL - 0.5 L
```

Every feeling is held between -1 and +1. That is the one nonlinear part of the model.

## How the numbers are computed

- **The method.** Each run uses the fourth-order Runge-Kutta method with a fixed step: 0.002 for the pair and 0.001 for the three, unless a line of the output says otherwise.
- **The ends of the scale.** After every full step, a feeling that has passed -1 or +1 is set back to that end. The four stages inside a step are not limited. `limit=None` takes the ends away.
- **Before time zero.** For the pair with a delay, each person sees the other at the starting value for every time before zero: `R0` (0.8 in the figures) and `J0` (0).
- **The delayed value.** The runs are stored at every step. A delayed value that falls between two stored points is taken on the straight line between them.
- **The exponent.** Two runs begin 1e-8 apart in Romeo's feeling. After every step the gap is measured, its logarithm is added to a sum, and the second run is brought back to 1e-8 from the first along the line between them. The first fifth of the run is left out. The exponent is the sum divided by the time covered. The book's runs cover 8,000 units of time, at steps of 0.005, 0.002, and 0.001 from (0.5, 0.1, -0.2, 0.3), and at 0.002 from (-0.3, 0.6, 0.4, -0.1).
- **The same path on every machine.** The three-person runs use one arithmetic operation at a time in plain Python, with no library routine inside the loop, so machines that follow the IEEE standard for arithmetic should give the same digits.

## Try your own values

```
python -c "import model; print(model.limit_delay(1, 2, 9))"
python -c "import model; print(model.exponent(tend=2000, p=(-1, 6, -8, -0.2, 6, -0.5)))"
```

The first line gives the longest delay for fading rates 1 and 2 and gains 3 and -3. The second gives the exponent of the three when Romeo's feeling fades at the rate 0.2, in the order `a, b, c, d, e, g` of `model.py`.

## What the results do not say

- The numbers are teaching values. The equations describe a structure. They do not describe a particular couple, and nothing here is advice to one.
- A play is evidence of nothing. It is used because most readers know it.
- The exponent of the three-person model is computed for one set of values, and no proof goes with it. It prints as 0.59 or 0.60, depending on the step.
- The values for the three were chosen from the scan in `scan.py`, where 110 of 1,080 sets of round numbers had an exponent above 0.15. They were not fitted to any record.
- The travel times of Chapter 7, three hours on horseback and eight on foot for about 25 miles, are round numbers a reader can change.

## Sources

- S. H. Strogatz, "Love affairs and differential equations," *Mathematics Magazine* 61(1), 1988, p. 35.
- J. C. Sprott, "Dynamical models of love," *Nonlinear Dynamics, Psychology, and Life Sciences* 8(3), 2004. The three-person equations are a linear love triangle of the kind that paper studies, with the ends of the scale added.
- W. Shakespeare, *Romeo and Juliet*, edited by B. A. Mowat and P. Werstine, Folger Shakespeare Library. The days and hours in Figures 7.4 and 17.5 follow this text.
- S. Jafari, J. C. Sprott, and S. M. R. H. Golpayegani, "Layla and Majnun: a complex love story," *Nonlinear Dynamics* 83, 2016, pp. 615-622. It is one of the cases offered in project D.16.

The scale from -1 to +1 and the third person, Julio, follow the way the author taught the model in class.

## Tested

December 23, 2026. This repository was cloned into an empty folder and a new environment was made with `pip install -r requirements.txt`: Python 3.13.18, numpy 2.5.5, and matplotlib 3.11.2, on Linux with two processor cores.

- `book_numbers.py` printed the same 204 numbers as the recorded output, in about a minute.
- `figures.py` drew the four figures, and every point of each picture matched the file in `fig/`. Those four files are the ones set in the manuscript. The lettering is in Liberation Serif when the machine has that typeface, and it will look different when it does not.
- `scan.py` gave the same 147 numbers as `scan_output.txt`, in 16 minutes while other work shared the two cores.

`run_all.py` compares numbers to within one unit in the last printed digit. If a script reports a difference on your machine, the two outputs are in `run/` and beside the script.

## Workshops and consulting

Energy Policy & Security Associates (EPS Associates) is available for workshops and in-house work that apply these methods to an organization's own systems and records. The author's proprietary tools for that work are not in this folder and are not covered by its license. They are available under license.

Contact: https://eps-associates.com

## License and citation

The code is free to use, change, and share, including in commercial work, under the MIT license in `LICENSE`. Keep the copyright notice. The license grants no rights in the proprietary tools, in the name EPS Associates, or in the text and figures of the book.

To cite: M. Amin, *The Coupled World* (manuscript, 2026), Chapters 7, 8, and 17 and Appendix D.
