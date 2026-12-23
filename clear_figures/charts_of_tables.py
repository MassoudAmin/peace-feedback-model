"""Charts for The Coupled World (manuscript of December 23, 2026, version 55): one chart above each table of numbers, and four new figures.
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
 'tab_18_1.png': ('Violence continues: the more deaths this month, the surer the next.', 'Share of months that were followed by a month with 25 deaths or more.'),
 'tab_18_2.png': ('Adding institutions to conflict history barely moves the forecast.', 'Each row adds one input. Diamond: the score on years the model had not seen. Farther right is better.'),
 'tab_18_5.png': ('Five wars began with no battle deaths on record in the six months before.', 'Counts for the six months before each war. Sudan in 2023, in maroon, is shown for contrast.'),
 'tab_19_1.png': ('Each added piece of information improves the ranking a little.', 'Left: the score on years the model had not seen. Right: wars found in the riskiest tenth of countries, of 58.'),
 'tab_19_2.png': ('Models with every sensor see a war coming best,\nand do worst when it starts from silence.', 'Each row is one model. Bar: its scores from 12 months ahead to 3 months ahead. Diamond: wars that\nbegin with no deaths on record in the year before. Farther right is better.'),
 'tab_19_3.png': ('Deaths next door add the most to what conflict history already tells.', 'Dot: how much the forecast improves when the group is added. Line: the range chance alone could give.\nA line that crosses zero is no clear gain.'),
 'tab_19_4.png': ('With a defense pact and a shared border, one state in three joined the war.', 'Share of states with each tie that joined. Line: the range chance alone could give.'),
 'tab_19_5.png': ('Equations forecast as well as a learned model, and the two together do slightly better.', 'Left panel: ranking score, right is better. Right panel: error of the stated chance, left is better.'),
 'tab_19_6.png': ('Read less often, a record misses most of what happened.', 'Left: days on which a limit was crossed and no reading showed it. Right: crossings that a reading caught.'),
 'tab_20_4.png': ('With low transparency, every team rule ends in war.', 'Share of 1,000 plays of the laboratory game that end in war, for five team rules.'),
 'tab_21_2.png': ('A count of past falls beats the formula, and both beat the computed time.', 'Error of each method on six tests of the chance that a reservoir reaches a lower level. Farther left is better.'),
 'tab_12_1.png': ('Before 2001 a rise in U.S. debt faded. Since then the estimate is on the growing side.', 'Dot: the shortfall of the correction. Line: its 95 percent band. Left of zero a rise fades; right of zero it grows.'),
 'tab_8_2.png': ('Five cold-weather events since 2011: in three of them customers were cut off.', 'Megawatts. The reports count lost generation in different ways, so compare sizes only.'),
 'tab_26_1.png': ('Twenty cases: the correction usually ran on a slower clock than the trouble, or never came.', 'Maroon: how fast the trouble moved. Black outline: how fast the correction came.\nA dot is a stated time. A bar means the record gives only the unit, such as hours.'),
 'fig_10_1.png': ('The same loop runs in a cell and in a nation. The clocks differ by a factor of millions.', 'Outline: how late the reading is. Maroon: how late the action is.'),
 'fig_23_1.png': ('A good signal for a rare event is still wrong most of the times it sounds.', 'Round numbers: an event on 10 of 10,000 nights; the signal sounds on 9 of those and on 200 quiet nights.'),
 'fig_25_1.png': ('Rules move fast after a failure and drift in the quiet years.', None),
 'fig_concl_1.png': ('Three conditions, one test: the dark bar must end before the gray bar.', None)}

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

def tab_18_1():
    R = rows('18.1'); n = len(R); f, (a,) = frame(n, 1.9, left=.30, top=.97, bottom=.24)
    for k, r in enumerate(R):
        y = n - 1 - k; c, p = num(r[1]), num(r[3]); a.plot([min(c, p), max(c, p)], [y, y], color=LG, lw=1.2, zorder=1)
        a.plot(c, y, 'o', mfc=MA, mec=MA, ms=6.5, zorder=3, label='a country' if k == 0 else None); a.plot(p, y, 'o', mfc='w', mec='k', ms=6.5, zorder=2, label='a fighting pair' if k == 0 else None)
    names(a, [r[0] + (' deaths this month' if k == 0 else '') for k, r in enumerate(R)]); a.set_xlim(0, 100)
    a.text(num(R[2][1]) + 2.5, n - 3, 'in a country', color=MA, fontsize=9, va='center'); a.text(num(R[2][3]) - 2.5, n - 3, 'between a fighting pair', fontsize=9, va='center', ha='right')
    a.set_xlabel('Percent of months followed by a month with 25 deaths or more'); save(f, 'tab_18_1.png')

def tab_18_2():
    R = rows('18.2'); n = len(R); f, (a,) = frame(n, 2.1, left=.50, top=.84, bottom=.22)
    for k, r in enumerate(R):
        y = n - 1 - k; tr, te = num(r[3]), num(r[4]); a.plot([tr, te], [y, y], color=LG, lw=1.2, zorder=1)
        a.plot(tr, y, 'o', mfc='w', mec='k', ms=6.5, zorder=3, label='years used for fitting, 1991–2020' if k == 0 else None)
        a.plot(te, y, 'D', mfc=MA, mec=MA, ms=6.5, zorder=3, label='test years, 2021–2024' if k == 0 else None)
    names(a, [r[0] for r in R]); a.set_xlim(.70, .87); a.set_xticks([.70, .75, .80, .85]); a.set_xlabel(SCORE)
    f.legend(loc='upper center', ncol=2, fontsize=9, handletextpad=.2, bbox_to_anchor=(.6, 1.0)); save(f, 'tab_18_2.png')

def tab_18_5():
    R = rows('18.5'); n = len(R); cols = [(1, 'UCDP deaths'), (2, 'ACLED events'), (3, 'ACLED fatalities'), (4, 'Demonstrations')]
    f, ax = frame(n, 2.5, left=.24, right=.97, top=.86, bottom=.06, panels=4, wspace=.3)
    for a, (c, title) in zip(ax, cols):
        v = [num(r[c]) for r in R]; top = max(v)
        for k, x in enumerate(v):
            y = n - 1 - k; a.barh(y, x, height=.52, color=MA if k == n - 1 else '#8f8f8f'); a.text(x + top * .05, y, f'{x:,.0f}', va='center', fontsize=9)
        a.set_xlim(0, top * 1.42); a.set_xticks([]); a.spines['bottom'].set_visible(False); a.xaxis.grid(False); a.set_title(title, fontsize=9.5, loc='left'); a.axvline(0, color='k', lw=.8)
    names(ax[0], [r[0] for r in R], x=-.06); save(f, 'tab_18_5.png')

def tab_19_1():
    R = rows('19.1'); n = len(R); f, ax = frame(n, 2.1, left=.50, top=.86, bottom=.22, panels=2, wspace=.16)
    a, b = ax
    for k, r in enumerate(R):
        y = n - 1 - k; a.plot([.80, num(r[1])], [y, y], color=LG, lw=1.2); a.plot(num(r[1]), y, 'o', color=MA, ms=6.5)
        b.barh(y, num(r[2]), height=.5, color='#8f8f8f'); b.text(num(r[2]) + 1.2, y, f'{num(r[2]):.0f}', va='center', fontsize=9)
    names(a, [r[0] for r in R], fs=9.2); a.set_xlim(.80, .89); a.set_xticks([.80, .82, .84, .86, .88]); a.set_xlabel('Ranking score (1 is perfect)')
    b.set_xlim(0, 58); b.set_xticks([0, 29, 58]); b.set_xlabel('Onsets in the top tenth, of 58'); save(f, 'tab_19_1.png')

def tab_19_2():
    R = rows('19.2'); n = len(R); f, (a,) = frame(n, 3.1, left=.47, top=.97, bottom=.16)
    for k, r in enumerate(R):
        y = n - 1 - k; v = [num(x) for x in r[1:]]; a.plot([v[3], v[2]], [y, y], color=LG, lw=.9, zorder=1)
        a.plot([v[2], v[0]], [y, y], color='#5a5a5a', lw=6, solid_capstyle='butt', zorder=2); a.plot(v[3], y, 'D', mfc=MA, mec=MA, ms=7, zorder=4)
    names(a, [r[0] for r in R]); a.set_xlim(.80, .945); v = [num(x) for x in R[7][1:]]
    a.text((v[0] + v[2]) / 2, .36, '12 to 3 months ahead', fontsize=8.8, ha='center', va='bottom'); a.text(v[3] + .006, .36, 'from silence', fontsize=8.8, color=MA, va='bottom', ha='center')
    a.text(num(R[2][4]) - .004, 5, 'the most even', fontsize=9, color=MA, va='center', ha='right'); a.set_xlabel(SCORE); save(f, 'tab_19_2.png')

def tab_19_3():
    R = rows('19.3'); n = len(R); f, (a,) = frame(n, 4.0, left=.37, right=.86, top=.92, bottom=.13)
    a.axvline(0, color='k', lw=.8, zorder=1)
    for k, r in enumerate(R):
        y = n - 1 - k; g = num(r[2]); lo, hi = interval(r[2]); s = num(r[4])
        a.plot([lo, hi], [y, y], color=MA, lw=1.5, zorder=2); a.plot(g, y, 'o', color=MA, ms=6.5, zorder=3, label='gain, with its 95 percent interval' if k == 0 else None)
        a.plot(s, y, 'D', mfc='w', mec='k', ms=5.5, zorder=3, label='gain in silent months' if k == 0 else None)
        a.text(1.02, y, f'{100*num(r[1]):.0f}%', transform=a.get_yaxis_transform(), va='center', fontsize=9, color=GR)
    a.text(1.02, n - .45, 'months\ncovered', transform=a.get_yaxis_transform(), va='bottom', fontsize=8.5, color=GR, linespacing=.9)
    names(a, [r[0] for r in R]); a.set_xlim(-.055, .10); a.set_xlabel('Rise in the ranking score when the group is added (conflict history alone: 0.83)')
    f.legend(loc='upper center', ncol=2, fontsize=9, handletextpad=.2, bbox_to_anchor=(.55, 1.0)); save(f, 'tab_19_3.png')

def tab_19_4():
    R = rows('19.4'); n = len(R); f, (a,) = frame(n, 1.9, left=.36, top=.82, bottom=.25)
    for k, r in enumerate(R):
        y = n - 1 - k; w = num(r[3]); lo, hi = interval(r[3]); d = num(r[4])
        a.plot([lo, hi], [y, y], color=MA, lw=1.5, zorder=2); a.plot(w, y, 'o', color=MA, ms=6.5, zorder=3, label='joined a war, with its 95 percent interval' if k == 0 else None)
        a.plot(d, y, 'D', mfc='w', mec='k', ms=5.5, zorder=3, label='joined a dispute with force' if k == 0 else None)
    names(a, [r[0] for r in R]); a.set_xlim(0, 50); a.set_xlabel('States with that tie that joined, percent')
    f.legend(loc='upper center', ncol=2, fontsize=9, handletextpad=.2, bbox_to_anchor=(.6, 1.02)); save(f, 'tab_19_4.png')

def tab_19_5():
    R = rows('19.5'); n = len(R); f, ax = frame(n, 2.9, left=.44, top=.88, bottom=.2, panels=2, wspace=.16); a, b = ax
    for k, r in enumerate(R):
        y = n - 1 - k
        for axx, i, j in ((a, 1, 2), (b, 3, 4)):
            u, v = num(r[i]), num(r[j]); axx.plot([u, v], [y, y], color=LG, lw=1.2, zorder=1)
            axx.plot(u, y, 'o', color=MA, ms=6.5, zorder=3, label='all pairs' if k == 0 and axx is a else None); axx.plot(v, y, 'o', mfc='w', mec='k', ms=6.5, zorder=3, label='distant pairs' if k == 0 and axx is a else None)
    names(a, [r[0] for r in R], fs=9.2); a.set_xlim(.86, .96); a.set_xticks([.86, .88, .90, .92, .94, .96]); a.set_xlabel('Ranking score\n(1 is perfect)'); b.set_xlim(4, 8.6); b.set_xlabel('Error of the stated chance\n(log score times 1,000)')
    f.legend(loc='upper center', ncol=2, fontsize=9, handletextpad=.2, bbox_to_anchor=(.72, 1.0)); save(f, 'tab_19_5.png')

def tab_19_6():
    R = rows('19.6'); lab = [r[0] for r in R]; x = list(range(len(R))); f, ax = plt.subplots(1, 2, figsize=(6.5, 2.5), sharey=True); a, b = ax
    def series(c): return [(i, num(r[c])) for i, r in enumerate(R) if num(r[c]) is not None]
    for axx, hc, gc, title in ((a, 1, 3, 'Days with a crossing that no reading shows'), (b, 2, 4, 'Crossings caught by a reading')):
        h = series(hc); g = series(gc)
        axx.plot(*zip(*g), '-o', color='k', ms=5, lw=1.3, label='grid frequency below 49.90 Hz'); axx.plot(*zip(*h), '-D', color=MA, ms=5, lw=1.3, label='house load above 4 kW')
        axx.set_xticks(x); axx.set_xticklabels([s.replace(' seconds', ' s').replace(' minutes', ' min').replace(' minute', ' min').replace(' hour', ' h') for s in lab], fontsize=9); axx.set_ylim(0, 100)
        axx.set_title(title, fontsize=9.8, loc='left'); axx.yaxis.grid(True, color='#e6e6e6', lw=.6); axx.set_axisbelow(True); axx.set_xlabel('Time between readings')
    a.set_ylabel('Percent'); b.legend(fontsize=9, loc='upper right'); f.subplots_adjust(left=.085, right=.985, top=.88, bottom=.2, wspace=.1); save(f, 'tab_19_6.png')

def tab_20_4():
    R = rows('20.4'); n = len(R); f, (a,) = frame(n, 2.1, left=.42, top=.84, bottom=.22)
    for k, r in enumerate(R):
        y = n - 1 - k; v = [num(c) for c in r[1:]]; a.plot([min(v), max(v)], [y, y], color=LG, lw=1.2, zorder=1)
        a.plot(v[0], y, 'o', mfc='w', mec='k', ms=6.5, zorder=3, label='transparency 0.9' if k == 0 else None)
        a.plot(v[1], y, 'o', mfc='#9a9a9a', mec='k', ms=6.5, zorder=3, label='0.5' if k == 0 else None); a.plot(v[2], y, 'D', mfc=MA, mec=MA, ms=6.5, zorder=4, label='0.2' if k == 0 else None)
    names(a, [r[0] for r in R], fs=9.2); a.set_xlim(-.03, 1.03); a.set_xlabel('Share of 1,000 plays that end in war')
    f.legend(loc='upper center', ncol=3, fontsize=9, handletextpad=.2, bbox_to_anchor=(.62, 1.0)); save(f, 'tab_20_4.png')

def tab_21_2():
    R = rows('21.2'); n = len(R); f, (a,) = frame(n, 2.6, left=.27, top=.80, bottom=.2)
    sty = [(3, 'o', 'w', 'k', 'the computed time'), (5, 's', '#9a9a9a', 'k', 'the average frequency'), (4, 'D', MA, MA, 'equation (21.19)'), (6, 'o', 'k', 'k', 'a count of past falls')]
    for k, r in enumerate(R):
        y = n - 1 - k; v = [num(r[c]) for c in (3, 4, 5, 6)]; a.plot([min(v), max(v)], [y, y], color=LG, lw=1.2, zorder=1)
        for c, m, fc, ec, name in sty: a.plot(num(r[c]), y, m, mfc=fc, mec=ec, ms=6.3, zorder=3, label=name if k == 0 else None)
    names(a, [r[0] for r in R]); a.set_xlim(.05, .37); a.set_xlabel('Error of the stated chance (Brier score; 0 is perfect)')
    f.legend(loc='upper center', ncol=2, fontsize=9, handletextpad=.2, bbox_to_anchor=(.62, 1.02)); save(f, 'tab_21_2.png')

def tab_12_1():
    R = rows('12.1'); n = len(R); f, (a,) = frame(n + .4, 2.4, left=.42, top=.97, bottom=.2)
    a.axvline(0, color='k', lw=.8, zorder=1)
    for k, r in enumerate(R):
        y = n - 1 - k; s = num(r[5]); lo, hi = interval(r[6]); col = MA if s > 0 else 'k'
        a.plot([lo, hi], [y, y], color=col, lw=1.5, zorder=2); a.plot(s, y, 'o', color=col, ms=6.5, zorder=3)
    names(a, [r[0] for r in R], fs=9.2); a.set_xlim(-.16, .14)
    a.text(-.155, n - .45, 'a rise in debt fades', fontsize=9, va='bottom'); a.text(.135, n - .45, 'a rise in debt grows', fontsize=9, va='bottom', ha='right', color=MA)
    a.set_xlabel('Shortfall of the correction, equation (12.5)'); save(f, 'tab_12_1.png')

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
    f = plt.figure(figsize=(6.5, 3.5)); a = f.add_axes([.03, .05, .50, .80]); b = f.add_axes([.60, .30, .37, .42])
    xs = [i % 100 for i in range(10000)]; ys = [99 - i // 100 for i in range(10000)]
    kind = ['hit'] * 9 + ['miss'] + ['false'] * 200 + ['quiet'] * 9790
    for kd, col, sz in (('quiet', '#c9c9c9', .55), ('false', 'k', 2.2), ('hit', MA, 5.0), ('miss', MA, 5.0)):
        x = [xs[i] for i in range(10000) if kind[i] == kd]; y = [ys[i] for i in range(10000) if kind[i] == kd]
        a.scatter(x, y, s=sz, marker='s', facecolors=('w' if kd == 'miss' else col), edgecolors=col, linewidths=(.7 if kd == 'miss' else 0), zorder=3 if kd != 'quiet' else 1)
    a.set_xlim(-1.5, 100.5); a.set_ylim(-1.5, 101); a.set_aspect('equal'); a.axis('off')
    a.set_title('10,000 nights, one square each', fontsize=10, loc='left', pad=22)
    a.text(0, 101.6, '10 with the event: the signal sounds on 9', fontsize=9, color=MA, va='bottom'); 
    a.annotate('200 quiet nights on which it sounds', xy=(60, 97.5), xytext=(34, 88), fontsize=9, va='center', arrowprops=dict(arrowstyle='-', lw=.6, color='k'), bbox=dict(fc='w', ec='none', pad=1.5))
    a.text(50, 45, '9,790 quiet nights, no signal', fontsize=9.5, ha='center', va='center', color=GR, bbox=dict(fc='w', ec='none', pad=2.5))
    k2 = ['hit'] * 9 + ['false'] * 200
    for i, kd in enumerate(k2): b.scatter(i % 19, 10 - i // 19, s=26, marker='s', color=MA if kd == 'hit' else 'k', linewidths=0)
    b.set_xlim(-.8, 18.8); b.set_ylim(-.8, 10.8); b.set_aspect('equal'); b.axis('off'); b.set_title('The 209 nights on which\nthe signal sounds', fontsize=10, loc='left', linespacing=.95)
    f.text(.60, .20, '9 are real: about 1 alarm in 23.', fontsize=9.8, color=MA); f.text(.60, .135, '200 are false.', fontsize=9.8); save(f, 'fig_23_1.png')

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
