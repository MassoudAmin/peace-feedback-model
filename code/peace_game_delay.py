"""Candidate 2, applied to the book's laboratory peace game (Chapter 20, script peace_game.py of the replication package).
The violence loop of the game between shocks is  V(t+1) = V(t) [1 + a - c V(t - d)],  a = b2 - b4*T,  c = b3*T*K*chi,
d = tau_d + tau_a (enforcement u = K * observation, observation = chi * V late by tau_d, applied tau_a later).
This is a difference-delay equation of the kind Levin and May (1976) studied. Its equilibrium V* = a/c has the
linearization v(t+1) = v(t) - a v(t-d): stable iff a < 2 sin(pi/(2(2d+1))).  The team gain K does not enter.
Checks: (1) reproduce the book's delay sweep with the package's own function; (2) the local bound;
(3) the full linearization with the fear path in the observation; (4) the deterministic game without shocks or noise.
Usage: python3 book_checks/code/peace_game_delay.py [<folder that holds peace_game.py>]   (default: code/ of the repository)
"""
import sys, os, importlib.util, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bc_paths import ROOT
spec = importlib.util.spec_from_file_location("peace_game", (sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "code")) + "/peace_game.py")
pg = importlib.util.module_from_spec(spec); spec.loader.exec_module(pg)
P = pg.P
a = P['b2'] - P['b4'] * P['T']
print("net open-loop persistence a = b2 - b4*T = %.3f ; own gain b2 = %.2f ; rule of thumb (17.11): 1/max(b2,c2h) = %.1f rounds" % (a, P['b2'], 1 / max(P['b2'], P['c2h'])))
print("\n(2) local bound a < 2 sin(pi/(2(2d+1)))")
for d in range(2, 10):
    lim = 2 * np.sin(np.pi / (2 * (2 * d + 1)))
    c = np.zeros(d + 2); c[0] = 1; c[1] = -1; c[-1] = a
    print("  total delay d=%d: limit %.4f  a=%.2f -> %s ; spectral radius %.4f ; with own gain 0.25: %s" % (d, lim, a, "stable" if a < lim else "UNSTABLE", np.abs(np.roots(c)).max(), "stable" if 0.25 < lim else "UNSTABLE"))
print("  largest stable whole delay: net gain %.2f -> %d rounds ; own gain 0.25 -> %d rounds" % (a, int(np.ceil((np.pi / (2 * np.arcsin(a / 2)) - 1) / 2) - 1), int(np.ceil((np.pi / (2 * np.arcsin(0.125)) - 1) / 2) - 1)))

print("\n(3) full linearization of (V, F) with the observation y = chi V(t - tau_d) + (1 - chi) F(t), u = K y(t - tau_a), no shocks, arms at zero")
def spectral_radius(K, chi, tau_d, tau_a):
    # equilibrium: V*(a - b3 T u*) = 0 -> u* = a/(b3 T);  F* = c1 V*/(c5 chi + c6 - c2h);  u* = K (chi V* + (1-chi) F*)
    phi = P['c1'] / (P['c5'] * chi + P['c6'] - P['c2h'])          # F* = phi V*
    ustar = a / (P['b3'] * P['T']); Vstar = ustar / (K * (chi + (1 - chi) * phi))
    n = tau_d + tau_a + 1                                           # history of V and F
    # state z = [v(t), v(t-1), ..., v(t-n+1), f(t), ..., f(t-n+1)]
    A = np.zeros((2 * n, 2 * n))
    # v(t+1) = v(t) - b3 T V* du(t),  du(t) = K (chi v(t - tau_a - tau_d) + (1-chi) f(t - tau_a))
    A[0, 0] = 1.0
    A[0, tau_a + tau_d] += -P['b3'] * P['T'] * Vstar * K * chi
    A[0, n + tau_a] += -P['b3'] * P['T'] * Vstar * K * (1 - chi)
    for i in range(1, n): A[i, i - 1] = 1.0
    # f(t+1) = f(t)(1 + c2h - c5 chi - c6) + c1 v(t)
    A[n, n] = 1 + P['c2h'] - P['c5'] * chi - P['c6']; A[n, 0] = P['c1']
    for i in range(1, n): A[n + i, n + i - 1] = 1.0
    return np.abs(np.linalg.eigvals(A)).max(), Vstar
for chi in (0.9, 1.0):
    print("  chi = %.1f, K = 1.5, tau_d = 1" % chi)
    for tot in range(2, 10):
        r, Vs = spectral_radius(1.5, chi, 1, tot - 1)
        print("    total delay %d: spectral radius %.4f %s (V* = %.3f)" % (tot, r, "stable" if r < 1 else "UNSTABLE", Vs))
print("  the same with other team gains (chi = 0.9, tau_d = 1): the limit does not move with K")
for K in (0.4, 1.5, 6.0):
    print("    K=%.1f:" % K, ["%d:%.3f" % (tot, spectral_radius(K, 0.9, 1, tot - 1)[0]) for tot in range(5, 9)])

print("\n(4) deterministic game: no shocks, no noise, started 20 percent above V*; peak of V over 600 rounds / V*")
def det(K, chi, tau_d, tau_a, H=600):
    d = tau_d + tau_a
    phi = P['c1'] / (P['c5'] * chi + P['c6'] - P['c2h']); Vs = (a / (P['b3'] * P['T'])) / (K * (chi + (1 - chi) * phi))
    V = np.full(H + 1, 1.2 * Vs); F = np.full(H + 1, phi * Vs)
    for t in range(d + 1, H):
        y = chi * V[t - tau_a - tau_d] + (1 - chi) * F[t - tau_a]
        u = min(K * y, P['umax'])
        V[t + 1] = max(V[t] + P['b2'] * V[t] - (P['b3'] * u * P['T'] + P['b4'] * P['T']) * V[t], 0)
        F[t + 1] = max(F[t] + P['c1'] * V[t] + P['c2h'] * F[t] - (P['c5'] * chi + P['c6']) * F[t], 0)
    return V[H // 2:].max() / Vs, V[H // 2:].min() / Vs, Vs
for tot in range(2, 10):
    hi, lo, Vs = det(1.5, 0.9, 1, tot - 1)
    print("  total delay %d: late-run max/V* = %.3f  min/V* = %.3f  (%s) ; war level 8.0 = %.1f V*" % (tot, hi, lo, "settles" if hi - lo < 1e-3 else "sustained swing", P['Vwar'] / Vs))

print("\n(1) the book's delay sweep, package function delay_sweep(chi=0.9), 1,000 plays per cell")
pg.delay_sweep(0.9)
