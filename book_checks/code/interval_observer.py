"""
Candidate 5: interval observer (Gouze, Rapaport, Hadj-Sadok 2000) on the positive pair of Chapter 8, equation (8.13),
with Figure 8.2's numbers: slower time constant four times the faster, sampling interval half the faster.

x_{k+1} = A x_k + E d_k,  A >= 0,  d_k in [0, dbar],  reading y_k = x_{1,k} (the shortfall of system 1).
Without a reading the upper bound is the worst trajectory z of (8.16): z_{k+1} = A z_k + E dbar (the lower bound is 0).
With the reading, the upper and lower observers
     xu_{k+1} = (A - L C) xu_k + L y_k + E dbar,     xl_{k+1} = (A - L C) xl_k + L y_k
enclose the state when A - L C >= 0 (the error dynamics stay cooperative) and x_0 lies between xl_0 and xu_0.
L = first column of A is the largest such gain.
The individual gains k12, k21 are not fixed by the book (only their product); k12 = k21 is assumed, and both
orderings of the time constants are run.
"""
import numpy as np
from scipy.linalg import expm
from scipy.integrate import quad_vec

def sampled(t1, t2, g, dt=0.5):
    k = np.sqrt(g)
    Ac = np.array([[-1 / t1, k / t1], [k / t2, -1 / t2]])
    Ec = np.array([1 / t1, 0.0])
    A = expm(Ac * dt)
    E = quad_vec(lambda s: expm(Ac * s) @ Ec, 0, dt)[0]
    return A, E

rng = np.random.default_rng(5)
for g in (0.40, 0.90):
    for (t1, t2) in ((1.0, 4.0), (4.0, 1.0)):
        A, E = sampled(t1, t2, g)
        assert (A >= 0).all() and (E >= 0).all()
        C = np.array([1.0, 0.0])
        L = A[:, 0].copy()
        F = A - np.outer(L, C)
        assert (F >= -1e-15).all()
        dbar = 1.0
        z_inf = np.linalg.solve(np.eye(2) - A, E * dbar)            # worst trajectory, no reading
        w_inf = np.linalg.solve(np.eye(2) - F, E * dbar)            # steady width of the interval observer
        # simulation check of enclosure with random disturbances
        x = np.zeros(2); xu = z_inf.copy(); xl = np.zeros(2); bad = 0
        for k in range(5000):
            d = rng.uniform(0, dbar)
            y = x[0]
            xu = F @ xu + L * y + E * dbar
            xl = F @ xl + L * y
            x = A @ x + E * d
            if (x > xu + 1e-12).any() or (x < xl - 1e-12).any():
                bad += 1
        print(f'gain {g:.2f}, tau1 = {t1:.0f}, tau2 = {t2:.0f}: worst trajectory settles at x1 = {z_inf[0]:.3f} dbar '
              f'(1/(1-g) = {1 / (1 - g):.3f}); interval-observer width on x1 = {w_inf[0]:.3f} dbar, on x2 = {w_inf[1]:.3f} dbar; '
              f'enclosure violations in 5,000 steps: {bad}')
