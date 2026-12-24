# The margin map

Code, checks, and a page that runs in a web browser for the section "A map of the margins" in Chapter 21 of *The Coupled World* by S. Massoud Amin (manuscript, December 2026). The map is used again in Chapters 20 and 25 and in project D.17 of Appendix D.

Open the page: https://massoudamin.github.io/peace-feedback-model/margin_map/

## The question

A system has many limits. Which one is nearest, how fast are we moving toward it, and if we start the remedy now, will it take effect in time?

## The idea

Every limit is a wall. The system is safe while it stays inside all of its walls. Power engineers describe the electric grid this way: each limit is a constraint, the states that meet every constraint form a region (the security region), the operating point is inside it, and a wall moves in when a line or a generator is lost.

A region with hundreds of walls cannot be drawn. Seen from where the system is now, each wall is two numbers:

- **Distance.** How far away the wall is.
- **Approach.** How far the system will move toward the wall before a remedy started now takes effect.

So each wall is one point on one sheet. That sheet is the margin map.

![Figure 21.9](fig/fig_21_8.png)

The picture file keeps the name `fig_21_8.png`. The figure became Figure 21.9 on December 24, 2026, when a figure on the outage record was added earlier in the chapter.

## How to read it

| On the map | What it means |
|---|---|
| A point | One limit of the system. |
| Across | Distance to that limit. Farther right is safer. |
| Up | Approach before the remedy acts. Higher is worse. Below zero, the margin is growing. |
| The dashed line | Distance and approach are equal. With no random movement, points above it are too late and points below it are in time. |
| The five colored bands | The chance of being too late. See the next table. |
| A round point | A wall that is ours. |
| A square point | A wall that belongs to a neighbor. We can neither watch it nor move it. This is a seam between two systems. |
| A hollow point joined by a dotted line | Where the same wall would be after the worst single loss, such as one line or one supplier. |
| A faded point with a broken outline | A wall whose numbers are estimates. The level gives the chance. This mark says how far to trust the numbers behind it. |
| A path of points | The same wall at earlier dates. It shows where we have been and which way we are headed. |

Both distance and approach are measured in the same unit: the size of the random movement of the margin over the time the remedy takes. That unit is what lets feet of water, megawatts, and days of cash share one chart.

## The five levels

The colors run in the order of the Homeland Security Advisory System, the five-color scale the United States used from 2002 to 2011. That scale was replaced by alerts that describe the threat and carry an end date. Here each level is a computed chance, and each has a response.

| Level | Color | Chance of being too late | What to do |
|---|---|---|---|
| 1 Clear | Green | Below 1 in 100 | Keep watching. |
| 2 Watch | Blue | 1 in 100 to 1 in 10 | Check the reading, and check that the remedy is ready. |
| 3 Act | Yellow | 1 in 10 to 1 in 2 | Start the correction now. |
| 4 Late | Orange | 1 in 2 to 9 in 10 | Start it, and prepare a faster remedy. |
| 5 Too late | Red | Above 9 in 10 | This remedy is very unlikely to take effect in time. Use a faster one, or limit the damage. |

The chance comes from a model in which the margin falls at a steady average rate and its random changes keep the same size. When a margin can fall in a sudden jump, or when the rate or the size of the random changes shifts with time, the chance can be different, and the chart is a first estimate.

A system is at least at the level of its worst wall. The limits between levels are round numbers. Change them in `margin.py` (the list `LEVELS`) if your tolerance differs.

## The four numbers for each wall

| Number | Meaning | Example: Lake Mead, end of November 2026 |
|---|---|---|
| Margin, `m` | Distance from the present state to the limit, in the limit's own unit | 16.35 feet above 1,025 feet |
| Loss, `f` | Average rate at which the margin is shrinking (negative if it is growing) | 4.7 feet a year |
| Random movement, `s` | Standard deviation of the change in the margin over one unit of time | 14.7 feet in a year |
| Time of the remedy, `tau` | Time to see the trouble plus time to act, until the remedy takes effect | 2 years |

From these:

