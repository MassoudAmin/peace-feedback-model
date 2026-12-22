# Scoring the Couplings

A free calculator, with its data and code, for Chapter 24 of *The Coupled World* by Massoud Amin.

## What it is

When many technologies or systems depend on one another, a group has to decide what to work on first. Often the decision is due before there are data to measure the connections. This calculator lets the group score each connection by judgment, one pair at a time, and shows what the scores imply and how far they can be trusted.

It runs in a web browser. There is nothing to install, it works offline once open, and nothing entered in it leaves the device.

Open it online: https://massoudamin.github.io/peace-feedback-model/chapter24/

To use it offline, download `index.html` and open it in a browser.

## What it does

- Ranks each element by how much it drives the others and how much it depends on them, including effects that pass through a third element.
- Places the elements on a plot, from foundations that support the rest to products that draw on them. This gives an order of work.
- Tests the ranking by letting the scores vary, the way they would if another group had scored them.
- Scores outside trends for and against each element, and shows where the trends disagree.
- Maps the elements against the fields of knowledge the organization has now, so the group can see what it can do alone and where it needs a partner.
- Saves the study with its date, so the scores can be checked later against what happened.

## Who it is for

| Reader | Use |
|---|---|
| Research directors and technology managers | Decide the order of development across a portfolio |
| Small companies and startups | List the technologies the venture depends on and does not control |
| Regulators and planners | See which systems have to grow together before approving a new load or fuel |
| Hospitals and other institutions planning for continuity | Record how power, water, communications, supplies, and staff depend on one another |
| Teachers and graduate students | Run a class exercise with documented matrices |
| Researchers | Reproduce the numbers in Chapter 24 and test the method on other data |

## What it does not do

A score is a judgment on a short scale. It ranks connections and shows which to measure first. It does not give a safety margin, a forecast with dates, or the return on an investment. Do not use it alone for a decision about safety, for investment advice, or as a finding about a conflict or a society.

## How to start

1. Download this folder and open `index.html` in a browser.
2. Look at a loaded matrix to see how the method works.
3. Choose the blank matrix, or paste your own from Excel or Google Sheets in step 4 of the page. `data/blank_template.csv` shows the layout.
4. Work down the page. Each step has a result and a check.
5. Save the study as a file and keep it with its date.

## A public check: scores from 2005 against the record today

The method has been used in many settings: in teaching, in capstone projects with companies, and in consulting. Most of that work is private. One application is public and old enough to check. In September 2005 a workshop for the Galvin Electricity Initiative scored technologies for a more reliable power system. The report was published in 2006 and placed seventeen elements in five groups, from foundations to pre-production. The benchmark compares those scores with what was built in the United States.

Ten of the seventeen have a public national measure. Seven do not, or none was found.

| Group in the 2006 report | Element | Measure used | Latest share |
|---|---|---|---|
| Foundation | Computing | Households with a computer | 95% (2021) |
| Foundation | Communications | Households with broadband | 90% (2021) |
| Foundation | Sensors | Advanced electric meters | 87% (2025) |
| Feeder | Power electronics | Wind and utility-scale solar, share of generation | 17% (2025) |
| Feeder | Control hierarchy | Systems that advise operators on isolating faults | 15% (2024, estimate) |
| Feeder | Grid interface | Customers on net metering | 3.5% (2025) |
| Feeder | Storage | Utility-scale batteries, share of capacity | 2% (2024) |
| Feeder | Distributed generation | Small-scale solar, share of generation | 2% (2025) |
| Synergy | Efficient appliances | Mostly LED bulbs for indoor lighting | 63% (2024) |
| Application | Microgrids | Share of electricity supplied | under 0.3% (2023) |

**What agrees.** The three foundations are widespread, the five feeders are at 2 to 17 percent, and microgrids, an application, are the smallest.

**What does not.** Efficient lighting spread faster than its group would suggest. It passed every feeder.

**How much this shows.** It is modest support for the method and falls short of proof. The measures were chosen in 2026, with the outcomes known. Two of the foundations, home computers and broadband, were already common in 2005 and are only indirect measures. Without those two, a match this good would come up by chance about one time in seven. The scores also gave an order and no dates, and policy drove much of what was built. `BENCHMARK.md` gives the method, the sources, and the seven elements that could not be checked.

## Files

| File | Contents |
|---|---|
| `index.html` | The calculator |
| `BENCHMARK.md`, `benchmark.py`, `benchmark_output.txt` | The check of the 2005 scores |
| `chapter24.py`, `data.py`, `chapter24_output.txt` | The script that reproduces the numbers in Chapter 24, and its recorded output |
| `data/` | Each matrix and the benchmark as CSV files that open in any spreadsheet |
| `LICENSE`, `CREDITS.md` | Terms of use, sources, and credit |

`python chapter24.py` needs Python 3 with numpy. `python benchmark.py` needs only Python 3. The calculator runs 5,000 trials without a fixed seed, so its percentages vary by a point or two between runs; the script uses 20,000 with a fixed seed.

## Workshops and consulting

This calculator is the open part of a larger set of tools. In workshops and in-house consulting the author uses it together with proprietary tools of his own. Those tools, the facilitator's guide, the exercises, and the company templates are not in this folder and are not covered by its license. Anyone can use the calculator without them.

The proprietary tools are available under license, and through workshops and in-house work by Energy Policy & Security Associates (EPS Associates).

Contact: https://eps-associates.com

## License and citation

The code is free to use, change, and share, including in commercial work, under the MIT license in `LICENSE`. Keep the copyright notice. The scored matrices come from other sources and are cited in `CREDITS.md`; the MIT license does not cover them. It also grants no rights in the proprietary tools, in the name EPS Associates, or in the text of the book.

To cite: M. Amin, *The Coupled World* (manuscript, 2026), chapter "Scoring the Couplings." The method builds on L. W. Carlson, "Using Technology Foresight to Create Business Value," *Research-Technology Management* 47 (5), 2004.
