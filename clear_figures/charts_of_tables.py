"""Charts for The Coupled World (manuscript of December 23, 2026, version 57): one chart above each table of numbers, and four new figures.
Data: tables.json, the numbers of fourteen tables as they stand in the manuscript. Run: python charts_of_tables.py   (writes fig/)"""
import json, re, os, math
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family': 'Liberation Serif', 'mathtext.fontset': 'stix', 'font.size': 10, 'axes.linewidth': .8, 'axes.spines.top': False,
                     'axes.spines.right': False, 'figure.dpi': 200, 'text.hinting': 'no_hinting', 'legend.frameon': False})
from clear import header, MA, GR, LG
HERE = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(os.path.join(HERE, 'tables.json'), encoding='utf-8'))
OUT = os.path.join(HERE, 'fig'); os.makedirs(OUT, exist_ok=True)

SCORE = 'Ranking score: 0.5 is a coin toss, 1 is perfect'
HEAD = {  # the finding, and how to read the chart
 'tab_18_1.png': ('The more deaths in a month, the more likely the next month is violent too.', 'Height of a bar: how often a month like this was followed by a month with 25 deaths or more.'),
 'tab_18_2.png': ('Adding institutions to conflict history barely moves the forecast.', 'Each row adds one input to the row above. A longer bar is a better forecast, scored on years the model had not seen.'),
 'tab_18_5.png': ('Five wars began with no battle deaths on record.\nA second record shows deaths before three of them.', 'Deaths recorded in the six months before each war began.'),
 'tab_19_1.png': ('With better information the model finds more of the wars in advance: 33 of 58, up from 26.', 'Each row adds information to the row above it. Dark bar: wars that began where the model saw the most risk.'),
 'tab_19_2.png': ('The models with every sensor do best when fighting has already begun,\nand worst when a war starts from silence.', 'Each row is one model, with two bars. A longer bar is a better forecast.'),
 'tab_19_3.png': ('Deaths in neighboring countries add the most to a forecast built on conflict history.', 'Length of a bar: how much the forecast improves when that kind of information is added.'),
 'tab_19_4.png': ('With a defense pact and a shared border, one state in three joined the war.', 'Height of a bar: the share of states with that tie to a warring state that joined.\nThin line: the range in which the true share probably lies.'),
 'tab_19_5.png': ('Equations forecast as well as a learned model, and the two together do slightly better.', 'Length of a bar: how well each way of building the model ranked the pairs of states that then used force.'),
 'tab_19_6.png': ('The less often a record is read, the less of what happened it catches.', 'Each point: the share of brief events that at least one reading caught.'),
 'tab_20_4.png': ('With low transparency, every team rule ends in war.', 'A heat map: each cell is the share of 1,000 plays of the laboratory game that ended in war. Darker is worse.'),
 'tab_21_2.png': ('A count of past falls beats the formula, and both beat the computed time.', 'Six tests of forecasting the chance that a reservoir falls to a lower level. One bar for each of four methods.'),
 'tab_12_1.png': ('Before 2001 a rise in U.S. debt faded. On the record since 2001, it grows.', 'A bar to the left of zero: the budget corrected enough. A bar to the right: it fell short.\nThin line: the range in which the true value probably lies.'),
 'tab_8_2.png': ('Five cold-weather events since 2011: in three of them customers were cut off.', 'Megawatts. Each report counts lost generation in its own way, so the bars compare rough size only.'),
 'tab_26_1.png': ('In most of twenty cases the correction moved more slowly than the trouble, or never came.', 'A dot chart. The time axis is logarithmic: it is stretched so that a second and ten years fit on one line.\nMaroon: how fast the trouble moved. Black outline: how fast the correction came.\nA dot is a stated time. A bar means the record gives only the unit, such as hours.'),
 'fig_10_1.png': ('The same loop runs in a cell and in a whole population.\nIts delays run from under a second to a year.', 'Outline: how late the reading is. Maroon: how late the action is.\nThe time axis is logarithmic: it is stretched so that a tenth of a second and a year fit on one line.'),
 'fig_23_1.png': ('A good signal for a rare event is still wrong most of the times it sounds.', 'A count picture, in round numbers. The event comes on 10 nights in 10,000.\nThe signal sounds on 9 of those 10, and on 200 quiet nights.'),
 'fig_25_1.png': ('Rules change within months after a failure. In the quiet years that follow, the effort fades.', None),
 'fig_concl_1.png': ('Each condition compares two times. It is met when the dark bar is the shorter.', None)}

def num(s):
    """First number in a cell: '+0.057 (...)' -> 0.057, '1.1%' -> 1.1, '37,332' -> 37332."""
    m = re.search(r'[\u2212\-+]?\d[\d,]*\.?\d*', s.replace('\u2212', '-'))
    return float(m.group(0).replace(',', '').replace('+', '')) if m else None

