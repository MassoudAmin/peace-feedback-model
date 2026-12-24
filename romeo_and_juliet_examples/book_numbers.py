"""Every number in the Romeo and Juliet worked examples of The Coupled World (Chapters 7, 8, and 17), printed in the order of the text.

    python book_numbers.py        about two minutes; the recorded output is book_numbers_output.txt"""
import math, os, re
import numpy as np
import model as M
roots = lambda A: np.linalg.eigvals(np.array(A, float))

print('Chapter 7. The letter that did not reach Mantua (equation 15.2: margin = time to the boundary - time to learn - time to act)')
TB, learned, ride, walk = 42, 39, 3, 8
print('  time to the boundary: %d hours; the sender learns at hour %d, with %.0f percent of the time gone' % (TB, learned, 100 * learned / TB))
print('  as written, a rider to Mantua and the ride back at %d hours each way: margin %d - %d - %d = %+d hours' % (ride, TB, learned, 2 * ride, TB - learned - 2 * ride))
print('  with an answer required and messengers on foot at %d hours each way: no answer by hour %d, margin %d - %d - %d = %+d hours' % (walk, 2 * walk, TB, 2 * walk, 2 * walk, TB - 4 * walk))

print()
print('Chapter 8. Two people and a delay')
rates = lambda aR, aJ, bR, bJ, Ts: ', '.join('%+.3f' % M.growth_rate(aR, aJ, bR, bJ, T) for T in Ts)
print('  Case 1, both answer warmth with warmth. Equal rates 1 and gains 0.6 (product 0.36, below 1): growth rate at delay 0, 3, 10: ' + rates(1, 1, .6, .6, (0, 3, 10)))
print('    unequal rates 1 and 2, gains 0.9 and 2.0 (product 1.8, below 2): growth rate at delay 0, 1, 4: ' + rates(1, 2, .9, 2., (0, 1, 4)))
print('    unequal rates 1 and 2, gains 1.1 and 2.0 (product 2.2, above 2): growth rate at delay 0, 1, 4: ' + rates(1, 2, 1.1, 2., (0, 1, 4)))
end = lambda bR, bJ, R0, T: '%+.3f, %+.3f' % tuple(x[-1] for x in M.pair(1, 1, bR, bJ, T, 60.0, h=0.005, R0=R0)[1:])
print('    above the threshold with the ends of the scale, gains 1.5 and 1.5 (product 2.25): R and J at time 60')
print('      start R = +0.2: ' + end(1.5, 1.5, .2, 0) + ';  start R = -0.2: ' + end(1.5, 1.5, -.2, 0) + ';  start +0.2 with delay 2: ' + end(1.5, 1.5, .2, 2))
print('      both pull away, gains -1.5 and -1.5: ' + end(-1.5, -1.5, .2, 0) + ';  with delay 2: ' + end(-1.5, -1.5, .2, 2))
t, R, J = M.pair(1, 1, .6, .6, 3, 12.0)
print('    Figure 8.3B, delay 3: R = %.3f and J = %.3f at time 12; the late echo in J peaks at %.3f' % (R[-1], J[-1], max(J)))
print('  Case 2, one answers warmth with warmth and one pulls away')
print('    with no delay the pair settles; it settles in a spiral when 4 beta squared is above the squared difference of the two rates')
for aR, aJ, b in ((1, 1, 2), (1, 6, 2)):
    r = roots([[-aR, -b], [b, -aJ]]); spiral = 4 * b * b > (aR - aJ) ** 2
    print('      rates %d and %d, beta %d: 4 beta squared %d, squared difference %d: roots ' % (aR, aJ, b, 4 * b * b, (aR - aJ) ** 2)
          + ('%.3f +/- %.3fi, a spiral' % (r[0].real, abs(r[0].imag)) if spiral else '%.3f and %.3f, no swing' % tuple(sorted(r.real))))
Tc = M.limit_delay(1, 1, 4.)
print('    equal rates 1, beta 2: limit %.4f by the general formula, %.4f by the arcsin form; swing rate at the limit %.4f' % (Tc, math.asin(.5) / math.sqrt(3), M.swing_rate(1, 1, 4.)))
print('    if a feeling left alone fades to %.0f percent in a week, the limit is %.2f days' % (100 * math.exp(-1), 7 * Tc))
for aR, aJ, b in ((1, 2, 3), (.5, 1.5, 1.2)):
    Tc2 = M.limit_delay(aR, aJ, b * b)
    print('    unequal rates %.1f and %.1f, beta %.1f: limit %.4f; real part of the root at 0.95, 1.00, 1.05 of the limit: %s'
          % (aR, aJ, b, Tc2, ', '.join('%+.4f' % (round(M.root_real_part(aR, aJ, b * b, x * Tc2), 4) + 0.0) for x in (.95, 1., 1.05))))
