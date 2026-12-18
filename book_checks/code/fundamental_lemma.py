"""
Candidate 6: persistence of excitation and the fundamental lemma (Willems, Rapisarda, Markovsky, De Moor 2005),
set beside Theorem 13.1 and the identification trap.

One-state linear loop (the size of Chapter 13's example):  x_{k+1} = a x_k + b u_k,   n = 1, m = 1.
For a one-step prediction a window holds one past sample and one future sample, L = n + 1 = 2.
Fundamental lemma: input persistently exciting of order L + n = 3  =>  the recorded windows span every window of the plant.
Full row rank of the depth-3 Hankel matrix of u needs T - 3 + 1 >= 3 columns: T >= (m+1)(L+n) - 1 = 5 samples.

(a) record under feedback alone, u = -K x: rank of the window matrix, the family of models that fit, error away from the data
(b) record of 5 samples with an exciting input: rank 3 = m L + n, the model is exact at any distance from the data
(c) Chapter 13's example: data at rest (kappa unknown, bound 0.25 at gamma*kappa = 0.6) against an excited record (kappa = 0)
(d) counts for the two-state pair of Chapter 8 (n = 2)
(e) the peace model's synthetic test (Chapter 20): record alone -0.24 against a true +0.22
"""
import numpy as np

def hankel(w, L):
    """w: array (T, q). Columns = windows of length L."""
    T = w.shape[0]
    return np.column_stack([w[t:t + L].reshape(-1) for t in range(T - L + 1)])

rng = np.random.default_rng(6)
a, b, K = 1.2, 1.0, 0.5            # an unstable plant held by its controller: closed loop a - bK = 0.7
n, m, L = 1, 1, 2

# (a) closed loop, no outside excitation
T = 40
x = np.zeros(T + 1); u = np.zeros(T); x[0] = 1.0
for k in range(T):
    u[k] = -K * x[k]
    x[k + 1] = a * x[k] + b * u[k]
W = hankel(np.column_stack([u, x[:T]]), L)
print('(a) record under feedback u = -K x, 40 samples')
print(f'    rank of the window matrix (u, x), L = 2: {np.linalg.matrix_rank(W, tol=1e-9)}  (m L + n = {m * L + n} needed)')
Hu = hankel(u.reshape(-1, 1), L + n)
print(f'    rank of the depth-{L + n} Hankel matrix of u: {np.linalg.matrix_rank(Hu, tol=1e-9)} of {L + n}: not persistently exciting of order {L + n}')
X = np.column_stack([x[:T], u])
theta, res, rk, sv = np.linalg.lstsq(X, x[1:], rcond=None)
print(f'    least squares for (a, b): rank {rk}; minimum-norm answer a = {theta[0]:.3f}, b = {theta[1]:.3f}; truth a = {a}, b = {b}')
print(f'    every pair (a + g K, b + g) fits the record exactly; the record fixes only a - bK = {theta[0] - theta[1] * K:.3f} (truth {a - b * K:.3f})')
# error of the minimum-norm model away from the data: a test point with u != -K x
for r in (0.1, 1.0, 10.0):
    xt, ut = 1.0, -K * 1.0 + r          # distance r from the line u = -K x, measured along u
    err = abs((a * xt + b * ut) - (theta[0] * xt + theta[1] * ut))
    print(f'    test point at distance {r:5.1f} from the recorded relation: one-step error {err:.4f}  (ratio {err / r:.4f} = kappa)')

# (b) five samples with an exciting input
T = 5
u = rng.standard_normal(T); x = np.zeros(T + 1); x[0] = 0.3
for k in range(T):
    x[k + 1] = a * x[k] + b * u[k]
Hu = hankel(u.reshape(-1, 1), L + n)
W = hankel(np.column_stack([u, x[:T]]), L)
print('\n(b) five samples with an exciting input')
print(f'    depth-{L + n} Hankel matrix of u is {Hu.shape[0]} x {Hu.shape[1]}, rank {np.linalg.matrix_rank(Hu)}: persistently exciting of order {L + n}')
print(f'    rank of the window matrix (u, x), L = 2: {np.linalg.matrix_rank(W)} = m L + n = {m * L + n}')
# every window of the plant is a combination of the recorded windows: test on 1,000 random windows 100 times larger
worst = 0.0
for _ in range(1000):
    x0, u0, u1 = 100 * rng.standard_normal(3)
    x1 = a * x0 + b * u0
    w = np.array([u0, x0, u1, x1])
    coef = np.linalg.lstsq(W, w, rcond=None)[0]
    worst = max(worst, np.linalg.norm(W @ coef - w) / np.linalg.norm(w))
print(f'    1,000 windows of the plant, 100 times farther out than the record: largest relative distance from the span of the recorded windows {worst:.1e}')
print(f'    minimum record length for order {L + n}: T >= (m+1)(L+n) - 1 = {(m + 1) * (L + n) - 1}')

# (c) Chapter 13's example
gam, eps = 2.0, 0.05
for kap in (0.3, 0.5):
    xk = 0.0
    for k in range(200):
        xk = gam * (eps + kap * xk)
    bound = gam * eps / (1 - gam * kap) if gam * kap < 1 else float('inf')
    print(f'\n(c) Chapter 13 example, gamma = {gam}, eps = {eps}, kappa = {kap}: state after 200 steps {xk:.4g}; bound (13.5) {bound}')
print('    with an excited record of a linear relation the fitted model is exact off the data: kappa = 0, bound (13.5) = gamma*eps = %.2f; with noise-free data eps = 0 and the bound is 0' % (gam * eps))

# (d) counts
for nn in (1, 2, 3):
    LL = nn + 1
    print(f'(d) n = {nn}, m = 1: one-step window L = {LL}, excitation order L + n = {LL + nn}, shortest record {(1 + 1) * (LL + nn) - 1} samples')
