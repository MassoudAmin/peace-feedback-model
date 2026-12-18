"""realtime_table_19_1.py
Table 19.1, logistic rows, with the death inputs as released.

The three logistic regressions of code/state_estimators.py (conflict history; history and recorded
deaths of the year and the year before; the inputs of the filters) are refitted on the four rolling
windows of code/estimator_ranking.py with the two death inputs replaced by what a forecaster had in
the predictor year (code/realtime_lib.py). Models, windows, at-risk sample, outcomes and scoring are
as shipped. Each row of the panel, fitting rows included, takes its inputs from its own year.

Printed for each version of the inputs: test AUC by window and its mean, onsets in the top tenth of
predicted risk, the gain over conflict history with a bootstrap interval (countries resampled with
replacement, the same draw in all four windows, 2,000 draws, as in code/precursor_ranking.py), and
the loss against release 26.1 with its interval. Then the at-risk rows before test onsets whose
inputs change.

Reads panels/panel2.csv, panels/pair_country_year.csv, panels/deaths_by_release.csv.
Run from the package root:  python3 code/realtime_table_19_1.py
"""
import sys, warnings, numpy as np, pandas as pd
sys.path.insert(0, 'code'); import realtime_lib as rl
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
warnings.filterwarnings('ignore')
WIN = [(2005, 2006, 2010), (2010, 2011, 2015), (2015, 2016, 2020), (2020, 2021, 2024)]
p = pd.read_csv('panels/panel2.csv').sort_values(['country', 'year']).reset_index(drop=True)
cs = sorted(p.country.unique()); years = rl.YEARS; C, T = len(cs), len(years); ci = {c: i for i, c in enumerate(cs)}
def grid(col):
    g = np.full((C, T), np.nan); g[p.country.map(ci).values, (p.year - 1991).values] = p[col].astype(float).values; return g
ON = grid('onset'); since46, ever46 = grid('since46'), grid('ever46')
X = np.stack([np.log1p(since46), np.log1p(ever46), grid('v2x_rule'), grid('v2x_polyarchy')], 2)
tt = np.arange(T)

def run(V, tr_end, lo, hi):
    """The three logistic rows of state_estimators.py for one window, death inputs from the cube V."""
    Y, L1 = V[:, tt, tt + 1], V[:, tt, tt]                                  # year t and year t-1, as known in year t
    TR = years <= tr_end; TE = (years >= lo) & (years <= hi)
    med = np.nanmedian(X[:, TR, :].reshape(-1, 4), axis=0); Xi = np.where(np.isnan(X), med, X)
    Xs = (Xi - Xi[:, TR, :].reshape(-1, 4).mean(0)) / Xi[:, TR, :].reshape(-1, 4).std(0)
    def logit(cols):
        F = np.stack(cols, 2); m = TR[None, :] & ~np.isnan(ON)
        return LogisticRegression(max_iter=2000).fit(F[m], ON[m]).predict_proba(F.reshape(-1, F.shape[2]))[:, 1].reshape(C, T)
    S = {'history': logit([since46, ever46]),
         'history + deaths': logit([since46, ever46, Y, L1]),
         'filter inputs': logit([Xs[:, :, 0], Xs[:, :, 1], Xs[:, :, 2], Xs[:, :, 3], Y, L1])}
    return S, TE[None, :] & ~np.isnan(ON)
def score(s, m):
    y = ON[m]; v = s[m]; k = max(1, int(round(0.1 * len(y)))); return roc_auc_score(y, v), int(y[np.argsort(-v)[:k]].sum()), int(y.sum())
def boot(pairs, n=2000, seed=20261218):
    """pairs: list over windows of (scores a, scores b, test mask). Interval of the mean over windows of AUC(a) - AUC(b)."""
    rng = np.random.default_rng(seed); out = []
    for _ in range(n):
        pick = rng.integers(0, C, C); v = []
        for a, b, m in pairs:
            mm = m[pick]; y = ON[pick][mm]
            if 0 < y.sum() < len(y): v.append(roc_auc_score(y, a[pick][mm]) - roc_auc_score(y, b[pick][mm]))
        out.append(np.mean(v))
    return np.percentile(out, [2.5, 97.5]), float(np.mean(np.array(out) > 0))

VERSIONS = [('recorded', 'release 26.1 (as published in the book)'), ('dyadic', 'annual-release rule, first 25-death year from the Dyadic Dataset (primary)'),
            ('strict', 'rule, strict panel-only first year'), ('lenient', 'rule, lenient panel-only first year'),
            ('vintage', 'releases as published for predictor years 2015-2024; the rule before 2015')]
res = {}
for v, label in VERSIONS:
    V = rl.cube(v); res[v] = [run(V, *w) for w in WIN]