```
distance  x = m / (s * sqrt(tau))
approach  y = f * tau / (s * sqrt(tau))
chance of being too late = Phi(y - x) + exp(2 x y) * Phi(-x - y)
```

`Phi` is the normal distribution function. The third line is equation (21.24) of the book, which is equation (21.19) written in distance and approach. For the example: x = 0.79, y = 0.46, chance 59 percent, level 4.

With no random movement (`s = 0`) the page falls back to the clock alone: too late when the time left, `m / f`, is shorter than `tau`.

The page also gives the **time left to start the remedy**: `m / f - tau`. That moment is the decision point. When it has passed, the page says how long ago.

## Start here

**No installation.** Open `index.html` in a browser, or use the link at the top. Choose an example or enter your own walls. The page runs on your device and sends nothing anywhere.

**With Python 3.11 or later**, from this folder:

```
pip install -r requirements.txt
python run_all.py
```

That runs the checks, draws Figure 21.9 into `fig/`, and compares every printed number with the output recorded for the book. It takes about a minute. `margin.py` and `checks.py` need no packages. `figures.py` needs numpy and matplotlib.

## Which file does what

| File | What it is |
|---|---|
| `index.html` | The map as a page: enter walls, see the level of each and of the system |
| `margin.py` | The equations: `coordinates`, `chance_too_late`, `level`, `time_left`, `start_by`, `walls`. Read this first |
| `checks.py`, `checks_output.txt` | Five checks of the equations against the book and against simulation |
| `figures.py`, `figures_output.txt`, `fig/fig_21_8.png` | Figure 21.9 and the Lake Mead numbers quoted in the chapter |
| `mead.csv` | Lake Mead, elevation at Hoover Dam at the end of each month, January 2000 to November 2026 |
| `run_all.py` | Runs the checks and the figure and compares with the recorded output |

## Try your own values

```
python -c "import margin; p = margin.chance_too_late(16.35, 4.7, 14.7, 2); print(round(p, 2), margin.level(p))"
python -c "import margin; print(margin.walls([[1, 0], [0, 1], [1, 1]], [4, 3, 5], [1, 1], [0.5, 0.2]))"
```

The first line gives the chance and the level for one wall. The second takes a region written as `A z <= b`, the present state, and its velocity, and returns the distance and the speed of approach for each wall. The time to leave the region at that velocity is the smallest distance divided by speed, in any number of dimensions.

## What the map borrows

| From | What |
|---|---|
| Power system operation | The region, its walls, and the walls that move in after a loss |
| First-passage theory | The chance of reaching a wall before a given time |
| The U.S. intelligence community's analytic standards | The chance of an event and the confidence in the evidence are stated apart |
| Military planning | The decision point, drawn with its timeline. Also the rule that a declared level puts its listed measures into effect, as with the five force protection conditions of the U.S. Department of Defense |
| Minard's drawing of 1869 | One band that carries a quantity through time, with a second variable in its color |

All five come from published sources, listed below.

## Keep a filled-in map private

The method and the public examples are here for anyone to check. A map filled in for a real system shows which of its limits is nearest and which belong to a neighbor. Treat that as you would any record of a weak point.

## The checks

1. The code reproduces Table 21.1 of the book at all six values.
2. For Lake Mead in July 2022 it gives 5.1 years and 59 percent, as in Chapter 21.
3. The formula agrees with 20,000 simulated paths at five points, two of them with the margin growing on average.
4. For 200 random regions in 2 to 12 dimensions, the time to leave the region equals the smallest of the times to its walls.
5. The five levels change at 1 in 100, 1 in 10, 1 in 2, and 9 in 10.

## How the Lake Mead numbers are computed

At the end of each month, the loss is the fall in elevation over the preceding 60 months, per year. The random movement is the standard deviation of the twelve-month changes inside those 60 months. This is the recipe of the reservoir test in Chapter 21 (`../what_a_record_cannot_show/reservoir_test.py`). The wall in the figure is 1,025 feet, the third shortage level. The limit for power is 950 feet. The time of the remedy is two years, the longer horizon of that test.

