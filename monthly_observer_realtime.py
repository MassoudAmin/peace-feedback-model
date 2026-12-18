"""monthly_observer_realtime.py
The UCDP rows of the monthly observer (Table 19.2), with the death record as released.

code/monthly_observer.py compares eight models on the country-month panel. Four of them need only
UCDP data and the yearly covariates:
    L0  logistic regression, conflict history
    L1  + institutional levels
    L2  + UCDP monthly deaths (state-based over 1, 3, 12 and 24 months; other types over 3 and 12)
    F1  Tobit Kalman filter on state-based deaths, one sensor
These are rerun here exactly as shipped (same panel, outcome, at-risk rule, windows, horizons, fits),
with one change when RULE is not "recorded": every death input is what was on record in the predictor
month (code/realtime_monthly_lib.py). For the regression that means the sums over the last 1, 3, 12
and 24 months as known in that month. For the filter it means that the filtered state of month m is
computed from the monthly series as it stood in month m, and the filter's parameters are fitted on
the series as it stood in the last fitting month. The other four models of monthly_observer.py use
ACLED counts or food prices and are not rerun.

Usage, from the package root:  python3 code/monthly_observer_realtime.py [recorded|month|year]
With "recorded" the four rows reproduce outputs/monthly_observer_output.txt.
Reads panels/monthly_panel_ucdp.csv and panels/pre_entry_events.csv.
"""
import warnings, sys, numpy as np, pandas as pd
from scipy.optimize import minimize
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score
sys.path.insert(0, 'code'); import realtime_monthly_lib as ml
warnings.filterwarnings('ignore'); rng = np.random.default_rng(0)
RULE = sys.argv[1] if len(sys.argv) > 1 else 'month'
K = ml.Known(RULE)
d = pd.read_csv('panels/monthly_panel_ucdp.csv')
countries = sorted(d.country.unique()); months = sorted(d.ym.unique()); C, T = len(countries), len(months)
G = lambda col: d.pivot(index='country', columns='ym', values=col).reindex(index=countries, columns=months).values.astype(float)
sb, ns, os_ = [G(c) for c in ['sb', 'ns', 'os']]
cov = np.stack([G(c) for c in ['since46', 'ever46', 'v2x_rule', 'v2x_polyarchy']], 2)
cov[:, :, 0] = np.log1p(cov[:, :, 0]); cov[:, :, 1] = np.log1p(cov[:, :, 1])
yearv = np.array([int(m[:4]) for m in months]); mi = {m: i for i, m in enumerate(months)}

def roll(x, k):                                   # as shipped: sum over months t-k+1..t; nan until k months exist
    c = np.cumsum(np.nan_to_num(x), 1); out = c.copy(); out[:, k:] = c[:, k:] - c[:, :-k]; out[:, :k - 1] = np.nan
    bad = np.cumsum(np.isnan(x), 1); b = bad.copy(); b[:, k:] = bad[:, k:] - bad[:, :-k]
    out[b > 0] = np.nan; return out
def known(kinds, k):                              # the same sum on the record of the predictor month
    out = K.known(kinds, k); out[:, :k - 1] = np.nan; return out
# outcome and sample: release 26.1, as shipped
s12 = roll(sb, 12)
at_risk = np.zeros((C, T), bool); at_risk[:, 23:] = (s12[:, 23:] < 25) & (s12[:, 11:-12] < 25)
def target(h):
    y = np.full((C, T), np.nan)
    for t in range(T - h):
        y[:, t] = (s12[:, t + 1:t + h + 1].max(1) >= 25).astype(float)
    y[~at_risk] = np.nan; return y
episode = np.zeros((C, T), bool); episode[:, 1:] = at_risk[:, :-1] & (s12[:, 1:] >= 25)
silent = at_risk & (s12 == 0)
L = np.log1p
U = np.stack([L(known(['sb'], 1)), L(known(['sb'], 3)), L(known(['sb'], 12)), L(known(['sb'], 24)), L(known(['ns', 'os'], 3)), L(known(['ns', 'os'], 12))], 2)
U = np.nan_to_num(U)
if RULE == 'recorded':
    U0 = np.nan_to_num(np.stack([L(sb), L(roll(sb, 3)), L(s12), L(roll(sb, 24)), L(roll(ns + os_, 3)), L(roll(ns + os_, 12))], 2)); assert np.allclose(U, U0)

