"""Candidate 5. Loop gain from a finite record.
(1) Equation (8.14), g = 1 - x0/x_inf, is the branching-process (Harris) estimator 'all later losses / all losses' when every round is counted.
    Its standard error for n0 independent first losses with Poisson successors: sqrt(g(1-g)/n0)
    (Dobson, Kim and Wierzbicki 2010, eq. (A.2), written there as lambda(1-lambda)(1-exp(-theta))/(K theta); K theta/(1-exp(-theta)) = n0).
    Checked by simulating Galton-Watson cascades.
(2) Equation (8.14) cannot return a value of one or more.
(3) Texas 2021 (Figure 97 of the inquiry, as quoted in Chapter 8): 21.5 percent traced to loss of power, 21.3 percent mixed.
(4) Events as the unit: intervals from the two events of Table 8.2 that report a share (2011: 27 to 29 percent; 2021: 21.5 to 42.8 percent).
(5) Reserve sized for the uncertainty: amplification 1/(1-g).
"""
import numpy as np
from scipy import stats
rng = np.random.default_rng(3)

print("(1) Galton-Watson check of SE = sqrt(g(1-g)/n0): simulated standard deviation of 1 - n0/N against the formula")
def total_progeny(n0, g):
    tot = n0; z = n0
    while z > 0:
        z = rng.poisson(g * z); tot += z
        if tot > 10**7: break
    return tot
for g in (0.215, 0.43, 0.7):
    for n0 in (10, 30, 100, 1000):
        est = np.array([1 - n0 / total_progeny(n0, g) for _ in range(20000)])
        print("   g=%.3f n0=%4d: mean estimate %.4f  sd %.4f  formula %.4f  share of estimates >= 1: %.4f" % (g, n0, est.mean(), est.std(), np.sqrt(g * (1 - g) / n0), (est >= 1).mean()))
print("   supercritical loop (true g = 1.2), saturating at 10^7 units: estimates", np.round([1 - 30 / total_progeny(30, 1.2) for _ in range(5)], 6), " (below one by construction)")

print("\n(3) Texas 2021, one event")
lo, hi = 0.215, 0.215 + 0.213
print("   allocation range: g from %.3f to %.3f (the 21.3 percent of mixed-cause losses) ; amplification 1/(1-g): %.3f to %.3f" % (lo, hi, 1 / (1 - lo), 1 / (1 - hi)))
print("   book's rounding 0.43: amplification %.3f" % (1 / (1 - 0.43)))
for n0 in (10, 25, 100, 400):
    a = lo - 1.96 * np.sqrt(lo * (1 - lo) / n0); b = 0.43 + 1.96 * np.sqrt(0.43 * 0.57 / n0)
    print("   n0 = %3d independent first losses: sampling half-widths %.3f and %.3f ; interval covering both allocations %.2f to %.2f" % (n0, 1.96 * np.sqrt(lo * (1 - lo) / n0), 1.96 * np.sqrt(0.43 * 0.57 / n0), max(a, 0), b))
half = (0.43 - 0.215) / 2
print("   sampling half-width at g=0.43 equals half the allocation range (%.4f) at n0 = %.1f" % (half, (1.96 * np.sqrt(0.43 * 0.57) / half) ** 2))
print("   one event, events as the unit: n = 1, no degrees of freedom, no interval for the next event")

print("\n(4) Table 8.2: events with a traced share: 2011 (0.27 to 0.29, two Texas basins, share of production outages) and 2021 (0.215 to 0.43)")
for label, vals in (("mixed losses left out (2011: 0.28, 2021: 0.215)", [0.28, 0.215]), ("mixed losses all counted (2011: 0.28, 2021: 0.43)", [0.28, 0.43])):
    v = np.array(vals); n = len(v); m = v.mean(); s = v.std(ddof=1)
    t1 = stats.t.ppf(0.95, n - 1); t2 = stats.t.ppf(0.975, n - 1)
    print("   %s: mean %.4f sd %.4f" % (label, m, s))
    print("      mean of such events: one-sided 95%% upper bound %.3f ; two-sided 95%% interval %.2f to %.2f" % (m + t1 * s / np.sqrt(n), m - t2 * s / np.sqrt(n), m + t2 * s / np.sqrt(n)))
    print("      next event:          one-sided 95%% upper bound %.3f" % (m + t1 * s * np.sqrt(1 + 1 / n)))
    for n3 in (3, 4, 5):
        t = stats.t.ppf(0.95, n3 - 1)
        print("      with %d measured events of the same mean and scatter: next-event bound %.3f" % (n3, m + t * s * np.sqrt(1 + 1 / n3)))
print("   2022 shed 5,400 MW and reports no share; 2024 and 2025 shed nothing, so the loop stayed open and they carry no information on g")

print("\n(4') distribution-free: n like events observed, the loop settled in all of them; 95% upper bound on the chance that it does not settle next time = 1 - 0.05^(1/n)")
for n in (1, 2, 3, 5, 10, 29, 59): print("   n=%2d: %.3f" % (n, 1 - 0.05 ** (1 / n)))
print("   events needed for a bound of 0.10: %d ; of 0.05: %d" % (int(np.ceil(np.log(0.05) / np.log(0.90))), int(np.ceil(np.log(0.05) / np.log(0.95)))))

print("\n(5) reserve against the final loss x0/(1-g) for the same first loss")
for g in (0.215, 0.43, 0.603, 0.713):
    print("   g=%.3f: final loss = %.2f x first loss ; relative to g=0.215: %.2f" % (g, 1 / (1 - g), (1 - 0.215) / (1 - g)))
