"""Candidate 1, context: dwell time (Liberzon and Morse 1999; Hespanha and Morse 1999).
Two closed loops, each asymptotically stable; switching between them too often is unstable; switching slowly enough is stable.
A1 = [[-0.1, 1], [-10, -0.1]],  A2 = [[-0.1, 10], [-1, -0.1]]  (both have eigenvalues -0.1 +/- 3.16j).
(1) periodic switching with dwell T in each mode: spectral radius of expm(A2 T) expm(A1 T).
(2) a dwell time that is sufficient: ||expm(A_i t)|| <= c exp(-lam t); any switching signal with dwell >= T* = ln(c)/lam gives a contraction
    per interval; checked on random switching signals with dwell >= T*.
"""
import numpy as np
from scipy.linalg import expm
A1 = np.array([[-0.1, 1.0], [-10.0, -0.1]]); A2 = np.array([[-0.1, 10.0], [-1.0, -0.1]])
print("eigenvalues:", np.round(np.linalg.eigvals(A1), 3), np.round(np.linalg.eigvals(A2), 3))
print("(1) periodic switching, dwell T in each mode: spectral radius of one cycle, growth rate per unit time")
for T in (0.1, 0.25, 0.4967, 1.0, 2.0, 5.0, 10.0, 12.0, 15.0, 25.0):
    r = np.abs(np.linalg.eigvals(expm(A2 * T) @ expm(A1 * T))).max()
    print("   T=%6.3f  rho=%10.4g  rate=%+.4f  %s" % (T, r, np.log(r) / (2 * T), "UNSTABLE" if r > 1 else "stable"))
# worst periodic dwell
Ts = np.linspace(0.01, 30, 6000); rr = np.array([np.log(np.abs(np.linalg.eigvals(expm(A2 * T) @ expm(A1 * T))).max()) / (2 * T) for T in Ts])
print("   worst growth rate %+.4f at T=%.3f ; periodic switching is unstable for some T up to %.2f" % (rr.max(), Ts[rr.argmax()], Ts[rr > 0].max()))
# overshoot constant: sup_t ||expm(A t)|| exp(0.1 t) = c
ts = np.linspace(0, 20, 20001); c = max(max(np.linalg.norm(expm(A * t), 2) * np.exp(0.1 * t) for t in ts[::20]) for A in (A1, A2))
lam = 0.1; Tstar = np.log(c) / lam
print("(2) ||expm(A_i t)|| <= c exp(-0.1 t) with c = %.4f ; sufficient dwell time T* = ln(c)/0.1 = %.2f" % (c, Tstar))
rng = np.random.default_rng(0); worst = -1e9
for trial in range(2000):
    M = np.eye(2); t = 0.0; mode = rng.integers(2)
    for _ in range(30):
        T = Tstar * (1.0 + rng.exponential(0.3)); M = expm((A1 if mode == 0 else A2) * T) @ M; t += T; mode = 1 - mode
    worst = max(worst, np.log(np.linalg.norm(M, 2)) / t)
print("   2,000 random switching signals with every dwell >= T*: largest growth rate of ||x|| = %+.4f per unit time (negative = decays)" % worst)
