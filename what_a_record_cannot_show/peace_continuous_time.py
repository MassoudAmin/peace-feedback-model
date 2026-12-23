"""Does a continuous-time, stochastic, or network form improve the peace-model forecast?

Uses the panels at the top of this repository, one level above this folder. Reads panels/panel2.csv, panels/monthly_panel_ucdp.csv, panels/pre_entry_events.csv, panels/borders.csv. Part B uses the deaths on
record in each month (code/realtime_monthly_lib.py), as Table 19.2 does; its first two rows reproduce that table. Same outcomes, at-risk rules, and four rolling
windows as code/estimator_ranking.py (yearly) and code/precursor_pathways.py (monthly).

A. Yearly record. Logistic regression against the grouped continuous-time proportional hazard (complementary log-log link),
   identical inputs.
B. Monthly record, onset within twelve months. (1) The working regression. (2) Neighbours across a land border.
   (3) Continuous-time memory: deaths decayed exponentially, decay rate chosen by likelihood in the fitting years.
   (4) Diffusion on the border graph: the decayed deaths spread by the heat kernel exp(-D Lap), D chosen the same way.
C. First passage. The Tobit Kalman filter's state is the exact sample of a linear stochastic differential equation. From the
   filtered state, the probability that the twelve-month sum of deaths reaches 25 in ANY of the next twelve months, against
   the probability that it is at or above 25 in the twelfth.
"""
import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import warnings, numpy as np, pandas as pd, statsmodels.api as sm, sys
sys.path.insert(0, 'code'); import realtime_monthly_lib as ml
from scipy.optimize import minimize
from scipy.stats import norm
from scipy.linalg import expm
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score
warnings.filterwarnings('ignore')
def scores(y, p): p = np.clip(p, 1e-9, 1 - 1e-9); return roc_auc_score(y, p), np.mean((y - p) ** 2), -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))
print('A. Yearly record: logistic against continuous-time hazard, same inputs')
d = pd.read_csv('panels/panel2.csv'); d['l_s46'] = np.log1p(d.since46); d['l_e46'] = np.log1p(d.ever46)
sets = {'conflict history': ['l_s46', 'l_e46'], 'history, institutions, recorded deaths': ['l_s46', 'l_e46', 'v2x_rule', 'v2x_polyarchy', 'ldeaths', 'ldeaths_prev'],
        'fullest model of Table 18.2': ['since46', 'ever46', 'v2x_polyarchy', 'v2x_rule', 'v2x_corr', 'v2x_freexp_altinf', 'v2x_polyarchy_d3', 'v2x_rule_d3', 'v2x_corr_d3', 'v2x_freexp_altinf_d3', 'mil', 'mil3']}
WIN = [(2005, 2006, 2010), (2010, 2011, 2015), (2015, 2016, 2020), (2020, 2021, 2024)]
for name, f in sets.items():
    dd = d.dropna(subset=['onset'] + f); rows = []; P = []
    for tr, lo, hi in WIN:
        a, b = dd[dd.year <= tr], dd[(dd.year >= lo) & (dd.year <= hi)]; sc = StandardScaler().fit(a[f]); Xa, Xb = sm.add_constant(sc.transform(a[f])), sm.add_constant(sc.transform(b[f]), has_constant='add')
        ya, yb = a.onset.astype(float).values, b.onset.astype(float).values
        m1 = sm.GLM(ya, Xa, family=sm.families.Binomial()).fit(); m2 = sm.GLM(ya, Xa, family=sm.families.Binomial(sm.families.links.CLogLog())).fit()
        p1, p2 = m1.predict(Xb), m2.predict(Xb); rows.append(scores(yb, p1) + scores(yb, p2) + (yb.sum(),)); P.append(pd.DataFrame(dict(c=b.country.values, y=yb, p1=p1, p2=p2, w=lo)))
    r = np.array(rows); m = r.mean(0); P = pd.concat(P)
    g = P.assign(e=(P.y - P.p2) ** 2 - (P.y - P.p1) ** 2); cs = g.c.unique(); G = {c: q for c, q in g.groupby('c')}; rb = np.random.default_rng(1); bt = []
    for _ in range(2000): z = pd.concat([G[c] for c in rb.choice(cs, len(cs))]); bt.append(z.groupby('w').e.mean().mean())
    print(f'  {name}: test country-years {len(P)}, countries {len(cs)}; Brier pooled over the four periods {((P.y-P.p1)**2).mean():.5f} logistic, {((P.y-P.p2)**2).mean():.5f} hazard; hazard minus logistic, mean of the periods {m[4]-m[1]:+.6f} (95 percent {np.percentile(bt,2.5):+.6f} to {np.percentile(bt,97.5):+.6f}, countries resampled)')
    print(f'  {name:42s} onsets {int(r[:,6].sum())}  AUC logistic {m[0]:.4f} hazard {m[3]:.4f} (diff {m[3]-m[0]:+.4f}; by window {" ".join(f"{x:+.4f}" for x in r[:,3]-r[:,0])})  Brier {m[1]:.5f} {m[4]:.5f}  log score {m[2]:.5f} {m[5]:.5f}  largest gap in one probability {np.abs(P.p1-P.p2).max():.3f}, median {np.abs(P.p1-P.p2).median():.5f}')

