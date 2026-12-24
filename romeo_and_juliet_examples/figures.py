"""Figures 7.4, 8.3, 8.4, and 17.5 of The Coupled World, written to fig/.

    python figures.py        about half a minute"""
import math, os
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
import model as M
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(HERE, 'fig'), exist_ok=True)
out = lambda f, name: (f.savefig(os.path.join(HERE, 'fig', name), dpi=300), plt.close(f))
FONT = next((n for n in ('Liberation Serif', 'Times New Roman', 'DejaVu Serif') if n in {x.name for x in fm.fontManager.ttflist}), 'serif')
plt.rcParams.update({'figure.dpi': 200, 'text.hinting': 'no_hinting', 'font.family': FONT, 'mathtext.fontset': 'stix', 'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': .8, 'xtick.major.width': .8, 'ytick.major.width': .8})
MA = '#7A0019'; GR = '#6b6b6b'; LG = '#d9d9d9'

def fig_7_4():
    """The forty-two hours: the play as written, and the same plan with an answer required."""
    f, a = plt.subplots(figsize=(6.5, 2.55)); h = .34
    a.barh(1, 39, height=h, color=MA, lw=0); a.barh(1, 3, left=39, height=h, color=LG, lw=0)
    a.text(19.5, 1, '39 hours pass before Friar Lawrence knows', color='white', ha='center', va='center', fontsize=10.5)
    a.text(0, 1.36, 'The play as written', fontsize=10.5, fontweight='bold', va='center')
    a.annotate('Friar Lawrence learns that the\nletter never left Verona', xy=(39, 1.17), xytext=(29.5, 1.55), fontsize=9.5, ha='center', va='center', arrowprops=dict(arrowstyle='-', lw=.8))
    a.text(42.5, 1, '3 hours left', fontsize=9.5, va='center')
    for x0, w, c, lab, tc in [(0, 16, GR, 'no answer by hour 16', 'white'), (16, 8, '#9a9a9a', 'second messenger', 'black'), (24, 8, '#bdbdbd', 'Romeo returns', 'black'), (32, 10, LG, '10 hours to spare', 'black')]:
        a.barh(0, w, left=x0, height=h, color=c, lw=0); a.text(x0 + w / 2, 0, lab, ha='center', va='center', fontsize=9.5, color=tc)
    a.text(0, .36, 'The same plan with an answer required, messengers on foot', fontsize=10.5, fontweight='bold', va='center')
    a.plot([42, 42], [-.3, 1.6], color='k', lw=.9, ls=(0, (5, 4))); a.text(42.5, 1.5, 'Juliet wakes', ha='left', va='center', fontsize=9.5)
    a.set_xlim(0, 49.5); a.set_ylim(-.35, 1.85); a.set_yticks([]); a.spines['left'].set_visible(False); a.set_xticks([0, 6, 12, 18, 24, 30, 36, 42]); a.set_xlabel('Hours after Juliet takes the drug')
    f.tight_layout(pad=.4); out(f, 'fig_7_4.png')

def fig_8_3():
    """Two people and a delay, on the scale from hate to love."""
    f, ax = plt.subplots(2, 2, figsize=(6.5, 4.1), sharey=True)
    cases = [(0, 0, 'A  Both answer warmth, fresh news', (1, 1, .6, .6, 0)), (0, 1, 'B  Both answer warmth, late news (T = 3)', (1, 1, .6, .6, 3)),
             (1, 0, 'C  Romeo pulls away, recent news (T = 0.15)', (1, 1, -2, 2, .15)), (1, 1, 'D  Romeo pulls away, late news (T = 0.6)', (1, 1, -2, 2, .6))]
    for i, j, title, par in cases:
        a = ax[i][j]; t, R, J = M.pair(*par, 12.0); a.axhline(0, color='k', lw=.6)
        a.plot(t, R, color=MA, lw=1.8, label='Romeo, R'); a.plot(t, J, color='k', lw=1.6, ls=(0, (5, 2.5)), label='Juliet, J')
        a.set_xlim(0, 12); a.set_ylim(-1.12, 1.12); a.set_xticks([0, 3, 6, 9, 12]); a.set_yticks([-1, 0, 1]); a.set_title(title, loc='left', fontweight='bold', fontsize=10.5)
        if j == 0: a.set_yticklabels(['hate  \u22121', 'indifference  0', 'love  +1'])
        if i == 1: a.set_xlabel('Time, in units of 1/\u03b1')
    ax[0][0].legend(frameon=False, fontsize=10, loc='upper right', handlelength=2, borderpad=0, labelspacing=.3)
    f.tight_layout(pad=.4, w_pad=1.2, h_pad=1.0); out(f, 'fig_8_3.png')