| End of | Margin above 1,025 ft | Chance within two years | Level |
|---|---|---|---|
| 2021 | 41.4 ft | under 1 percent | 1 |
| 2022 | 19.8 ft | 55 percent | 4 |
| 2023 | 43.2 ft | 8 percent | 2 |
| 2024 | 38.3 ft | 23 percent | 3 |
| 2025 | 37.2 ft | 20 percent | 3 |
| November 2026 | 16.3 ft | 59 percent | 4 |

## What the map does not say

- It assumes a steady average loss and random movement in small steps. A wall that moves in a jump, as when a line trips, is shown before and after. The jump is outside the formula.
- The loss and the random movement come from the past. If the future differs, the level is wrong.
- In the book's test on eight reservoirs, a count of how often the level had fallen that far in the past did better than the formula (Table 21.2). Where a long record exists, count first and use the formula to see what changes when the loss or the noise changes.
- The chance is for one wall and one remedy. For several walls with shared shocks, the chance that all hold is between the product of the single chances and the smallest of them (Proposition 21.2).
- The map cannot be drawn in full for war. No public record gives the time a remedy such as mediation takes from first warning to effect (Chapter 20).
- The limits between levels are a choice. They are not derived.

## Sources

- T. E. DyLiacco, "The adaptive reliability control system," *IEEE Transactions on Power Apparatus and Systems* PAS-86(5), 1967, pp. 517-531. The limits of a power system written as constraints.
- F. F. Wu and S. Kumagai, "Steady-state security regions of power systems," *IEEE Transactions on Circuits and Systems* 29(11), 1982, pp. 703-711. The region.
- U.S. Department of Homeland Security, "Secretary Napolitano announces new National Terrorism Advisory System," press release, January 27, 2011. The end of the five-color scale.
- Office of the Director of National Intelligence, *Analytic Standards*, Intelligence Community Directive 203, January 2, 2015. Likelihood and confidence kept apart.
- Joint Chiefs of Staff, *DOD Dictionary of Military and Associated Terms*, November 2021. The entries "decision point" and "decision support template."
- U.S. Air Force, Hanscom Air Force Base, "FPCON measures," https://www.hanscom.af.mil/News/Article/993367/fpcon-measures/. The five force protection conditions.
- S. Redner, *A Guide to First-Passage Processes*, Cambridge University Press, 2001. The first-passage result behind equation (21.19).
- E. R. Tufte, *The Visual Display of Quantitative Information*, Graphics Press, 1983. Minard's drawing of 1869, the model for the band in panel C.
- U.S. Bureau of Reclamation, Lake Mead at Hoover Dam, end-of-month elevation, https://www.usbr.gov/lc/region/g4000/hourly/mead-elv.html. U.S. government data; cite the Bureau of Reclamation.

## Tested

December 23, 2026. This repository was cloned into an empty folder and a new environment was made with `pip install -r requirements.txt`: Python 3.13.18, numpy 2.5.5, and matplotlib 3.11.2, on Linux with two processor cores.

- `checks.py` printed the same 109 numbers as the recorded output, in under a minute.
- `figures.py` printed the same 122 numbers, and every point of the picture matched `fig/fig_21_8.png`, the file set in the manuscript (version 55: with the finding stated above the picture and a key of the five levels). The lettering is in Liberation Serif when the machine has that typeface.
- `index.html` was opened in Chrome at the width of a phone. Each example gave the level and the chance printed above, the arithmetic of the page agreed with `margin.py` at nine test points, and the page reported no errors.

## Workshops and consulting

Energy Policy & Security Associates (EPS Associates) is available for workshops and in-house work that apply these methods to an organization's own systems and records. The author's proprietary tools for that work are not in this folder and are not covered by its license. They are available under license.

Contact: https://eps-associates.com

## License and citation

The code is free to use, change, and share, including in commercial work, under the MIT license in `LICENSE`. Keep the copyright notice. The license grants no rights in the proprietary tools, in the name EPS Associates, or in the text and figures of the book. The Lake Mead data belong to the public record of the Bureau of Reclamation.

To cite: M. Amin, *The Coupled World* (manuscript, 2026), Chapter 21.
