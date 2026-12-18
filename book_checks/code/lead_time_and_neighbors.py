"""
lead_time_and_neighbors.py - (1) how the forecast's skill changes with lead time on the real-time record;
                       (2) what deaths in neighbouring countries add on the yearly real-time record.

Usage:  python3 book_checks/code/lead_time_and_neighbors.py [<pkg_root> <realtime_npz> <out_dir> [nboot]]
        (defaults: the repository root, book_checks/data/realtime_record.npz, book_checks/outputs/)

(1) Lead time.  The rows scored are the package's: country-years (c, t) at risk in t, outcome an onset in t + 1,
    the same 3,142 rows and 58 onsets at every lead.  At lead h the forecast is made at the end of year
    s = t - (h - 1), so the target year is s + h.  Inputs are those known at the end of year s: conflict history
    of year s, the record of years s and s - 1 as it stood at the end of year s, institutions of year s.
    The model is fitted on rows through TR_END - (h - 1): the onsets a forecaster had seen when the first forecast
    of the window was made, less one year, as in the package at h = 1.
    The sample of rows is defined with knowledge of year t (the country was still below 25 deaths in t and t - 1);
    a forecaster at s does not know that.  The test therefore measures how fast the inputs lose their value for
    the same 58 onsets, not the skill of an operational h-year forecast over all countries.
(2) Neighbours.  borders.csv read two-way; neighbours' deaths in year t as recorded at the end of year t.
"""
import sys, os, json, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import observer_lib as o
from bc_paths import ROOT, RECORD, OUT
warnings.filterwarnings('ignore')
root, npz, outdir = sys.argv[1:4] if len(sys.argv) > 3 else (ROOT, RECORD, OUT); NBOOT = int(sys.argv[4]) if len(sys.argv) > 4 else 10000
d = o.load(root, npz); C, T = d.C, d.T; years = o.YEARS; ON = d.ON

def shift(G, k):
    out = np.full_like(G, np.nan, dtype=float)
    if k == 0: return G.astype(float)
    out[:, k:] = G[:, :-k]; return out

res = {}; PM = {}
print('== (1) lead time, real-time record: mean test AUC over the four windows (58 onsets), onsets in the top tenth')
for h in (1, 2, 3):
    lag = h - 1; Yt, Yl = o.diag_inputs(d, False, lagk=lag)
    s46, e46 = shift(d.since46, lag), shift(d.ever46, lag)
    sc = {k: [] for k in ['B', 'S', 'A', 'T']}; met = {k: [] for k in sc}
    for (TR_END, TE_LO, TE_HI) in o.WIN:
        TRh = years <= TR_END - lag; TE = (years >= TE_LO) & (years <= TE_HI)
        Xs0 = o.standardize(d, years <= TR_END - 2 * lag)             # covariates standardised on years whose values a forecaster had
        Xs = np.stack([shift(Xs0[:, :, j], lag) for j in range(4)], 2)
        sB, _ = o.logit_scores([s46, e46], ON, TRh)
        sS, _ = o.logit_scores([s46, e46, Yt, Yl], ON, TRh)
        sA, _ = o.logit_scores([Xs[:, :, 0], Xs[:, :, 1], Xs[:, :, 2], Xs[:, :, 3], Yt, Yl], ON, TRh)
        # Tobit filter: parameters on the record as it stood at the end of TR_END - 2*lag (fit rows through that year); h-step forecast
        fit_end = TR_END - 2 * lag; TRf = years <= fit_end
        Yv, y0v = o.rec(d, fit_end); thp = o.fit_package(Xs0, Yv, y0v, TRf)
        sT = np.full((C, T), np.nan)
        for t in range(TE_LO, TE_HI + 1):
            s = t - lag; si = s - 1991; Yv, y0v = o.rec(d, s)
            zf, Pf, mu = o.package_filter(thp, Xs0, Yv, y0v, 'tkf', si)
            sT[:, t - 1991] = o.p_onset(thp, zf, Pf, mu[:, si], h)
        for k, s_ in zip(['B', 'S', 'A', 'T'], [sB, sS, sA, sT]):
            sc[k].append(o.pair_matrix(s_, ON, TE)); met[k].append(o.metrics(s_, ON, TE))
    for k in sc:
        PM[(h, k)] = sc[k]; res[f'h{h}_{k}'] = dict(mean_auc=float(np.mean([m['auc'] for m in met[k]])), aucs=[m['auc'] for m in met[k]], top=int(sum(m['top'] for m in met[k])))
keys = list(PM); bs, sk = o.boot_mean_auc([PM[k] for k in keys], C, NBOOT); ix = {k: i for i, k in enumerate(keys)}
def ci(v): return float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))
lab = dict(B='history alone', S='history + small violence', A='logistic, all inputs', T='package Tobit filter')
for k in ['B', 'S', 'A', 'T']:
    for h in (1, 2, 3):
        lo, hi = ci(bs[:, ix[(h, k)]]); r = res[f'h{h}_{k}']; r['ci'] = [lo, hi]
        print(f"  {lab[k]:26s} lead {h} year(s): {r['mean_auc']:.4f} ({lo:.3f} to {hi:.3f}); by window " + ' '.join(f'{a:.3f}' for a in r['aucs']) + f"; top tenth {r['top']} of 58")
