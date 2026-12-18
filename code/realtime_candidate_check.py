"""realtime_candidate_check.py
The last test window with the counts a forecaster could hold in January of the outcome year.

The annual-release rule grants the forecaster the GED release that covers the predictor year t. That
release appears in the middle of year t+1. In January of t+1 the forecaster held two things:
  - the GED release that covers year t-1, and
  - from 2020 for the whole world, the UCDP Candidate Events file for year t, which publishes events
    month by month whatever the pair's annual total (so small counts of pairs that have not reached 25
    deaths are in it), with a status flag for events still under review.
This script reruns the three logistic rows of Table 19.1 for the last window (fit through 2020, test
rows 2021-2024, eleven onsets) with, for the test rows,
    deaths of year t    from the Candidate file of year t (all events, or only events flagged Clear)
    deaths of year t-1  from the GED release whose last data year is t-1
and the fitting rows as in the vintage version of code/realtime_lib.py.

panels/candidate_country_year.csv holds the state-based deaths by country in the January-December
Candidate files of 2020-2024 (GEDEvent_v20_01_20_12.csv to GEDEvent_v24_01_24_12.csv,
ucdp.uu.se/downloads/candidateged/): cand_all, all events; cand_clear, events with code_status Clear.
Reads that file and the realtime panels. Run from the package root:  python3 code/realtime_candidate_check.py
"""
import sys, warnings, numpy as np, pandas as pd
sys.path.insert(0, 'code'); import realtime_lib as rl
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
warnings.filterwarnings('ignore')
p = pd.read_csv('panels/panel2.csv').sort_values(['country', 'year']).reset_index(drop=True)
cs = rl.countries(); years = rl.YEARS; C, T = len(cs), len(years); ci = {c: i for i, c in enumerate(cs)}; tt = np.arange(T)
def grid(col):
    g = np.full((C, T), np.nan); g[p.country.map(ci).values, (p.year - 1991).values] = p[col].astype(float).values; return g
ON = grid('onset'); since46, ever46 = grid('since46'), grid('ever46')
X = np.stack([np.log1p(since46), np.log1p(ever46), grid('v2x_rule'), grid('v2x_polyarchy')], 2)
TR = years <= 2020; TE = years >= 2021; m_te = TE[None, :] & ~np.isnan(ON)
med = np.nanmedian(X[:, TR, :].reshape(-1, 4), axis=0); Xi = np.where(np.isnan(X), med, X)
Xs = (Xi - Xi[:, TR, :].reshape(-1, 4).mean(0)) / Xi[:, TR, :].reshape(-1, 4).std(0)
cand = pd.read_csv('panels/candidate_country_year.csv')
def inputs(version):
    """Y (year t) and L1 (year t-1) for every row."""
    base = 'vintage' if version.startswith('cand') else version
    V = rl.cube(base); Y, L1 = V[:, tt, tt + 1].copy(), V[:, tt, tt].copy()
    if version.startswith('cand'):
        col = 'cand_all' if version == 'cand_all' else 'cand_clear'
        Vv = rl.cube('vintage')
        for yr in range(2021, 2025):
            t = yr - 1991; q = cand[cand.year == yr].set_index('country')[col].reindex(cs).fillna(0).values
            Y[:, t] = np.log1p(q)                                      # year t from the Candidate file of year t
            L1[:, t] = Vv[:, t - 1, t]                                 # year t-1 from the release whose last data year is t-1
    return Y, L1
def scores(Y, L1):
    def logit(cols):
        F = np.stack(cols, 2); m = TR[None, :] & ~np.isnan(ON)
        return LogisticRegression(max_iter=2000).fit(F[m], ON[m]).predict_proba(F.reshape(-1, F.shape[2]))[:, 1].reshape(C, T)
    return {'history': logit([since46, ever46]), 'history + deaths': logit([since46, ever46, Y, L1]),
            'filter inputs': logit([Xs[:, :, 0], Xs[:, :, 1], Xs[:, :, 2], Xs[:, :, 3], Y, L1])}
def score(s):
    y = ON[m_te]; v = s[m_te]; k = max(1, int(round(0.1 * len(y)))); return roc_auc_score(y, v), int(y[np.argsort(-v)[:k]].sum()), int(y.sum())
def boot(a, b, n=2000, seed=20261218):
    rng = np.random.default_rng(seed); out = []
    for _ in range(n):
        pick = rng.integers(0, C, C); mm = m_te[pick]; y = ON[pick][mm]
        if 0 < y.sum() < len(y): out.append(roc_auc_score(y, a[pick][mm]) - roc_auc_score(y, b[pick][mm]))
    return np.percentile(out, [2.5, 97.5])
