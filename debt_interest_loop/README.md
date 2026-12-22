# The debt and interest loop

Calculator, code, and data for Chapter 12 of *The Coupled World* by Massoud Amin, section "The loop between public debt and interest."

## What it is

A borrower that rolls its debt over is inside a feedback loop. Debt sets the interest bill, the bill adds to the deficit, and the deficit adds to the debt. More debt can also raise the rate that lenders ask. One path works against the loop: the borrower tightens its budget as debt rises.

This folder measures each path for the United States from 1948 to 2025 and for eighteen advanced economies from 1870 to 2020. It asks whether the correction is strong enough to return the debt ratio to its path after a shock, and whether that answer gives any warning of what debt does next.

## Start here

Open the calculator: https://massoudamin.github.io/peace-feedback-model/debt_interest_loop/

It runs in a browser, on a phone too. Nothing entered in it leaves the device. The U.S. record is loaded. You can change any term, or paste in the record of a country, a city, a utility, or a company and estimate its fiscal response.

To use it offline, download `index.html` and open it in a browser.

## The model

```
b(t) = [(1 + r) / (1 + g)] b(t-1) - p(t)               (12.4)  debt accounting
Δb(t+1) ≈ (1 + ρ* - ρ) Δb(t)                           (12.5)  a departure from the path
ρ* = (r - g) + b ∂r/∂b                                 (12.6)  the required response
```

A departure dies out when the multiplier 1 + ρ* - ρ lies between -1 and 1, that is, when ρ* < ρ < ρ* + 2. Every multiplier measured here is positive (0.22 to 1.75 in the eighteen-country cases), so the test has one side: with ρ above ρ* a departure shrinks without changing sign, and with ρ below ρ* it grows each year by the fraction ρ* - ρ, the shortfall.

| Term | In economics | In dynamical systems |
|---|---|---|
| b | debt ratio | state |
| r - g | interest-growth differential | growth rate of a departure with no feedback |
| ∂r/∂b | effect of debt on the borrowing rate | reinforcing feedback |
| ρ | coefficient of the fiscal reaction function (Bohn 1998) | gain of the correcting feedback |
| ρ* | smallest response that stabilizes the ratio. Without the ∂r/∂b term, ρ* < ρ < ρ* + 2 is the condition that defines a passive fiscal policy (Leeper 1991). ρ* < 0 is the condition r < g - φ of Mian, Straub, and Sufi (2025), with φ = b ∂r/∂b | lower stability threshold |
| 1 + ρ* - ρ | persistence of a debt shock | eigenvalue of the closed loop, per year |
| pass-through of market rates to the rate paid | partial adjustment | first-order lag. While the coefficients are fixed and no entry of the two-state system is negative (ρ at most 1 + r - g), it sets the speed, and only its long-run gain enters ρ*. The upper limit lies outside that range, and the lag moves it |

## What the data show

- **Pass-through.** The average rate paid on U.S. debt closes about a third of its gap to market rates each year, and 89 percent of a change gets through in the end. At 2025 debt, one added point on market rates costs $86 billion in the first year, $184 billion by the third, and $270 billion a year in the end.
- **Debt to rates.** One more point of debt went with 1.4 basis points on the long-term rate in 1990 to 2020, and with less than one over longer periods. Published U.S. studies find 2 to 4.
- **The U.S. fiscal response changed.** It was +0.086 for 1948 to 2000 and -0.044 for 2001 to 2025, with a break dated 2009.
- **Shortfall today.** At fiscal 2025 values it is 0.057 a year, with a 95 percent band of 0.007 to 0.108. The band is wide because it rests on 25 years of budgets.
- **As a warning, it is weak.** In 216 cases from eighteen countries, a shortfall measured over 20 years did not separate the cases in which debt rose from the others (AUC 0.50, a coin toss). With shorter windows the AUC is 0.58 to 0.59. Mauro and Zhou (2021), with 55 countries, found the same for r - g and default.
- **How debts came down.** Where debt fell by 15 points or more in ten years, deficits averaged 0.3 percent of GDP. Where it rose that much, they averaged 4.0 percent. Growth took about as much off the ratio in both groups.