def interval(s):
    """'+0.057 (+0.024 to +0.091)' -> (0.024, 0.091); '−0.143 to −0.078' -> (-0.143, -0.078)."""
    v = [float(x.replace('\u2212', '-').replace('+', '')) for x in re.findall(r'[\u2212\-+]?\d+\.?\d*', s)]
    return (v[-2], v[-1])

def rows(k): return T[k]['rows'][1:]

def frame(n, h, left=.40, right=.985, top=.88, bottom=.17, panels=1, wspace=.12):
    f, ax = plt.subplots(1, panels, figsize=(6.5, h), sharey=True); ax = [ax] if panels == 1 else list(ax)
    for a in ax:
        a.set_ylim(-.6, n - .4); a.set_yticks([]); a.spines['left'].set_visible(False); a.xaxis.grid(True, color='#e6e6e6', lw=.6); a.set_axisbelow(True)
    f.subplots_adjust(left=left, right=right, top=top, bottom=bottom, wspace=wspace); return f, ax

def names(a, labels, x=None, fs=9.5):
    n = len(labels)
    for k, s in enumerate(labels): a.text(-.03 if x is None else x, n - 1 - k, s, ha='right', va='center', fontsize=fs, transform=a.get_yaxis_transform())

def save(f, name):
    if name in HEAD: header(f, *HEAD[name])
    f.savefig(os.path.join(OUT, name), dpi=300); plt.close(f)

def bars_from_chance(a, labels, vals, color=MA, fs=9.5, digits=2):
    """Horizontal bars for a ranking score, drawn from 0.5 (a coin toss) toward 1 (perfect), with the score at the end of each bar."""
    n = len(vals)
    for k, v in enumerate(vals):
        y = n - 1 - k; a.barh(y, v - .5, left=.5, height=.58, color=color[k] if isinstance(color, list) else color); a.text(v + .006, y, f'{v:.{digits}f}', va='center', fontsize=fs)
    a.set_xlim(.5, 1.0); a.set_xticks([.5, .6, .7, .8, .9, 1.0]); a.set_xticklabels(['0.5\ncoin toss', '0.6', '0.7', '0.8', '0.9', '1.0\nperfect'], fontsize=9)
    a.axvline(.5, color='k', lw=.8)

def tab_18_1():
    R = rows('18.1'); f, a = plt.subplots(figsize=(6.5, 2.7)); w = .38; c = [num(r[1]) for r in R]; p = [num(r[3]) for r in R]
    a.bar([i - w / 2 for i in range(5)], c, w, color=MA, label='in a country'); a.bar([i + w / 2 for i in range(5)], p, w, color='#a3a3a3', label='between a fighting pair')
    for i in range(5):
        a.text(i - w / 2, c[i] + 2, f'{c[i]:.0f}%', ha='center', fontsize=9.5, color=MA, fontweight='bold'); a.text(i + w / 2, p[i] + 2, f'{p[i]:.0f}%', ha='center', fontsize=9, color='#555555')
    a.set_xticks(range(5)); a.set_xticklabels(['none', '1 to 9', '10 to 49', '50 to 199', '200 or more'], fontsize=10); a.set_xlabel('Deaths this month'); a.set_ylabel('Chance of 25 or more\ndeaths next month', fontsize=9.5)
    a.set_ylim(0, 104); a.set_yticks([0, 25, 50, 75, 100]); a.set_yticklabels(['0', '25%', '50%', '75%', '100%']); a.legend(loc='upper left', fontsize=9.5); f.subplots_adjust(left=.14, right=.985, top=.97, bottom=.2); save(f, 'tab_18_1.png')

def tab_18_2():
    R = rows('18.2'); n = len(R); f, (a,) = frame(n, 2.2, left=.50, right=.97, top=.97, bottom=.24); a.xaxis.grid(False)
    bars_from_chance(a, None, [num(r[4]) for r in R]); names(a, [r[0] for r in R]); save(f, 'tab_18_2.png')

