"""Six earlier figures of The Coupled World redrawn to the rule of clear.py: the finding in words above the picture, and one line on how to read it.
Run: python redrawn_figures.py   (writes fig/fig_12_4.png, fig_17_5.png, fig_18_1.png, fig_19_2.png, fig_20_1.png, fig_26_2.png)
Figure 12.4 needs ../debt_interest_loop/out/cases.csv, which eighteen_countries.py in that folder writes after its one download."""
import os, re, math
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from clear import header, MA, GR, LG
plt.rcParams.update({'font.family': 'Liberation Serif', 'mathtext.fontset': 'stix', 'font.size': 10, 'axes.linewidth': .8, 'axes.spines.top': False,
                     'axes.spines.right': False, 'figure.dpi': 200, 'text.hinting': 'no_hinting', 'legend.frameon': False})
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); CASES = os.environ.get('CW_CASES', os.path.join(REPO, 'debt_interest_loop', 'out', 'cases.csv'))
os.makedirs(os.path.join(HERE, 'fig'), exist_ok=True)
def save(f, name): f.savefig(os.path.join(HERE, 'fig', name), dpi=300); plt.close(f)

def fig_18_1():
    w = pd.read_csv(REPO + '/panels/wvs7_country_measures_weighted.csv'); p = pd.read_csv(REPO + '/panels/panel.csv'); q = p[(p.year >= 2020) & (p.year <= 2024)]
    pk = np.expm1(q.groupby('country').ldeaths.max()).rename('peak'); m = w.merge(pk, left_on='country', right_index=True); assert len(m) == 62
    from scipy.stats import spearmanr
    r = spearmanr(m.trust, m.peak); f, a = plt.subplots(figsize=(6.5, 3.7)); y = np.log10(m.peak + 1)
    a.scatter(m.trust, y, s=22, color='#6f6f6f', zorder=3, clip_on=False)
    short = {'Russia (Soviet Union)': 'Russia', 'Myanmar (Burma)': 'Myanmar'}; lab = {'Ethiopia': (1, .12, 'left'), 'Ukraine': (1, .12, 'left'), 'Russia (Soviet Union)': (1, -.02, 'left'), 'Lebanon': (1, .1, 'left'),
           'Myanmar (Burma)': (1, .08, 'left'), 'Pakistan': (1, 0, 'left'), 'Nigeria': (-1, .1, 'right'), 'Iraq': (1, -.14, 'left'), 'India': (1, 0, 'left'), 'China': (-1, .16, 'right'), 'Canada': (0, .2, 'center'), 'New Zealand': (0, .2, 'center')}
    for _, row in m.iterrows():
        if row.country in lab:
            dx, dy, ha = lab[row.country]; a.text(row.trust + dx, math.log10(row.peak + 1) + dy, short.get(row.country, row.country), fontsize=8.8, ha=ha, va='center')
    hi = m[m.trust > 32]; top = hi.peak.max(); a.axvspan(32, 68, color='#f1e6e8', zorder=0)
    a.text(50, 3.6, f'Above 32 percent trust:\n{len(hi)} countries, at most {top:,.0f} battle death\nin any year', fontsize=9.3, color=MA, ha='center', va='center', linespacing=1.0)
    a.set_yticks(range(0, 6)); a.set_yticklabels(['none', '10', '100', '1,000', '10,000', '100,000']); a.set_ylim(-.25, 5.5); a.set_xlim(0, 68)
    a.set_xlabel('People who say most people can be trusted, percent'); a.set_ylabel('Battle deaths in the worst year')
    a.yaxis.grid(True, color='#e6e6e6', lw=.6); a.set_axisbelow(True); f.subplots_adjust(left=.13, right=.985, top=.97, bottom=.15)
    header(f, 'Where people trust one another more, battle deaths were lower, with exceptions.', 'A scatter plot: each dot is one of 62 countries. Farther right: more trust.\nHigher: more battle deaths in its worst year, 2020 to 2024. Each step up is ten times more.')
    save(f, 'fig_18_1.png'); print(f'18.1: n {len(m)}, Spearman {r.correlation:.2f}, p {r.pvalue:.2f}; above 32 percent trust: {len(hi)} countries, highest peak {top:.0f}')

