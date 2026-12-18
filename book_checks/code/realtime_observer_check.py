"""
realtime_observer_check.py - numerical checks of Proposition 19.1.

Usage:  python3 book_checks/code/realtime_observer_check.py [<pkg_root> <realtime_npz> <results_json>]
        (defaults: the repository root, book_checks/data/realtime_record.npz, book_checks/outputs/realtime_observer_results.json)

(1) Part (c), Monte Carlo: draw x ~ N(xp, Pp), e = x + v, v ~ N(0, r); keep the draws with a <= e <= b;
    compare the sample mean and variance of x with the closed form, over a grid of cases.
(2) Known-truth test inside the model: the fitted state model is simulated, one fighting pair per country.
    The complete record is y* = max(0, e).  The pair is included in the first year with y* >= log 26, and from
    that year its whole history is in the record; before it the record shows zero.  Three observers forecast
    next year's onset from at-risk rows:
       floor-zero Tobit filter on the real-time record          (the package's reading of a zero)
       status-aware observer of Proposition 19.1 on the real-time record
       floor-zero Tobit filter on the complete record            (what the back-filled release would allow)
"""
import sys, os, json, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.stats import norm
from sklearn.metrics import roc_auc_score
import observer_lib as o
from bc_paths import ROOT, RECORD, OUT
warnings.filterwarnings('ignore')
root, npz, resj = sys.argv[1:4] if len(sys.argv) > 3 else (ROOT, RECORD, os.path.join(OUT, 'realtime_observer_results.json'))
rng = np.random.default_rng(20261218)

# ---------------------------------------------------------------- (1) Monte Carlo check of the update
print('== (1) Proposition 19.1(c): closed form against Monte Carlo (2,000,000 draws per case)')
print(f"{'xp':>6s} {'Pp':>5s} {'r':>5s} {'a':>7s} {'b':>7s} | {'mean: formula':>13s} {'Monte Carlo':>11s} | {'var: formula':>12s} {'Monte Carlo':>11s} | {'kept':>8s}")
worst = 0.0
cases = [(-6.0, 5.0, 0.5, -np.inf, 0.0), (-1.0, 5.0, 0.5, -np.inf, 0.0), (-1.0, 5.0, 0.5, -np.inf, np.log(25)), (2.0, 5.0, 0.5, -np.inf, np.log(25)),
         (4.0, 3.0, 0.3, -np.inf, np.log(25)), (2.0, 5.0, 0.5, np.log(6), np.log(30)), (0.0, 2.0, 0.1, np.log(2), np.log(26)), (3.0, 1.0, 1.0, 2.9, 3.1), (1.0, 4.0, 0.6, 0.5, np.inf)]
for xp, Pp, r, a, b in cases:
    x = xp + np.sqrt(Pp) * rng.standard_normal(2_000_000); e = x + np.sqrt(r) * rng.standard_normal(2_000_000)
    keep = (e >= a) & (e <= b); S = Pp + r
    Z, eb, vb = o.trunc_moments(np.array([xp]), np.sqrt(S), np.array([a]), np.array([b]))
    K = Pp / S; mf = xp + K * (eb[0] - xp); vf = Pp - K * Pp + K ** 2 * vb[0]
    mm, vm = x[keep].mean(), x[keep].var()
    se_m = np.sqrt(vm / keep.sum()); worst = max(worst, abs(mf - mm) / se_m)
    print(f'{xp:6.1f} {Pp:5.1f} {r:5.1f} {a:7.2f} {b:7.2f} | {mf:13.4f} {mm:11.4f} | {vf:12.4f} {vm:11.4f} | {keep.sum():8d}')
print(f'largest gap between formula and Monte Carlo mean, in Monte Carlo standard errors: {worst:.2f}')
# limits: a = b gives the Kalman update; variance never above the prior
S = 5.5; K = 5.0 / S
Z, eb, vb = o.trunc_moments(np.array([1.0]), np.sqrt(S), np.array([2.0 - 1e-9]), np.array([2.0 + 1e-9]))
print(f'limit a = b = 2.0 with xp = 1.0, Pp = 5.0, r = 0.5: mean {1.0 + K * (eb[0] - 1.0):.6f} (Kalman {1.0 + K * (2.0 - 1.0):.6f}); variance {5.0 - K * 5.0 + K ** 2 * vb[0]:.6f} (Kalman {5.0 - K * 5.0:.6f})')