def tab_18_5():
    R = rows('18.5'); n = len(R); f, ax = frame(n + .5, 2.5, left=.26, right=.95, top=.84, bottom=.05, panels=2, wspace=.3)
    for a, c, title in zip(ax, (1, 3), ('Battle deaths on record (UCDP)', 'Deaths in a second record (ACLED)')):
        v = [num(r[c]) for r in R]; top = 919
        for k, x in enumerate(v):
            y = n - 1 - k - (.5 if k == n - 1 else 0); a.barh(y, x, height=.55, color='#8f8f8f' if k == n - 1 else MA); a.text(x + top * .03, y, f'{x:,.0f}', va='center', fontsize=10, fontweight='bold' if x == 0 else 'normal')
        a.set_xlim(0, top * 1.25); a.set_ylim(-1.1, n - .4); a.set_xticks([]); a.spines['bottom'].set_visible(False); a.xaxis.grid(False); a.set_title(title, fontsize=10, loc='left'); a.axvline(0, color='k', lw=.8)
    for k, r in enumerate(R): ax[0].text(-.05, n - 1 - k - (.5 if k == n - 1 else 0), r[0], ha='right', va='center', fontsize=9.5, transform=ax[0].get_yaxis_transform(), color='#555555' if k == n - 1 else 'k')
    ax[0].text(-.05, .28, 'for contrast:', ha='right', va='center', fontsize=8.8, style='italic', color='#555555', transform=ax[0].get_yaxis_transform()); save(f, 'tab_18_5.png')

def tab_19_1():
    R = rows('19.1'); n = len(R); f, (a,) = frame(n, 2.3, left=.50, right=.86, top=.97, bottom=.2); a.xaxis.grid(False)
    for k, r in enumerate(R):
        y = n - 1 - k; v = num(r[2]); a.barh(y, 58, height=.58, color='#e4e4e4'); a.barh(y, v, height=.58, color=MA); a.text(v - 1.2, y, f'{v:.0f}', va='center', ha='right', color='w', fontsize=10, fontweight='bold')
        a.text(1.03, y, f'score {num(r[1]):.2f}', transform=a.get_yaxis_transform(), va='center', fontsize=9, color='#555555')
    names(a, [r[0] for r in R], fs=9.2); a.set_xlim(0, 58); a.set_xticks([0, 29, 58]); a.set_xticklabels(['0', '29', 'all 58']); a.set_xlabel('Wars that began in the countries ranked in the riskiest tenth'); save(f, 'tab_19_1.png')

def tab_19_2():
    R = rows('19.2'); n = len(R); f, (a,) = frame(n, 4.1, left=.47, right=.965, top=.87, bottom=.14); a.xaxis.grid(False); a.axvline(.5, color='k', lw=.8)
    for k, r in enumerate(R):
        y = n - 1 - k; v3, vs = num(r[1]), num(r[4])
        a.barh(y + .19, v3 - .5, left=.5, height=.36, color='#6e6e6e', label='a war that follows fighting, seen three months ahead' if k == 0 else None); a.text(v3 + .006, y + .19, f'{v3:.2f}', va='center', fontsize=9)
        a.barh(y - .19, vs - .5, left=.5, height=.36, color=MA, label='a war that begins from silence' if k == 0 else None); a.text(vs + .006, y - .19, f'{vs:.2f}', va='center', fontsize=9, color=MA)
    names(a, [r[0] for r in R]); a.set_xlim(.5, 1.0); a.set_xticks([.5, .6, .7, .8, .9, 1.0]); a.set_xticklabels(['0.5\ncoin toss', '0.6', '0.7', '0.8', '0.9', '1.0\nperfect'], fontsize=9)
    f.legend(loc='upper left', ncol=1, fontsize=9.5, handletextpad=.5, bbox_to_anchor=(.455, 1.0), labelspacing=.3); save(f, 'tab_19_2.png')

def tab_19_3():
    R = rows('19.3'); n = len(R); f, (a,) = frame(n, 3.9, left=.38, right=.97, top=.93, bottom=.13); a.xaxis.grid(False); a.axvline(0, color='k', lw=.8, zorder=3)
    for k, r in enumerate(R):
        y = n - 1 - k; g = num(r[2]); lo, hi = interval(r[2]); clear = lo > 0
        a.barh(y, g, height=.6, color=MA if clear else ('#d9b3bb' if g > 0 else '#bdbdbd'), zorder=2); a.plot([lo, hi], [y, y], color='k', lw=.9, zorder=4)
        a.text(max(hi, g) + .003, y, ('+' if g > 0 else '\u2212') + f'{abs(g):.3f}', va='center', fontsize=9, color='k')
    names(a, [r[0] for r in R]); a.set_xlim(-.055, .112); a.set_xticks([-.05, 0, .05, .10]); a.set_xticklabels(['\u22120.05\nworse', '0\nno gain', '+0.05', '+0.10\nbetter'], fontsize=9)
    from matplotlib.patches import Patch; from matplotlib.lines import Line2D
    f.legend(handles=[Patch(color=MA, label='a clear gain'), Patch(color='#d9b3bb', label='a gain that could be chance'), Line2D([], [], color='k', lw=.9, label='the range in which the true gain probably lies')], loc='upper left', ncol=3, fontsize=9.2, handletextpad=.4, columnspacing=1.2, bbox_to_anchor=(.12, 1.0)); save(f, 'tab_19_3.png')

