"""
Item 9: which measurement to ask for next. The rule in the book's terms: buy the reading that most shrinks the
information set at the boundary, or most raises the margin M, per unit of cost. Applied to the book's numbers.

(a) Timing margin, M = TB - tau_d - tau_a: what each candidate purchase adds.
    Chapter 9 (insulin): TB = 15, tau_d = 10, tau_a = 15 min.   Chapter 7 (grid-gas seam): TB = 45, tau_d = 8, tau_a = 12 + 30.
    A sensor can return at most its own delay: delta M <= tau_d.
(b) Texas loop gain (Chapter 8): the record leaves g between 0.215 and 0.43; what each further record would settle.
(c) Hospital generator (Chapter 22): endurance 71 h at full load, 133 h at half load, roads closed 96 h.
(d) Observability Gramian of the positive pair of Figure 8.2 with a reading of x1 or of x2 (log-determinant).
"""
import numpy as np
from scipy.linalg import expm

def table(name, TB, td, ta, options):
    M0 = TB - td - ta
    print(f'  {name}: M = {TB} - {td} - {ta} = {M0:+.0f} min; the most any sensor can add is tau_d = {td} min, giving {M0 + td:+.0f}')
    rows = []
    for label, TB2, td2, ta2 in options:
        M = TB2 - td2 - ta2
        rows.append((M - M0, label, M))
    for gain, label, M in sorted(rows, reverse=True):
        print(f'     {label:58s} adds {gain:+5.0f} min -> M = {M:+.0f}')

print('(a) what each purchase adds to the timing margin')
table('Chapter 9, insulin', 15, 10, 15, [
    ('forecast of the reading 30 min ahead (Tw replaces TB)', 30, 10, 15),
    ('sensor with half the lag (tau_d 10 -> 5)', 15, 5, 15),
    ('sensor with no lag (tau_d -> 0)', 15, 0, 15),
    ('faster rescue (tau_a 15 -> 10)', 15, 10, 10)])
table('Chapter 7, grid-gas seam', 45, 8, 42, [
    ('forecast of the reading 60 min ahead (Tw replaces TB)', 60, 8, 42),
    ('second channel (tau_d 8 -> 3)', 45, 3, 42),
    ('sensor with no delay (tau_d -> 0)', 45, 0, 42),
    ('authority given in advance (tau_a 42 -> 37)', 45, 8, 37),
    ('resource that responds in 15 min (tau_a 42 -> 27)', 45, 8, 27)])

print('\n(b) Texas loop gain, equation (8.14), shares from the inquiry: power loss 21.5 percent, mixed causes 21.3 percent')
lo, hi = 0.215, 0.43
amp = lambda g: 1 / (1 - g)
print(f'  record as it is: g in [{lo}, {hi}], final loss / first loss in [{amp(lo):.3f}, {amp(hi):.3f}]; a reserve sized at {hi} is {amp(hi) / amp(lo):.3f} times the one needed at {lo}')
print(f'  distance of the whole interval from the stability limit g = 1: {1 - hi:.2f}; no reading inside it changes the verdict "stable"')
cands = [
    ('assign the mixed-cause 21.3 percent, feeder by feeder', hi - lo, 0.0),
    ('split the 21.5 percent between ordered shedding and storm damage', 0.0, lo),
    ('finer coding of the 43 percent lost to freezing', 0.0, 0.0)]
for label, top, bottom in cands:
    print(f'     {label:66s} settles {top + bottom:.3f} of g (upper part {top:.3f}, lower part {bottom:.3f})')
print(f'  with both of the first two the honest interval [0, {hi}] (width {hi:.2f}, amplification 1 to {amp(hi):.2f}) becomes a point')

print('\n(c) hospital generator: endurance against a road closure of 96 h')
tank = 10000.0
for label, burn in (('full load', 140.0), ('half load', 75.0)):
    T = tank / burn
    print(f'  {label}: {T:.1f} h; margin against 96 h: {T - 96:+.1f} h')
print('  information set of the margin with the load unknown: [-24.6, +37.3] h, both signs; a reading of the load leaves one sign.')
print('  a finer fuel gauge moves each end by the gauge error over the burn: 1 percent of the tank = %.1f h at full load, %.1f h at half load: it cannot change the sign' % (100 / 140, 100 / 75))

print('\n(d) observability Gramian of the pair (8.13), Figure 8.2 numbers, 40 samples; log-determinant by reading')
for g in (0.4, 0.9):
    for (t1, t2) in ((1.0, 4.0), (4.0, 1.0)):
        k = np.sqrt(g)
        A = expm(np.array([[-1 / t1, k / t1], [k / t2, -1 / t2]]) * 0.5)
        out = []
        for C in (np.array([[1.0, 0.0]]), np.array([[0.0, 1.0]]), np.eye(2)):
            W = sum(np.linalg.matrix_power(A.T, j) @ C.T @ C @ np.linalg.matrix_power(A, j) for j in range(40))
            out.append(np.linalg.slogdet(W)[1])
        slow = 'x2' if t2 > t1 else 'x1'
        print(f'  gain {g}, tau1 = {t1:.0f}, tau2 = {t2:.0f} (slow state {slow}): log det W, read x1: {out[0]:6.2f}; read x2: {out[1]:6.2f}; both: {out[2]:6.2f}; '
              f'gain of the second sensor after x1: {out[2] - out[0]:.2f}, after x2: {out[2] - out[1]:.2f}')
