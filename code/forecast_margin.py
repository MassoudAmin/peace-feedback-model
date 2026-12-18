"""
Item 10: a forecast as a negative delay. Proposition 23.1 (new, proved in the log), numerical check and applications.

Model. m(t): distance of the monitored quantity from its limit (m > 0 inside). Reading y(t) = m(t - tau_d).
A response triggered at t takes effect at t + tau_a. A forecast yhat(t + Tw | t) of the reading Tw ahead has error
at most e:  |yhat(t + Tw | t) - y(t + Tw)| <= e  for every t.
Rule: trigger at the first t with yhat(t + Tw | t) <= e.
Claims: (i) at the trigger the boundary is at least Tw - tau_d away, so the response is in time with margin
            M_f >= Tw - tau_d - tau_a, whatever the speed of approach;
        (ii) the rule fires only if the true reading Tw later is at most 2e from the limit.
"""
import numpy as np

rng = np.random.default_rng(10)
dt = 0.05

def trial(Tw, tau_d, tau_a, e, rmax, m0, T=300.0):
    n = int(T / dt)
    # a random path that drifts toward the limit, rate between +rmax/4 (away) and -rmax (toward), changing every few minutes
    rate = np.zeros(n)
    k = 0
    while k < n:
        seg = int(rng.uniform(2, 20) / dt)
        rate[k:k + seg] = -rng.uniform(-0.25, 1.0) * rmax
        k += seg
    m = m0 + np.cumsum(rate) * dt
    nd, nw, na = int(round(tau_d / dt)), int(round(Tw / dt)), int(round(tau_a / dt))
    y = np.concatenate([np.full(nd, m[0]), m[:n - nd]])                 # y(t) = m(t - tau_d)
    # forecast of y(t + Tw): the true future reading plus an error of size up to e, random sign and size
    fut = y[nw:]
    yhat = fut + rng.choice([-1.0, 1.0], size=fut.size) * rng.uniform(0, e, size=fut.size)
    idx = np.nonzero(yhat <= e)[0]
    if idx.size == 0:
        return 'none', None, None
    i = idx[0]
    if not (m <= 0).any():
        return 'no boundary', None, fut[i]
    hit = int(np.argmax(m <= 0))
    return 'trigger', (hit - i - na) * dt, fut[i]

print('Check of Proposition 23.1 on 20,000 random paths')
worst_margin, worst_ratio, cnt = np.inf, 0.0, 0
for _ in range(20000):
    Tw = rng.uniform(5, 60); tau_d = rng.uniform(0, 15); tau_a = rng.uniform(0, 20)
    e = rng.uniform(0.1, 20); rmax = rng.uniform(0.5, 4); m0 = rng.uniform(60, 400)
    if m0 <= 2 * e + rmax * (Tw + tau_d):      # start in normal operation: no trigger at time zero
        continue
    out, margin, ytrue = trial(Tw, tau_d, tau_a, e, rmax, m0)
    if out in ('trigger', 'no boundary'):
        worst_ratio = max(worst_ratio, ytrue / (2 * e))
    if out == 'trigger':
        cnt += 1
        worst_margin = min(worst_margin, margin - (Tw - tau_d - tau_a))
print(f'  paths that triggered and later reached the limit: {cnt}')
print(f'  smallest (realized margin) - (Tw - tau_d - tau_a): {worst_margin:+.3f} min  (claim (i): never below zero, up to the grid step {dt})')
print(f'  largest (true reading at t + Tw)/(2e) at a trigger: {worst_ratio:.3f}  (claim (ii): never above 1)')

print('\nChapter 9, insulin: TB = 15, tau_d = 10, tau_a = 15 minutes; fall 2 mg/dL per minute; limit 70, level 100')
TB, td, ta, r = 15.0, 10.0, 15.0, 2.0
print(f'  threshold at the limit: M = TB - tau_d - tau_a = {TB - td - ta:+.0f} min (book: -10)')
Tw = 30.0
print(f'  forecast of the reading {Tw:.0f} min ahead: M_f = Tw - tau_d - tau_a = {Tw - td - ta:+.0f} min (book: 5 to spare); gain {Tw - TB:+.0f} min')
print(f'  smallest lead with a positive margin: Tw > tau_d + tau_a = {td + ta:.0f} min')
mn = 100.0 - 70.0
print(f'  room between the usual level and the limit: m_n = {mn:.0f} mg/dL; no trigger at the usual level needs 2e(Tw) < {mn:.0f}: forecast error below {mn / 2:.0f} mg/dL at {Tw:.0f} min')
guard = r * (td + ta)
print(f'  a threshold with no forecast needs a guard band r(tau_d + tau_a) = {guard:.0f} mg/dL: trigger at a reading of {70 + guard:.0f}, above the usual {100:.0f}: it would fire at rest')
print(f'  with error growing at c mg/dL per minute of lead, e = c Tw: usable lead T* = m_n/(2c); c = 0.5 -> {mn / (2 * 0.5):.0f} min, c = 1 -> {mn / 2:.0f} min, c = 2 (no skill beyond the rate bound) -> {mn / 4:.1f} min < {td + ta:.0f}')

print('\nChapter 7 worked problem, grid-gas seam: TB = 45, tau_d = 8, tau_a = 12 + 30 = 42 minutes')
TB, td, ta = 45.0, 8.0, 42.0
print(f'  M = {TB - td - ta:+.0f} min (book: -5)')
for target in (0.0, 10.0):
    print(f'  forecast lead for a margin of {target:.0f} min: Tw = {target + td + ta:.0f} min')
print(f'  a perfect sensor (tau_d = 0) gives M = {TB - ta:+.0f} min at most; a forecast of 60 min gives +10 without touching tau_a')

print('\nTexas, February 15, 2021 (Chapter 15): tF = 9 min, tR = 4 min 23 s, M = 4 min 37 s')
print('  each minute of warning before 59.4 Hz that lets load shed begin early adds a minute: Tw = 5 min -> M = 9 min 37 s')
