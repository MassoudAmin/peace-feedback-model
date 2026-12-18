"""
Candidate 8: performative prediction (Perdomo, Zrnic, Mendler-Dünner, Hardt 2020) beside (13.4)-(13.5).

Book (Theorem 13.1): a fixed model in a loop. Error |e_k| <= eps + kappa*dist(x_k, D); an error moves the state by at most
gamma times the largest error so far. If gamma*kappa < 1: |e_k| <= eps/(1 - gamma*kappa), drift <= gamma*eps/(1 - gamma*kappa).
Worst case of the chapter: x_{k+1} = gamma*(eps + kappa*x_k), gamma = 2, eps = 0.05.

Perdomo et al. (Theorem 3.5): a model retrained on the data it moved. theta_{t+1} = argmin E_{z ~ D(theta_t)} loss(z; theta).
If D is s-sensitive (Wasserstein-1), the loss beta-smooth and mu-strongly convex, retraining contracts with factor s*beta/mu.
Their tightness example (Proposition 3.6): squared loss (beta = mu), D(theta) a point mass at 1 + s*theta: theta_{t+1} = 1 + s*theta_t.

Both worst cases are the same affine recursion  v_{k+1} = c + rho*v_k, with
    rho = gamma*kappa (book)   and   rho = s*beta/mu (retraining).
"""
import numpy as np

gam, eps = 2.0, 0.05
print('Book, Chapter 13 example: x_{k+1} = gamma*(eps + kappa*x_k)')
for kap in (0.3, 0.45, 0.5, 0.55):
    rho = gam * kap
    x, traj = 0.0, []
    for k in range(60):
        x = gam * (eps + kap * x); traj.append(x)
    lim = gam * eps / (1 - rho) if rho < 1 else float('inf')
    n99 = next((k + 1 for k, v in enumerate(traj) if rho < 1 and v >= 0.99 * lim), None)
    print(f'  kappa = {kap}: gamma*kappa = {rho:.2f}; x_60 = {traj[-1]:.4g}; bound (13.5) = {lim}; steps to 99 percent of the bound: {n99}')

print('\nRepeated retraining of a mean predictor (squared loss, beta/mu = 1) on data whose mean is c + s*theta')
rng = np.random.default_rng(8)
for s in (0.6, 0.9, 1.0, 1.1):
    c = gam * eps                              # same constant as the book's example: 0.10
    th = 0.0; traj = []
    for t in range(60):
        z = c + s * th + 0.01 * rng.standard_normal(20000)     # data drawn after deployment of theta
        th = z.mean(); traj.append(th)                         # retrain: least squares on the new data
    stable = c / (1 - s) if s < 1 else float('inf')
    print(f'  sensitivity s = {s}: s*beta/mu = {s:.2f}; theta_60 = {traj[-1]:.4g}; stable point c/(1-s) = {stable}')

print('\nSame numbers in both readings: gamma*kappa = 0.6 (gamma = 2, kappa = 0.3) and s*beta/mu = 0.6:')
x = th = 0.0
for k in range(1, 9):
    x = gam * (eps + 0.3 * x); th = gam * eps + 0.6 * th
    print(f'  step {k}: loop state {x:.5f}   retrained model {th:.5f}')
print('  both converge to 0.25 with factor 0.6 per step; at a product of 1 both grow without limit.')
print('  Perdomo et al. step count to reach within delta: (1 - rho)^-1 log(dist/delta); rho = 0.6, dist = 0.25, delta = 0.0025:',
      round(np.log(0.25 / 0.0025) / (1 - 0.6), 1), 'rounds (bound);',
      next(k for k in range(1, 100) if 0.25 * 0.6 ** k <= 0.0025), 'rounds (exact)')