print('    beta squared below the product of the rates (rates 1 and 2, beta 1.3): growth rate at delay 0, 1, 4: ' + rates(1, 2, -1.3, 1.3, (0, 1, 4)))
for lab, T in (('C', .15), ('D', .6)):
    t, R, J = M.pair(1, 1, -2, 2, T, 60.0); k = int(28 / .002)
    print('    Figure 8.3%s, delay %.2f: largest size of R after time 28: %.3f; of J: %.3f' % (lab, T, max(abs(x) for x in R[k:]), max(abs(x) for x in J[k:])))
up = lambda X, k0: [t[k] for k in range(k0, len(t) - 1) if X[k] < 0 <= X[k + 1]]
zr, zj = up(R, int(30 / .002)), up(J, int(30 / .002)); period = (zr[-1] - zr[0]) / (len(zr) - 1); lag = [z for z in zj if z > zr[0]][0] - zr[0]
print('      the swing of Figure 8.3D: period %.2f; Juliet behind Romeo by %.2f, %.0f percent of a period' % (period, lag, 100 * lag / period))

print()
print('Chapter 8. A third person')
a, b, c, d, e, g = M.THREE
r = roots([[a, b], [c, d]]); print('  Juliet and Romeo alone: roots %.3f +/- %.3fi' % (r[0].real, abs(r[0].imag)))
r = sorted(roots([[a, b], [e, g]]).real); print('  Juliet and Julio alone: roots %.3f and %+.3f' % (r[0], r[1]))
r = roots([[a, b, 0, -b], [c, d, 0, 0], [0, -b, a, b], [0, 0, e, g]]); print('  the three without the ends of the scale: largest real part %+.3f' % max(r.real))
t, X = M.three(tend=200.0, h=0.002, limit=None); print('    largest feeling by time 200 without the ends of the scale: %.1e' % max(abs(v) for v in X[-1]))
print('  largest Lyapunov exponent with the ends of the scale, over 8,000 units of time')
for h in (0.005, 0.002, 0.001): print('    step %.3f: %.2f' % (h, M.exponent(tend=8000.0, h=h)))
print('    step 0.002 from a second beginning (-0.3, 0.6, 0.4, -0.1): %.2f' % M.exponent(x0=(-.3, .6, .4, -.1), tend=8000.0, h=0.002))
print('    with a fading rate of 0.2 for Romeo (d = -0.2), over 2,000 units: %.2f' % M.exponent(tend=2000.0, h=0.002, p=(a, b, c, -.2, e, g)))
print('  time until two runs are 0.1 apart, by the size of the first difference in Romeo\'s feeling (Figure 8.4B)')
errs = (1e-2, 1e-3, 1e-4, 1e-5, 1e-6, 1e-7); T = [M.time_apart(x) for x in errs]
for x, tt in zip(errs, T): print('    %.7f: %.1f' % (x, tt))
print('    gain for each tenfold better first reading: %.1f units of time; ln 10 divided by 0.6: %.1f' % ((T[-1] - T[0]) / 5, math.log(10) / .6))

print()
print('Chapter 17. The two houses of Verona, condition (17.10)')
P = dict(b2=0.25, b3=0.60, b4=0.05, umax=3.0); src = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code', 'peace_simulation.py')
if os.path.exists(src):
    txt = open(src, encoding='utf-8').read(); base = txt[txt.index('BASE = dict('):]; base = base[:base.index('\n\n')]
    P = {k: float(re.search(r'\b%s=([0-9.]+)' % k, base)[1]) for k in P}; print('  coefficients read from code/peace_simulation.py: b2 %.2f, b3 %.2f, b4 %.2f, ceiling on enforcement %.1f' % (P['b2'], P['b3'], P['b4'], P['umax']))
else: print('  coefficients (code/peace_simulation.py was not found, so the values are those typed here): b2 %.2f, b3 %.2f, b4 %.2f, ceiling %.1f' % (P['b2'], P['b3'], P['b4'], P['umax']))
need = lambda trust: (P['b2'] - P['b4'] * trust) / (P['b3'] * trust)
print('  enforcement that keeps violence from growing at a trust of 0.6: %.2f' % need(.6))
print('  at a trust of 0.1: %.1f, above the ceiling' % need(.1))
print('  trust below which no enforcement within the ceiling is enough: %.3f' % (P['b2'] / (P['b3'] * P['umax'] + P['b4'])))
