"""
Candidate 4: the target-tube recursion of Bertsekas and Rhodes (1971) on the example of Chapter 8,
x_{k+1} = 2 x_k + u_k + d_k, |u| <= 1, |d| <= dbar, tube X_k = [-1, 1] for every k.

(a) state measured (their Proposition 2): X*_k = T*_k ∩ X_k,
        E*_{k+1} = X*_{k+1} eroded by [-dbar, dbar],   T*_k = { x : 2x + u in E*_{k+1} for some |u| <= 1 }.
    For symmetric intervals X* = [-c, c]:  c_new = min(1, (c - dbar + 1)/2).
(b) information-state version with a quantized reading of N cells: the set of possible states [-c, c]
    is split in N cells; the band is kept iff  2c/N + dbar <= c  and the recentring control is admissible.
(c) no reading: the set of possible states doubles each step.
Result: what one bit buys, measured as the largest band that can be kept for ever.
"""
from fractions import Fraction as F

def kernel_full_state(dbar, iters=200):
    c = F(1)
    for _ in range(iters):
        c_new = min(F(1), (c - dbar + 1) / 2)
        if c_new == c:
            break
        c = c_new
    return c

print('(a) state measured: largest band kept for ever (the viability kernel of the tube |x| <= 1)')
for dbar in (F(0), F(1, 10), F(1, 5), F(1, 4), F(1, 2)):
    c = kernel_full_state(dbar)
    print(f'    dbar = {float(dbar):.2f}: kernel |x| <= {float(c):.4f}   (closed form 1 - dbar = {float(1 - dbar):.4f})')

def band_range_with_reading(N, dbar):
    """bands [-c, c] that a uniform N-cell reading keeps for ever:
       keep:  2c/N + dbar <= c            <=>  c >= dbar N/(N - 2)      (N > 2), or dbar = 0 and N = 2
       outer cell x in [c - 2c/N, c]: need u with 2x+u+d in [-c, c]:  u <= -c - dbar ... and |u| <= 1  <=>  c + dbar <= 1
    """
    if N == 2:
        return (F(0), F(1)) if dbar == 0 else None
    lo = dbar * N / (N - 2)
    hi = 1 - dbar
    return (lo, hi) if lo <= hi else None

print('(b) a reading of N cells per step: bands [-c, c] of possible states that can be kept for ever')
for N in (2, 3, 4, 8):
    for dbar in (F(0), F(1, 10), F(1, 5), F(1, 4)):
        r = band_range_with_reading(N, dbar)
        txt = 'none' if r is None else f'{float(r[0]):.3f} <= c <= {float(r[1]):.3f}'
        print(f'    N = {N} ({__import__("math").log2(N):.3f} bits), dbar = {float(dbar):.2f}: {txt}')

print('(c) no reading: a band of half-width c becomes 2c + dbar after one step whatever u; no band of positive width is kept')
c = F(6, 10); k = 0
while c <= 1:
    c = 2 * c; k += 1
print(f'    from the book\'s band 0.6 with dbar = 0: outside the limit after {k} step (2 x 0.6 = 1.2 > 1)')
print()
print('Reading of the result: with no disturbance, one bit per step keeps every band up to c = 1, the whole kernel of the')
print('fully measured problem. In the sense of Bertsekas and Rhodes (1973) the sign of x is sufficiently informative there:')
print('a finer sensor adds nothing to the set that can be guaranteed. In Theorem 8.3\'s class the empty reading is.')