# ---------------------------------------------------------------- (2) known-truth test, one pair per country
d = o.load(root, npz); C, T = d.C, d.T; years = o.YEARS
R = json.load(open(resj)); par = R['realtime']['windows'][3]['par_pkg']        # parameters fitted through 2020 on the real-time record
phi, q, r_, a0, a = par['phi'], par['q'], par['r'], par['a0'], np.array(par['a'])
TR = years <= 2020; Xs = o.standardize(d, TR); mu = a0 + Xs @ a
th = np.array([a0, *a, np.log(phi / (1 - phi)), np.log(q), np.log(r_)])
print(f'\n== (2) known-truth test: {C} countries, {T} years, package parameters fitted through 2020 on the real-time record: phi {phi:.3f}, q {q:.2f}, r {r_:.2f}')
NREP = 40; acc = {k: [] for k in ['tobit0_rt', 'status_rt', 'tobit0_full']}; rm = {k: [] for k in acc}; hid = {k: [] for k in acc}; counts = []
for rep in range(NREP):
    z = np.zeros((C, T)); zprev = mu[:, 0] + rng.normal(0, np.sqrt(q / (1 - phi ** 2)), C)
    e0 = zprev + rng.normal(0, np.sqrt(r_), C)
    for t in range(T):
        mp = mu[:, t - 1] if t > 0 else mu[:, 0]
        z[:, t] = mp + phi * (zprev - mp) + rng.normal(0, np.sqrt(q), C); zprev = z[:, t]
    e = z + rng.normal(0, np.sqrt(r_), (C, T)); ystar = np.maximum(e, 0); y0star = np.maximum(e0, 0)
    big = np.concatenate([(y0star >= o.THR25)[:, None], ystar >= o.THR25], 1)             # years 1990..2024
    first = np.where(big.any(1), big.argmax(1), 10 ** 6)                                  # index of the inclusion year (0 = 1990)
    atrisk = np.zeros((C, T), bool); onset = np.zeros((C, T), bool)
    prev = np.concatenate([y0star[:, None], ystar[:, :-1]], 1)
    atrisk[:, :-1] = (ystar[:, :-1] < o.THR25) & (prev[:, :-1] < o.THR25); onset[:, :-1] = ystar[:, 1:] >= o.THR25
    sc = {k: np.full((C, T), np.nan) for k in acc}; zf_ = {k: np.full((C, T), np.nan) for k in acc}
    for ti in range(T - 1):
        inc = first <= ti + 1                                                             # included by the end of year ti (index ti+1 in 1990.. numbering)
        Yv = np.where(inc[:, None], ystar, 0.0); y0v = np.where(inc, y0star, 0.0)
        zf, Pf, m_ = o.package_filter(th, Xs, Yv, y0v, 'tkf', ti); sc['tobit0_rt'][:, ti] = o.p_onset(th, zf, Pf, m_[:, ti]); zf_['tobit0_rt'][:, ti] = zf
        zf, Pf, m_, _ = o.ic_filter(th, Xs, Yv, y0v, 'Ist', ti, est=inc); sc['status_rt'][:, ti] = o.p_onset(th, zf, Pf, m_[:, ti]); zf_['status_rt'][:, ti] = zf
        zf, Pf, m_ = o.package_filter(th, Xs, ystar, y0star, 'tkf', ti); sc['tobit0_full'][:, ti] = o.p_onset(th, zf, Pf, m_[:, ti]); zf_['tobit0_full'][:, ti] = zf
    rt_now = np.where((first[:, None] <= np.arange(1, T + 1)[None, :]), ystar, 0.0)        # own-vintage real-time reading
    hidden = atrisk & (ystar > 0) & (rt_now == 0)                                          # small counts the real-time record does not show
    counts.append((atrisk.sum(), onset[atrisk].sum(), hidden.sum(), onset[hidden].sum()))
    for k in acc:
        acc[k].append(roc_auc_score(onset[atrisk], sc[k][atrisk]))
        rm[k].append(np.sqrt(np.mean((zf_[k][:, :-1] - z[:, :-1])[atrisk[:, :-1]] ** 2)))
        g = atrisk & (rt_now == 0)
        hid[k].append(roc_auc_score(onset[g], sc[k][g]))
cn = np.array(counts).mean(0)
print(f'mean per replication: at-risk rows {cn[0]:.0f}, onsets {cn[1]:.1f}; at-risk rows with a small count the real-time record does not show {cn[2]:.0f}, onsets among them {cn[3]:.1f}')
lab = dict(tobit0_rt='floor-zero Tobit filter, real-time record', status_rt='observer of Proposition 19.1, real-time record', tobit0_full='floor-zero Tobit filter, complete record')
for k in acc:
    print(f'  {lab[k]:48s} onset AUC {np.mean(acc[k]):.4f} (se {np.std(acc[k], ddof=1) / np.sqrt(NREP):.4f});  among rows with a zero in real time {np.mean(hid[k]):.4f};  RMSE of the state on at-risk rows {np.mean(rm[k]):.3f}')
dd = np.array(acc['status_rt']) - np.array(acc['tobit0_rt']); print(f'  Proposition 19.1 observer minus floor-zero filter, real-time record: {dd.mean():+.4f} (se {dd.std(ddof=1) / np.sqrt(NREP):.4f}); positive in {int((dd > 0).sum())} of {NREP} replications')
dd = np.array(acc['tobit0_full']) - np.array(acc['status_rt']); print(f'  complete record minus Proposition 19.1 observer on the real-time record: {dd.mean():+.4f} (se {dd.std(ddof=1) / np.sqrt(NREP):.4f}); positive in {int((dd > 0).sum())} of {NREP} replications')
dd = np.array(hid['status_rt']) - np.array(hid['tobit0_rt']); print(f'  same first difference among rows with a zero in real time: {dd.mean():+.4f} (se {dd.std(ddof=1) / np.sqrt(NREP):.4f})')
