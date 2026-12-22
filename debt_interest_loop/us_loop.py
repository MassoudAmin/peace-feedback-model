#!/usr/bin/env python3
"""The debt and interest loop of the United States, fiscal years 1948 to 2025.

    python us_loop.py

Reads data/ only; no download is needed. Prints every U.S. number in the section
"The loop between public debt and interest" (The Coupled World, Chapter 12) and writes
out/us_record.csv and out/us_rolling_response.csv.

Notation, as in the book:
    b    debt held by the public, percent of GDP
    r    average interest rate paid on the debt, percent (net interest / last year's debt)
    g    growth of GDP in current dollars, percent
    p    primary balance, percent of GDP
    rho  fiscal response: change in p for one more point of b (Bohn 1998)
    rho* required response, equation (12.6): (r - g) + b * dr/db
A departure of b from its path is multiplied each year by 1 + rho* - rho, equation (12.5).
It dies out when rho* < rho < rho* + 2. Every multiplier measured here is positive, so the
test comes down to rho > rho*.
"""
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm
from statsmodels.tsa.filters.hp_filter import hpfilter

HERE = Path(__file__).resolve().parent
DATA, OUT = HERE / "data", HERE / "out"
OUT.mkdir(exist_ok=True)
LENDERS = 3.0      # dr/db: basis points on the rate for one more point of debt (studies: 2 to 4)


def required_response(b, r_minus_g, lenders=LENDERS):
    """Equation (12.6). Inputs in percent and basis points; the answer is per year."""
    return (r_minus_g + lenders / 100 * b) / 100


def multiplier_with_lag(b, r_minus_g, rho, speed, share, lenders=LENDERS):
    """Yearly multiplier when the rate paid closes the share `speed` of its gap each year and `share` of a
    change in market rates gets through in the end. The state is (departure of debt, departure of the rate)."""
    b, rg, m = b / 100, r_minus_g / 100, lenders / 100
    F = np.array([[1 + rg - rho + b * speed * share * m, b * (1 - speed)], [speed * share * m, 1 - speed]])
    return np.abs(np.linalg.eigvals(F)).max()


def stable_range(b, r_minus_g, speed, share):
    """The two limits on rho between which a departure dies out, by bisection."""
    stable = lambda x: multiplier_with_lag(b, r_minus_g, x, speed, share) < 1
    ends = []
    for out in (-1.0, 4.0):
        inside = 1.0
        for _ in range(60):
            mid = (inside + out) / 2
            inside, out = (mid, out) if stable(mid) else (inside, mid)
        ends.append(inside)
    return ends


def fiscal_year(monthly):
    """Fiscal-year averages: October to September from 1977, July to June before."""
    m = monthly.dropna()
    year = np.where(m.index.year >= 1977, m.index.year + (m.index.month >= 10), m.index.year + (m.index.month >= 7))
    return m.groupby(year).mean()[m.groupby(year).count() >= 9]


def monthly(name, col):
    s = pd.read_csv(DATA / name, parse_dates=["date"]).set_index("date")[col]
    s.index = s.index.to_period("M").to_timestamp()
    return s


def us_record():
    fred = pd.read_csv(DATA / "fred_annual.csv", index_col="year")
    cbo = pd.read_csv(DATA / "cbo_actuals_extract.csv", index_col="fiscal_year")
    f = pd.DataFrame({"b": fred.debt_pct_gdp, "balance": fred.balance_pct_gdp, "gdp": fred.gdp_bn})
    f.loc[1984:2025, "gdp"] = cbo.gdp_bn                                 # CBO actuals from 1984
    f.loc[1984:2025, "b"] = 100 * cbo.debt_bn / cbo.gdp_bn
    interest = (fred.net_interest_mn / 1000).where(f.index <= 2014, cbo.net_interest_bn.reindex(f.index))
    f = f.loc[1940:2025].copy(); interest = interest.loc[1940:2025]
    f["interest"] = 100 * interest / f.gdp
    f["p"] = f.balance + f.interest
    f["r"] = 100 * interest / (f.b * f.gdp / 100).shift(1)
    f["g"] = 100 * f.gdp.pct_change()
    f["y1"] = fiscal_year(monthly("one_year_yield.csv", "rate"))
    f["y10"] = fiscal_year(monthly("ten_year_yield.csv", "rate"))
    cpi = monthly("cpi.csv", "cpi")
    f["real_growth"] = f.g - fiscal_year(100 * (cpi / cpi.shift(12) - 1))
    cycle, _ = hpfilter(np.log(fred.real_gdp_bn.loc[1929:2025]), lamb=100)
    f["gap"] = 100 * cycle.reindex(f.index)                              # Hodrick-Prescott output gap, percent
    f["korea"] = f.index.isin([1951, 1952, 1953]).astype(float)
    return f


