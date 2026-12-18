"""
Candidate 2: the data-rate theorem beside Theorem 8.3 and the one-bit example of Chapter 8.

Plant of the book's example:  x_{k+1} = 2 x_k + u_k (+ d_k),  |u_k| <= 1,  limit |x_k| <= 1,
the operator knows |x_0| <= 0.6.  Tatikonda & Mitter (2004), Nair & Evans (2004):
the minimum rate is log2|a| = log2 2 = 1 bit per step.

(a) reproduce the book's numbers: no reading -> need u <= -0.2 and u >= 0.2; sign bit -> band 0.6 maps to itself
(b) counting bound with a bounded disturbance |d| <= dbar, N symbols per step (proved in the log):
        N >= a / (1 - dbar/x_max)        i.e.  bits >= log2 a - log2(1 - dbar/x_max)        (8.17)
    checked by exhaustive search over interval partitions and controls on a grid
(c) one bit with a disturbance: the band grows by dbar a side each step; three levels restore it
(d) Figure 8.2's loop at gain 1.05: unstable eigenvalue of the exactly sampled pair, bits per sample
(e) one bit delayed by one step
"""
import itertools
import numpy as np
from fractions import Fraction as F
from scipy.linalg import expm

A_, XMAX, UMAX = 2.0, 1.0, 1.0

print('(a) the book\'s example, no disturbance')
c = 0.6
# no reading: x in [-c, c]; 2x+u in [-2c+u, 2c+u] inside [-1,1]  <=>  u <= 1-2c and u >= -1+2c
print(f'    no reading: need u <= {1 - 2 * c:+.1f} and u >= {-1 + 2 * c:+.1f}: feasible = {1 - 2 * c >= -1 + 2 * c}')
lo, hi = 0.0, c
u = -c
print(f'    sign bit, x in [0, {c}], u = {u}: next state in [{2 * lo + u:+.1f}, {2 * hi + u:+.1f}]  (the same band)')
print(f'    data-rate limit log2|a| = {np.log2(A_):.3f} bit per step; the sign bit carries 1 bit: equality')
print(f'    width of the band: {2 * c} -> halved by the bit -> {c} -> doubled by the plant -> {2 * c}: it never shrinks')

print('\n(b) counting bound (8.17): smallest number of symbols N per step, N >= a/(1 - dbar/x_max)')
print('    dbar    bound on N   smallest integer N    bits log2(N)   lower bound in bits')
for dbar in (0.0, 0.05, 0.1, 0.2, 0.25, 0.3, 0.5):
    nb = A_ / (1 - dbar / XMAX)
    N = int(np.ceil(nb - 1e-12))
    print(f'    {dbar:4.2f}    {nb:8.3f}     {N:6d}             {np.log2(N):6.3f}        {np.log2(nb):6.3f}')


def safe_forever(N, dbar, c0, umax=UMAX, steps=400):
    """Uniform N-cell quantizer on the current band [-c, c], control recentres the cell.
    Returns (ok, list of band half-widths). The band after one step has half-width a*c/N + dbar."""
    c, hist = F(c0), [F(c0)]
    for _ in range(steps):
        cell = c / N                                  # half-width of one cell
        centre_max = c - cell                         # largest |cell centre|
        if A_ * float(centre_max) > umax + 1e-12:     # the recentring control must be admissible
            # use the largest admissible control instead: band no longer centred -> treat as failure of this rule
            return False, hist
        c = F(2) * cell + F(dbar)
        hist.append(c)
        if c > 1:
            return False, hist
    return True, hist


print('\n(c) one bit (N = 2) against a disturbance, from the band 0.6, sign rule u = -(band) (the book\'s rule, scaled)')
for dbar in ('1/20', '1/10', '1/5'):
    c, k, hist = F(6, 10), 0, [F(6, 10)]
    while c <= 1 and k < 1000:
        # x in [0, c]: 2x+u+d in [u-dbar, 2c+u+dbar]; best u = -c gives band c + dbar
        c = c + F(dbar); k += 1; hist.append(c)
    print(f'    dbar = {float(F(dbar)):.2f}: band half-width per step {[float(h) for h in hist[:6]]} ... leaves |x| <= 1 at step {k}')
