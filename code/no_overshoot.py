"""Candidate 2, the second limit: with the report d periods old, the error of rule (24.4) keeps its sign (no overshoot)
exactly when K <= d^d/(d+1)^(d+1).  Reason: a solution that never changes sign needs a positive real root of
z^(d+1) - z^d + K = 0, and max over z>0 of z^d - z^(d+1) is d^d/(d+1)^(d+1), reached at z = d/(d+1).
Check: start with the error constant for d+1 periods (no correction has landed), run 5,000 periods, look for a sign change."""
import numpy as np
def signchange(K, d, n=3000):
    e = [1.0] * (d + 1)
    for _ in range(n):
        e.append(e[-1] - K * e[-1 - d])
        if e[-1] < 0: return True
    return False
for d in range(1, 9):
    Kc = d ** d / (d + 1) ** (d + 1)
    below = [signchange(Kc * f, d) for f in np.linspace(0.05, 1.0, 40)]
    above = [signchange(Kc * f, d) for f in (1.001, 1.01, 1.1, 1.5, 2.0)]
    print("d=%d  K_c=%.4f (%.0f%% of the stability limit %.4f): sign change at 40 gains up to K_c: %s ; at 5 gains above: %s" % (
        d, Kc, 100 * Kc / (2 * np.sin(np.pi / (2 * (2 * d + 1)))), 2 * np.sin(np.pi / (2 * (2 * d + 1))), any(below), all(above)))