print('\n  differences, 95% interval by country bootstrap, share of draws above zero, bootstrap sd (1.96 sd = the resolution limit of that comparison)')
def dd(a, b, text):
    v = bs[:, ix[a]] - bs[:, ix[b]]; lo, hi = ci(v); dif = res[f'h{a[0]}_{a[1]}']['mean_auc'] - res[f'h{b[0]}_{b[1]}']['mean_auc']
    res[f'h{a[0]}{a[1]}-h{b[0]}{b[1]}'] = dict(diff=float(dif), ci=[lo, hi], share_pos=float((v > 0).mean()), sd=float(v.std(ddof=1)))
    print(f'  {text:66s} {dif:+.4f} ({lo:+.3f} to {hi:+.3f}); above zero {100 * (v > 0).mean():5.1f}%; sd {v.std(ddof=1):.4f}; limit {1.96 * v.std(ddof=1):.3f}')
for h in (1, 2, 3): dd((h, 'S'), (h, 'B'), f'small violence over history alone, lead {h}')
for h in (1, 2, 3): dd((h, 'T'), (h, 'B'), f'Tobit filter over history alone, lead {h}')
for h in (1, 2, 3): dd((h, 'A'), (h, 'B'), f'logistic with all inputs over history alone, lead {h}')
for k in ['B', 'S', 'A', 'T']:
    for h in (2, 3): dd((1, k), (h, k), f'{lab[k]}: lead 1 over lead {h}')

# ---------------------------------------------------------------- (2) neighbours
b = pd.read_csv(f'{root}/panels/borders.csv'); ci_ = d.ci
A = np.zeros((C, C), bool); miss = set()
for c1, c2 in zip(b.country, b.neighbour):
    if c1 in ci_ and c2 in ci_: A[ci_[c1], ci_[c2]] = A[ci_[c2], ci_[c1]] = True
    else: miss |= {c for c in (c1, c2) if c not in ci_}
print(f'\n== (2) neighbours: {len(b)} border rows read two-way; countries with at least one neighbour {int(A.any(1).sum())} of {C}; names not in the panel: {sorted(miss)}')
Yt, Yl = o.diag_inputs(d, False)
NB = np.zeros((C, T)); NBl = np.zeros((C, T))
for ti in range(T):
    k = ti + 1
    NB[:, ti] = np.log1p(A.astype(float) @ d.R[:, k, k]); NBl[:, ti] = np.log1p(A.astype(float) @ d.R[:, k - 1, k])
sc = {k: [] for k in ['S', 'Snb', 'A', 'Anb', 'B', 'Bnb']}; met = {k: [] for k in sc}
for (TR_END, TE_LO, TE_HI) in o.WIN:
    TR = years <= TR_END; TE = (years >= TE_LO) & (years <= TE_HI); Xs = o.standardize(d, TR)
    cols = dict(B=[d.since46, d.ever46], S=[d.since46, d.ever46, Yt, Yl], A=[Xs[:, :, 0], Xs[:, :, 1], Xs[:, :, 2], Xs[:, :, 3], Yt, Yl])
    for k in ['B', 'S', 'A']:
        s0, _ = o.logit_scores(cols[k], ON, TR); s1, _ = o.logit_scores(cols[k] + [NB, NBl], ON, TR)
        for kk, s_ in ((k, s0), (k + 'nb', s1)): sc[kk].append(o.pair_matrix(s_, ON, TE)); met[kk].append(o.metrics(s_, ON, TE))
keys2 = list(sc); bs2, _ = o.boot_mean_auc([sc[k] for k in keys2], C, NBOOT); ix2 = {k: i for i, k in enumerate(keys2)}
for base in ['B', 'S', 'A']:
    a0 = np.mean([m['auc'] for m in met[base]]); a1 = np.mean([m['auc'] for m in met[base + 'nb']]); v = bs2[:, ix2[base + 'nb']] - bs2[:, ix2[base]]; lo, hi = ci(v)
    t0 = sum(m['top'] for m in met[base]); t1 = sum(m['top'] for m in met[base + 'nb'])
    res[f'nb_{base}'] = dict(base=float(a0), with_nb=float(a1), diff=float(a1 - a0), ci=[lo, hi], top0=int(t0), top1=int(t1), sd=float(v.std(ddof=1)))
    print(f"  {dict(B='history alone', S='history + small violence', A='logistic, all inputs')[base]:26s} {a0:.4f} ({t0} of 58) -> with neighbours' deaths {a1:.4f} ({t1} of 58): {a1 - a0:+.4f} ({lo:+.3f} to {hi:+.3f}); above zero {100 * (v > 0).mean():.1f}%; limit {1.96 * v.std(ddof=1):.3f}")
json.dump(res, open(f'{outdir}/lead_time_and_neighbors.json', 'w'), indent=1)