print('\nB. Monthly record, onset within twelve months')
q = pd.read_csv('panels/monthly_panel_ucdp.csv'); countries = sorted(q.country.unique()); months = sorted(q.ym.unique()); C, T = len(countries), len(months)
ci = {c: i for i, c in enumerate(countries)}; mi = {m: i for i, m in enumerate(months)}; yearv = np.array([int(m[:4]) for m in months])
G = lambda col: q.pivot(index='country', columns='ym', values=col).reindex(index=countries, columns=months).values.astype(float)
sb, ns, os_ = [G(c) for c in ['sb', 'ns', 'os']]
cov = np.stack([G(c) for c in ['since46', 'ever46', 'v2x_rule', 'v2x_polyarchy']], 2); cov[:, :, :2] = np.log1p(cov[:, :, :2])
def roll(x, k):
    c = np.cumsum(np.nan_to_num(x), 1); o = c.copy(); o[:, k:] = c[:, k:] - c[:, :-k]; o[:, :k - 1] = np.nan; return o
s12 = roll(sb, 12); at_risk = np.zeros((C, T), bool); at_risk[:, 23:] = (s12[:, 23:] < 25) & (s12[:, 11:-12] < 25); silent = at_risk & (s12 == 0)
h = 12; y = np.full((C, T), np.nan)
for t in range(T - h): y[:, t] = (s12[:, t + 1:t + h + 1].max(1) >= 25).astype(float)
yend = np.full((C, T), np.nan); yend[:, :T - h] = (s12[:, h:] >= 25).astype(float)
y[~at_risk] = np.nan; yend[~at_risk] = np.nan; L = np.log1p
K = ml.Known('month')
def known(kinds, k): o = K.known(kinds, k); o[:, :k - 1] = np.nan; return o
k12 = np.nan_to_num(known(['sb'], 12))
U = np.nan_to_num(np.stack([L(known(['sb'], 1)), L(known(['sb'], 3)), L(known(['sb'], 12)), L(known(['sb'], 24)), L(known(['ns', 'os'], 3)), L(known(['ns', 'os'], 12))], 2))
B = np.zeros((C, C)); bd = pd.read_csv('panels/borders.csv')
for a, b in zip(bd.country, bd.neighbour): B[ci[a], ci[b]] = B[ci[b], ci[a]] = 1
nb3, nb12 = B @ np.nan_to_num(known(['sb'], 3)), B @ k12; nbact = B @ (k12 >= 25).astype(float); nbmax = np.max(B[:, :, None] * k12[None], axis=1)
NB = np.nan_to_num(np.stack([L(nb3), L(nb12), nbact, L(nbmax)], 2)); Lap = np.diag(B.sum(1)) - B
HALF = [1, 2, 4, 8, 16, 32, 64]; own = {k: np.zeros((C, T)) for k in HALF}; oth = {k: np.zeros((C, T)) for k in HALF}
for t in range(T):
    a_, b_ = K.record_at(['sb'], t), K.record_at(['ns', 'os'], t); age = t - np.arange(t + 1)
    for k in HALF: w_ = 0.5 ** (age / k); own[k][:, t] = a_ @ w_; oth[k][:, t] = b_ @ w_
DIF = [0.0, 0.03, 0.1, 0.3, 1.0, 3.0]; HK = {D: expm(-D * Lap) for D in DIF}
W2 = [(2005, 2006, 2010), (2010, 2011, 2015), (2015, 2016, 2020), (2020, 2021, 2025)]
def rows(lo, hi): te = np.zeros((C, T), bool); te[:, (yearv >= lo) & (yearv <= hi)] = True; return te
def train(e): tr = np.zeros((C, T), bool); tr[:, 24:mi[f'{e}-12'] + 1 - h] = True; return tr & at_risk
def fit(X, tr, yy=y):
    k = tr & ~np.isnan(yy); sc = StandardScaler().fit(X[k]); m = LogisticRegression(max_iter=3000).fit(sc.transform(X[k]), yy[k]); p = m.predict_proba(sc.transform(X.reshape(-1, X.shape[2])))[:, 1].reshape(C, T)
    return p, -np.mean(yy[k] * np.log(p[k]) + (1 - yy[k]) * np.log(1 - p[k]))