print('    three levels (N = 3, log2 3 = %.3f bits):' % np.log2(3))
for dbar, c0 in (('1/5', '3/5'), ('1/4', '3/4'), ('1/10', '3/5')):
    # invariant band c needs  a*c/3 + dbar <= c  (c >= 3 dbar)  and control |u| = c + dbar <= 1 for the outer cells
    c0f, db = F(c0), F(dbar)
    inv = (2 * c0f / 3 + db <= c0f)
    u_outer = c0f + db          # x in [c/3, c]: 2x+u+d in [2c/3+u-db, 2c+u+db] within [-c, c] <=> -5c/3+db <= u <= -c-db
    feas = (-F(5, 3) * c0f + db <= -c0f - db) and (u_outer <= 1)
    print(f'    dbar = {float(db):.2f}, band {float(c0f):.2f}: band maps into itself = {inv}, outer-cell control u = -{float(u_outer):.2f} admissible = {feas}')

# brute-force confirmation of the counting bound on a grid: best achievable band after one step, any partition into N intervals
def best_next_band(c, N, dbar, grid=241):
    """Smallest worst-case half-width of the set of next states, over all splits of [-c, c] into N intervals
    (cut points on a grid) and all controls: a cell of length L gives a next-state set of length a*L + 2*dbar."""
    pts = np.linspace(-c, c, grid)
    best = np.inf
    for cuts in itertools.combinations(range(1, grid - 1), N - 1):
        edges = np.concatenate(([-c], pts[list(cuts)], [c]))
        worst = max(np.diff(edges)) * A_ + 2 * dbar          # longest next-state set (full length)
        best = min(best, worst / 2)
    return best

print('\n    brute force over all cut points (grid of 241): smallest achievable next half-band from the band c')
for N, dbar, c in ((2, 0.0, 0.6), (2, 0.1, 0.6), (3, 0.2, 0.6), (3, 0.25, 0.75)):
    b = best_next_band(c, N, dbar, grid=241 if N == 2 else 61)
    print(f'    N = {N}, dbar = {dbar:4.2f}, c = {c:4.2f}: best next half-band {b:.4f}  (formula a c/N + dbar = {A_ * c / N + dbar:.4f}); stays within c: {b <= c + 1e-9}')

# Monte Carlo and adversarial runs of the three-level rule at dbar = 0.2, band 0.6
rng = np.random.default_rng(1)
c, dbar = 0.6, 0.2
viol = 0
for run in range(2000):
    x = rng.uniform(-c, c)
    for k in range(500):
        cellw = 2 * c / 3
        idx = min(int((x + c) // cellw), 2)
        lo = -c + idx * cellw
        centre = lo + cellw / 2
        u = -2 * centre
        d = rng.choice([-dbar, dbar]) if run % 2 else rng.uniform(-dbar, dbar)
        x = 2 * x + u + d
        if abs(x) > c + 1e-12 or abs(u) > 1 + 1e-12:
            viol += 1
print(f'    three-level rule, dbar = 0.2, band 0.6: 2,000 runs of 500 steps (random and extreme disturbances): violations = {viol}')

print('\n(d) Figure 8.2: pair (8.13) with loop gain k12*k21, slower time constant four times the faster, sampling interval half the faster')
for g in (0.40, 0.90, 1.05):
    for (t1, t2) in ((1.0, 4.0), (4.0, 1.0)):
        k = np.sqrt(g)
        Ac = np.array([[-1 / t1, k / t1], [k / t2, -1 / t2]])
        s = np.max(np.linalg.eigvals(Ac).real)
        lam = np.max(np.abs(np.linalg.eigvals(expm(Ac * 0.5))))
        bits = max(0.0, np.log2(lam))
        qc = max(0.0, 1 - 1 / lam ** 2)
        print(f'    gain {g:4.2f}, tau1 = {t1:.0f}, tau2 = {t2:.0f}: continuous eigenvalue {s:+.5f}, sampled {lam:.5f}, '
              f'data rate {bits:.5f} bit/sample' + (f' (one bit every {1 / bits:.0f} samples)' if bits > 0 else '') +
              f', critical arrival probability {qc:.4f}')
print('    Texas loop gains 0.215 and 0.43 (equation (8.14)): both below one -> no unstable mode -> rate 0, critical arrival probability 0')

print('\n(e) the sign bit delayed by one step (the bit about x_{k-1} arrives at k)')
# at time k the operator knows x_k within a set of length m (the full band); u_k must put 2x+u in [-1,1] for all of it
m = 1.2
print(f'    set of possible x_k when u_k is chosen has length {m}; its image has length {2 * m} > 2 (the limit): no admissible u; safe only if the band is <= 0.5')
