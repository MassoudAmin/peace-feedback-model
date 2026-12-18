"""
Candidate 3: Kalman filtering with intermittent observations (Sinopoli et al. 2004).

Scalar case (C invertible): the expected error covariance is bounded iff the arrival probability
exceeds  q_c = 1 - 1/alpha^2, alpha the largest eigenvalue magnitude of A.

(a) reproduce the paper's scalar example: A = -1.25  ->  0.36
(b) the plant of Chapter 8's example, a = 2  ->  0.75; check by the two bounds of the paper:
      lower bound sequence  S_{k+1} = (1 - q) a^2 S_k + Q        (diverges iff (1-q) a^2 >= 1)
      upper bound sequence  V_{k+1} = g_q(V_k) = a^2 V + Q - q a^2 V^2/(V + R)   (Jensen)
    and by Monte Carlo of the Riccati recursion with Bernoulli arrivals
(c) Figure 8.2's loop at gain 1.05 and the stable Texas gains
(d) the worst-case (set-membership) counterpart in the one-bit example: one lost bit
"""
import numpy as np

def qc(alpha):
    return max(0.0, 1 - 1 / alpha ** 2)

print('(a) paper example A = -1.25:', round(qc(1.25), 4))
a, Q, R = 2.0, 1.0, 1.0
print(f'(b) a = 2: critical arrival probability = {qc(a):.4f}')
for q in (0.70, 0.74, 0.76, 0.80, 0.90):
    S = V = 1.0
    for k in range(400):
        S = (1 - q) * a * a * S + Q
        V = a * a * V + Q - q * a * a * V * V / (V + R)
        if S > 1e12:
            break
    print(f'    arrival probability {q:.2f}: lower-bound sequence -> {S:.4g}   upper-bound sequence -> {V:.4g}   '
          f'((1-q)a^2 = {(1 - q) * a * a:.2f})')

rng = np.random.default_rng(3)
print('    Monte Carlo, mean of P_k over 200,000 runs at k = 10, 20, 30, 40:')
for q in (0.70, 0.80):
    P = np.ones(200000)
    out = []
    for k in range(1, 41):
        arr = rng.random(P.size) < q
        P = a * a * P + Q - arr * a * a * P * P / (P + R)
        if k % 10 == 0:
            out.append(P.mean())
    print(f'    q = {q:.2f}: ' + ', '.join(f'{v:.3g}' for v in out))

print('(c) Figure 8.2 loop, gain 1.05: sampled eigenvalue 1.00497 ->', round(qc(1.00497), 4))
print('    stable loop (Texas gains 0.215 to 0.43) or a reserve with eigenvalue one: bound 1 - 1/alpha^2 <= 0 -> no threshold')
print('(d) worst case in the one-bit example: with the bit lost at one step the operator knows only |x| <= 0.6,')
print('    needs u <= -0.2 and u >= 0.2 at once: a single lost reading ends the guarantee (book, Chapter 8).')
