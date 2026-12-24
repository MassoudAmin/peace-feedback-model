"""Figure 21.9 of The Coupled World: the margin map (the file keeps the name fig_21_8.png). Run: python figures.py"""
import csv, math, os
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from margin import LEVELS, chance_xy, chance_too_late, coordinates, level

plt.rcParams.update({'font.family': 'Liberation Serif', 'mathtext.fontset': 'stix', 'font.size': 10.5, 'axes.linewidth': .8,
                     'axes.spines.top': False, 'axes.spines.right': False, 'figure.dpi': 200, 'text.hinting': 'no_hinting'})
MA = '#7A0019'; GR = '#6b6b6b'

def tint(h, a=.42):
    """The level colors, lightened for print."""
    r, g, b = (int(h[k:k + 2], 16) for k in (1, 3, 5)); return '#%02x%02x%02x' % tuple(round(255 * (1 - a) + c * a) for c in (r, g, b))

def header(f, title, how=None):
    """Write the finding (bold) and how to read the chart (gray) above it. The canvas grows upward and the chart keeps its size."""
    w, h = f.get_size_inches(); add = .12 + .2 + (.165 if how else 0) + .1; H = h + add
    for ax in f.axes:
        p = ax.get_position(); ax.set_position([p.x0, p.y0 * h / H, p.width, p.height * h / H])
    f.set_size_inches(w, H); y = 1 - .09 / H; f.text(.012, y, title, fontsize=11, fontweight='bold', va='top', ha='left')
    if how: f.text(.012, y - .23 / H, how, fontsize=9.2, color='#404040', va='top', ha='left')

def lake_mead():
    """Monthly end-of-month elevations of Lake Mead, feet (U.S. Bureau of Reclamation)."""
    v, lab = [], []
    for r in csv.reader(open('mead.csv')):
        if r and r[0].isdigit():
            for k, c in enumerate(r[1:13]):
                if c.strip(): v.append(float(c)); lab.append((int(r[0]), k + 1))
    return v, lab

def rate_and_noise(v, i, W=60):
    """The recipe of Chapter 21: average loss over the preceding five years, and the spread of twelve-month changes in them."""
    w = v[i - W:i + 1]; dy = [w[j + 12] - w[j] for j in range(len(w) - 12)]; mu = sum(dy) / len(dy)
    return -(w[-1] - w[0]) / W * 12, math.sqrt(sum((d - mu) ** 2 for d in dy) / (len(dy) - 1))