# ------------------------------------------------------------------ Tobit Kalman filter, one sensor (the shipped filter with K = 1)
def unpack(th):
    return 1 / (1 + np.exp(-th[0])), np.exp(th[1]), th[2], th[3:7], np.exp(th[7])       # phi, q, a0, a, r   (c = 0, l = 1 for the death sensor)
def run(th, Y, covz, t1, want=False):
    """Filter months 0..t1-1 of the series Y (units x months). Returns the negative log-likelihood, or filtered means and variances."""
    phi, q, a0, a, r = unpack(th); n = Y.shape[0]
    mu = a0 + covz @ a
    m = mu[:, 0].copy(); P = np.full(n, q / max(1 - phi ** 2, 1e-3)); ll = 0.0
    M = np.zeros((n, t1)); V = np.zeros((n, t1))
    for t in range(t1):
        if t > 0:
            m = mu[:, t] + phi * (m - mu[:, t]); P = phi ** 2 * P + q
        y = Y[:, t]; ok = ~np.isnan(y)
        if ok.any():
            hm = m; S = P + r
            pos = ok & (y > 0); zero = ok & ~pos
            mn, Pn = m.copy(), P.copy()
            if pos.any():
                Kg = P[pos] / S[pos]; e = y[pos] - hm[pos]
                mn[pos] = m[pos] + Kg * e; Pn[pos] = (1 - Kg) * P[pos]
                ll += np.sum(-0.5 * (np.log(2 * np.pi * S[pos]) + e ** 2 / S[pos]))
            if zero.any():
                b = -1.0 / np.sqrt(r); s = np.sqrt(1 + b ** 2 * P[zero]); eta = (b * m[zero]) / s
                lam = np.exp(norm.logpdf(eta) - norm.logcdf(eta))
                mn[zero] = m[zero] + P[zero] * b * lam / s
                Pn[zero] = np.maximum(P[zero] - P[zero] ** 2 * b ** 2 / s ** 2 * lam * (eta + lam), 1e-6)
                ll += np.sum(norm.logcdf(eta))
            m, P = mn, Pn
        M[:, t] = m; V[:, t] = P
    return (M, V) if want else -ll
def fit_filter(Y, covz, t1, th0, maxfun):
    f = lambda th: run(th, Y, covz, t1) / 1e4
    return minimize(f, th0, method='L-BFGS-B', options=dict(maxiter=200, maxfun=maxfun)).x
def filter_as_known(th, covz):
    """Filtered mean and variance for every month, each from the monthly series as it stood in that month."""
    M, V = run(th, L(sb), covz, T, want=True)                                   # release 26.1
    if RULE == 'recorded': return M, V
    q = K.q[K.q.kind == 1]; cidx = q.country.map(K.ci).values; m0 = q.ym.map(K.mi).values; e = q.e.values
    for t in range(T):
        hit = (m0 <= t) & (e > t)                                               # events not yet on record in month t
        if not hit.any(): continue
        cc = np.unique(cidx[hit]); Y = L(K.record_at(['sb'], t)[cc])            # the series of those countries as on record in month t
        Mt, Vt = run(th, Y, covz[cc], t + 1, want=True); M[cc, t] = Mt[:, -1]; V[cc, t] = Vt[:, -1]
    return M, V

# ------------------------------------------------------------------ evaluation over windows, as shipped
def auc(p, y, rows):
    k = rows & ~np.isnan(y) & ~np.isnan(p)
    return roc_auc_score(y[k], p[k]) if k.sum() > 0 and 0 < y[k].sum() < k.sum() else np.nan
def logit(X, y, tr):
    k = tr & ~np.isnan(y); sc = StandardScaler().fit(X[k]); mdl = LogisticRegression(max_iter=3000, C=1.0).fit(sc.transform(X[k]), y[k])
    return mdl.predict_proba(sc.transform(X.reshape(-1, X.shape[2])))[:, 1].reshape(C, T)
