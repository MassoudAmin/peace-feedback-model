"""
realtime_observer.py - the real-time observer (Proposition 19.1) tested beside the package's models, on the
look-ahead-free record, over the four windows of Table 19.1 (58 onsets).

Usage:  python3 book_checks/code/realtime_observer.py [<pkg_root> <realtime_npz> <out_dir> [nboot]]
        (defaults: the repository root, book_checks/data/realtime_record.npz, book_checks/outputs/)

Step 0 reproduces the published numbers on the release-26.1 inputs (control) and the second rerun's numbers (printed as "rerun_B") on the
real-time inputs.  Then the observer variants of outputs/realtime_observer_preregistration.txt.
Every score for row (c, t) uses only the record as it stood at the end of year t (function rec / diag_inputs),
covariates of year t, and parameters fitted on the record as it stood at the end of the last fitting year.
"""
import sys, os, json, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.stats import norm
import observer_lib as o
from bc_paths import ROOT, RECORD, OUT
warnings.filterwarnings('ignore')

root, npz, outdir = sys.argv[1:4] if len(sys.argv) > 3 else (ROOT, RECORD, OUT)
NBOOT = int(sys.argv[4]) if len(sys.argv) > 4 else 10000
d = o.load(root, npz); C, T = d.C, d.T; years = o.YEARS; ON = d.ON

def estimate_pi(d, fit_end):
    """Share of small counts (1-24, as known at the end of fit_end) that the record of their own year showed as zero.
       Uses only vintages <= fit_end."""
    k = fit_end - 1990; num = den = 0
    for yi in range(1, k + 1):
        now = d.R[:, yi, k]; then = d.R[:, yi, yi]
        small = (now >= 1) & (now <= 24)
        den += small.sum(); num += (small & (then == 0)).sum()
    return num / max(den, 1), int(num), int(den)

def run(published):
    res = dict(windows=[]); S = {}                                        # S[name] = list of score arrays per window
    Yt, Yl = o.diag_inputs(d, published)
    for wi, (TR_END, TE_LO, TE_HI) in enumerate(o.WIN):
        TR = years <= TR_END; TE = (years >= TE_LO) & (years <= TE_HI)
        Xs = o.standardize(d, TR); w = dict(window=f'{TE_LO}-{TE_HI}', fit_through=TR_END); sc = {}
        sc['B'], _ = o.logit_scores([d.since46, d.ever46], ON, TR)
        sc['S'], mS = o.logit_scores([d.since46, d.ever46, Yt, Yl], ON, TR)
        sc['A'], _ = o.logit_scores([Xs[:, :, 0], Xs[:, :, 1], Xs[:, :, 2], Xs[:, :, 3], Yt, Yl], ON, TR)
        # ---- package filters: parameters on the fit-vintage history; filter over the vintage of each test year
        Yv, y0v = o.rec(d, TR_END, published); thp = o.fit_package(Xs, Yv, y0v, TR)
        pi, pnum, pden = estimate_pi(d, TR_END) if not published else (0.0, 0, 0)
        w['pi'] = [float(pi), pnum, pden]
        fits = {}
        for model in ['I0', 'I25', 'I25b', 'Ipi', 'Ist']:
            if published and model != 'I0': continue
            th, ll = o.fit_ic(Xs, Yv, y0v, TR, model, pi, start=thp, est=d.EST[:, TR_END - 1990]); fits[model] = th
            a0_, a_, phi_, q_, r_ = o.unpack(th); w[f'par_{model}'] = dict(phi=float(phi_), q=float(q_), r=float(r_), a0=float(a0_), a=[float(x) for x in a_], loglik=float(ll))
        a0_, a_, phi_, q_, r_ = o.unpack(thp); w['par_pkg'] = dict(phi=float(phi_), q=float(q_), r=float(r_), a0=float(a0_), a=[float(x) for x in a_])
        names = ['KFp', 'TKFp'] + list(fits) + ([] if published else ['I25_pkgpar', 'I25b_pkgpar'])
        for nm in names: sc[nm] = np.full((C, T), np.nan)
        st = {nm: (np.full((C, T), np.nan), np.full((C, T), np.nan)) for nm in names}
        for ty in range(TE_LO, TE_HI + 1):
            ti = ty - 1991; Yv, y0v = o.rec(d, ty, published)
            for nm in names:
                if nm == 'KFp': zf, Pf, mu = o.package_filter(thp, Xs, Yv, y0v, 'kf', ti); th = thp
                elif nm == 'TKFp': zf, Pf, mu = o.package_filter(thp, Xs, Yv, y0v, 'tkf', ti); th = thp
                elif nm.endswith('_pkgpar'): zf, Pf, mu, _ = o.ic_filter(thp, Xs, Yv, y0v, nm.split('_')[0], ti, pi, est=d.EST[:, ty - 1990]); th = thp
                else: zf, Pf, mu, _ = o.ic_filter(fits[nm], Xs, Yv, y0v, nm, ti, pi, est=d.EST[:, ty - 1990]); th = fits[nm]
                sc[nm][:, ti] = o.p_onset(th, zf, Pf, mu[:, ti]); st[nm][0][:, ti] = zf; st[nm][1][:, ti] = Pf
        for nm in sc:
            w[nm] = o.metrics(sc[nm], ON, TE)
            S.setdefault(nm, []).append(sc[nm])
        w['_st'] = st; w['_TE'] = TE
        res['windows'].append(w)
    res['_sc'] = S
    for nm in S:
        ws = res['windows']
        res[nm] = dict(mean_auc=float(np.mean([x[nm]['auc'] for x in ws])), aucs=[x[nm]['auc'] for x in ws], top=int(sum(x[nm]['top'] for x in ws)),
                       tops=[x[nm]['top'] for x in ws], top_lo=int(sum(x[nm]['top_lo'] for x in ws)), top_hi=int(sum(x[nm]['top_hi'] for x in ws)),
                       n_on=int(sum(x[nm]['n_on'] for x in ws)), n=int(sum(x[nm]['n'] for x in ws)))
    return res