## Run the code

Python 3 with numpy, pandas, statsmodels, matplotlib, and openpyxl:

```
pip install numpy pandas statsmodels matplotlib openpyxl
python us_loop.py               # a few seconds; no download
python eighteen_countries.py    # about 15 seconds; needs one free download, below
python book_figures.py          # Figures 12.3 and 12.4
```

`us_loop.py` prints every U.S. number in the section, with Table 12.1. `eighteen_countries.py` prints the others, with Table 12.2. The recorded output is in `out/`.

The second script reads the Jordà-Schularick-Taylor Macrohistory Database, release 6. Download the Excel file from https://www.macrohistory.net/database/ and save it as `data/JSTdatasetR6.xlsx`. It is not included here because its license differs from ours (see `CREDITS.md`).

## Use your own record

In step 5 of the calculator, paste one row for each year with these headings. Values are percent of GDP, or percent of yearly revenue for a city, a utility, or a company.

| Column | Content |
|---|---|
| `year`, `debt`, `balance` | required; `balance` is revenue minus all spending except interest |
| `rate`, `growth` | average interest rate paid; growth of GDP or revenue in current prices |
| `cycle` | output gap or another measure of the cycle; without it the page uses `growth` |
| `event` | 1 in years to set apart, such as a war or a merger; 0 otherwise |

Use 25 years or more. With fewer, the standard error understates the doubt.

## Limits

- The equations are a linear approximation near the path, with constant coefficients. Table 12.1 and the calculator leave out the lag. With it, the U.S. departure at fiscal 2025 values doubles in about 14 years instead of 12. Figure 12.3 shows how far from constant the U.S. response has been.
- The result describes the regime in force. It gives no forecast, no date, and no probability of default, and it is not investment advice.
- ρ is an estimated regression coefficient. It describes what budgets did when debt rose and does not prove why.
- For the eighteen countries the budget balance is central government and the debt is total public debt. Interest payments are not in that record, so the primary balance there is estimated from the long-term rate. The two series agree well in most countries and poorly in Norway.

## Files

| File | Contents |
|---|---|
| `index.html` | the calculator |
| `us_loop.py`, `eighteen_countries.py`, `book_figures.py` | the scripts |
| `data/` | U.S. series, with their sources in `CREDITS.md` |
| `out/us_loop_output.txt`, `out/eighteen_countries_output.txt` | recorded output |
| `out/us_record.csv` | the U.S. record by fiscal year: debt, primary balance, rate paid, growth, output gap |
| `LICENSE`, `CREDITS.md` | terms, sources, and credit |

## Workshops and consulting

Energy Policy & Security Associates (EPS Associates) is available for workshops and in-house work that apply this analysis to an organization's own accounts and to the systems it depends on. The author's proprietary tools for that work are not in this folder and are not covered by its license. They are available under license.

Contact: https://eps-associates.com

## License and citation

The code is free to use, change, and share, including in commercial work, under the MIT license in `LICENSE`. Keep the copyright notice. The data keep the terms of their providers (`CREDITS.md`). The license grants no rights in the proprietary tools, in the name EPS Associates, or in the text and figures of the book.

To cite: M. Amin, *The Coupled World* (manuscript, 2026), Chapter 12, "Markets in the Loop."

## References

- Bohn, H. 1998. "The Behavior of U.S. Public Debt and Deficits." *Quarterly Journal of Economics* 113 (3): 949-963.
- Jordà, Ò., M. Schularick, and A. M. Taylor. 2017. "Macrofinancial History and the New Business Cycle Facts." *NBER Macroeconomics Annual 2016* 31: 213-263.
- Leeper, E. M. 1991. "Equilibria under 'Active' and 'Passive' Monetary and Fiscal Policies." *Journal of Monetary Economics* 27 (1): 129-147.
- Mauro, P., and J. Zhou. 2021. "r-g<0: Can We Sleep More Soundly?" *IMF Economic Review* 69 (1): 197-229.
- Mian, A., L. Straub, and A. Sufi. 2025. "A Goldilocks Theory of Fiscal Deficits." *American Economic Review* 115 (12): 4253-4291.

The chapter has the full list.
