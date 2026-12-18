"""
Candidate 7: the price of excitation.

(a) The book's own numbers (Chapter 22 worked example and Exercise 22.2): a hospital generator, 10,000-gallon tank,
    140 gallons an hour at full load (71 hours); a hidden fault at rate f = 0.5 a year, found only by a test or a call.
    A one-hour test at full load is a probe: it spends reserve and buys knowledge of the state of the reserve.
(b) Simchowitz and Foster (2020): for the linear-quadratic regulator with unknown (A, B) the regret is of order sqrt(T).
    Check of the rate on the plant of Chapter 8's example with noise: x' = 2x + u + w, w ~ N(0,1), cost x^2 + u^2,
    certainty-equivalent control with Gaussian probing of variance min(1, 1/sqrt(epoch length)), doubling epochs.
"""
import numpy as np

print('(a) generator test as a probe')
tank, burn = 10000.0, 140.0
print(f'    endurance at full load {tank / burn:.1f} h; one one-hour test burns {burn:.0f} gal = {100 * burn / tank:.1f} percent of the tank = 1 h of the {tank / burn:.0f}')
f = 0.5
def unavail(T):
    return 1 - (1 - np.exp(-f * T)) / (f * T)
rows = []
for name, T in (('yearly', 1.0), ('quarterly', 0.25), ('monthly', 1 / 12), ('weekly', 1 / 52)):
    tests = 1 / T
    rows.append((name, tests, tests * burn, unavail(T), f * T / 2))
    print(f'    {name:9s} tests: {tests:5.0f} a year, fuel {tests * burn:7.0f} gal a year, share of time the fault lies hidden {unavail(T):.4f} (approx fT/2 = {f * T / 2:.4f})')
dy, dm = rows[0], rows[2]
extra = dm[2] - dy[2]; gain = dy[3] - dm[3]
print(f'    monthly against yearly: {extra:.0f} more gallons a year ({extra / burn:.0f} h of full-load endurance) buy {100 * gain:.1f} points of availability: {extra / (100 * gain):.0f} gal per point')
dw = rows[3]
extra2 = dw[2] - dm[2]; gain2 = dm[3] - dw[3]
print(f'    weekly against monthly: {extra2:.0f} more gallons a year buy {100 * gain2:.1f} points: {extra2 / (100 * gain2):.0f} gal per point (diminishing return)')
# square-root law of the cheapest schedule: cost per year c/T + (f T/2) Lh ; T* = sqrt(2c/(f Lh))
print('    cheapest interval for a test cost c and a loss Lh per year of hidden fault: T* = sqrt(2c/(f Lh)); the yearly cost at T* is sqrt(2 c f Lh)')

print('\n(b) regret of a learner on x\' = 2x + u + w (cost x^2 + u^2)')
a, b = 2.0, 1.0
P = 2 + np.sqrt(5.0)                       # scalar Riccati: P^2 - 4P - 1 = 0
Kstar = -a * b * P / (1 + b * b * P)
print(f'    informed controller: K* = {Kstar:.4f}, closed loop {a + b * Kstar:.4f}, cost per step J* = P = {P:.4f}')

def dare_gain(ah, bh):
    p = 1.0
    for _ in range(500):
        p = 1 + ah * ah * p - (ah * bh * p) ** 2 / (1 + bh * bh * p)
    return -ah * bh * p / (1 + bh * bh * p)

def run(T, seed, probe=True):
    """Certainty-equivalent learner. First 64 steps: the stabilizing gain K0 with unit probing (warm start, as the
    theorem assumes). Then doubling epochs; in each, u = K x + sigma g with sigma^2 = min(1, 1/sqrt(epoch length)).
    Safeguard: if |x| > 30 the learner returns to K0 until the epoch ends."""
    rng = np.random.default_rng(seed)
    K0 = -1.5                              # a stabilizing first gain (closed loop 0.5)
    x, K = 0.0, K0
    Sxx = np.zeros((2, 2)); Sxy = np.zeros(2)
    cost = np.zeros(T)
    t, k = 0, 6
    first = True
    while t < T:
        tau = 2 ** k
        sig2 = 1.0 if first else (min(1.0, tau ** -0.5) if probe else 0.0)
        Kuse = K
        for _ in range(tau):
            if t >= T:
                break
            if abs(x) > 30:
                Kuse = K0
            u = Kuse * x + np.sqrt(sig2) * rng.standard_normal()
            xn = a * x + b * u + rng.standard_normal()
            cost[t] = x * x + u * u
            z = np.array([x, u]); Sxx += np.outer(z, z); Sxy += z * xn
            x = xn; t += 1
        ah, bh = np.linalg.solve(Sxx, Sxy)
        Kn = dare_gain(ah, bh)
        if np.isfinite(Kn) and abs(bh) > 1e-3:
            K = Kn
        if not first:
            k += 1
        first = False
    return np.cumsum(cost)

Ts = [1024, 4096, 16384, 32768]
runs = 200
C = np.array([run(Ts[-1], s) for s in range(runs)])
reg = C.mean(axis=0) - P * np.arange(1, Ts[-1] + 1)
se = C.std(axis=0) / np.sqrt(runs)
for T in Ts:
    print(f'    T = {T:6d}: mean regret {reg[T - 1]:8.1f} (s.e. {se[T - 1]:.1f}) = {reg[T - 1] / P:6.1f} steps of the informed cost; regret/sqrt(T) = {reg[T - 1] / np.sqrt(T):.2f}')
slope = np.polyfit(np.log(Ts), np.log([reg[T - 1] for T in Ts]), 1)[0]
print(f'    fitted exponent of T: {slope:.2f}  (theory: 0.5)')
print(f'    share of the cost that was learning at T = 1024: {100 * reg[1023] / (P * 1024):.1f} percent; at T = 32768: {100 * reg[-1] / (P * 32768):.1f} percent')