def ols(y, X, lags):
    return sm.OLS(y, sm.add_constant(X), missing="drop").fit(cov_type="HAC", cov_kwds={"maxlags": lags})


def response(f, first, last, drop=()):
    """Bohn's regression: p on last year's b and the output gap, Newey-West standard error."""
    X = pd.DataFrame({"b_last": f.b.shift(1), "gap": f.gap})
    if first <= 1953: X["korea"] = f.korea
    keep = [t for t in range(first, last + 1) if t not in drop]
    m = ols(f.p.loc[keep], X.loc[keep], 2)
    return m.params["b_last"], m.bse["b_last"]


def response_real_growth(f, first, last):
    X = pd.DataFrame({"b_last": f.b.shift(1), "growth": f.real_growth})
    for t in (2009, 2010, 2020, 2021):
        if first <= t <= last: X[f"y{t}"] = (X.index == t).astype(float)
    m = ols(f.p.loc[first:last], X.loc[first:last], 2)
    return m.params["b_last"], m.bse["b_last"]


def break_test(f, draws=400, seed=20261221):
    """Sup-F for one break in the constant and in rho at an unknown date, 15 percent trimmed at each end;
    p-value from a wild bootstrap with the regressors held fixed."""
    w = f.loc[1948:2025]
    X = sm.add_constant(pd.DataFrame({"b_last": f.b.shift(1), "gap": f.gap, "korea": f.korea}).loc[1948:2025]).values
    n = len(w); dates = range(int(0.15 * n), int(0.85 * n))
    ssr = lambda y, Z: float(((y - Z @ np.linalg.lstsq(Z, y, rcond=None)[0]) ** 2).sum())
    broken = {k: np.column_stack([X, X[:, 1] * (np.arange(n) >= k), (np.arange(n) >= k).astype(float)]) for k in dates}
    def sup(y):
        r0 = ssr(y, X)
        return max(((r0 - ssr(y, Z)) / 2 / (ssr(y, Z) / (n - Z.shape[1])), k) for k, Z in broken.items())
    y = w.p.values; F, k = sup(y)
    fit = X @ np.linalg.lstsq(X, y, rcond=None)[0]; e = y - fit; rng = np.random.default_rng(seed)
    return F, int(w.index[k]), float(np.mean([sup(fit + e * rng.standard_normal(n))[0] >= F for _ in range(draws)]))


