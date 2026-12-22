#!/usr/bin/env python3
"""The debt and interest loop in eighteen advanced economies, 1870 to 2020.

    python eighteen_countries.py

Needs one download: the Jorda-Schularick-Taylor Macrohistory Database, release 6, from
https://www.macrohistory.net/database/ . Save the Excel file as data/JSTdatasetR6.xlsx.
Its license is CC BY-NC-SA 4.0 (non-commercial use, with credit, same terms); see CREDITS.md.

Prints every eighteen-country number in the section "The loop between public debt and
interest" (The Coupled World, Chapter 12), with Table 12.2, and writes out/cases.csv,
which book_figures.py uses for Figure 12.4.

Fixed before any outcome was looked at: a 20-year window, a 10-year horizon, a starting year
every five years from 1890 to 2010, the war years 1914-1920 and 1939-1947 left out. The three
other choices of window and horizon in Table 12.2 were added afterward as a check.
"""
from pathlib import Path
import sys
import numpy as np, pandas as pd, statsmodels.api as sm

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
SOURCE = HERE / "data" / "JSTdatasetR6.xlsx"


def load():
    if not SOURCE.exists():
        sys.exit("Download release 6 from https://www.macrohistory.net/database/ and save it as data/JSTdatasetR6.xlsx")
    j = pd.read_excel(SOURCE).sort_values(["iso", "year"]).reset_index(drop=True)
    by = j.groupby("iso")
    j["b"] = 100 * j.debtgdp                                        # public debt, percent of GDP
    j["balance"] = 100 * (j.revenue - j.expenditure) / j.gdp        # central government, interest included
    j["g"] = by.gdp.pct_change()                                    # growth in current prices, a fraction
    j["inflation"] = by.cpi.pct_change()
    j["real_growth"] = (j.rgdpmad * j["pop"]).groupby(j.iso).pct_change()
    j["b_last"] = by.b.shift(1)
    j["war"] = j.year.between(1914, 1920) | j.year.between(1939, 1947)
    # the record has no interest payments; the rate paid is taken as the 8-year average of the long-term rate
    rate_paid = by.ltrate.transform(lambda x: x.rolling(8, min_periods=5).mean())
    j["p"] = j.balance + rate_paid * j.b_last / 100 / (1 + j.g)     # primary balance, estimated
    return j


def auc(score, event):
    """Probability that a case with the event is ranked above a case without it."""
    s, e = np.asarray(score, float), np.asarray(event, bool)
    if e.all() or not e.any(): return np.nan
    rank = pd.Series(s).rank().values
    return (rank[e].sum() - e.sum() * (e.sum() + 1) / 2) / (e.sum() * (~e).sum())


def dummies(z, *cols):
    return [pd.get_dummies(z[c], prefix=c, drop_first=True, dtype=float) for c in cols]


def clustered(y, X, iso):
    return sm.OLS(y, sm.add_constant(X)).fit(cov_type="cluster", cov_kwds={"groups": iso.astype("category").cat.codes})


def cases(j, window, horizon, least):
    """One row for each country and starting year. The shortfall is rho* - rho. With the overall balance,
    which contains interest, that is -(g + rho_o), where rho_o is the response of the overall balance."""
    rows = []
    for iso, z in j.groupby("iso"):
        z = z.set_index("year")
        for t in range(1890, 2020 - horizon + 1, 5):
            past = z.loc[t - window + 1:t]; past = past[~past.war].dropna(subset=["balance", "b_last", "g", "real_growth"])
            ahead = z.loc[t + 1:t + horizon]
            if len(past) < least or len(ahead) < horizon or ahead.war.any() or pd.isna(z.b.get(t)) or pd.isna(z.b.get(t + horizon)): continue
            rho_o = sm.OLS(past.balance, sm.add_constant(past[["b_last", "real_growth"]])).fit().params["b_last"]
            rows.append((iso, t, -(past.g.mean() + rho_o), z.b[t + horizon] - z.b[t], 100 * ahead.inflation.max()))
    return pd.DataFrame(rows, columns=["iso", "start", "shortfall", "change", "highest_inflation"])