print('Last window: fit on rows through 2020, test rows 2021-2024 (onsets of 2022-2025)')
print(f"{'death inputs':78s} {'history':>8s} {'+ deaths':>15s} {'gain (95%)':>26s} {'filter inputs':>15s}")
LAB = [('recorded', 'release 26.1 (as published)'), ('dyadic', 'annual-release rule (Dyadic)'), ('vintage', 'releases as published: years t and t-1 from the release that covers year t'),
       ('cand_clear', 'January of t+1: year t from the Candidate file (Clear events), t-1 from its release'), ('cand_all', 'January of t+1: year t from the Candidate file (all events), t-1 from its release')]
for v, lab in LAB:
    S = scores(*inputs(v)); h, d, f = score(S['history']), score(S['history + deaths']), score(S['filter inputs']); lo, hi = boot(S['history + deaths'], S['history'])
    print(f'{lab:78s} {h[0]:8.3f} {f"{d[0]:.3f} ({d[1]} of {d[2]})":>15s} {f"{d[0] - h[0]:+.3f} ({lo:+.3f} to {hi:+.3f})":>26s} {f"{f[0]:.3f} ({f[1]} of {f[2]})":>15s}')
# what the Candidate files held on the test rows
r = p[(p.year >= 2021) & p.onset.notna()][['country', 'year', 'onset']].merge(cand, on=['country', 'year'], how='left').fillna({'cand_all': 0, 'cand_clear': 0})
D26 = rl.deaths('recorded'); Dr = rl.deaths('dyadic'); Dv = rl.deaths('vintage')
r['r26'] = [D26[ci[c], y - 1991, y - 1990] for c, y in zip(r.country, r.year)]; r['rule'] = [Dr[ci[c], y - 1991, y - 1990] for c, y in zip(r.country, r.year)]; r['rel'] = [Dv[ci[c], y - 1991, y - 1990] for c, y in zip(r.country, r.year)]
print(f'\nAt-risk test rows 2021-2024: {len(r)}. Rows with any state-based deaths in year t: release 26.1 {int((r.r26 > 0).sum())}; rule {int((r.rule > 0).sum())}; release of year t {int((r.rel > 0).sum())}; Candidate, Clear events {int((r.cand_clear > 0).sum())}; Candidate, all events {int((r.cand_all > 0).sum())}')
print('Rows before the eleven test onsets, deaths of year t:')
print(f"   {'country':24s} row   release 26.1   rule   release of year t   Candidate Clear   Candidate all")
for q in r[r.onset == 1].itertuples(): print(f'   {q.country:24s} {q.year}   {int(q.r26):10d} {int(q.rule):6d} {int(q.rel):19d} {int(q.cand_clear):17d} {int(q.cand_all):15d}')

# ---------------------------------------------------------------- four-window means with the Candidate counts in the last window
WIN = [(2005, 2006, 2010), (2010, 2011, 2015), (2015, 2016, 2020), (2020, 2021, 2024)]
def window(version, tr_end, lo, hi):
    Y, L1 = inputs(version); tr = years <= tr_end; te = ((years >= lo) & (years <= hi))[None, :] & ~np.isnan(ON)
    def logit(cols):
        F = np.stack(cols, 2); m = tr[None, :] & ~np.isnan(ON)
        return LogisticRegression(max_iter=2000).fit(F[m], ON[m]).predict_proba(F.reshape(-1, F.shape[2]))[:, 1].reshape(C, T)
    md = np.nanmedian(X[:, tr, :].reshape(-1, 4), axis=0); xi = np.where(np.isnan(X), md, X); xs = (xi - xi[:, tr, :].reshape(-1, 4).mean(0)) / xi[:, tr, :].reshape(-1, 4).std(0)
    out = []
    for cols in ([since46, ever46, Y, L1], [xs[:, :, 0], xs[:, :, 1], xs[:, :, 2], xs[:, :, 3], Y, L1]):
        s = logit(cols); y = ON[te]; v = s[te]; k = max(1, int(round(0.1 * len(y)))); out.append((roc_auc_score(y, v), int(y[np.argsort(-v)[:k]].sum())))
    return out
print('\nFour-window means (the Candidate files change only the test rows 2021-2024; windows 1 to 3 as in the vintage version)')
for v, lab in [('recorded', 'release 26.1'), ('dyadic', 'rule (Dyadic)'), ('vintage', 'releases as published'), ('cand_clear', 'Candidate file, Clear events, in the last window'), ('cand_all', 'Candidate file, all events, in the last window')]:
    r_ = [window(v, *w) for w in WIN]
    print(f'{lab:50s} history + deaths {np.mean([x[0][0] for x in r_]):.3f} ({sum(x[0][1] for x in r_)} of 58), by window ' + ' '.join(f'{x[0][0]:.3f}' for x in r_) + f';   filter inputs {np.mean([x[1][0] for x in r_]):.3f} ({sum(x[1][1] for x in r_)} of 58)')
