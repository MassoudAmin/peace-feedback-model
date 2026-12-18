"""neighbors_check.py - robustness of the neighbours result of lead_time_and_neighbors.py (yearly real-time record, four windows).
Usage: python3 book_checks/code/neighbors_check.py [<pkg_root> <realtime_npz>]   (defaults: the repository root, book_checks/data/realtime_record.npz)
Variants: neighbours' deaths of year t only; of year t-1 only (one more year of lead); the package's earlier yearly measure
(share of land neighbours with 25 or more deaths in t-1, loops4.py); release-26.1 counts instead of the real-time record;
a placebo in which each country's neighbour list is replaced by that of another country (random permutation)."""
import sys, os, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import observer_lib as o
from bc_paths import ROOT, RECORD
warnings.filterwarnings('ignore')
root, npz = sys.argv[1:3] if len(sys.argv) > 2 else (ROOT, RECORD)
d = o.load(root, npz); C, T = d.C, d.T; years = o.YEARS; ON = d.ON
b = pd.read_csv(f'{root}/panels/borders.csv'); A = np.zeros((C, C))
for c1, c2 in zip(b.country, b.neighbour): A[d.ci[c1], d.ci[c2]] = A[d.ci[c2], d.ci[c1]] = 1
Yt, Yl = o.diag_inputs(d, False)
def feats(A_, real_time=True):
    NB = np.zeros((C, T)); NBl = np.zeros((C, T)); SH = np.zeros((C, T))
    deg = np.maximum(A_.sum(1), 1)
    for ti in range(T):
        k = ti + 1
        cur = d.R[:, k, k] if real_time else d.N[:, k]; prev = d.R[:, k - 1, k] if real_time else d.N[:, k - 1]
        NB[:, ti] = np.log1p(A_ @ cur); NBl[:, ti] = np.log1p(A_ @ prev); SH[:, ti] = (A_ @ (prev >= 25)) / deg
    return NB, NBl, SH
def run(extra, base='S'):
    aucs = []; tops = 0
    for (TR_END, TE_LO, TE_HI) in o.WIN:
        TR = years <= TR_END; TE = (years >= TE_LO) & (years <= TE_HI)
        cols = [d.since46, d.ever46] + ([Yt, Yl] if base == 'S' else []) + extra
        s, mdl = o.logit_scores(cols, ON, TR); m = o.metrics(s, ON, TE); aucs.append(m['auc']); tops += m['top']
    return np.mean(aucs), aucs, tops, mdl.coef_[0]
NB, NBl, SH = feats(A)
for lab, ex in [('history + small violence (base)', []), ('+ neighbours deaths t and t-1', [NB, NBl]), ('+ neighbours deaths t only', [NB]), ('+ neighbours deaths t-1 only', [NBl]),
                ('+ share of neighbours with 25 or more deaths in t-1 (loops4.py measure)', [SH])]:
    a, w, t, cf = run(ex); print(f'{lab:74s} {a:.4f}  ' + ' '.join(f'{x:.3f}' for x in w) + f'  top tenth {t} of 58   last-window coefficients on the added inputs {np.round(cf[4:], 3)}')
NBp, NBlp, _ = feats(A, real_time=False); a, w, t, _ = run([NBp, NBlp]); print(f"{'+ neighbours deaths t and t-1, release 26.1 counts':74s} {a:.4f}  " + ' '.join(f'{x:.3f}' for x in w) + f'  top tenth {t} of 58')
rg = np.random.default_rng(20261218); pl = []
for _ in range(200):
    perm = rg.permutation(C); Ap = A[perm][:, perm]; n1, n2, _ = feats(Ap); pl.append(run([n1, n2])[0])
pl = np.array(pl); print(f'placebo, neighbour lists permuted across countries, 200 draws: mean AUC {pl.mean():.4f}, 2.5% {np.percentile(pl, 2.5):.4f}, 97.5% {np.percentile(pl, 97.5):.4f}, max {pl.max():.4f}')
# where the gain comes from: onsets by whether the real-time record of the country itself was silent