WINDOWS = [(2005, 2006, 2010), (2010, 2011, 2015), (2015, 2016, 2020), (2020, 2021, 2025)]
HOR = [3, 6, 12]; NAMES = ['L0 history', 'L1 + institutions', 'L2 + UCDP monthly deaths', 'F1 Tobit filter, deaths']
res = {h: {n: [] for n in NAMES} for h in HOR}; sil = {h: {n: [] for n in NAMES} for h in HOR}
counts = []; keep = {h: [] for h in HOR}; th1 = None
for (tr_end, lo, hi) in WINDOWS:
    t1 = mi[f'{tr_end}-12'] + 1
    covm = np.nanmean(cov[:, :t1].reshape(-1, 4), 0); covs = np.nanstd(cov[:, :t1].reshape(-1, 4), 0)
    covz = np.nan_to_num((cov - covm) / covs)
    first = th1 is None
    if first: th1 = np.array([2.5, -1.5, -4.0, 0, 0, 0, 0, 0.0])
    Yfit = np.zeros((C, T)); Yfit[:, :t1] = L(K.record_at(['sb'], t1 - 1))      # the series as it stood in the last fitting month
    th1 = fit_filter(Yfit, covz, t1, th1, 700 if first else 300)
    M1, V1 = filter_as_known(th1, covz)
    X = {'L0 history': covz[:, :, :2], 'L1 + institutions': covz, 'L2 + UCDP monthly deaths': np.concatenate([covz, U], 2),
         'F1 Tobit filter, deaths': np.concatenate([covz, M1[:, :, None], np.sqrt(V1)[:, :, None]], 2)}
    te = np.zeros((C, T), bool); te[:, (yearv >= lo) & (yearv <= hi)] = True
    counts.append((lo, hi, int((episode & te).sum()), int((at_risk & te).sum()), int((silent & te).sum())))
    print(f'window {lo}-{hi}: fitted phi {unpack(th1)[0]:.3f} per month', flush=True)
    for h in HOR:
        y = target(h); tr = np.zeros((C, T), bool); tr[:, 24:t1 - h] = True; tr &= at_risk
        P = {n: logit(X[n], y, tr) for n in X}
        for n in NAMES:
            res[h][n].append(auc(P[n], y, te & at_risk)); sil[h][n].append(auc(P[n], y, te & silent))
        keep[h].append(dict(P=P, y=y, te=te))
print(f'\ndeath inputs: {RULE}; countries {C}, months {months[0]} to {months[-1]}; share of country-months with zero state-based deaths {np.mean(sb == 0):.3f}')
print('test window, onset episodes, at-risk country-months, of which silent (no state-based death in twelve months):')
for cnt in counts: print(f'   {cnt[0]}-{cnt[1]}: {cnt[2]:4d} {cnt[3]:7d} {cnt[4]:7d}')
def table(R, title):
    print('\n' + title); print(f'{"model":38s}' + ''.join(f'  h={h:<2d} mean (min-max)   ' for h in HOR))
    for n in NAMES:
        print(f'{n:38s}' + ''.join(f'  {np.nanmean(R[h][n]):.3f} ({np.nanmin(R[h][n]):.2f}-{np.nanmax(R[h][n]):.2f})     ' for h in HOR))
table(res, 'AUC for onset within h months, all at-risk country-months, mean over four windows')
table(sil, 'AUC among silent country-months (no state-based death in the last twelve months)')
print('\nby window, horizon 12 months, all at-risk country-months:')
for n in NAMES: print(f'{n:38s}' + '  '.join(f'{v:.3f}' for v in res[12][n]))
# gain of the monthly deaths over history and institutions, mean over the four windows, bootstrap by country
def boot4(h, a_, b_, n=1000):
    out = []
    for _ in range(n):
        cs = rng.integers(0, C, C); v = []
        for w in keep[h]:
            rows = (w['te'] & at_risk & ~np.isnan(w['y']))[cs]; yy = w['y'][cs][rows]
            if 0 < yy.sum() < len(yy): v.append(roc_auc_score(yy, w['P'][a_][cs][rows]) - roc_auc_score(yy, w['P'][b_][cs][rows]))
        out.append(np.mean(v))
    return np.percentile(out, [2.5, 97.5])
print('\ngain in AUC, mean over the four windows, with a 95 percent interval from 1,000 resamples of countries:')
for h in HOR:
    for a_, b_ in [('L2 + UCDP monthly deaths', 'L1 + institutions'), ('F1 Tobit filter, deaths', 'L1 + institutions'), ('F1 Tobit filter, deaths', 'L2 + UCDP monthly deaths')]:
        lo, hi = boot4(h, a_, b_); g = np.nanmean(res[h][a_]) - np.nanmean(res[h][b_])
        print(f'   h={h:<2d}  {a_}  minus  {b_}:  {g:+.3f}  ({lo:+.3f} to {hi:+.3f})')