def fig_19_2():
    src = REPO + '/outputs/estimator_ranking_realtime_dyadic_output.txt'
    names = {'Ensemble (mean rank of all estimators)': 'Ensemble of all estimators', 'Logistic, same inputs as the filters': 'Logistic regression: all inputs', 'Neural network (feed-forward)': 'Feed-forward neural network',
             'Particle filter (censored likelihood)': 'Particle filter', 'Logistic, history and recorded deaths below the threshold': 'Logistic regression: history + low-level deaths',
             'Hidden Markov model, three regimes': 'Hidden Markov model', 'Logistic, conflict history (baseline)': 'Logistic regression: conflict history', 'Recurrent network (GRU)': 'Gated recurrent network'}
    rows = []
    for l in open(src, encoding='utf8'):
        m = re.match(r'^(\d+)\s+(.+?)\s+(0\.\d{3})\s+(0\.\d{3})\s+(0\.\d{3})\s+(0\.\d{3})\s+(0\.\d{3})\s+\d+ of 58', l)
        if m: rows.append((int(m.group(1)), names.get(m.group(2).strip(), m.group(2).strip()), float(m.group(3)), [float(m.group(k)) for k in (4, 5, 6, 7)]))
    assert len(rows) == 20; f, a = plt.subplots(figsize=(6.5, 4.15))
    for rk, name, mean, w in rows:
        y = 21 - rk; simple = name.startswith('Logistic regression'); c = MA if simple else 'k'
        a.plot([min(w), max(w)], [y, y], color=c, lw=1.2, solid_capstyle='butt'); a.plot(mean, y, 'o', ms=6.3, mfc=c if simple else 'w', mec=c, mew=1.2, zorder=3)
        a.text(.642, y, name, ha='right', va='center', fontsize=9.3, color=c); a.text(.958, y, f'{mean:.2f}', va='center', ha='right', fontsize=9.3, color=c)
    best = rows[0][2]; simp = max(r[2] for r in rows if r[1].startswith('Logistic regression'))
    a.set_xlim(.65, .96); a.set_ylim(.3, 20.7); a.set_yticks([]); a.spines['left'].set_visible(False); a.xaxis.grid(True, color='#e6e6e6', lw=.6); a.set_axisbelow(True); a.set_xticks([.65, .70, .75, .80, .85, .90])
    a.set_xlabel('Ranking score: 0.5 is a coin toss, 1 is perfect'); f.subplots_adjust(left=.43, right=.985, top=.985, bottom=.115)
    header(f, f'Twenty methods on one test: a simple model comes within {best - simp:.2f} of the best.', 'A dot chart. Circle: the average score over four test periods. Line: from its worst period to its best.\nFarther right is better. Maroon: the three simple models. Black: sixteen state estimators and their ensemble.')
    save(f, 'fig_19_2.png'); print('19.2: best', best, 'best simple', simp)

def fig_20_1():
    COL = ['Confirmed on\nlater years', 'Seen, weak or\nunconfirmed', 'Looked for,\nnot found', 'No public\nrecord']
    ROW = [('Inside one society', None), ('Violence feeds later violence (R2)', 0), ('Institutions hear and answer grievance (B1)', 1), ('Trust and enforcement together hold violence down', 1), ('Arms spending draws down reserves', 1),
           ('Reserves hold violence down', 2), ('Fear and hoarding (R1)', 3), ('The delays of the loops, and how trust changes', 3), ('Between societies', None), ('Deaths across a border raise the risk next door', 0),
           ('Pacts and reach lead distant states to use force', 0), ('One state\u2019s arms answer its neighbor\u2019s (R3)', 1), ('Agreements and outside management (B2)', 1)]
    f, a = plt.subplots(figsize=(6.5, 4.1)); X = [0, 1.25, 2.5, 3.75]; n = len(ROW); E = [-.62, .62, 1.87, 3.12, 4.37]; sty = [dict(mfc=MA, mec=MA), dict(mfc='#8c8c8c', mec='#8c8c8c'), dict(mfc='w', mec='k', mew=1.3), dict(mfc='w', mec='#8c8c8c', mew=1.3)]
    a.add_patch(plt.Rectangle((E[0], -1.45), E[1] - E[0], n + .95, fc='#f4e9eb', ec='none', zorder=0))
    for k, (lab, c) in enumerate(ROW):
        y = n - 1 - k
        if c is None: a.text(-.8, y - .08, lab, fontsize=10.5, style='italic', ha='right', va='center'); continue
        a.plot([E[0], E[-1]], [y, y], color='#dddddd', lw=.6, zorder=1); a.text(-.8, y, lab, ha='right', va='center', fontsize=10, fontweight='bold' if c == 0 else 'normal')
        a.plot(X[c], y, 'o', ms=9.5, zorder=3, **sty[c])
        if c == 3: a.plot([X[c] - .11, X[c] + .11], [y, y], color='#8c8c8c', lw=1.3, zorder=4)
    cnt = [sum(1 for _, c in ROW if c == k) for k in range(4)]
    for x, t, c in zip(X, COL, cnt): a.text(x, n - .3, t, ha='center', va='bottom', fontsize=9.5, linespacing=1.05); a.text(x, -1.0, str(c), ha='center', va='center', fontsize=15, fontweight='bold', color=MA if x == 0 else '#3d3d3d')
    a.text(-.8, -1.0, 'How many of the eleven', ha='right', va='center', fontsize=10)
    for x in E: a.plot([x, x], [-1.45, n - .5], color='#cfcfcf', lw=.6, zorder=0)
    a.set_xlim(-5.45, 4.45); a.set_ylim(-1.5, n + 1.0); a.axis('off'); f.subplots_adjust(left=.005, right=.995, top=.995, bottom=.005)
    header(f, f'Of {sum(cnt)} couplings in the peace model, the record confirms {["zero","one","two","three","four"][cnt[0]]}.', 'Each row is one coupling, placed under the strongest evidence found for it.'); save(f, 'fig_20_1.png'); print('20.1 counts', cnt)

