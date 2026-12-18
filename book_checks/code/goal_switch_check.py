"""Candidate 1: numerical check of Proposition 15.1 (changing the goal under delay), both directions, on a lattice.
Plant (exact on a lattice of step 0.1): p+ = p + v, v+ = v + u + d;  u in {-1,-0.9,...,1}, d in {-0.1, 0, 0.1} at every instant.
New goal: keep |p| <= 3 (safe set K').  Present controller (old goal): u = +0.3 (it is driving the state toward a far target).
Kernel V' of the new goal: largest subset of K' from which some u keeps the next state in the subset for every d (fixed-point iteration,
exact on the lattice).  Z_n(x): states possible n instants later under the present controller and every disturbance sequence.
Check 1 (sufficiency): Z_n(x) subset of V'  ->  a state-feedback policy keeps K' in every sampled disturbance history.
Check 2 (necessity):   Z_n(x) not subset of V' ->  some disturbance history defeats EVERY policy; verified with the game value
                       (adversary's forced-exit set, computed independently by backward induction on exits) and against three explicit policies.
Check 3 (linear form): Z_n(x) = A_pi^n x + c_n + W_n and the condition is A_pi^n x + c_n in V' minus W_n (Pontryagin difference).
"""
import itertools, random
import numpy as np
P_MAX, V_MAX = 30, 40                 # lattice units of 0.1: |p| <= 3.0 ; velocities tracked to |v| <= 4.0
U = list(range(-10, 11)); D = (-1, 0, 1); U_OLD = 3
def step(s, u, d): return (s[0] + s[1], s[1] + u + d)
inK = lambda s: abs(s[0]) <= P_MAX
states = [(p, v) for p in range(-P_MAX, P_MAX + 1) for v in range(-V_MAX, V_MAX + 1)]

# kernel by fixed point: remove states with no action that keeps all successors inside
V = set(states); changed = True; rounds = 0
while changed:
    changed = False; rounds += 1
    for s in list(V):
        if not any(all(step(s, u, d) in V for d in D) for u in U):
            V.discard(s); changed = True
mu = {s: next(u for u in sorted(U, key=abs) if all(step(s, u, d) in V for d in D)) for s in V}
print("kernel V' of the new goal: %d of %d lattice states of K' (|v| <= %.1f tracked); fixed point after %d rounds" % (len(V), len(states), V_MAX / 10, rounds))
vmax_at0 = max(v for (p, v) in V if p == 0); print("  largest speed in the kernel at p=0: %.1f ; at p=2.5: %.1f" % (vmax_at0 / 10, max(v for (p, v) in V if p == 25) / 10))

# independent computation of the adversary's forced-exit set: states from which, for every u, some d leads to exit or to the set
L = set(s for s in states if False); frontier = True
def bad(s, L): return (not inK(s)) or (s in L) or abs(s[1]) > V_MAX
L = set()
while True:
    new = set(s for s in states if s not in L and all(any(bad(step(s, u, d), L) for d in D) for u in U))
    if not new: break
    L |= new
print("  check: kernel and forced-exit set partition K' on the lattice: %s" % (V.isdisjoint(L) and len(V) + len(L) == len(states)))

def reach(x, n):
    Z = {x}
    for _ in range(n): Z = {step(s, U_OLD, d) for s in Z for d in D}
    return Z

rng = random.Random(1)
tot = {n: [0, 0] for n in range(0, 7)}; suff_runs = suff_viol = 0; nec_cases = nec_defeated = 0; lin_ok = lin_n = 0
pol = {"brake hard": lambda s: -10 if s[1] > 0 else (10 if s[1] < 0 else 0),
       "proportional": lambda s: int(max(-10, min(10, round(-0.5 * s[0] - 1.5 * s[1])))),
       "kernel rule where defined": lambda s: mu.get(s, -10 if s[1] > 0 else 10)}
for n in range(0, 7):
    # W_n and c_n for the linear form: A = [[1,1],[0,1]], old loop adds U_OLD to v each step
    A = np.array([[1, 1], [0, 1]]); An = np.linalg.matrix_power(A, n)
    Wn = reach((0, 0), n)                                  # includes the constant c_n (reach from the origin)
    for x in V:
        Z = reach(x, n)
        ok = Z <= V
        tot[n][0] += ok; tot[n][1] += 1
        if rng.random() < 0.02:                            # linear form on a sample
            lin_n += 1
            Ax = tuple(int(t) for t in An @ np.array(x))
            lin_ok += (Z == {(Ax[0] + w[0], Ax[1] + w[1]) for w in Wn}) and (ok == all((Ax[0] + w[0], Ax[1] + w[1]) in V for w in Wn))
        if ok and rng.random() < 0.03:                     # sufficiency: random disturbance histories, kernel rule after hand-over
            for _ in range(20):
                s = x
                for _ in range(n): s = step(s, U_OLD, rng.choice(D))
                for _ in range(200):
                    s = step(s, mu[s], rng.choice(D))
                    if not inK(s): suff_viol += 1; break
                suff_runs += 1
        if (not ok) and rng.random() < 0.03:               # necessity: a reachable hand-over state outside the kernel defeats every policy
            z = next(iter(Z - V)); nec_cases += 1
            good = z in L or not inK(z)
            for name, f in pol.items():                    # adversary plays the forced-exit strategy against explicit policies
                s = z; out = not inK(s)
                for _ in range(400):
                    if out: break
                    u = f(s)
                    d = next((d for d in D if bad(step(s, u, d), L)), None)
                    if d is None: break
                    s = step(s, u, d); out = (not inK(s)) or abs(s[1]) > V_MAX
                good = good and out
            nec_defeated += good
print("\nshare of the kernel from which a switch decided now is still safe, by delay n (instants):")
for n in range(0, 7): print("  n=%d: %5.1f%%  (%d of %d states)" % (n, 100 * tot[n][0] / tot[n][1], tot[n][0], tot[n][1]))
print("\nsufficiency: %d sampled histories from states that meet the condition, %d left K'" % (suff_runs, suff_viol))
print("necessity:   %d sampled states that fail the condition; a disturbance history defeated all three test policies and the game value in %d" % (nec_cases, nec_defeated))
print("linear form: Z_n(x) = A^n x + (c_n + W_n) and the Pontryagin-difference test agreed in %d of %d sampled states" % (lin_ok, lin_n))
