"""
Chapter 8, the epidemic example for Theorem 8.3 (when a sensor cannot help).

Five towns in a ring. x is the share of each town that is infected; people who recover can be infected again.
One step:  x <- x + h[(1 - x) * beta * (1 - u) * (A x) - delta * x] + h * d,
with h = 0.2, beta = 0.8, delta = 0.3, inflow d between 0 and 0.02 in every town, first shares between 0 and 0.10,
and a ceiling of 0.30 in every town. u is the fraction by which contacts are reduced, held constant.
The update never falls when a share or an inflow rises, so one worst trajectory decides the question.

Run: python book_checks/code/epidemic_ring_example.py     (NumPy only; a few seconds)
"""
import numpy as np

n, h, beta, delta, dmax, T = 5, 0.2, 0.8, 0.3, 0.02, 150
A = np.array([[0, 1, 0, 0, 1], [1, 0, 1, 0, 0], [0, 1, 0, 1, 0], [0, 0, 1, 0, 1], [1, 0, 0, 1, 0]], float) / 2.0
assert h * (beta * A.sum(1).max() + delta) <= 1.0   # the update keeps order on [0, 1]^5


def step(x, u, d):
    return x + h * ((1 - x) * beta * (1 - u) * (x @ A.T) - delta * x) + h * d


def worst(u):
    z = 0.10 * np.ones(n)
    path = [z]
    for _ in range(T):
        z = step(z, u, dmax * np.ones(n))
        path.append(z)
    return np.array(path)


lo, hi = 0.0, 1.0
for _ in range(60):
    mid = (lo + hi) / 2
    if worst(mid).max() <= 0.30 + 1e-12:
        hi = mid
    else:
        lo = mid
print(f"smallest constant reduction that keeps the worst trajectory under 0.30 for {T} steps: {hi:.5f}")
print(f"worst trajectory at a reduction of 0.5813: largest share {worst(0.5813).max():.5f}")
print(f"worst trajectory at a reduction of 0.5810: ends at {worst(0.5810)[-1].max():.5f}")

rng = np.random.default_rng(7)
Z = worst(0.5813)
X = rng.uniform(0, 0.10, (20000, n))
over_ceiling = above_worst = 0
for k in range(T):
    X = step(X, 0.5813, rng.uniform(0, dmax, (20000, n)))
    over_ceiling += int(np.any(X > 0.30 + 1e-12))
    above_worst += int(np.any(X > Z[k + 1] + 1e-12))
print(f"20,000 random histories under the same fixed reduction: steps with a share over the ceiling {over_ceiling}; "
      f"steps with a share above the worst trajectory {above_worst}")
# at a share of 0.30 the worst update does not rise when 0.7 * 0.8 * (1 - u) * 0.30 + 0.02 <= 0.3 * 0.30
print(f"reduction that keeps the ceiling over any horizon: 7/12 = {7 / 12:.4f}")