def fig_26_2():
    C = [('Ohio, August 14, 2003', '112 minutes', 81), ('Aquidneck Island, January 21, 2019', '5 hours 15 minutes', 70), ('A person on insulin, worked example', '15 minutes', 67), ('A new armed conflict, read from monthly deaths', 'the six months before it', 100), ('Maersk, June 2017', 'hours', 100),
         ('Texas, February 15, 2021', '9 minutes', 0), ('Silicon Valley Bank, March 2023', 'one day', 0), ('Heathrow, March 2025', '6 years 8 months', 0)]
    f, a = plt.subplots(figsize=(6.5, 3.35)); Y = [8.3, 7.3, 6.3, 5.3, 4.3, 2.4, 1.4, 0.4]
    for (n, w, s), y in zip(C, Y):
        a.barh(y, 100, height=.6, color='#e4e4e4', lw=0); a.barh(y, s, height=.6, color=MA, lw=0); a.text(-3, y + .14, n, ha='right', va='center', fontsize=10); a.text(-3, y - .26, 'whole time: ' + w, ha='right', va='center', fontsize=8.5, color=GR)
        if s: a.text(s - 2, y, 'all of it' if s == 100 else f'{s}%', ha='right', va='center', fontsize=10.5, color='w')
        else: a.text(2, y, 'none: seen from the start', ha='left', va='center', fontsize=10)
    a.text(0, 8.86, 'Nobody saw it in time', fontsize=10, fontweight='bold', va='bottom'); a.text(0, 2.96, 'It was seen from the start, and the time went afterward', fontsize=10, fontweight='bold', va='bottom')
    a.set_xlim(0, 100); a.set_ylim(-.1, 9.5); a.set_yticks([]); a.set_xticks([0, 25, 50, 75, 100]); a.set_xticklabels(['0', '25', '50', '75', '100%']); a.spines['left'].set_visible(False)
    a.set_xlabel('Share of the whole time that passed before anyone saw the trouble'); f.tight_layout(pad=.4)
    k = sum(1 for c in C if c[2] >= 50); header(f, f'In {["","one","two","three","four","five","six"][k]} of eight cases, most or all of the time was gone before anyone saw the trouble.', 'Dark: the part of the time that passed unseen. Light: what was left to act in.'); save(f, 'fig_26_2.png')

