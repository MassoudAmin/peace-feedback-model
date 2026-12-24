"""
Proposition 13.1 (drift between retrainings), Chapter 13 and Appendix A of the manuscript of December 24, 2026.

Setting of Theorem 13.1, with two changes. The relation g moves by at most delta from one instant to the next, and the model
is fitted again every N instants. Each fitting meets (13.3) for the relation as it is at that instant:
    |e| <= eps + kappa * dist(x, D).
An error moves the state by at most gamma times the largest error so far.

(a) The data of each fitting contain the ideal path until the next fitting. If gamma*kappa < 1:
        |e_k| <= (eps + delta*N) / (1 - gamma*kappa),   |x_k - xbar_k| <= gamma * (eps + delta*N) / (1 - gamma*kappa).
(b) The data of the first fitting contain the state at which the loop starts. Each later fitting uses the states the loop
    itself visited since the fitting before, and the ideal path moves by at most v from one instant to the next. If 2*gamma*kappa < 1, the same bounds apply with
    eps + (delta + kappa*v)*N in place of eps + delta*N and 2*gamma*kappa in place of gamma*kappa.

The check. One state. The error at every instant is the largest the assumptions allow,
    e_k = eps + delta*(k - m) + kappa*dist(x_k, D_m),   m the instant of the last fitting,
and the next state is the ideal state plus gamma*s*E_k, with E_k the largest error so far and s either 1 at every instant
(the adversary) or drawn between -1 and 1. Random gains, drifts, speeds and intervals; 400 instants a run; fixed seeds.
No data files. About five seconds.
"""
import random


def run(case, gamma, kappa, eps, delta, v, N, steps, adversary, seed):
    rnd = random.Random(seed)
    xbar = [0.0]
    for k in range(steps):
        xbar.append(xbar[-1] + (v if adversary else rnd.uniform(-v, v)))
    x = [xbar[0]]
    E = 0.0
    drift = 0.0
    m = 0                     # instant of the last fitting
    data, visited = [xbar[0]], []
    for k in range(steps):
        if k > 0 and k % N == 0:
            m = k
            data, visited = (visited if visited else data), []
        if case == 'a':       # the data contain the ideal path of this interval
            dist = min(abs(x[k] - xbar[i]) for i in range(m, min(m + N, steps) + 1))
        else:                 # the data are the states the loop visited in the interval before
            dist = min(abs(x[k] - p) for p in data)
        e = eps + delta * (k - m) + kappa * dist
        E = max(E, e)
        visited.append(x[k])
        s = 1.0 if adversary else rnd.uniform(-1, 1)
        x.append(xbar[k + 1] + gamma * s * E)
        drift = max(drift, abs(x[k + 1] - xbar[k + 1]))
    return E, drift


def bound(case, gamma, kappa, eps, delta, v, N):
    g = gamma * kappa * (2 if case == 'b' else 1)
    return (eps + (delta + (kappa * v if case == 'b' else 0.0)) * N) / (1 - g)


print('Proposition 13.1, checked on random loops')
rnd = random.Random(1)
runs = {'a': 0, 'b': 0}
above = {'a': 0, 'b': 0}
closest = {'a': 0.0, 'b': 0.0}
sets = 20000
for trial in range(sets):
    gamma = rnd.uniform(0.1, 3); kappa = rnd.uniform(0.0, 1.0); eps = rnd.uniform(0.001, 0.2)
    delta = rnd.uniform(0, 0.05); v = rnd.uniform(0, 0.3); N = rnd.randint(1, 25)
    for case in 'ab':
        if gamma * kappa * (2 if case == 'b' else 1) >= 0.98:
            continue          # the condition of the proposition is not met, or the bound is too large to test
        b = bound(case, gamma, kappa, eps, delta, v, N)
        for adversary in (True, False):
            E, d = run(case, gamma, kappa, eps, delta, v, N, 400, adversary, trial)
            runs[case] += 1
            if E > b * (1 + 1e-9) or d > gamma * b * (1 + 1e-9):
                above[case] += 1
            closest[case] = max(closest[case], E / b)
print(f'   sets of numbers drawn: {sets}; each set is run twice for each part whose condition it meets')
for case, name in (('a', 'part (a), data that contain the ideal path'), ('b', 'part (b), data from the loop itself')):
    print(f'   {name}: {runs[case]} runs, {above[case]} above the bound, largest error over bound {closest[case]:.4f}')
print(f'   all runs: {runs["a"] + runs["b"]}; above either bound: {above["a"] + above["b"]}')

print('\nThe example of the chapter: gamma = 2, kappa = 0.3, eps = 0.05')
g, k, e = 2.0, 0.3, 0.05
print(f'   without drift, bound on the error (Theorem 13.1): {e / (1 - g * k):.3f}')
for N in (10, 5):
    b = bound('a', g, k, e, 0.002, 0.0, N)
    E, d = run('a', g, k, e, 0.002, 0.0, N, 2000, True, 0)
    print(f'   drift 0.002 an instant, a fitting every {N:2d} instants: bound on the error {b:.3f}, worst case reached {E:.3f}; '
          f'bound on the drift of the state {g * b:.3f}, worst case {d:.3f}')
