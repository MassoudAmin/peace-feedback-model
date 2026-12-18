"""
shortest_warning.py - the shortest achievable warning from the monthly death record (Page 1954; Lorden 1971; Moustakides 1986).

Usage:  python3 book_checks/code/shortest_warning.py [<GEDEvent_v26_1.csv>]   (default: data/GEDEvent_v26_1.csv)

Setting of the theorems: independent readings X1, X2, ...; density f0 up to an unknown time, f1 after it.
A stopping rule T with mean time to a false alarm E_inf[T] >= gamma has worst-case mean delay (Lorden's criterion)
at least (log gamma / I)(1 + o(1)) as gamma grows, I = KL(f1 || f0) = sum f1 log(f1/f0)   (Lorden 1971, Theorem 3),
and Page's CUSUM rule with its threshold set so that E_inf[T] = gamma attains the minimum exactly (Moustakides 1986).

Applied here.  Monthly state-based deaths by country, UCDP GED 26.1 (the back-filled record, so more than a
forecaster had), built as in code/silence_sensitivity.py of the package.
  onset month     first month with >= 25 deaths after 24 months each below 25  (new fighting; every such month)
  war onset       the same and >= 1,000 deaths within twelve months, first per country (the nineteen of Chapter 18)
  build-up        the L months before an onset month (each is below 25 by the definition)          -> f1
  quiet           months below 25 whose 24 preceding months are each below 25, outside every build-up -> f0
  reading         the month's recorded deaths in three bands: 0, 1-9, 10-24
The readings are treated as independent draws within each regime (the theorems' hypothesis; persistence within the
build-up would lower the information further).  The bound for a lasting change also bounds the delay for a build-up
that ends after L months.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from bc_paths import DATA
csv = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DATA, 'GEDEvent_v26_1.csv')
g = pd.read_csv(csv, usecols=['country', 'date_start', 'type_of_violence', 'best'])
g = g[g.type_of_violence == 1]; g['ym'] = pd.to_datetime(g.date_start).dt.to_period('M')
idx = pd.period_range('1989-01', '2025-12', freq='M')
cm = g.groupby(['country', 'ym']).best.sum().unstack(fill_value=0).reindex(columns=idx, fill_value=0)
V = cm.values; names = list(cm.index); nC, nM = V.shape
print(f'monthly panel: {nC} countries with any state-based event, {nM} months 1989-01 to 2025-12')

def onsets(war):
    out = []
    for c in range(nC):
        v = V[c]; t = 24
        while t < nM - (12 if war else 0):
            if v[t - 24:t].max() < 25 and v[t] >= 25 and (not war or v[t:t + 12].sum() >= 1000):
                out.append((c, t))
                if war: break
            t += 1
    return out
war = onsets(True); new = onsets(False)
sil = sum(V[c, t - 6:t].sum() == 0 for c, t in war)
print(f'control: war onsets {len(war)}, of which silent in the six months before {sil}   (book: nineteen, eleven)')
print(f'onset months at the 25-death level (every one, all countries): {len(new)}; silent in the six months before: {sum(V[c, t - 6:t].sum() == 0 for c, t in new)}')

def band(x): return np.digitize(x, [0.5, 9.5])            # 0 -> 0, 1-9 -> 1, 10-24 -> 2
def dists(ons, L, allons):
    pre = np.zeros((nC, nM), bool)
    for c, t in allons: pre[c, max(0, t - 12):t + 1] = True          # keep every build-up (up to 12 months) and onset month out of "quiet"
    quiet = np.zeros((nC, nM), bool)
    for c in range(nC):
        v = V[c]
        for t in range(24, nM):
            if v[t] < 25 and v[t - 24:t].max() < 25 and not pre[c, t]: quiet[c, t] = True
    f0 = np.bincount(band(V[quiet]), minlength=3).astype(float)
    b1 = [band(V[c, t - L:t]) for c, t in ons]
    return f0, b1
def kl(f1, f0):
    p1 = f1 / f1.sum(); p0 = f0 / f0.sum(); m = p1 > 0
    return float((p1[m] * np.log(p1[m] / p0[m])).sum()), p1, p0

def cusum_exact(p0, p1, gamma, nsim=20000, seed=1):
    """Page's rule on the banded reading: W <- max(0, W + log(p1[x]/p0[x])), alarm at W >= b.  The threshold b is the smallest
       on a fine grid with mean time to false alarm >= gamma (Monte Carlo); returns b, that mean time, and the mean delay from W = 0 under f1."""
    rg = np.random.default_rng(seed); llr = np.log(np.maximum(p1, 1e-12) / p0)
    def run(p, b, n, cap):
        W = np.zeros(n); Tt = np.zeros(n); alive = np.ones(n, bool); t = 0
        while alive.any() and t < cap:
            t += 1; x = rg.choice(3, size=int(alive.sum()), p=p)
            W[alive] = np.maximum(0.0, W[alive] + llr[x]); hit = np.zeros(n, bool); hit[alive] = W[alive] >= b
            Tt[hit] = t; alive &= ~hit
        Tt[alive] = cap; return Tt.mean()
    lo, hi = 0.01, 12.0
    for _ in range(18):
        mid = 0.5 * (lo + hi); arl = run(p0, mid, 4000, int(gamma * 40))
        if arl >= gamma: hi = mid
        else: lo = mid
    b = hi; arl = run(p0, b, nsim, int(gamma * 60)); delay = run(p1, b, nsim, 100000)
    return b, arl, delay

rg = np.random.default_rng(20261218)
for lab, ons in [('all onset months at the 25-death level', new), ('the nineteen war onsets', war)]:
    for L in (6, 12):
        f0, b1 = dists(ons, L, new); f1 = np.bincount(np.concatenate(b1), minlength=3).astype(float)
        I, p1, p0 = kl(f1, f0)
        # bootstrap over onsets for I
        Ib = []
        for _ in range(2000):
            pick = rg.integers(0, len(b1), len(b1)); ff = np.bincount(np.concatenate([b1[i] for i in pick]), minlength=3).astype(float); Ib.append(kl(ff, f0)[0])
        lo, hi = np.percentile(Ib, [2.5, 97.5])
        print(f'\n== {lab}; build-up window L = {L} months ({len(ons)} onsets, {int(f1.sum())} build-up months; {int(f0.sum())} quiet months)')
        print(f'   reading bands 0 / 1-9 / 10-24:  quiet f0 = {p0[0]:.4f} / {p0[1]:.4f} / {p0[2]:.4f};  build-up f1 = {p1[0]:.4f} / {p1[1]:.4f} / {p1[2]:.4f}')
        print(f'   information per month I = KL(f1 || f0) = {I:.3f} nats (95% interval over onsets {lo:.3f} to {hi:.3f})')
        for gamma, txt in [(12, 'one false alarm a year per country'), (60, 'one in five years'), (120, 'one in ten years')]:
            line = f'   {txt:36s} gamma = {gamma:3d} months: first-order bound log(gamma)/I = {np.log(gamma) / I:5.1f} months (interval {np.log(gamma) / hi:.1f} to {np.log(gamma) / lo:.1f})'
            if L == 6:
                b, arl, dl = cusum_exact(p0, p1, gamma); line += f';  Page rule at threshold {b:.2f}: mean time to false alarm {arl:.0f}, mean delay {dl:.1f} months'
            print(line)
# the frontier of Page's rule for the main case: mean time to false alarm against mean delay
f0, b1 = dists(new, 6, new); f1 = np.bincount(np.concatenate(b1), minlength=3).astype(float); I, p1, p0 = kl(f1, f0)
print('\n== Page rule, all onset months, L = 6: mean time to a false alarm (months, per quiet country) against mean delay (months)')
for gamma in (12, 24, 36, 60, 84, 120, 180, 240):
    b, arl, dl = cusum_exact(p0, p1, gamma, seed=7); print(f'   target {gamma:3d}: threshold {b:.2f}, mean time to false alarm {arl:6.0f}, mean delay {dl:5.1f};  first-order bound log(target)/I = {np.log(gamma) / I:.1f}')
# sensitivity: quiet months of every one of the 199 panel countries (those never in the record add 90 x 420 months of zeros)
f0all = f0.copy(); f0all[0] += (199 - nC) * (nM - 24); Ia, p1a, p0a = kl(f1, f0all)
print(f'\nsensitivity, quiet months of all 199 countries ({int(f0all.sum())} months): f0 = {p0a[0]:.4f} / {p0a[1]:.4f} / {p0a[2]:.4f}; I = {Ia:.3f} nats per month')
for gamma in (60, 120, 240):
    b, arl, dl = cusum_exact(p0a, p1a, gamma, seed=11); print(f'   target {gamma:3d}: threshold {b:.2f}, mean time to false alarm {arl:6.0f}, mean delay {dl:5.1f};  first-order bound {np.log(gamma) / Ia:.1f}')
# the same with the build-up split by whether the six months were silent
f0, b1 = dists(new, 6, new); s = np.array([x.sum() == 0 for x in b1])
print(f'\nonset months whose six-month build-up shows no recorded death: {int(s.sum())} of {len(b1)}: for these f1 puts all its mass on zero and I = log(1/f0(0)) = {np.log(f0.sum() / f0[0]):.4f} nats per month')
f1n = np.bincount(np.concatenate([b for b, z in zip(b1, s) if not z]), minlength=3).astype(float); In, p1n, p0n = kl(f1n, f0)
print(f'the other {int((~s).sum())}: f1 = {p1n[0]:.3f} / {p1n[1]:.3f} / {p1n[2]:.3f}, I = {In:.3f} nats per month; log(120)/I = {np.log(120) / In:.1f} months')