def tab_19_4():
    R = rows('19.4'); f, a = plt.subplots(figsize=(6.5, 2.6)); v = [num(r[3]) for r in R]; iv = [interval(r[3]) for r in R]
    a.bar(range(4), v, .55, color=[MA, '#a3a3a3', '#a3a3a3', '#a3a3a3'])
    for i in range(4):
        a.plot([i, i], iv[i], color='k', lw=.9); a.text(i + .33, v[i], f'{v[i]:.1f}%', va='center', fontsize=11, fontweight='bold', color=MA if i == 0 else 'k')
    a.set_xticks(range(4)); a.set_xticklabels(['A defense pact\nand a land border', 'A defense pact,\nno border', 'A land border,\nno pact', 'Neither'], fontsize=9.5)
    a.set_ylim(0, 50); a.set_yticks([0, 10, 20, 30, 40, 50]); a.set_yticklabels(['0', '10%', '20%', '30%', '40%', '50%']); a.set_ylabel('States that joined the war', fontsize=9.5); a.set_xlim(-.6, 3.7)
    f.subplots_adjust(left=.11, right=.985, top=.97, bottom=.2); save(f, 'tab_19_4.png')

def tab_19_5():
    R = rows('19.5'); n = len(R); f, (a,) = frame(n, 2.8, left=.50, right=.97, top=.97, bottom=.2); a.xaxis.grid(False)
    bars_from_chance(a, None, [num(r[1]) for r in R], color=['#6e6e6e', '#6e6e6e', MA, '#6e6e6e', '#6e6e6e', '#6e6e6e', '#b5b5b5'], digits=3); names(a, [r[0] for r in R], fs=9.2); save(f, 'tab_19_5.png')

def tab_19_6():
    R = rows('19.6'); lab = [r[0] for r in R]; f, a = plt.subplots(figsize=(6.5, 2.7))
    g = [(i, num(r[4])) for i, r in enumerate(R)]; h = [(i, num(r[2])) for i, r in enumerate(R) if num(r[2]) is not None]
    a.plot(*zip(*g), '-o', color='k', ms=6, lw=1.6); a.plot(*zip(*h), '-D', color=MA, ms=6, lw=1.6)
    for i, v in g: a.text(i, v + 5 if i < 3 else v - 11, f'{v:.0f}%', ha='center', fontsize=9.5)
    for i, v in h: a.text(i + .08, v + 5, f'{v:.0f}%', ha='left', fontsize=9.5, color=MA)
    a.text(.5, 84, 'dips in the frequency of the power grid', fontsize=9.5, va='center'); a.text(3.1, 52, 'peaks in the load\nof one house', fontsize=9.5, color=MA, va='center', linespacing=1.0)
    a.set_xticks(range(len(R))); a.set_xticklabels(['every\n10 seconds', 'every\nminute', 'every\n5 minutes', 'every\n15 minutes', 'every\n30 minutes', 'every\nhour'], fontsize=9.5); a.set_ylim(-14, 100); a.set_yticks([0, 25, 50, 75, 100]); a.set_yticklabels(['0', '25%', '50%', '75%', '100%'])
    a.set_ylabel('Events that a reading caught', fontsize=9.5); a.set_xlabel('How often the record is read'); a.set_xlim(-.4, 5.5); f.subplots_adjust(left=.11, right=.985, top=.97, bottom=.27); save(f, 'tab_19_6.png')

def tab_20_4():
    R = rows('20.4'); n = len(R); f, a = plt.subplots(figsize=(6.5, 2.6)); cols = ['High transparency\n(0.9)', 'Middle\n(0.5)', 'Low transparency\n(0.2)']
    def shade(v): return tuple((255 * (1 - v) + c * v) / 255 for c in (0x7A, 0x00, 0x19))
    for k, r in enumerate(R):
        for j in range(3):
            v = num(r[j + 1]); a.add_patch(plt.Rectangle((j, n - 1 - k), 1, 1, fc=shade(v * .92), ec='w', lw=2)); a.text(j + .5, n - .5 - k, f'{100 * v:.0f}%', ha='center', va='center', fontsize=11, fontweight='bold', color='w' if v > .5 else 'k')
        a.text(-.06, n - .5 - k, r[0].split(' (')[0], ha='right', va='center', fontsize=10); a.text(-.06, n - .82 - k, '', ha='right')
    for j, t in enumerate(cols): a.text(j + .5, n + .12, t, ha='center', va='bottom', fontsize=9.5, linespacing=1.0)
    a.set_xlim(-1.3, 3.02); a.set_ylim(0, n + .9); a.axis('off'); f.subplots_adjust(left=.02, right=.98, top=.98, bottom=.03); save(f, 'tab_20_4.png')