def main():
    f = us_record()
    f[["b", "p", "r", "g", "gap", "korea", "interest", "gdp", "y1", "y10"]].round(6).to_csv(OUT / "us_record.csv", index_label="year")
    last = f.loc[2025]

    print("1. Equation (12.4) against the record, 1949 to 2025")
    fitted = f.b.shift(1) * (1 + f.r / 100) / (1 + f.g / 100) - f.p
    d, dh = (f.b - f.b.shift(1)).loc[1949:], (fitted - f.b.shift(1)).loc[1949:]
    print(f"   share of the variance of yearly changes in b that the identity gives: {1 - ((d - dh) ** 2).sum() / ((d - d.mean()) ** 2).sum():.2f}")
    print("   the rest is other means of financing and small differences between sources")

    print("\n2. The lag from market rates to the rate paid, 1962 to 2025: partial adjustment")
    coef = {}
    for label, cols in (("one-year and ten-year yields", ["y1", "y10"]), ("one-year yield only", ["y1"]), ("ten-year yield only", ["y10"])):
        m = ols(f.r.loc[1962:2025], pd.DataFrame({"r_last": f.r.shift(1)}).join(f[cols]).loc[1962:2025], 3)
        lam, k = 1 - m.params["r_last"], m.params[cols].sum(); coef[label] = (lam, k)
        print(f"   {label:30s} share of the gap closed each year {lam:.2f} (s.e. {m.bse['r_last']:.3f}); long-run pass-through {k / lam:.2f}")
    lam, k = coef["one-year and ten-year yields"]
    print("   one added percentage point on market rates at 2025 debt:")
    for label, share in (("first year", k), ("third year", k * (1 - (1 - lam) ** 3) / lam), ("in the end", k / lam)):
        print(f"      {label:11s} {share * last.b / 100:.2f} percent of GDP, ${share * last.b / 1e4 * last.gdp:.0f} billion a year")

    print("\n3. The fiscal response rho (Bohn 1998)")
    crisis = (2009, 2010, 2011, 2012, 2020, 2021)
    for label, v in (("1948-2000, output gap", response(f, 1948, 2000)), ("1948-2000, real growth", response_real_growth(f, 1948, 2000)),
                     ("2001-2025, output gap", response(f, 2001, 2025)), ("2001-2025, real growth", response_real_growth(f, 2001, 2025)),
                     ("2001-2025 without 2009-12, 2020-21", response(f, 2001, 2025, crisis))):
        print(f"   {label:36s} {v[0]:+.3f} (s.e. {v[1]:.3f})")
    F, year, pval = break_test(f)
    print(f"   one break at an unknown date: sup-F {F:.1f}, at {year}, bootstrap p {'below 0.01' if pval < 0.01 else f'{pval:.2f}'}")
    roll = pd.Series({e: response(f, e - 24, e)[0] for e in range(1972, 2026)}, name="rho")
    roll.round(6).to_csv(OUT / "us_rolling_response.csv", index_label="last_year")
    print(f"   rolling 25-year windows: highest {roll.max():+.2f} ({roll.idxmax()}), then {roll[2012]:+.2f} by 2012")

    print(f"\n4. Table 12.1 (lenders add {LENDERS:.0f} basis points for each point of debt)")
    early, late = response(f, 1948, 2000), response(f, 2001, 2025)
    avg = lambda a, z: (f.b.loc[a:z].mean(), (f.r - f.g).loc[a:z].mean())
    print(f"   {'':44s}{'r-g':>6s}{'b':>5s}{'rho*':>8s}{'rho':>8s}{'shortfall':>11s}   95% band")
    for label, (b, rg), (rho, se) in (("1948-1980, averages", avg(1948, 1980), early), ("1981-2000, averages", avg(1981, 2000), early),
                                      ("2001-2025, averages", avg(2001, 2025), late), ("Fiscal 2025, rate paid", (last.b, last.r - last.g), late),
                                      ("Fiscal 2025, repriced at 5%, growth 4.5%", (last.b, 0.5), late), ("The same, with the 1948-2000 rho", (last.b, 0.5), early)):
        need = required_response(b, rg); s = need - rho
        print(f"   {label:44s}{rg:+6.1f}{b:5.0f}{need:+8.3f}{rho:+8.3f}{s:+11.3f}   {s - 1.96 * se:+.3f} to {s + 1.96 * se:+.3f}")
    need = required_response(last.b, 0.5)
    print(f"   tightening required for each added ten points of debt, repriced case: {10 * need:.2f} percent of GDP, ${need * 0.1 * last.gdp:.0f} billion a year")
    s = required_response(last.b, last.r - last.g) - late[0]
    dbl = lambda x: np.log(2) / np.log(1 + x)
    print(f"   years for a departure to double at fiscal 2025 values: {dbl(s):.1f}; at the ends of the band {dbl(s - 1.96 * late[1]):.0f} and {dbl(s + 1.96 * late[1]):.1f}")

    print(f"   with the lag of part 2 and its long-run pass-through: {dbl(multiplier_with_lag(last.b, last.r - last.g, late[0], lam, k / lam) - 1):.1f}")
    print("   limits on rho between which a departure dies out, fiscal 2025 values, by the share of the gap closed each year:")
    for speed in (0.05, lam, 0.95):
        low, high = stable_range(last.b, last.r - last.g, speed, k / lam)
        print(f"      {speed:.2f}: {low:.4f} to {high:.3f}")
    print("   the lag leaves the lower limit where it is and moves the upper one")

    print("\n5. Debt and yield side by side (fiscal-year averages)")
    print(f"   1981: debt {f.b[1981]:.1f} percent of GDP, ten-year yield {f.y10[1981]:.1f} percent.  2020: {f.b[2020]:.1f} and {f.y10[2020]:.1f}")
    print(f"   2000 to 2025: debt from {f.b[2000]:.0f} to {f.b[2025]:.0f} percent of GDP; primary balance averaged {f.p.loc[2001:2025].mean():.1f}")


if __name__ == "__main__":
    main()
