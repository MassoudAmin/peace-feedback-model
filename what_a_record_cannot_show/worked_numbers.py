"""The worked numbers of Chapters 19, 21, and 26 and Appendix A that need no data: Table 21.1, the worked example of Corollary 21.1, the band (19.7),
the exact and sampled forms of Theorem A.11, the limit of a silent record, and the shares of Table 26.4."""
import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq

def gone(r, Pe):                                     # equation (21.19): chance that the margin is gone by r times the computed time
    return norm.cdf((r - 1) * np.sqrt(Pe / r)) + np.exp(2 * Pe + norm.logcdf(-(1 + r) * np.sqrt(Pe / r)))
print('Table 21.1. Pe | gone at the computed time, percent | share of the computed time by which 1 in 100, 1 in 20, 1 in 10, 1 in 2 are over')
for Pe in (1, 2, 4, 10, 25, 100):
    print(f'  {Pe:4d} | {100 * gone(1, Pe):.0f} |', ' '.join(f'{brentq(lambda r: gone(r, Pe) - q, 1e-4, 20):.2f}' for q in (.01, .05, .10, .50)))

print('\nCorollary 21.1: margin 10, loss 1 an hour, variance 1 an hour, 1 percent for a bad start, 2 percent for a slow response, 5 percent acceptable')
z = -norm.ppf((.05 - .01 - .02) / 2); t = brentq(lambda x: x + z * np.sqrt(x) - 10, 1, 9.9)
print(f'  z = {z:.2f}; longest response time {int(t)} h {60 * (t - int(t)):.0f} min; reserve for a response of five hours {5 + z * np.sqrt(5):.1f} units')

print('\nBand (19.7): yearly chance 2 percent, cap 3 percent a year, end of June')
H, cap = -np.log(.98), .03; print(f'  between {100 * (1 - np.exp(-max(H - cap / 2, 0))):.2f} and {100 * (1 - np.exp(-min(H, cap / 2))):.2f} percent')

print('\nTheorem A.11: R0 = 1, a = b = 0.6, D = 1, corridor of length pi, no noise, one unit of time')
print(f'  exact least reserve {1 - .6 - .6 * (1 - np.exp(-1)):.4f}, exact average {1 - .6:.4f}')
for n, m in ((8, 10), (64, 640)):
    dy = np.pi / n; e = np.arange(n + 1) * dy; use = .6 + .6 * np.diff(np.sin(e)) / dy; dt = 1 / m      # use averaged over each cell
    A = (np.diag(np.ones(n - 1), 1) + np.diag(np.ones(n - 1), -1) - 2 * np.eye(n)) / dy ** 2; A[0, 0] = A[-1, -1] = -1 / dy ** 2
    R = np.ones(n); M = np.linalg.inv(np.eye(n) - dt * A)
    for _ in range(m): R = M @ (R - dt * use)
    print(f'  {n} cells, {m} steps: least {R.min():.4f}, average {R.mean():.4f}')

print(f'\nSix months with no recorded event: with 95 percent confidence the rate is below {-np.log(.05) / 6:.2f} recorded events a month, one every {6 / -np.log(.05):.1f} months')

print('\nTable 26.4: share of the whole time that passed before anyone saw')
for case, whole, before in (('Ohio, August 14, 2003', 112, 91), ('Aquidneck Island, January 21, 2019', 5 * 60 + 15, 3 * 60 + 41), ('A person on insulin, worked example', 15, 10)):
    print(f'  {case}: {before} of {whole} minutes, {100 * before / whole:.0f} percent')