LAB = dict(B='logistic: conflict history', S='logistic: history + small violence', A='logistic: all inputs (history, institutions, deaths)',
           KFp='package Kalman filter', TKFp='package Tobit Kalman filter (floor at zero)',
           I0='exact-moment update, floor at zero (I0)', I25='REAL-TIME OBSERVER, threshold log 25 (I25, primary)',
           I25b='real-time observer, whole interval (I25b)', Ipi='real-time observer, soft threshold (Ipi)',
           Ist='status-aware observer (Ist; added after first results)',
           I25_pkgpar='I25 with the package parameters', I25b_pkgpar='I25b with the package parameters')
def show(res, title):
    print(f'\n== {title}')
    print(f"{'model':56s} {'mean AUC':>8s}  {'2006-10':>7s} {'2011-15':>7s} {'2016-20':>7s} {'2021-24':>7s}  {'top tenth':>9s} {'by window':>15s} {'tie range':>9s}")
    for nm in LAB:
        if nm not in res: continue
        x = res[nm]; print(f"{LAB[nm]:56s} {x['mean_auc']:8.4f}  " + ' '.join(f'{a:7.3f}' for a in x['aucs']) + f"  {x['top']:3d} of {x['n_on']:2d} {str(x['tops']):>15s} {x['top_lo']:4d}-{x['top_hi']:<4d}")

def pms(res, nm): return [o.pair_matrix(res['_sc'][nm][wi], ON, res['windows'][wi]['_TE']) for wi in range(4)]

