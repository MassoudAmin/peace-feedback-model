"""Checks of margin.py against the book and against simulation. Run: python checks.py"""
import math, random
from margin import chance_too_late, chance_xy, coordinates, level, time_left, walls

print('1. Table 21.1 of the book, from equation (21.19). Chance the margin is gone at the computed time, percent,')
print('   and the share of the computed time by which 1 case in 20 is over.')
def share(P, a):
    lo, hi = 1e-6, 5.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if chance_too_late(1.0, 1.0, math.sqrt(1.0 / P), mid) < a: lo = mid
        else: hi = mid
    return lo
for P, want_pct, want_20 in [(1, 67, .18), (2, 63, .29), (4, 59, .41), (10, 56, .57), (25, 54, .71), (100, 52, .84)]:
    got = 100 * chance_too_late(1.0, 1.0, math.sqrt(1.0 / P), 1.0)
    print(f'   Pe = {P:3d}: {got:4.0f} percent (book {want_pct}), 1 in 20 at {share(P, .05):.2f} (book {want_20:.2f})')

print('2. Lake Mead, July 2022 (Chapter 21): margin 90.9 feet, loss 7.7 feet a year, noise 12.65 feet.')
lo, hi = .01, 50
for _ in range(80):
    mid = (lo + hi) / 2
    if chance_too_late(90.9, 7.7, 12.65, mid) < .05: lo = mid
    else: hi = mid
print(f'   1 chance in 20 that the margin is gone within {lo:.1f} years (book 5.1).')
print(f'   Chance it is gone within the computed time of {time_left(90.9, 7.7):.1f} years: {100*chance_too_late(90.9, 7.7, 12.65, 90.9/7.7):.0f} percent (book 59).')

print('3. The formula against simulation, 20,000 paths each, step 1/2000 of the response time.')
random.seed(7)
def sim(x, y, n=20000, k=2000):
    hit = 0; dt = 1.0 / k; sd = math.sqrt(dt)
    for _ in range(n):
        d = x
        for _ in range(k):
            d += -y * dt + sd * random.gauss(0, 1)
            if d <= 0: hit += 1; break
    return hit / n
for x, y in [(1.0, 0.5), (2.0, 1.5), (1.5, -0.5), (0.8, -1.0), (2.5, 2.5)]:
    print(f'   distance {x:4.1f}, approach {y:4.1f}: formula {100*chance_xy(x, y):5.1f} percent, simulation {100*sim(x, y):5.1f} percent')

print('4. A region with many walls: the time to leave it at steady speed is the smallest of the times to its walls.')
random.seed(11); worst = 0.0
for trial in range(200):
    n = random.randint(2, 12); k = random.randint(n + 1, 3 * n)
    A = [[random.gauss(0, 1) for _ in range(n)] for _ in range(k)]; b = [abs(random.gauss(0, 1)) + .2 for _ in range(k)]
    v = [random.gauss(0, 1) for _ in range(n)]
    T = [d / s for d, s in walls(A, b, [0.0] * n, v) if s > 0]
    if not T: continue
    t = min(T); lo, hi = 0.0, 2 * t + 1
    for _ in range(60):
        mid = (lo + hi) / 2
        inside = all(sum(a * vi * mid for a, vi in zip(row, v)) <= bi for row, bi in zip(A, b))
        lo, hi = (mid, hi) if inside else (lo, mid)
    worst = max(worst, abs(lo - t) / t)
print('   200 random regions in 2 to 12 dimensions: largest difference between the two times, as a share of the time: ' + ('below 1e-12' if worst < 1e-12 else f'{worst:.1e}'))

print('5. The five levels at their limits.')
for p in (0.005, 0.01, 0.05, 0.10, 0.3, 0.5, 0.7, 0.9, 0.95):
    print(f'   chance {p:5.3f}: level {level(p)}')