def tab_21_2():
    R = rows('21.2'); f, a = plt.subplots(figsize=(6.5, 2.9)); sty = [(3, '#d0d0d0', 'the computed time'), (5, '#8f8f8f', 'the average frequency'), (4, MA, 'the formula, equation (21.19)'), (6, 'k', 'a count of past falls')]; w = .2
    for j, (c, col, name) in enumerate(sty): a.bar([i + (j - 1.5) * w for i in range(len(R))], [num(r[c]) for r in R], w * .92, color=col, label=name)
    a.set_xticks(range(len(R))); a.set_xticklabels([r[0].replace(', ', '\n').replace('Fourteen regions', '14 regions') for r in R], fontsize=9.3); a.set_ylabel('Error of the forecast\n(shorter is better)', fontsize=9.5); a.set_ylim(0, .37)
    f.legend(loc='upper center', ncol=4, fontsize=9.2, handletextpad=.4, columnspacing=1.1); f.subplots_adjust(left=.12, right=.985, top=.88, bottom=.17); save(f, 'tab_21_2.png')

def tab_12_1():
    R = rows('12.1'); n = len(R); f, (a,) = frame(n + .5, 2.6, left=.42, right=.97, top=.97, bottom=.2); a.xaxis.grid(False); a.axvline(0, color='k', lw=.8, zorder=3)
    for k, r in enumerate(R):
        y = n - 1 - k; s = num(r[5]); lo, hi = interval(r[6]); col = MA if s > 0 else '#6e6e6e'
        a.barh(y, s, height=.58, color=col, zorder=2); a.plot([lo, hi], [y, y], color='k', lw=.9, zorder=4)
    names(a, [r[0] for r in R], fs=9.2); a.set_xlim(-.16, .14); a.set_xticks([-.15, -.10, -.05, 0, .05, .10])
    a.text(-.155, n - .35, '\u2190 a rise in debt fades', fontsize=9.5, va='bottom', color='#444444'); a.text(.135, n - .35, 'a rise in debt grows \u2192', fontsize=9.5, va='bottom', ha='right', color=MA)
    a.set_xlabel('Shortfall of the correction, with its 95 percent band'); save(f, 'tab_12_1.png')

def tab_8_2():
    R = rows('8.2'); n = len(R); f, (a,) = frame(n, 2.4, left=.40, top=.86, bottom=.2)
    for k, r in enumerate(R):
        y = n - 1 - k; g = num(r[1]) if r[1][0].isdigit() else None; s = num(r[2]) if r[2][0].isdigit() else None
        if g: a.barh(y + .17, g, height=.3, color='#8f8f8f', label='generation lost' if k == 0 else None); a.text(g + 1200, y + .17, f'{g:,.0f}', va='center', fontsize=8.8)
        else: a.text(1200, y + .17, 'not reported', va='center', fontsize=8.8, color=GR, style='italic')
        if s: a.barh(y - .17, s, height=.3, color=MA, label='firm load shed' if k == 0 else None); a.text(s + 1200, y - .17, f'{s:,.0f}', va='center', fontsize=8.8, color=MA)
        else: a.text(1200, y - .17, 'none', va='center', fontsize=8.8, color=MA, style='italic')
    names(a, [re.sub(r', (part of the|most of the|Texas and the South Centr).*', '', r[0]) for r in R], fs=9.2); a.set_xlim(0, 105000); a.set_xticks([0, 25000, 50000, 75000, 100000]); a.set_xticklabels(['0', '25,000', '50,000', '75,000', '100,000'])
    a.set_xlabel('Megawatts'); f.legend(loc='upper center', ncol=2, fontsize=9, handletextpad=.4, bbox_to_anchor=(.68, 1.0)); save(f, 'tab_8_2.png')


S_, MIN, HR, DAY, WK, MO, YR = 1, 60, 3600, 86400, 604800, 2629800, 31557600
UNIT = {'minutes': (MIN, HR), 'hours': (HR, DAY), 'days': (DAY, WK), 'weeks': (WK, MO), 'months': (MO, YR), 'years': (YR, 10 * YR)}
def timeaxis(a, lo, hi):
    a.set_xscale('log'); a.set_xlim(lo, hi); tk = [(1, '1 second'), (MIN, '1 minute'), (HR, '1 hour'), (DAY, '1 day'), (MO, '1 month'), (YR, '1 year'), (10 * YR, '10 years')]
    tk = [(v, s) for v, s in tk if lo <= v <= hi]; a.set_xticks([v for v, s in tk]); a.set_xticklabels([s for v, s in tk], fontsize=9); a.minorticks_off()
