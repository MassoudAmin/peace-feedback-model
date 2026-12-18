"""
Candidate 1 (Blackwell 1951, 1953) applied to Exercise 23.1 of the book.

Exercise 23.1: an alarm is real with probability q. Acting costs 20 either way.
Waiting costs 0 if the alarm is false and Lw if it is real. A perfect test is worth
14 (q = 0.3, Lw = 100), 8 (q = 0.1, Lw = 100), 0 (Lw = 15).

Here: (a) reproduce 14, 8, 0 with equation (23.2);
      (b) value of a garbled test (the perfect test passed through a channel that flips 1 answer in 10);
      (c) two tests that are not garblings of each other: A never misses, 3 false alarms in 10;
          B never gives a false alarm, misses 3 real alarms in 10;
      (d) check the garbling relations by linear programming (Blackwell's condition P_Q = P_P M, M stochastic).
"""
import numpy as np
from scipy.optimize import linprog

ACT = 20.0


def voi(q, Lw, test):
    """test = 2x2 matrix, rows = state (real, false), cols = answer (pos, neg). Equation (23.2)."""
    prior = np.array([q, 1 - q])
    loss = np.array([[ACT, Lw],      # state real:  act, wait
                     [ACT, 0.0]])    # state false: act, wait
    now = min(prior @ loss[:, 0], prior @ loss[:, 1])
    after = 0.0
    for a in range(test.shape[1]):
        joint = prior * test[:, a]            # P(state, answer)
        after += min(joint @ loss[:, 0], joint @ loss[:, 1])
    return now, after, now - after


def is_garbling(P, Q):
    """Is Q a garbling of P?  Find a row-stochastic M with P @ M = Q (rows = states)."""
    nP, nQ = P.shape[1], Q.shape[1]
    nvar = nP * nQ
    A_eq, b_eq = [], []
    for s in range(P.shape[0]):
        for j in range(nQ):
            row = np.zeros(nvar)
            for i in range(nP):
                row[i * nQ + j] = P[s, i]
            A_eq.append(row); b_eq.append(Q[s, j])
    for i in range(nP):
        row = np.zeros(nvar); row[i * nQ:(i + 1) * nQ] = 1
        A_eq.append(row); b_eq.append(1.0)
    r = linprog(np.zeros(nvar), A_eq=np.array(A_eq), b_eq=np.array(b_eq), bounds=[(0, 1)] * nvar)
    return r.status == 0


perfect = np.array([[1.0, 0.0], [0.0, 1.0]])
flip = np.array([[0.9, 0.1], [0.1, 0.9]])
garbled = perfect @ flip                       # right nine times in ten
A = np.array([[1.0, 0.0], [0.3, 0.7]])         # never misses; 3 false alarms in 10
B = np.array([[0.7, 0.3], [0.0, 1.0]])         # no false alarm; misses 3 in 10
nothing = np.array([[1.0], [1.0]])             # a frozen screen: the same answer in both states

tests = {'perfect': perfect, 'garbled (9 in 10)': garbled, 'A (never misses)': A, 'B (no false alarm)': B,
         'frozen screen': nothing}
cases = [(0.3, 100.0), (0.1, 100.0), (0.3, 15.0)]

print('Value of information, equation (23.2), in the units of Exercise 23.1')
print(f"{'test':22s}" + ''.join(f"  q={q}, Lw={Lw:5.0f}" for q, Lw in cases))
for name, T in tests.items():
    print(f'{name:22s}' + ''.join(f'  {voi(q, Lw, T)[2]:15.3f}' for q, Lw in cases))

print('\nGarbling relations (Blackwell): is the second a garbling of the first?')
pairs = [('perfect', 'garbled (9 in 10)'), ('garbled (9 in 10)', 'perfect'), ('perfect', 'A (never misses)'),
         ('perfect', 'B (no false alarm)'), ('A (never misses)', 'B (no false alarm)'),
         ('B (no false alarm)', 'A (never misses)'), ('garbled (9 in 10)', 'frozen screen'),
         ('A (never misses)', 'garbled (9 in 10)'), ('B (no false alarm)', 'garbled (9 in 10)'),
         ('garbled (9 in 10)', 'A (never misses)'), ('garbled (9 in 10)', 'B (no false alarm)')]
for p, q in pairs:
    print(f'  {q:20s} a garbling of {p:20s}: {is_garbling(tests[p], tests[q])}')

# Blackwell's theorem, direction "garbling => never worth more", checked on 20,000 random decision problems
rng = np.random.default_rng(0)
worst = {'garbled vs perfect': -np.inf, 'A vs perfect': -np.inf, 'B vs perfect': -np.inf}
rev = 0
for _ in range(20000):
    q = rng.uniform(0.01, 0.99)
    loss = rng.uniform(0, 100, size=(2, 3))    # three actions, random losses
    prior = np.array([q, 1 - q])

    def val(T):
        return sum(min((prior * T[:, a]) @ loss[:, k] for k in range(3)) for a in range(T.shape[1]))
    vp, vg, va, vb = val(perfect), val(garbled), val(A), val(B)
    worst['garbled vs perfect'] = max(worst['garbled vs perfect'], vp - vg)   # must be <= 0 (loss with perfect <= loss with garbled)
    worst['A vs perfect'] = max(worst['A vs perfect'], vp - va)
    worst['B vs perfect'] = max(worst['B vs perfect'], vp - vb)
    if (va - vb) > 1e-9:
        rev += 1
print('\n20,000 random decision problems (random prior, three actions, random losses):')
for k, v in worst.items():
    print(f'  largest (expected loss with the finer test) - (expected loss with the coarser), {k}: {v:.2e}  (never positive)')
print(f'  A does strictly worse than B in {rev} problems and strictly better or equal in {20000 - rev}: no order between A and B')
