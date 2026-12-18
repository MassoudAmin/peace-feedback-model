"""Candidate 2. Delayed correction x(k+1) = x(k) - K x(k-d).
(a) Levin and May (1976): asymptotically stable iff 0 < K < 2 cos(d pi/(2d+1)) = 2 sin(pi/(2(2d+1))).
    Confirm from the roots of z^(d+1) - z^d + K = 0 by bisection on K.
(b) No-overshoot threshold: the dominant root is real and positive iff K <= d^d/(d+1)^(d+1).
(c) Reproduce the sequences printed in Chapter 24 (Figure 24.1, Exercise 24.1) and Chapter 16.
(d) Continuous-time counterpart: dx/dt = -k x(t - tau) stable iff k tau < pi/2; the discrete bound against (pi/2)/(d + 1/2).
"""
import numpy as np
from scipy.special import lambertw

def rho(K, d):
    c = np.zeros(d + 2); c[0] = 1.0; c[1] = -1.0; c[-1] += K
    return np.abs(np.roots(c)).max()

def crit_numeric(d):
    lo, hi = 1e-9, 2.5
    # rho<1 on (0,K*); find the first K where rho crosses 1
    Ks = np.linspace(1e-6, 2.2, 22001)
    r = np.array([rho(K, d) for K in Ks])
    i = np.argmax(r >= 1.0)
    lo, hi = Ks[i - 1], Ks[i]
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if rho(mid, d) < 1: lo = mid
        else: hi = mid
    return 0.5 * (lo + hi), bool((r[:i] < 1).all())

print("(a) stability limit of x(k+1) = x(k) - K x(k-d)")
print(" d   2cos(d*pi/(2d+1))  2sin(pi/(2(2d+1)))  numeric limit   stable on whole (0,K*)   (pi/2)/(d+1/2)   no-overshoot d^d/(d+1)^(d+1)")
for d in range(0, 9):
    a = 2 * np.cos(d * np.pi / (2 * d + 1)); b = 2 * np.sin(np.pi / (2 * (2 * d + 1)))
    num, allst = crit_numeric(d)
    no = (d ** d) / ((d + 1) ** (d + 1)) if d > 0 else 1.0
    print(" %d   %.6f           %.6f            %.6f        %s                    %.4f           %.4f" % (d, a, b, num, allst, (np.pi / 2) / (d + 0.5), no))

print("\n(a') K slightly negative: unstable (root at z>1):", [round(rho(-0.01, d), 4) for d in range(0, 4)])

print("\n(b) dominant root real and positive up to d^d/(d+1)^(d+1)?")
for d in range(1, 6):
    Kc = d ** d / (d + 1) ** (d + 1)
    for K in (0.98 * Kc, 1.02 * Kc):
        c = np.zeros(d + 2); c[0] = 1.0; c[1] = -1.0; c[-1] += K
        z = np.roots(c); zd = z[np.argmax(np.abs(z))]
        print("  d=%d K=%.4f (%.2f of threshold %.4f): dominant root %s |z|=%.4f" % (d, K, K / Kc, Kc, np.round(zd, 4), abs(zd)))

def run(K, d, e0, n, target=None, start=None):
    """error recursion e(k+1) = e(k) - K e(k-d); first d+1 errors equal e0 (no correction has landed yet)"""
    e = [e0] * (d + 1)
    while len(e) < n: e.append(e[-1] - K * e[-1 - d])
    return np.array(e)

print("\n(c) sequences printed in the book")
for K in (0.5, 1.0, 1.5, 2.0):
    e = run(K, 0, 10.0, 6); print("  Fig 24.1A  K=%.1f  y = 10 - e:" % K, np.round(10 - e[1:], 2))
e = run(1.0, 1, 10.0, 15); print("  Fig 24.1B  d=1 K=1    y = 10 - e:", np.round(10 - e[2:], 2), " <- 10,20,20,10,0,0 repeating (limit K*=1)")
e = run(0.5, 2, 40.0, 40); print("  Ex 24.1   d=2 K=0.5  e:", np.round(e[:12], 2), " min e = %.2f (overshoot %.1f) ; rho=%.4f ; K/K* = %.3f" % (e.min(), -e.min(), rho(0.5, 2), 0.5 / (2 * np.sin(np.pi / 10))))
e = run(0.25, 2, 40.0, 40); print("  Ex 24.1   d=2 K=0.25 e:", np.round(e[:11], 2), " min e = %.2f ; rho=%.4f ; K/K* = %.3f" % (e.min(), rho(0.25, 2), 0.25 / (2 * np.sin(np.pi / 10))))
for K in (4 / 27, 0.25, 0.5, 0.6, 0.618, 0.62, 0.7):
    e = run(K, 2, 40.0, 400)
    k10 = next((i for i in range(len(e)) if np.all(np.abs(e[i:]) < 4.0)), None)
    print("  d=2 K=%.4f: rho=%.4f  overshoot=%.2f  periods until |e| stays below 10%% of 40: %s  |e| at k=399: %.3g" % (K, rho(K, 2), max(0, -e.min()), k10, abs(e[-1])))
print("  Chapter 16 sentence (d=1): oscillates once g > 0.25, diverges once g > 1:")
for g in (0.2, 0.25, 0.26, 0.9, 1.0, 1.05):
    z = np.roots([1, -1, g]); print("    g=%.2f roots %s max|z|=%.4f" % (g, np.round(z, 4), np.abs(z).max()))

print("\n(d) continuous time dx/dt = -k x(t - tau): rightmost root via Lambert W")
for kt in (1.0, 1.5, 1.5707, 1.5709, 2.0):
    s = max((lambertw(-kt, j)).real for j in range(-4, 5)); print("  k*tau=%.4f  Re(s)*tau=%+.5f" % (kt, s))

print("\n(e) largest whole delay d that keeps a gain K stable:  d < (pi/(2 asin(K/2)) - 1)/2")
for K in (1.0, 0.5, 0.25, 0.22, 0.2, 0.1):
    dmax = (np.pi / (2 * np.arcsin(K / 2)) - 1) / 2
    print("  K=%.2f: d < %.3f, so largest stable whole delay %d ; rule of thumb 1/K = %.2f ; continuous rule (pi/2)/K = %.2f" % (K, dmax, int(np.ceil(dmax) - 1), 1 / K, np.pi / 2 / K))