def mark(a, y, item, kind):
    """kind 't' the trouble (filled, maroon); 'c' the correction (open, black). item: ('dot', seconds) or ('bar', lo, hi)."""
    if item[0] == 'dot': a.plot(item[1], y, 'o', mfc=MA if kind == 't' else 'w', mec=MA if kind == 't' else 'k', ms=6.3, mew=1.1, zorder=4)
    else:
        a.plot([item[1], item[2]], [y, y], color=MA if kind == 't' else 'k', lw=5.6, solid_capstyle='butt', zorder=2)
        if kind == 'c': a.plot([item[1] * 1.035, item[2] / 1.035], [y, y], color='w', lw=3.4, solid_capstyle='butt', zorder=3)

def tab_26_1():
    U = lambda u: ('bar',) + UNIT[u]
    C = {  # the two clocks of Table 26.1, as the table words them: a dot is a stated time, a bar spans the unit the table gives
     'Northeast, 1965': ([('dot', 12 * MIN)], [], 'absent'), 'New York, 1977': ([('bar', 6 * HR, 12 * HR)], [('dot', 25 * HR)], ''),
     'Akron, 2003': ([('dot', 2 * HR), ('dot', 7 * MIN)], [], 'absent'), 'Galaxy IV, 1998': ([U('minutes')], [U('days')], ''),
     'Funding markets, 2008': ([U('days')], [U('weeks')], ''), 'Cushing, 2020': ([('dot', DAY)], [], 'after the fact'),
     'Texas, 2021': ([U('days'), ('dot', 9 * MIN)], [('dot', 4 * MIN + 23)], ''), 'Ukraine, 2015': ([('dot', 30 * MIN)], [U('hours')], ''),
     'Maersk, 2017': ([U('hours')], [('dot', 10 * DAY)], ''), 'South Australia, 2016': ([('dot', 7)], [], 'absent'),
     'India, 2012': ([U('minutes')], [], 'sent and disobeyed'), 'Puerto Rico, 2017': ([U('hours')], [('dot', 11 * MO)], ''),
     'Bellevue, 2012': ([U('hours')], [('dot', 13 * HR), ('dot', 4 * DAY)], ''), 'Eskom, 2010s': ([U('years')], [U('years')], ''),
     'Brazil, 2001': ([U('months')], [], 'quota from June 2001'), 'Kariba, 2024': ([('bar', 2.5 * MO, 3.5 * MO)], [], 'scheduled power cuts'),
     'Colonial Pipeline, 2021': ([U('hours')], [('dot', 5 * DAY)], ''), 'Iberia, 2025': ([('dot', 20)], [], 'absent'),
     'Heathrow, 2025': ([], [('dot', 11 * HR)], ''), 'Sri Lanka, 2022': ([U('months')], [('dot', YR)], '')}
    names_ = [r[0] for r in rows('26.1')]; assert set(names_) == set(C), set(names_) ^ set(C)
    first = lambda it: min([math.sqrt(i[1] * i[2]) if i[0] == 'bar' else i[1] for i in it]) if it else 9 * HR
    order = sorted(names_, key=lambda k: first(C[k][0])); n = len(order)
    f, (a,) = frame(n, 4.9, left=.235, right=.80, top=.925, bottom=.09); timeaxis(a, .8, 20 * YR)
    for k, name in enumerate(order):
        y = n - 1 - k; t, c, note = C[name]; a.axhline(y, color='#efefef', lw=.6, zorder=0)
        allx = [v for it in t + c for v in (it[1:] if it[0] == 'bar' else it[1:2])]
        if len(t) > 1: a.plot([min(v for it in t for v in it[1:]), max(v for it in t for v in it[1:])], [y + .17, y + .17], color=MA, lw=.8, zorder=1)
        if len(c) > 1: a.plot([c[0][1], c[1][1]], [y - .17, y - .17], color='k', lw=.8, zorder=1)
        for it in t: mark(a, y + .17, it, 't')
        for it in c: mark(a, y - .17, it, 'c')
        if not t: a.text(1.0, y + .12, 'a fire at night', fontsize=8.6, color=MA, style='italic', va='center')
        if note: a.text(1.02, y - .14, note, transform=a.get_yaxis_transform(), fontsize=8.6, style='italic', va='center')
    names(a, order, fs=9.2); a.text(1.02, n - .35, 'no time given\nfor the correction:', transform=a.get_yaxis_transform(), fontsize=8.4, color=GR, va='bottom', linespacing=.92)
    a.plot([], [], 'o', color=MA, ms=6.3, label='the clock of the trouble'); a.plot([], [], 'o', mfc='w', mec='k', ms=6.3, mew=1.1, label='the clock of the correction')
    f.legend(loc='upper center', ncol=2, fontsize=9, handletextpad=.2, bbox_to_anchor=(.5, 1.0)); save(f, 'tab_26_1.png')