res['snapshot'] = [None, None, run(rl.cube('snapshot', 2015), *WIN[2]), run(rl.cube('snapshot', 2020), *WIN[3])]
VERSIONS.append(('snapshot', 'as vintage, with the fitting rows all taken from the one release at the end of the fitting period (windows 3 and 4)'))
print('Table 19.1, logistic rows. Test windows 2006-2010, 2011-2015, 2016-2020, 2021-2024; onsets per window', [score(res['recorded'][k][0]['history'], res['recorded'][k][1])[2] for k in range(4)])
for v, label in VERSIONS:
    ws = [k for k in range(4) if res[v][k] is not None]
    print(f'\n== {label}')
    print(f"{'model':20s} {'mean AUC':>8s}   " + ' '.join(f'{f"{WIN[k][1]}-{str(WIN[k][2])[2:]}":>7s}' for k in ws) + f"   {'top tenth':>10s}   gain over history (95% interval; share of draws above zero)")
    for name in ['history', 'history + deaths', 'filter inputs']:
        sc = [score(res[v][k][0][name], res[v][k][1]) for k in ws]
        line = f'{name:20s} {np.mean([s[0] for s in sc]):8.3f}   ' + ' '.join(f'{s[0]:7.3f}' for s in sc) + f"   {f'{sum(s[1] for s in sc)} of {sum(s[2] for s in sc)}':>10s}"
        if name != 'history':
            (lo, hi), pos = boot([(res[v][k][0][name], res[v][k][0]['history'], res[v][k][1]) for k in ws])
            g = np.mean([s[0] for s in sc]) - np.mean([score(res[v][k][0]['history'], res[v][k][1])[0] for k in ws])
            line += f'   {g:+.3f} ({lo:+.3f} to {hi:+.3f}; {pos:.2f})'
        print(line)
    if v != 'recorded':
        for name in ['history + deaths', 'filter inputs']:
            d = np.mean([score(res['recorded'][k][0][name], res['recorded'][k][1])[0] - score(res[v][k][0][name], res[v][k][1])[0] for k in ws])
            (lo, hi), pos = boot([(res['recorded'][k][0][name], res[v][k][0][name], res[v][k][1]) for k in ws])
            print(f'   release 26.1 minus this version, {name}: {d:+.3f} ({lo:+.3f} to {hi:+.3f}; above zero in {pos:.2f} of draws)' + ('' if len(ws) == 4 else '   [windows 3 and 4 only]'))
# windows 3 and 4 alone, for comparison with the releases as published
print('\n== Windows 3 and 4 only (test rows 2016-2024, 20 onsets): the windows for which releases as published exist')
for v, label in VERSIONS:
    out = []
    for name in ['history', 'history + deaths', 'filter inputs']:
        sc = [score(res[v][k][0][name], res[v][k][1]) for k in (2, 3)]; out.append(f'{name} {np.mean([s[0] for s in sc]):.3f} ({sum(s[1] for s in sc)} of {sum(s[2] for s in sc)})')
    print(f'{v:9s} ' + '; '.join(out))

# ---------------------------------------------------------------- rows whose inputs change
print('\n== Country-years whose death inputs change')
rec = rl.panel_columns('recorded')
for v in ['dyadic', 'strict', 'lenient', 'vintage']:
    q = rl.panel_columns(v); ch = (np.abs(q.ldeaths - rec.ldeaths) > 1e-9) | (np.abs(q.ldeaths_prev - rec.ldeaths_prev) > 1e-9)
    q = q.assign(changed=ch.values).merge(p[['country', 'year', 'onset']], on=['country', 'year'])
    te = q.year >= 2006
    print(f'{v:8s} country-years changed {int(q.changed.sum())} of {len(q)}; at-risk rows changed {int((q.changed & q.onset.notna()).sum())} of {int(q.onset.notna().sum())}; '
          f'rows before an onset changed {int((q.changed & (q.onset == 1)).sum())} of {int((q.onset == 1).sum())}; in the four test windows: at-risk rows {int((q.changed & q.onset.notna() & te).sum())}, rows before an onset {int((q.changed & (q.onset == 1) & te).sum())} of {int(((q.onset == 1) & te).sum())}')
print('\nAt-risk rows before test onsets (rows 2006-2024) whose inputs change under the primary version (deaths, not logs):')
d = rl.panel_columns('dyadic').merge(rec, on=['country', 'year'], suffixes=('', '_rec')).merge(p[['country', 'year', 'onset']], on=['country', 'year'])
vt = rl.panel_columns('vintage').rename(columns={'ldeaths': 'ld_v', 'ldeaths_prev': 'ldp_v'}); d = d.merge(vt, on=['country', 'year'])
d = d[(d.onset == 1) & (d.year >= 2006) & ((np.abs(d.ldeaths - d.ldeaths_rec) > 1e-9) | (np.abs(d.ldeaths_prev - d.ldeaths_prev_rec) > 1e-9) | (np.abs(d.ld_v - d.ldeaths_rec) > 1e-9) | (np.abs(d.ldp_v - d.ldeaths_prev_rec) > 1e-9))]
e = lambda x: int(round(np.expm1(x)))
print(f"{'country':28s} {'row':>4s} {'onset':>5s}   deaths in t-1, t:  release 26.1    rule (Dyadic)    release of year t")
for r in d.itertuples():
    rv = f'{e(r.ldp_v):4d},{e(r.ld_v):4d}' if r.year >= 2015 else '   (none)'
    print(f'{r.country:28s} {r.year:4d} {r.year + 1:5d}                      {e(r.ldeaths_prev_rec):4d},{e(r.ldeaths_rec):4d}        {e(r.ldeaths_prev):4d},{e(r.ldeaths):4d}        {rv}')