def main():
    j = load(); pct = lambda x, q: np.nanpercentile(x, q)

    print("1. Debt and the long-term rate: panel with country and year effects, short rate and inflation held fixed")
    z0 = j[~(j.year.between(1914, 1922) | j.year.between(1939, 1949))].assign(infl=100 * j.inflation).dropna(subset=["ltrate", "b", "stir", "infl"])
    z0 = z0[z0.infl.abs() < 50]
    for a, e in ((1990, 2020), (1950, 2020), (1870, 2020)):
        z = z0[z0.year.between(a, e)]
        m = clustered(z.ltrate, pd.concat([z[["b", "stir", "infl"]]] + dummies(z, "iso", "year"), axis=1), z.iso)
        print(f"   {a}-{e}: {100 * m.params['b']:.2f} basis points for one point of debt (s.e. {100 * m.bse['b']:.2f}), {len(z)} country-years")
    jp = j[(j.iso == "JPN") & (j.b >= 100)]
    print(f"   Japan, years with debt above GDP: {len(jp)}; average long-term rate {jp.ltrate.mean():.1f} percent")
    w = j.pivot(index="year", columns="iso", values="ltrate").diff()
    for a, e in ((1950, 1972), (1990, 2020)):
        c = w.loc[a:e].dropna(axis=1, thresh=int(0.8 * (e - a + 1))).corr().values
        print(f"   average correlation of yearly changes in long-term rates between countries, {a}-{e}: {np.nanmean(c[np.triu_indices_from(c, 1)]):.2f}")

    print("\n2. The fiscal response of the primary balance, country effects, standard errors clustered by country")
    for a, e in ((1950, 1989), (1990, 2020)):
        z = j[~j.war & j.year.between(a, e)].dropna(subset=["p", "b_last", "real_growth"])
        m = clustered(z.p, pd.concat([z[["b_last", "real_growth"]]] + dummies(z, "iso"), axis=1), z.iso)
        print(f"   {a}-{e}: {m.params['b_last']:+.3f} (s.e. {m.bse['b_last']:.3f})")

    print("\n3. Table 12.2: the shortfall over the window against the change in debt over the horizon")
    print("   ranges are 95 percent, from 2,000 resamples of countries")
    rng = np.random.default_rng(20261221); first = None
    for window, horizon, least in ((20, 10, 15), (15, 10, 12), (10, 5, 8), (20, 5, 15)):
        e = cases(j, window, horizon, least); first = e if first is None else first
        rise = 1.5 * horizon; isos = e.iso.unique(); groups = {i: x for i, x in e.groupby("iso")}
        gap = lambda x: x[x.shortfall > 0].change.mean() - x[x.shortfall <= 0].change.mean()
        A, D = [], []
        for _ in range(2000):
            s = pd.concat([groups[i] for i in rng.choice(isos, len(isos))]); A.append(auc(s.shortfall, s.change >= rise)); D.append(gap(s))
        up, no = e[e.shortfall > 0], e[e.shortfall <= 0]
        print(f"   {window} and {horizon:2d} years: {len(e)} cases, {100 * len(up) / len(e):.0f}% with a shortfall; change {up.change.mean():+.1f} after one, {no.change.mean():+.1f} after none; "
              f"difference {gap(e):.1f} ({pct(D, 2.5):.1f} to {pct(D, 97.5):.1f}); AUC {auc(e.shortfall, e.change >= rise):.2f} ({pct(A, 2.5):.2f} to {pct(A, 97.5):.2f})")
    e = first; e.round(6).to_csv(OUT / "cases.csv", index=False)
    print(f"   20 and 10: rises of 15 points or more followed {100 * (e[e.shortfall > 0].change >= 15).mean():.0f}% of the cases with a shortfall and {100 * (e[e.shortfall <= 0].change >= 15).mean():.0f}% of those without")
    for iso, t in (("USA", 2000), ("USA", 2005), ("JPN", 1990)):
        r = e[(e.iso == iso) & (e.start == t)].iloc[0]; print(f"   {iso} {t}: shortfall {r.shortfall:+.2f}, change in debt over ten years {r.change:+.1f}")

    print("\n4. What moved the ratio over ten years, by outcome (averages; points of GDP, then percent a year)")
    rows = []
    for r in e.itertuples():
        z = j[(j.iso == r.iso) & j.year.between(r.start + 1, r.start + 10)]
        growth, budget = (z.b_last * (1 / (1 + z.g) - 1)).sum(), -z.balance.sum()
        rows.append((r.change, growth, budget, r.change - growth - budget, z.balance.mean(), 100 * z.real_growth.mean(), 100 * z.inflation.mean()))
    d = pd.DataFrame(rows, columns=["change", "growth", "budget", "remainder", "balance", "real growth", "inflation"])
    down, up = (e.change <= -15) & (e.highest_inflation < 10), e.change >= 15
    print("   " + " " * 34 + "cases" + "".join(f"{c:>12s}" for c in d))
    for label, k in (("fell 15 or more, inflation below 10", down), ("rose 15 or more", up), ("all", up | True)):
        print(f"   {label:35s}{int(k.sum()):4d}" + "".join(f"{v:12.1f}" for v in d[k.values].mean()))


if __name__ == "__main__":
    main()