def fig_10_1():
    f = plt.figure(figsize=(6.5, 3.9)); top = f.add_axes([.02, .74, .96, .25]); a = f.add_axes([.20, .12, .775, .52]); top.axis('off'); top.set_xlim(0, 100); top.set_ylim(0, 20)
    box = [(3, 'State x'), (28, 'Observation y,\nlate by τ$_d$'), (53, 'Who acts'), (78, 'Action u,\nlate by τ$_a$')]
    for x, s in box:
        top.add_patch(plt.Rectangle((x, 7), 19, 10, fc='w', ec='k', lw=.9)); top.text(x + 9.5, 12, s, ha='center', va='center', fontsize=9.5, linespacing=.95)
    for x in (22, 47, 72): top.annotate('', xy=(x + 6, 12), xytext=(x, 12), arrowprops=dict(arrowstyle='-|>', lw=1, color='k'))
    top.plot([87.5, 87.5, 12.5, 12.5], [7, 2.5, 2.5, 7], color='k', lw=1); top.annotate('', xy=(12.5, 7), xytext=(12.5, 5.5), arrowprops=dict(arrowstyle='-|>', lw=1, color='k'))
    top.text(50, 3.6, 'the same loop at every scale', ha='center', va='bottom', fontsize=9, color=GR, style='italic')
    S = [('Cell and organ', [], [('bar', MIN, HR)], 'creatinine: inside its normal range over half the loss'),
         ('Brain', [('dot', 1)], [('bar', .1, 1)], ''), ('Bedside device', [('bar', 5 * MIN, 15 * MIN)], [('bar', 10 * MIN, 15 * MIN)], ''),
         ('Hospital', [], [('bar', HR, DAY)], 'meters and rounds; the basement unseen'), ('Population', [('bar', DAY, MO)], [('bar', DAY, YR)], '')]
    n = len(S); a.set_ylim(-.6, n - .4); a.set_yticks([]); a.spines['left'].set_visible(False); a.xaxis.grid(True, color='#e6e6e6', lw=.6); a.set_axisbelow(True)
    a.set_xscale('log'); a.set_xlim(.05, 2 * YR); tk = [(.1, '0.1 second'), (1, '1 second'), (MIN, '1 minute'), (HR, '1 hour'), (DAY, '1 day'), (MO, '1 month'), (YR, '1 year')]
    a.set_xticks([v for v, s in tk]); a.set_xticklabels([s for v, s in tk], fontsize=9); a.minorticks_off()
    for k, (name, obs, act, note) in enumerate(S):
        y = n - 1 - k; a.axhline(y, color='#efefef', lw=.6, zorder=0); a.text(-.03, y, name, ha='right', va='center', fontsize=9.5, transform=a.get_yaxis_transform())
        for it in obs: mark(a, y + .18, it, 'c')
        for it in act: mark(a, y - .18, it, 't')
        if note: a.text(.07, y + .2, note, fontsize=8.6, style='italic', va='center')
    a.text(1.45, n - 2 + .18, 'one heartbeat', fontsize=8.6, va='center')
    a.plot([], [], 's', mfc='w', mec='k', ms=7, label='delay of the observation, τ$_d$'); a.plot([], [], 's', color=MA, ms=7, label='delay of the action, τ$_a$')
    a.legend(loc='upper center', ncol=2, fontsize=9, handletextpad=.3, bbox_to_anchor=(.45, 1.19)); save(f, 'fig_10_1.png')