def fig_8_4():
    """A third person: two beginnings 0.001 apart, and what a better first reading buys."""
    f, (a, b) = plt.subplots(1, 2, figsize=(6.5, 2.85), gridspec_kw=dict(width_ratios=[1.55, 1]))
    x0 = list(M.START); t, X = M.three(x0, 40.0); y0 = list(x0); y0[1] += 0.001; t, Y = M.three(y0, 40.0)
    p = M.THREE; t, P = M.three((x0[0], x0[1], 0.0, 0.0), 40.0, p=(p[0], p[1], p[2], p[3], 0.0, p[5]))      # no Julio: his feeling stays at zero
    col = lambda Z: np.array([z[1] for z in Z])
    a.axhline(0, color='k', lw=.6); a.plot(t, col(P), color='#9a9a9a', lw=1.1, label='the pair alone')
    a.plot(t, col(X), color=MA, lw=1.6, label='with Julio'); a.plot(t, col(Y), color='k', lw=1.2, ls=(0, (4, 2.2)), label='with Julio, start 0.001 apart')
    a.set_xlim(0, 40); a.set_ylim(-1.12, 1.78); a.set_yticks([-1, 0, 1]); a.set_yticklabels(['hate  \u22121', '0', 'love  +1']); a.set_xlabel('Time, in units of Juliet\u2019s fading time'); a.set_ylabel('Romeo\u2019s feeling for Juliet')
    a.legend(frameon=False, fontsize=9.5, loc='upper right', handlelength=2, borderpad=0, labelspacing=.2, ncol=2, columnspacing=1.0); a.set_title('A  Two beginnings', loc='left', fontweight='bold', fontsize=10.5)
    eps = [1e-2, 1e-3, 1e-4, 1e-5, 1e-6, 1e-7]; T = [M.time_apart(e) for e in eps]
    le = 0.6; xs = np.array([1e-7, 1e-2]); c = np.mean(np.array(T) + np.log(np.array(eps)) / le)
    b.plot(xs, c - np.log(xs) / le, color='k', lw=1.0, ls=(0, (5, 4))); b.plot(eps, T, 'o', color=MA, ms=5.5)
    b.set_xscale('log'); b.set_xlim(3e-8, 3e-2); b.set_ylim(0, 40); b.set_xticks([1e-7, 1e-5, 1e-3]); b.set_xlabel('Error in the first reading'); b.set_ylabel('Time until 0.1 apart'); b.set_title('B  A better reading', loc='left', fontweight='bold', fontsize=10.5)
    f.tight_layout(pad=.4, w_pad=1.3); out(f, 'fig_8_4.png')

def fig_17_5():
    """Five days in Verona: the killings, what the Prince did, and what he could not see."""
    f, a = plt.subplots(figsize=(6.5, 3.0)); days = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
    for i in range(7): a.axvline(i, color='#e3e3e3', lw=.8, zorder=0)
    for i, dn in enumerate(days): a.text(i + .5, 3.38, dn, ha='center', va='center', fontsize=10)
    for r, y in {'Violence': 2.5, 'The Prince': 1.5, 'Out of sight': 0.5}.items():
        a.text(-.08, y, r, ha='right', va='center', fontsize=10.5, fontweight='bold'); a.axhline(y - .5, color='#bdbdbd', lw=.6, xmin=0, xmax=1)
    def ev(x, y, lab, col, dx=.07, ha='left'):
        a.plot(x, y, 'o', color=col, ms=6.5, zorder=3); a.text(x + dx, y, lab, ha=ha, va='center', fontsize=9, color='k', linespacing=1.05)
    ev(.36, 2.5, 'third street\nfight', MA); ev(1.62, 2.5, 'Mercutio and\nTybalt killed', MA); ev(4.86, 2.5, 'Paris, Romeo,\nJuliet die', MA, dx=-.07, ha='right')
    ev(.42, 1.5, 'rule: death for\nthe next fight', 'k'); ev(1.68, 1.5, 'exile in\nplace of death', 'k'); ev(5.27, 1.5, 'inquiry:\n\u201cAll are\npunished\u201d', 'k')
    ev(1.58, 0.62, 'the marriage', '#6b6b6b'); a.barh(.33, 1.75, left=3.0, height=.2, color='#bdbdbd', lw=0, zorder=2); a.text(3.875, .62, 'the 42 hours; the letter is stopped', ha='center', va='center', fontsize=9)
    a.set_xlim(0, 6); a.set_ylim(0, 3.6); a.set_xticks([]); a.set_yticks([])
    for s in ('left', 'bottom'): a.spines[s].set_visible(False)
    f.tight_layout(pad=.3); f.subplots_adjust(left=.165); out(f, 'fig_17_5.png')

if __name__ == '__main__':
    for fn in (fig_7_4, fig_8_3, fig_8_4, fig_17_5): fn(); print('drawn: fig/%s.png' % fn.__name__)