# ---------------------------------------------------------------- step 0: controls
PUB = run(True); show(PUB, 'CONTROL: release-26.1 inputs as shipped (published: history 0.811 / 26; small violence 0.864 / 36; all inputs 0.894 / 35; Kalman 0.900; Tobit 0.904)')
RT = run(False); show(RT, 'REAL-TIME inputs (annual-release rule, exact version; rerun_B: small violence 0.833 / 31; Tobit 0.869 / 32)')
print('\nfitted parameters by window, real-time record at the fit vintage:')
for w in RT['windows']:
    print(f"  fit through {w['fit_through']}: package phi {w['par_pkg']['phi']:.3f} q {w['par_pkg']['q']:.2f} r {w['par_pkg']['r']:.2f} | " +
          ' | '.join(f"{m} phi {w['par_'+m]['phi']:.3f} q {w['par_'+m]['q']:.2f} r {w['par_'+m]['r']:.2f} a0 {w['par_'+m]['a0']:.2f} ll {w['par_'+m]['loglik']:.1f}" for m in ['I0', 'I25', 'I25b', 'Ipi', 'Ist']) +
          f" | pi = {w['pi'][1]}/{w['pi'][2]} = {w['pi'][0]:.3f}")

# ---------------------------------------------------------------- bootstrap by country
order = ['B', 'S', 'A', 'KFp', 'TKFp', 'I0', 'I25', 'I25b', 'Ipi', 'Ist', 'I25_pkgpar', 'I25b_pkgpar']
bs, sk = o.boot_mean_auc([pms(RT, nm) for nm in order] + [pms(PUB, 'S'), pms(PUB, 'TKFp')], C, NBOOT)
ix = {nm: i for i, nm in enumerate(order)}; ix['S_pub'] = len(order); ix['TKFp_pub'] = len(order) + 1
def ci(v): return float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))
print(f'\n== bootstrap by country, {len(bs)} draws ({sk} skipped), real-time inputs: mean test AUC, 95% interval')
out = dict(nboot=int(len(bs)), models={}, diffs={})
for nm in order:
    lo, hi = ci(bs[:, ix[nm]]); out['models'][nm] = dict(mean_auc=RT[nm]['mean_auc'], ci=[lo, hi], top=RT[nm]['top'], tops=RT[nm]['tops'], aucs=RT[nm]['aucs'])
    print(f"  {LAB[nm]:56s} {RT[nm]['mean_auc']:.4f}  ({lo:.3f} to {hi:.3f})   top tenth {RT[nm]['top']} of 58")
print('\n== differences of mean test AUC on the same country-years, 95% interval, share of draws above zero')
def diff(a, b, label):
    v = bs[:, ix[a]] - bs[:, ix[b]]; lo, hi = ci(v)
    pa = RT[a]['mean_auc'] if a in RT else None; pb = RT[b]['mean_auc'] if b in RT else None
    pa = PUB[a[:-4]]['mean_auc'] if a.endswith('_pub') else pa; pb = PUB[b[:-4]]['mean_auc'] if b.endswith('_pub') else pb
    out['diffs'][f'{a}-{b}'] = dict(diff=float(pa - pb), ci=[lo, hi], share_pos=float((v > 0).mean()), sd=float(v.std(ddof=1)))
    print(f"  {label:78s} {pa - pb:+.4f}  ({lo:+.3f} to {hi:+.3f})   above zero {100 * (v > 0).mean():5.1f}%   bootstrap sd {v.std(ddof=1):.4f}")
