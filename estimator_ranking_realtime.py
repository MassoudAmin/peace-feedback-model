"""
estimator_ranking_realtime.py
code/estimator_ranking.py for the death record as released: runs code/state_estimators_realtime.py
on the four rolling test windows and ranks the estimators (Tables 19.1 and C.5).

    fit through 2005, test 2006-2010;  fit through 2010, test 2011-2015;
    fit through 2015, test 2016-2020;  fit through 2020, test 2021-2024.

Usage, from the package root:  python3 code/estimator_ranking_realtime.py [version]
version: recorded (release 26.1, the control; reproduces estimator_ranking.py), dyadic (the
annual-release rule; primary and the default), strict, lenient, vintage (releases as published
for predictor years 2015-2024), snapshot (windows 3 and 4 only). See code/realtime_lib.py.

Added to the shipped table: for each estimator the gain over conflict history and over the
logistic regression on the same inputs, as the mean over the windows, with a 95 percent interval
from 2,000 resamples of countries (the same draw in every window, as in code/precursor_ranking.py;
set the environment variable NBOOT for another number),
and, for a version other than recorded, the loss against release 26.1 with its interval.
The scores are kept in outputs/realtime_scores_<version>.npz so that the comparison does not refit.
"""
import os, sys, json, subprocess, tempfile
import numpy as np
from sklearn.metrics import roc_auc_score
VERSION = sys.argv[1] if len(sys.argv) > 1 else 'dyadic'
NBOOT = int(os.environ.get('NBOOT', 2000))                    # resamples of countries for the intervals
ALLWIN = [(2005, 2006, 2010), (2010, 2011, 2015), (2015, 2016, 2020), (2020, 2021, 2024)]
def run(version):
    """Runs the four windows (two for snapshot); returns the summary rows and the score arrays, cached in outputs/."""
    WIN = ALLWIN[2:] if version == 'snapshot' else ALLWIN; cache = f'outputs/realtime_scores_{version}.npz'
    if os.path.exists(cache):
        z = np.load(cache, allow_pickle=True); return json.loads(str(z['summary'])), [dict(names=list(z['names']), p25=z[f'p25_{k}'], ON=z['ON'], TE=z[f'TE_{k}']) for k in range(len(WIN))], WIN
    res, sc = [], []
    for tr, lo, hi in WIN:
        f = tempfile.mktemp(suffix='.json'); g = tempfile.mktemp(suffix='.npz')
        env = dict(os.environ, TR_END=str(tr), TE_LO=str(lo), TE_HI=str(hi), FAST='1', DUMP=f, SCORES=g, VERSION=version)
        subprocess.run([sys.executable, 'code/state_estimators_realtime.py'], env=env, check=True, stdout=subprocess.DEVNULL)
        res.append({r['name']: r for r in json.load(open(f))}); z = np.load(g); sc.append(dict(names=list(z['names']), p25=z['p25'], ON=z['ON'], TE=z['TE']))
        os.remove(f); os.remove(g)
    np.savez_compressed(cache, summary=json.dumps(res), names=np.array(sc[0]['names']), ON=sc[0]['ON'], **{f'p25_{k}': s['p25'].astype(np.float64) for k, s in enumerate(sc)}, **{f'TE_{k}': s['TE'] for k, s in enumerate(sc)})
    return res, sc, WIN
res, sc, WIN = run(VERSION); names = list(res[0].keys()); nw = len(WIN)
ON = sc[0]['ON']; C = ON.shape[0]
def masks(k): return sc[k]['TE'][None, :] & ~np.isnan(ON)
def boot(pairs, n=NBOOT, seed=20261218):
    """pairs: for each window (scores a, scores b, mask). 95 percent interval of the mean over windows of AUC(a) - AUC(b)."""
    rng = np.random.default_rng(seed); out = []
    for _ in range(n):
        pick = rng.integers(0, C, C); v = []
        for a, b, m in pairs:
            mm = m[pick]; y = ON[pick][mm]
            if 0 < y.sum() < len(y): v.append(roc_auc_score(y, a[pick][mm]) - roc_auc_score(y, b[pick][mm]))
        out.append(np.mean(v))
    return np.percentile(out, [2.5, 97.5])