def fig_17_5():
    f, a = plt.subplots(figsize=(6.5, 3.0)); days = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
    for i in range(7): a.axvline(i, color='#e3e3e3', lw=.8, zorder=0)
    for i, dn in enumerate(days): a.text(i + .5, 3.38, dn, ha='center', va='center', fontsize=10)
    rows = {'Violence': 2.5, 'The Prince acts': 1.5, 'What he\ndoes not know': 0.5}
    for r, y in rows.items(): a.text(-.08, y, r, ha='right', va='center', fontsize=10.5, fontweight='bold', linespacing=.95); a.axhline(y - .5, color='#bdbdbd', lw=.6, xmin=0, xmax=1)
    def ev(x, y, lab, col, dx=.07, ha='left', dy=0): a.plot(x, y, 'o', color=col, ms=6.5, zorder=3); a.text(x + dx, y + dy, lab, ha=ha, va='center', fontsize=9, color='k', linespacing=1.05)
    ev(.36, 2.5, 'third street\nfight', MA); ev(1.62, 2.5, 'Mercutio and\nTybalt killed', MA); ev(4.86, 2.5, 'Paris, Romeo,\nJuliet die', MA, dx=-.07, ha='right')
    ev(.42, 1.5, 'rule: death for\nthe next fight', 'k'); ev(1.68, 1.5, 'exile in\nplace of death', 'k'); ev(5.27, 1.5, 'inquiry:\n\u201cAll are\npunished\u201d', 'k', dx=.07)
    for (x0, x1) in ((.36, .42), (1.62, 1.68), (4.86, 5.27)): a.annotate('', xy=(x1, 1.62), xytext=(x0, 2.38), arrowprops=dict(arrowstyle='-|>', lw=.9, color=MA))
    a.text(3.0, 1.95, 'each act comes after the violence', fontsize=9, color=MA, ha='center', style='italic')
    ev(1.58, 0.62, 'the marriage', '#6b6b6b', dy=0); a.barh(.33, 1.75, left=3.0, height=.2, color='#bdbdbd', lw=0, zorder=2); a.text(3.875, .62, 'the 42 hours; the letter is stopped', ha='center', va='center', fontsize=9)
    a.set_xlim(0, 6); a.set_ylim(0, 3.6); a.set_xticks([]); a.set_yticks([])
    for s in ('left', 'bottom'): a.spines[s].set_visible(False)
    f.tight_layout(pad=.3); f.subplots_adjust(left=.175)
    header(f, 'The Prince acts only after each fight. He learns of the marriage and the letter when it is too late.', 'Read left to right, Sunday morning to Friday morning. An arrow runs from the violence to what the Prince did next.'); save(f, 'fig_17_5.png')

def fig_12_4():
    e = pd.read_csv(CASES); f, a = plt.subplots(figsize=(6.5, 3.9)); a.axhline(0, color='k', lw=.8); a.axvline(0, color='k', lw=.8)
    a.scatter(e.shortfall.clip(-.35, .35), e.change, s=15, facecolors='none', edgecolors='0.45', lw=.7); u = e[e.iso == 'USA']; a.scatter(u.shortfall.clip(-.35, .35), u.change, s=28, color=MA, zorder=3)
    up, dn = e[e.shortfall > 0].change.mean(), e[e.shortfall <= 0].change.mean()
    a.plot([0, .37], [up, up], color=MA, lw=2.0, zorder=4); a.plot([-.37, 0], [dn, dn], color='k', lw=2.0, zorder=4)
    a.text(.365, up + 3, f'average rise {up:+.1f} points', ha='right', va='bottom', fontsize=9.5, color=MA, bbox=dict(fc='w', ec='none', pad=1)); a.text(-.365, dn + 3, f'average rise {dn:+.1f} points', ha='left', va='bottom', fontsize=9.5, bbox=dict(fc='w', ec='none', pad=1))
    a.text(-.365, 84, 'The correction was enough', fontsize=10, fontweight='bold', va='top'); a.text(.365, 84, 'The correction fell short', fontsize=10, fontweight='bold', va='top', ha='right', color=MA)
    a.text(-.365, -57, 'maroon dots: the United States', fontsize=9, color=MA, va='bottom')
    a.set_xlim(-.38, .38); a.set_ylim(-62, 88); a.set_xlabel('Shortfall of the correction over the previous 20 years'); a.set_ylabel('Change in debt over the next 10 years,\npoints of GDP'); f.subplots_adjust(left=.12, right=.985, top=.975, bottom=.14)
    header(f, 'A shortfall over twenty years did not predict which debts would rise.', f'A scatter plot: each circle is one country and starting year, {len(e)} in all.\nThe two heavy lines are the averages on each side, and they are close.'); save(f, 'fig_12_4.png')
    print(f'12.4: cases {len(e)}, average change with a shortfall {up:.1f}, without {dn:.1f}, share with a shortfall {100*(e.shortfall>0).mean():.0f}%')

if __name__ == '__main__':
    for g in (fig_18_1, fig_19_2, fig_20_1, fig_26_2, fig_17_5): g()
    if os.path.exists(CASES): fig_12_4()
    else: print('12.4: not drawn; it needs', os.path.relpath(CASES, HERE))