diff('S', 'B', 'small violence over history alone')
diff('A', 'S', 'institutional levels over small violence')
diff('TKFp', 'A', 'package Tobit filter over the logistic on the same inputs')
diff('TKFp', 'KFp', 'package Tobit filter over the package Kalman filter')
diff('TKFp', 'S', 'package Tobit filter over small violence')
diff('TKFp', 'B', 'package Tobit filter over history alone')
diff('I25', 'TKFp', 'REAL-TIME OBSERVER (I25) over the package Tobit filter')
diff('I25', 'A', 'real-time observer (I25) over the logistic on the same inputs')
diff('I25', 'S', 'real-time observer (I25) over small violence')
diff('I25', 'B', 'real-time observer (I25) over history alone')
diff('I25b', 'TKFp', 'whole-interval observer (I25b) over the package Tobit filter')
diff('I0', 'TKFp', 'exact-moment update at floor zero (I0) over the package Tobit filter')
diff('Ipi', 'TKFp', 'soft-threshold observer (Ipi) over the package Tobit filter')
diff('Ist', 'TKFp', 'status-aware observer (Ist, post hoc) over the package Tobit filter')
diff('I25_pkgpar', 'TKFp', 'I25 with the package parameters over the package Tobit filter')
diff('KFp', 'A', 'package Kalman filter over the logistic on the same inputs')
diff('A', 'B', 'logistic with all inputs over history alone')
diff('I25b_pkgpar', 'TKFp', 'I25b with the package parameters over the package Tobit filter')
diff('S_pub', 'S', 'small violence: release 26.1 over real time (the look-ahead)')
diff('TKFp_pub', 'TKFp', 'package Tobit: release 26.1 over real time (the look-ahead)')
diff('TKFp_pub', 'I25', 'package Tobit on release 26.1 over the real-time observer')

# ---------------------------------------------------------------- what the observer does on the rows that lost their record
print('\n== at-risk rows of the four windows by real-time reading (own vintage): rows, onsets, and mean rank percentile of the onsets')
from scipy.stats import rankdata
for wi, w in enumerate(RT['windows']):
    pass
Yt_rt, Yl_rt = o.diag_inputs(d, False); Yt_pub, Yl_pub = o.diag_inputs(d, True)
tot = {}
for wi, w in enumerate(RT['windows']):
    m = w['_TE'][None, :] & ~np.isnan(ON)
    lost = m & ((Yt_pub > 0) | (Yl_pub > 0)) & (Yt_rt == 0) & (Yl_rt == 0)
    silent = m & (Yt_pub == 0) & (Yl_pub == 0)
    seen = m & ((Yt_rt > 0) | (Yl_rt > 0))
    for nm in ['B', 'S', 'TKFp', 'I25', 'I25b', 'Ist']:
        r_ = np.full((C, T), np.nan); r_[m] = rankdata(RT['_sc'][nm][wi][m]) / m.sum()
        for lab, g in [('record lost under the rule', lost), ('silent in both records', silent), ('some recorded deaths in real time', seen)]:
            t_ = tot.setdefault((lab, nm), [0, 0, []]); t_[0] += int(g.sum()); t_[1] += int(ON[g].sum()); t_[2] += list(r_[g & (ON == 1)])
for lab in ['some recorded deaths in real time', 'record lost under the rule', 'silent in both records']:
    n_, k_ = tot[(lab, 'B')][:2]
    print(f"  {lab:36s} rows {n_:5d}, onsets {k_:2d};  mean rank percentile of those onsets: " + ', '.join(f"{nm} {np.mean(tot[(lab, nm)][2]):.3f}" for nm in ['B', 'S', 'TKFp', 'I25', 'I25b', 'Ist']))

np.savez_compressed(f'{outdir}/realtime_observer_scores.npz', ON=ON, countries=np.array(d.countries), years=years,
                    **{f'rt_{nm}': np.stack(RT['_sc'][nm]) for nm in RT['_sc']}, **{f'pub_{nm}': np.stack(PUB['_sc'][nm]) for nm in PUB['_sc']},
                    **{f'zf_{nm}': np.stack([w['_st'][nm][0] for w in RT['windows']]) for nm in ['TKFp', 'I25', 'I25b', 'Ist']},
                    **{f'Pf_{nm}': np.stack([w['_st'][nm][1] for w in RT['windows']]) for nm in ['TKFp', 'I25', 'I25b', 'Ist']})
def strip(res): return {k: v for k, v in res.items() if k not in ('_sc',)} | dict(windows=[{k: v for k, v in w.items() if not k.startswith('_')} for w in res['windows']])
json.dump(dict(published=strip(PUB), realtime=strip(RT), boot=out), open(f'{outdir}/realtime_observer_results.json', 'w'), indent=1)
print('\nwritten', f'{outdir}/realtime_observer_results.json', f'{outdir}/realtime_observer_scores.npz')