st = lambda *a: np.stack(a, 2)
names = ['working regression', '+ neighbours across a border', 'continuous-time memory', '+ diffusion on the border graph', 'working + diffusion']
out = {n: [] for n in names}; keepP = {n: [] for n in names}
for e, lo, hi in W2:
    tr, te = train(e), rows(lo, hi); P = {}; t1 = mi[f'{e}-12'] + 1
    covz = np.nan_to_num((cov - np.nanmean(cov[:, :t1].reshape(-1, 4), 0)) / np.nanstd(cov[:, :t1].reshape(-1, 4), 0)); base = np.concatenate([covz, U], 2)
    P[names[0]] = fit(base, tr)[0]; P[names[1]] = fit(np.concatenate([base, NB], 2), tr)[0]
    best = min(((fit(np.concatenate([cov0, st(L(own[k1]), L(own[k2]), L(oth[k3]))], 2), tr)[1], k1, k2, k3) for cov0 in [covz] for k1 in HALF for k2 in HALF if k2 > k1 for k3 in [4, 16]))
    _, k1, k2, k3 = best; mem = np.concatenate([covz, st(L(own[k1]), L(own[k2]), L(oth[k3]))], 2); P[names[2]] = fit(mem, tr)[0]
    off = lambda D, k: HK[D] @ own[k] - np.diag(HK[D])[:, None] * own[k]                       # what reaches a country from the others
    bd2 = min((fit(np.concatenate([mem, L(np.maximum(off(D, k), 0))[:, :, None]], 2), tr)[1], D, k) for D in DIF[1:] for k in [4, 16, 64]); _, D, k = bd2
    P[names[3]] = fit(np.concatenate([mem, L(np.maximum(off(D, k), 0))[:, :, None]], 2), tr)[0]
    bd3 = min((fit(np.concatenate([base, L(np.maximum(off(D_, k_), 0))[:, :, None]], 2), tr)[1], D_, k_) for D_ in DIF[1:] for k_ in [4, 16, 64]); P[names[4]] = fit(np.concatenate([base, L(np.maximum(off(bd3[1], bd3[2]), 0))[:, :, None]], 2), tr)[0]
    print(f'  window {lo}-{hi}: half-lives {k1} and {k2} months; diffusion D = {D} (memory {k} months) | with working model D = {bd3[1]} ({bd3[2]} months)')
    for n in names:
        k_ = te & ~np.isnan(y); s_ = k_ & silent; out[n].append(scores(y[k_], P[n][k_]) + (roc_auc_score(y[s_], P[n][s_]),)); keepP[n].append((P[n], k_))
for n in names: m = np.mean(out[n], 0); print(f'  {n:34s} AUC {m[0]:.3f} (windows {" ".join(f"{x[0]:.3f}" for x in out[n])})  silent {m[3]:.3f}  Brier {m[1]:.5f}  log score {m[2]:.5f}')
rng = np.random.default_rng(0)
def boot(n1, n0, sil=False, R=1000):
    o = []
    for _ in range(R):
        w = np.bincount(rng.integers(0, C, C), minlength=C); v = []
        for (p1, k), (p0, _) in zip(keepP[n1], keepP[n0]):
            kk = k & silent if sil else k; ww = np.repeat(w[:, None], T, 1)[kk]; yy = y[kk]
            if (ww * yy).sum() > 0: v.append(roc_auc_score(yy, p1[kk], sample_weight=ww) - roc_auc_score(yy, p0[kk], sample_weight=ww))
        o.append(np.mean(v))
    return np.percentile(o, [2.5, 97.5])
for a, b in [(names[1], names[0]), (names[2], names[0]), (names[3], names[2]), (names[4], names[0]), (names[4], names[1])]:
    i = boot(a, b); g = np.mean([x[0] for x in out[a]]) - np.mean([x[0] for x in out[b]]); gs = np.mean([x[3] for x in out[a]]) - np.mean([x[3] for x in out[b]]); i2 = boot(a, b, True)
    print(f'  {a} minus {b}: {g:+.3f} ({i[0]:+.3f} to {i[1]:+.3f}); silent {gs:+.3f} ({i2[0]:+.3f} to {i2[1]:+.3f})'); sys.stdout.flush()