def fig_23_1():
    f = plt.figure(figsize=(6.5, 2.9)); b = f.add_axes([.03, .05, .52, .78]); k2 = ['hit'] * 9 + ['false'] * 200
    for i, kd in enumerate(k2): b.add_patch(plt.Rectangle((i % 19 + .12, 10 - i // 19 + .12), .76, .76, fc=MA if kd == 'hit' else '#2b2b2b', ec='none'))
    b.set_xlim(0, 19); b.set_ylim(0, 11.2); b.set_aspect('equal'); b.axis('off'); b.set_title('Each square is one night on which the signal sounded: 209', fontsize=10, loc='left')
    f.text(.60, .70, '9', fontsize=30, color=MA, fontweight='bold', va='center'); f.text(.665, .70, 'were real.', fontsize=12, color=MA, va='center')
    f.text(.60, .47, '200', fontsize=30, color='#2b2b2b', fontweight='bold', va='center'); f.text(.765, .47, 'were false.', fontsize=12, va='center')
    f.text(.60, .21, 'The signal caught 9 of the 10 events,\nand 22 alarms in 23 were still false.', fontsize=10, va='center', linespacing=1.25); save(f, 'fig_23_1.png')

def fig_25_1():
    f = plt.figure(figsize=(6.5, 3.3)); a = f.add_axes([.04, .60, .93, .29]); b = f.add_axes([.04, .10, .93, .29])
    for ax_, lo, hi in ((a, 2010.5, 2026.2), (b, 1963, 2015)):
        ax_.set_xlim(lo, hi); ax_.set_ylim(0, 1); ax_.set_yticks([]); [ax_.spines[k].set_visible(False) for k in ('left', 'top', 'right')]
    a.set_xticks(range(2011, 2026, 2)); a.plot([2011.6, 2021.12], [.2, .2], color='#9a9a9a', lw=8, solid_capstyle='butt')
    a.text(2016.3, .37, 'recommendations of 2011: voluntary for ten years', ha='center', fontsize=9, color='#4a4a4a')
    a.plot([2021.12, 2021.44], [.2, .2], color=MA, lw=8, solid_capstyle='butt')
    a.annotate('the storm, February 2021;\nlaw four months later', xy=(2021.28, .30), xytext=(2021.28, .62), fontsize=9, color=MA, ha='center', va='bottom', linespacing=.95, arrowprops=dict(arrowstyle='-', lw=.6, color=MA))
    a.plot(2025.45, .2, 'D', color=MA, ms=6); a.text(2025.9, .37, 'Senate Bill 6,\nJune 2025', ha='right', fontsize=8.8, color=MA, linespacing=.95)
    a.set_title('A. Texas: the same content, voluntary and then law', fontsize=10, loc='left')
    b.set_xticks([1965, 1972, 1980, 1993, 2000, 2013])
    for x, c in ((1965, MA), (1968, 'k'), (1972, 'k')): b.plot(x, .2, 'D', color=c, ms=6)
    b.text(1964.2, .40, 'the blackout of 1965; reliability councils\nwithin three years; EPRI in 1972', fontsize=8.8, linespacing=.95)
    w = 1.6; top = .80
    for x, v in ((1993, 741), (2000, 193)):
        b.add_patch(plt.Rectangle((x - w / 2, 0), w, top * v / 741, fc='#8f8f8f', ec='none')); b.text(x + w / 2 + .5, top * v / 741 - .02, f'${v} million', fontsize=9, va='top')
    b.text(1992.2, .88, 'research spending by the industry, 2000 dollars', fontsize=8.8, color='#4a4a4a'); b.plot(2013, .2, 'D', color='k', ms=6); b.text(2013.6, .40, 'research at 0.1 percent\nof revenue, 2013', ha='right', fontsize=8.8, linespacing=.95)
    b.set_title('B. After 1965: the response, and then the quiet years', fontsize=10, loc='left'); save(f, 'fig_25_1.png')

def fig_concl_1():
    f = plt.figure(figsize=(6.5, 2.75)); a = f.add_axes([.02, .02, .96, .96]); a.set_xlim(0, 100); a.set_ylim(0, 30); a.axis('off')
    R3 = [('Correction before propagation', 'time to detect and correct', 'time for the disturbance to cross the threshold', 22, 37),
          ('Reserve outlasts repair', 'time to restore the lost function', 'time the reserve can carry the deficit', 25, 37),
          ('Sight and authority at the seam', 'time until someone with authority to act sees the state at the interface', 'time for the trouble to cross the threshold', 18, 37)]
    for k, (name, short, long, s, l) in enumerate(R3):
        y = 27.6 - 10.2 * k; a.text(0, y, name, fontsize=10.3, fontweight='bold', va='center')
        a.add_patch(plt.Rectangle((1, y - 3.9), s, 2.1, fc=MA, ec='none')); a.text(1 + s + 1.2, y - 2.85, short, fontsize=9, va='center', color=MA)
        a.add_patch(plt.Rectangle((1, y - 6.5), l, 2.1, fc='#a8a8a8', ec='none')); a.text(1 + l + 1.2, y - 5.45, long, fontsize=9, va='center', color='#3d3d3d')
        a.plot([1, 1], [y - 6.9, y - 1.4], color='k', lw=.8)
    save(f, 'fig_concl_1.png')

if __name__ == '__main__':
    for g in (tab_18_1, tab_18_2, tab_18_5, tab_19_1, tab_19_2, tab_19_3, tab_19_4, tab_19_5, tab_19_6, tab_20_4, tab_21_2, tab_12_1, tab_8_2, tab_26_1, fig_10_1, fig_23_1, fig_25_1, fig_concl_1): g(); print(g.__name__, 'drawn')
