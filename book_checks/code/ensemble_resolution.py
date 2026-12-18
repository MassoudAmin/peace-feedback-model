"""
ensemble_resolution.py - the package's twenty models on the real-time panel (scores kept by package_scores_realtime.py):
mean test AUC, top tenth, and the resolution of the comparisons that Table 19.1 and Table C.5 make.

Usage:  python3 book_checks/code/ensemble_resolution.py [<pkg_root> <realtime_npz> <package_scores_npz>]
        (defaults: the repository root, book_checks/data/realtime_record.npz, book_checks/outputs/package_scores_realtime.npz)
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import observer_lib as o
from bc_paths import ROOT, RECORD, OUT
root, npz, s5 = sys.argv[1:4] if len(sys.argv) > 3 else (ROOT, RECORD, os.path.join(OUT, 'package_scores_realtime.npz'))
d = o.load(root, npz); ON = d.ON; years = o.YEARS; C = d.C
Z = np.load(s5, allow_pickle=False); names = [str(x) for x in Z['names']]
assert np.array_equal(np.isnan(Z['ON']), np.isnan(ON)) and np.nanmax(np.abs(Z['ON'] - ON)) == 0
TEs = [(years >= lo) & (years <= hi) for _, lo, hi in o.WIN]
S = {nm: [Z[f'w{wi}_{k}'] for wi in range(4)] for k, nm in enumerate(names)}
tab = []
for nm in names:
    mets = [o.metrics(S[nm][wi], ON, TEs[wi]) for wi in range(4)]
    tab.append((nm, np.mean([m['auc'] for m in mets]), sum(m['top'] for m in mets), [m['auc'] for m in mets]))
tab.sort(key=lambda r: -r[1])
print('== the package code, unchanged, on the real-time panel: mean test AUC over four windows, onsets in the top tenth of 58')
for k, (nm, a, t, w) in enumerate(tab): print(f'{k + 1:3d} {nm:58s} {a:.4f}  ' + ' '.join(f'{x:.3f}' for x in w) + f'  {t} of 58')
pm = {nm: [o.pair_matrix(S[nm][wi], ON, TEs[wi]) for wi in range(4)] for nm in names}
bs, sk = o.boot_mean_auc([pm[nm] for nm in names], C, 10000); ix = {nm: i for i, nm in enumerate(names)}
def find(key): return [n for n in names if n.startswith(key)][0]
E, Tb, K, A, Sm, B = find('Ensemble'), find('Tobit'), find('Kalman filter'), find('Logistic, same'), find('Logistic, history and'), find('Logistic, conflict')
print('\n== differences of mean test AUC (DeLong SE with windows independent; country bootstrap, 10,000 draws)')
def cmp(a, b, text):
    va = vb = cv = 0.0; dA = []
    for wi in range(4):
        Aa, Ab, v1, v2, c12, _, _ = o.delong_pair(S[a][wi], S[b][wi], ON, TEs[wi]); va += v1; vb += v2; cv += c12; dA.append(Aa - Ab)
    se = np.sqrt(max(va + vb - 2 * cv, 0) / 16); dif = np.mean(dA); v = bs[:, ix[a]] - bs[:, ix[b]]; lo, hi = np.percentile(v, [2.5, 97.5])
    print(f'  {text:62s} {dif:+.4f} | DeLong SE {se:.4f}, limit {1.96 * se:.3f} | bootstrap sd {v.std(ddof=1):.4f}, limit {1.96 * v.std(ddof=1):.3f}, interval {lo:+.3f} to {hi:+.3f}, above zero {100 * (v > 0).mean():.1f}%')
cmp(E, Tb, 'ensemble over Tobit filter'); cmp(E, K, 'ensemble over Kalman filter'); cmp(E, A, 'ensemble over logistic on the same inputs'); cmp(Tb, A, 'Tobit filter over logistic on the same inputs')
cmp(Tb, K, 'Tobit filter over Kalman filter'); cmp(A, Sm, 'logistic all inputs over small violence'); cmp(Sm, B, 'small violence over history alone'); cmp(E, B, 'ensemble over history alone'); cmp(E, Sm, 'ensemble over small violence')
best = tab[0][0]; n_ties = 0
print(f'\nmodels whose difference from the best ({best}) has a bootstrap interval that includes zero:')
for nm, a, t, w in tab[1:]:
    v = bs[:, ix[best]] - bs[:, ix[nm]]; lo, hi = np.percentile(v, [2.5, 97.5])
    if lo <= 0 <= hi: n_ties += 1
    print(f'   {nm:58s} best minus this {tab[0][1] - a:+.4f} ({lo:+.3f} to {hi:+.3f}) {"includes zero" if lo <= 0 <= hi else "excludes zero"}')
print(f'{n_ties} of the other {len(tab) - 1} models cannot be told from the best')