print('\nC. First passage from the filtered state (Tobit Kalman filter, one state per country)')
Y = L(np.nan_to_num(sb))
def run(th, covz, t1, want=False):
    phi = 1 / (1 + np.exp(-th[0])); Q = np.exp(th[1]); r = np.exp(th[7]); mu = th[2] + covz @ th[3:7]; m = mu[:, 0].copy(); P = np.full(C, Q / max(1 - phi ** 2, 1e-3)); ll = 0.; M = np.zeros((C, t1)); V = np.zeros((C, t1))
    for t in range(t1):
        if t: m = mu[:, t] + phi * (m - mu[:, t]); P = phi ** 2 * P + Q
        yy = Y[:, t]; pos = yy > 0; z = ~pos; S = P + r; mn, Pn = m.copy(), P.copy(); Kg = P[pos] / S[pos]; e = yy[pos] - m[pos]; mn[pos] = m[pos] + Kg * e; Pn[pos] = (1 - Kg) * P[pos]
        ll += np.sum(-.5 * (np.log(2 * np.pi * S[pos]) + e ** 2 / S[pos])); b = -1 / np.sqrt(r); s = np.sqrt(1 + b * b * P[z]); eta = b * m[z] / s; lam = np.exp(norm.logpdf(eta) - norm.logcdf(eta))
        mn[z] = m[z] + P[z] * b * lam / s; Pn[z] = np.maximum(P[z] - P[z] ** 2 * b * b / s ** 2 * lam * (eta + lam), 1e-6); ll += np.sum(norm.logcdf(eta)); m, P = mn, Pn; M[:, t] = m; V[:, t] = P
    return (M, V, mu, phi, Q, r) if want else -ll
th = np.array([2.5, -1.5, -4., 0, 0, 0, 0, 0.]); R = []
for e, lo, hi in W2:
    t1 = mi[f'{e}-12'] + 1; cm = np.nanmean(cov[:, :t1].reshape(-1, 4), 0); cs = np.nanstd(cov[:, :t1].reshape(-1, 4), 0); cz = np.nan_to_num((cov - cm) / cs)
    th = minimize(lambda v: run(v, cz, t1) / 1e4, th, method='L-BFGS-B', options=dict(maxiter=200, maxfun=700 if lo == 2006 else 400)).x
    M, V, mu, phi, Q, r = run(th, cz, T, True); k = rows(lo, hi) & ~np.isnan(y); I, J = np.where(k); n = len(I); S = 400; z = M[I, J][:, None] + np.sqrt(V[I, J])[:, None] * rng.standard_normal((n, S))
    past = np.stack([np.nan_to_num(sb)[I, J - a] for a in range(11, -1, -1)], 1); cum = np.repeat(past.sum(1)[:, None], S, 1).astype(np.float32); hit = np.zeros((n, S), bool); m0 = mu[I, J][:, None]
    for a in range(12):
        z = m0 + phi * (z - m0) + np.sqrt(Q) * rng.standard_normal((n, S)); dd = np.round(np.expm1(np.clip(z + np.sqrt(r) * rng.standard_normal((n, S)), 0, 12))); cum += dd - past[:, a][:, None]; hit |= cum >= 25
    pf, pe = hit.mean(1), (cum >= 25).mean(1); yk, ye = y[k], yend[k]
    reg = fit(np.concatenate([cz, M[:, :, None], np.sqrt(V)[:, :, None]], 2), train(e))[0][k]
    R.append((roc_auc_score(yk, pf), roc_auc_score(yk, pe), pf.mean(), pe.mean(), yk.mean(), ye.mean(), np.mean((yk - pf) ** 2), np.mean((yk - pe) ** 2), scores(yk, np.clip(pf, .5/S, 1 - .5/S))[2], scores(yk, np.clip(pe, .5/S, 1 - .5/S))[2]) + scores(yk, reg))
    print(f'  window {lo}-{hi}: phi {phi:.4f} per month (relaxation time {-1/np.log(phi):.0f} months), step sd {np.sqrt(Q):.2f}, reading sd {np.sqrt(r):.2f} | any month: AUC {R[-1][0]:.3f} mean probability {pf.mean():.4f} against observed {yk.mean():.4f} | twelfth month only: AUC {R[-1][1]:.3f} mean {pe.mean():.4f}, observed in that month {ye.mean():.4f}'); sys.stdout.flush()
m = np.mean(R, 0); print(f'  mean of windows: AUC any {m[0]:.3f}, twelfth {m[1]:.3f}; probability any {m[2]:.4f}, twelfth {m[3]:.4f}; observed any {m[4]:.4f}, twelfth {m[5]:.4f}; share of onsets no longer at or above 25 in the twelfth month {1-m[5]/m[4]:.2f}; Brier {m[6]:.5f} {m[7]:.5f}; log score {m[8]:.5f} {m[9]:.5f} | regression on the same filtered state: AUC {m[10]:.3f} Brier {m[11]:.5f} log score {m[12]:.5f}')