S = lambda k, n: sc[k]['p25'][sc[k]['names'].index(n)]
BASE, SAME = 'Logistic, conflict history (baseline)', 'Logistic, same inputs as the filters'
rows = []
for n in names:
    a = [r[n]['auc'] for r in res]; w = [r[n]['war'] for r in res]
    rows.append((n, np.mean(a), a, sum(r[n]['top'] for r in res), sum(r[n]['n'] for r in res), np.mean(w), sum(r[n]['wtop'] for r in res), sum(r[n]['wn'] for r in res)))
rows.sort(key=lambda r: -r[1])
print(f'death inputs: {VERSION}' + ('' if NBOOT == 2000 else f'   (intervals from {NBOOT} resamples of countries)'))
print('Onsets per window:', [res[k][names[0]]['n'] for k in range(nw)], ' escalations to war per window:', [res[k][names[0]]['wn'] for k in range(nw)])
print(f"{'rank':4s} {'estimator':58s} {'mean onset AUC':>14s}  " + ' '.join(f'{f"{lo}-{str(hi)[2:]}":>7s}' for _, lo, hi in WIN) + f"  {'top tenth':>10s}  {'mean war AUC':>12s} {'top tenth':>10s}")
for k, r in enumerate(rows):
    print(f"{k+1:<4d} {r[0]:58s} {r[1]:14.3f}  " + ' '.join(f'{x:7.3f}' for x in r[2]) + f"  {f'{r[3]} of {r[4]}':>10s}  {r[5]:12.3f} {f'{r[6]} of {r[7]}':>10s}")
best = rows[0][1]
print(f'\nEstimators within 0.02 of the best mean onset AUC ({best:.3f}): ' + '; '.join(r[0] for r in rows if best - r[1] <= 0.02))
auc = {n: np.mean([res[k][n]['auc'] for k in range(nw)]) for n in names}
single = [n for n in names if not n.startswith('Logistic') and not n.startswith('Ensemble')]
print(f'Of the {len(single)} single estimators, {sum(auc[n] < auc[SAME] for n in single)} score below the logistic regression on the same inputs ({auc[SAME]:.3f}).')
print(f"\n{'estimator':58s} {'gain over conflict history (95%)':>34s} {'gain over the regression on the same inputs (95%)':>52s}")
for r in rows:
    n = r[0]
    if n == BASE: continue
    lo1, hi1 = boot([(S(k, n), S(k, BASE), masks(k)) for k in range(nw)])
    line = f'{n:58s} {f"{auc[n] - auc[BASE]:+.3f} ({lo1:+.3f} to {hi1:+.3f})":>34s}'
    if n != SAME:
        lo2, hi2 = boot([(S(k, n), S(k, SAME), masks(k)) for k in range(nw)]); line += f' {f"{auc[n] - auc[SAME]:+.3f} ({lo2:+.3f} to {hi2:+.3f})":>52s}'
    print(line)
if VERSION != 'recorded':
    r0, s0, W0 = run('recorded'); off = len(W0) - nw
    print(f"\n{'estimator':58s} {'release 26.1':>12s} {'this version':>12s} {'loss (95%)':>28s}" + ('   [windows 3 and 4 only]' if off else ''))
    for r in rows:
        n = r[0]
        if n == BASE: continue
        a0 = np.mean([r0[k + off][n]['auc'] for k in range(nw)]); S0 = lambda k, n=n: s0[k + off]['p25'][s0[k + off]['names'].index(n)]
        lo, hi = boot([(S0(k), S(k, n), masks(k)) for k in range(nw)])
        print(f'{n:58s} {a0:12.3f} {auc[n]:12.3f} {f"{a0 - auc[n]:+.3f} ({lo:+.3f} to {hi:+.3f})":>28s}')
