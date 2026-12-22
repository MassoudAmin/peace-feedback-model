# Credits and terms

## Covered by the MIT license

The code in this folder: `index.html`, `us_loop.py`, `eighteen_countries.py`, and `book_figures.py`.

## Data included here

| File | Source | Terms |
|---|---|---|
| `data/fred_annual.csv` | FRED, Federal Reserve Bank of St. Louis: FYPUGDA188S, FYFSGDA188S, FYGDP, FYOINT (through 2014), GDPCA. The series come from the Office of Management and Budget and the Bureau of Economic Analysis. | U.S. government series; cite FRED and the source |
| `data/cbo_actuals_extract.csv` | Congressional Budget Office, https://github.com/US-CBO/eval-projections: actual debt, net interest, and GDP, fiscal 1984 to 2025 | Cite the Congressional Budget Office |
| `data/ten_year_yield.csv` | Federal Reserve Board, H.15, ten-year constant maturity, from the copy at https://github.com/datasets/bond-yields-us-10y | Cite the Federal Reserve Board |
| `data/one_year_yield.csv` | Federal Reserve Bank of New York, Treasury term premia file: the fitted one-year yield (ACMY01) of the model of Adrian, Crump, and Moench (2013). An extract of one column, taken from a public copy that ends in July 2026. | © 2026 Federal Reserve Bank of New York. Content from the New York Fed subject to the Terms of Use at newyorkfed.org. |
| `data/cpi.csv` | Consumer price index from Robert Shiller's monthly file, from the copy at https://github.com/datasets/s-and-p-500 | Cite Robert Shiller |

`out/us_record.csv` is computed from these files.

## Data to download

The eighteen-country record is the Jordà-Schularick-Taylor Macrohistory Database, release 6, https://www.macrohistory.net/database/. Its license is Creative Commons Attribution-NonCommercial-ShareAlike 4.0. Read it before you use the file. It allows non-commercial use with credit, and anything shared that is built on the data has to carry the same terms. For paid work, ask its authors first.

`out/eighteen_countries_output.txt` is computed from that database and is shared under the same license, CC BY-NC-SA 4.0. Files that `eighteen_countries.py` and `book_figures.py` write from it, `out/cases.csv` and `out/figure_12_4.png`, are not included.

Cite: Jordà, Ò., M. Schularick, and A. M. Taylor. 2017. "Macrofinancial History and the New Business Cycle Facts." In *NBER Macroeconomics Annual 2016*, vol. 31, edited by M. Eichenbaum and J. A. Parker. Chicago: University of Chicago Press. Release 6, consulted December 21, 2026.

## Credit for the method

The debt accounting is standard in public finance. The regression of the primary balance on debt is from Bohn (1998), and the active and passive fiscal regimes are from Leeper (1991). The term for the lenders' response is the sensitivity φ of Mian, Straub, and Sufi (2025). Chapter 12 puts these together as one feedback loop, applies the stability test of Chapter 8 to it, measures each term, and sets the result against what debt did over the following ten years.

## What the license does not grant

The MIT license applies to the code listed above and to nothing else. It grants no rights in the author's proprietary tools, in the names Energy Policy & Security Associates and EPS Associates, or in the text and figures of *The Coupled World*. Later versions may be released under other terms.