def main():
    os.makedirs('fig', exist_ok=True); out = []
    f = plt.figure(figsize=(6.5, 5.5)); gs = f.add_gridspec(3, 2, width_ratios=[1, 1.6], height_ratios=[2.55, .62, 1.0], left=.085, right=.985, top=.955, bottom=.055, hspace=.42, wspace=.2)
    a = f.add_subplot(gs[0, 0]); b = f.add_subplot(gs[0, 1]); key = f.add_subplot(gs[1, :]); c = f.add_subplot(gs[2, :])
    # A: a region with walls, seen from above
    P = np.array([[.5, .6], [3.1, .2], [4.6, 1.5], [4.2, 3.5], [2.2, 4.2], [.3, 3.0]])
    a.add_patch(Polygon(P, closed=True, fc='#f4f4f4', ec='k', lw=1.1))
    a.plot([4.6, 4.2], [1.5, 3.5], color=MA, lw=2.8, solid_capstyle='butt')
    a.plot([3.1, 4.6], [.2, 1.5], color='#f4f4f4', lw=2.2); a.plot([3.1, 4.6], [.2, 1.5], color='k', lw=1.3, ls=(0, (2, 2)))
    a.plot([3.92, 3.6], [1.75, 3.35], color=MA, lw=1.1, ls=(0, (4, 3)))
    x0 = np.array([1.7, 2.0]); a.plot(*x0, 'o', color='k', ms=6)
    a.annotate('', xy=(2.5, 3.0), xytext=x0, arrowprops=dict(arrowstyle='-|>', lw=1.3, color='k', shrinkA=3, shrinkB=0))
    n = np.array([2.0, .4]); n = n / np.linalg.norm(n); foot = x0 + n * ((np.array([4.6, 1.5]) - x0) @ n)
    a.plot([x0[0], foot[0]], [x0[1], foot[1]], color=GR, lw=.9, ls=(0, (1, 2)))
    a.text(1.7, 1.5, 'the state now', ha='center', fontsize=9.5)
    a.text(1.9, 2.82, 'its motion', ha='right', fontsize=9.5)
    a.text(2.85, 1.88, 'distance', ha='center', fontsize=9.5, color=GR, rotation=11)
    a.text(2.0, .72, 'allowed region', fontsize=9.5, ha='center', color=GR)
    for yy, kw, t in [(-.55, dict(color=MA, lw=2.8, solid_capstyle='butt'), 'a wall: one limit'),
                      (-1.15, dict(color=MA, lw=1.1, ls=(0, (4, 3))), 'the same wall after a loss'),
                      (-1.75, dict(color='k', lw=1.3, ls=(0, (2, 2))), "a neighbor's wall (a seam)")]:
        a.plot([.35, 1.05], [yy, yy], **kw); a.text(1.25, yy, t, fontsize=9.5, va='center')
    a.set_xlim(0, 5.3); a.set_ylim(-2.1, 4.5); a.set_aspect('equal'); a.axis('off'); a.set_anchor('N'); a.set_title('A. A system is safe inside its limits', fontsize=10.5, loc='left')
    # B: the map
    X, Y = np.meshgrid(np.linspace(.001, 7, 420), np.linspace(-1, 3, 300)); Z = np.vectorize(chance_xy)(X, Y)
    tops = [0] + [L[3] for L in LEVELS]; tops[-1] = 1.0001
    b.contourf(X, Y, Z, levels=tops, colors=[tint(L[2]) for L in LEVELS])
    b.contour(X, Y, Z, levels=tops[1:-1], colors='k', linewidths=.5)
    b.plot([0, 2.2], [0, 2.2], color='k', lw=.9, ls=(0, (5, 4)))
    yl = 2.62; edges = [0.0]
    for top in (.9, .5, .1, .01):
        lo, hi = 0.001, 7.0
        for _ in range(60):
            mid = (lo + hi) / 2; lo, hi = (mid, hi) if chance_xy(mid, yl) > top else (lo, mid)
        edges.append(lo)
    edges.append(7.0)
    for k, (n_, name, col, top, todo) in enumerate(reversed(LEVELS)):
        b.text((edges[k] + edges[k + 1]) / 2 - .06, yl, f'{n_}\n{name}', ha='center', va='center', fontsize=9.5, linespacing=.95)
    v, lab = lake_mead(); tau = 2.0; pts = []
    for ym in [(2021, 12), (2022, 12), (2023, 12), (2024, 12), (2025, 12), lab[-1]]:
        i = lab.index(ym); fr, s = rate_and_noise(v, i); m = v[i] - 1025
        x, y = coordinates(m, fr, s, tau); p = chance_too_late(m, fr, s, tau); pts.append((x, y))
        out.append(f'Lake Mead, end of {ym[1]}/{ym[0]}: elevation {v[i]:.2f} ft, margin above 1,025 ft {m:.1f} ft, loss {fr:.1f} ft a year, noise {s:.1f} ft; '
                   f'distance {x:.2f}, approach {y:.2f}; chance of reaching 1,025 ft within 2 years {100*p:.0f} percent, level {level(p)}')
    px, py = zip(*pts)
    for k in range(len(pts) - 1): b.annotate('', xy=pts[k + 1], xytext=pts[k], arrowprops=dict(arrowstyle='-|>', lw=1.2, color=MA, shrinkA=2.5, shrinkB=3.5, mutation_scale=9))
    b.plot(px[:-1], py[:-1], 'o', color=MA, ms=4.2); b.plot(px[-1], py[-1], 'o', color=MA, ms=9, mec='k', mew=.9)
    b.text(1.2, 1.66, 'no time to spare', fontsize=8.6, rotation=49, ha='center', va='center')
    for (x, y), t, dx, dy, ha in [(pts[0], '2021', .12, .1, 'left'), (pts[1], '2022', .1, .13, 'left'), (pts[2], '2023', .13, -.04, 'left'),
                                  (pts[5], 'now:\nNov. 2026', .0, -.5, 'center')]:
        b.text(x + dx, y + dy, t, fontsize=9, color=MA, ha=ha, va='center', fontweight='bold' if t.startswith('now') else 'normal', linespacing=.95)
    b.annotate('2024, 2025', xy=(pts[4][0], pts[4][1] - .05), xytext=(2.25, -.42), fontsize=9, color=MA, ha='center', va='center', arrowprops=dict(arrowstyle='-', lw=.6, color=MA))
    i = len(v) - 1; fr, s = rate_and_noise(v, i); m = v[i] - 950; x, y = coordinates(m, fr, s, tau); p = chance_too_late(m, fr, s, tau)
    b.plot(x, y, 's', color='k', ms=6, mfc='white'); b.text(x + .15, y + .02, 'the limit for power,\n950 feet: level 1', fontsize=9, va='center', linespacing=.95)
    out.append(f'Lake Mead, end of 11/2026, wall at 950 ft: margin {m:.1f} ft; distance {x:.2f}, approach {y:.2f}; chance within 2 years {100*p:.2f} percent, level {level(p)}')
    b.set_xlim(0, 7); b.set_ylim(-1, 3); b.set_xticks(range(0, 8)); b.set_yticks([-1, 0, 1, 2, 3])
    b.set_xlabel('Distance to the limit (farther right is safer)'); b.set_ylabel('Approach before the remedy acts\n(higher is worse)', linespacing=.95)
    b.set_title('B. Each limit is one point; the color is its level', fontsize=10.5, loc='left')
    # the key: five levels and what to do at each
    key.set_xlim(0, 100); key.set_ylim(0, 10); key.axis('off'); todo = {5: 'limit the damage', 4: 'start, and find\na faster remedy', 3: 'start the\ncorrection now', 2: 'check the reading\nand the remedy', 1: 'keep watching'}
    for k, (n_, name, col_, top_, _) in enumerate(reversed(LEVELS)):
        x0 = k * 20.2; key.add_patch(plt.Rectangle((x0, 0), 19, 10, fc=tint(col_), ec='none')); key.text(x0 + 9.5, 7.3, f'{n_}  {name}', ha='center', va='center', fontsize=10, fontweight='bold'); key.text(x0 + 9.5, 3.2, todo[n_], ha='center', va='center', fontsize=8.8, linespacing=.95)
    key.set_title('The five levels, and what to do at each', fontsize=10.5, loc='left', pad=3)
    # C: the margin through time, as a band whose height is the margin and whose color is the level
    col = {L[0]: tint(L[2]) for L in LEVELS}; counts = {k: 0 for k in col}
    for i in range(60, len(v) - 1):
        fr, s = rate_and_noise(v, i); m = v[i] - 1025; lv = level(chance_too_late(m, fr, s, tau)); counts[lv] += 1
        t = lab[i][0] + (lab[i][1] - .5) / 12; t1 = lab[i + 1][0] + (lab[i + 1][1] - .5) / 12
        c.fill_between([t, t1 + .01], [0, 0], [m, v[i + 1] - 1025], color=col[lv], lw=0)
    tt = [y + (mo - .5) / 12 for y, mo in lab[60:]]; c.plot(tt, [z - 1025 for z in v[60:]], color='k', lw=.8)
    c.axhline(0, color='k', lw=1.0); c.text(2005.1, 4, '1,025 feet, the third shortage level', fontsize=9, va='bottom')
    k = lab.index((2022, 7)); c.annotate(f'July 2022: {v[k]-1025:.0f} feet', xy=(2022.55, v[k] - 1025), xytext=(2019.2, 78), fontsize=9, arrowprops=dict(arrowstyle='-', lw=.6))
    c.set_xlim(2005, 2027); c.set_ylim(0, 125); c.set_yticks([0, 50, 100]); c.set_xticks(range(2005, 2027, 3)); c.set_ylabel('Margin, feet')
    c.set_title('C. Lake Mead since 2005: the height is the margin above 1,025 feet, the color is its level', fontsize=10.5, loc='left')
    out.append('Months at each level, January 2005 to October 2026, wall at 1,025 ft, remedy time 2 years: ' + ', '.join(f'level {k_}: {n_}' for k_, n_ in counts.items()))
    i = len(v) - 1; fr, s = rate_and_noise(v, i); L = LEVELS[level(chance_too_late(v[i] - 1025, fr, s, tau)) - 1]
    header(f, f'Lake Mead against its 1,025-foot limit: level {L[0]} of 5, {L[1]}, in November 2026.', 'Each point is one limit. Farther right: the limit is farther away. Higher: the lake is closing on it faster.')
    f.savefig('fig/fig_21_8.png', dpi=300); plt.close(f)
    out.append('Where each level begins along the line of no approach (distance at which the chance falls to the limit):')
    for n_, name, col, top, todo in LEVELS[:-1]:
        lo, hi = 0.001, 10
        for _ in range(60):
            mid = (lo + hi) / 2; lo, hi = (mid, hi) if chance_xy(mid, 0) > top else (lo, mid)
        out.append(f'  chance {top:.2f} at distance {lo:.2f}')
    open('figures_output.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))

if __name__ == '__main__':
    main()
