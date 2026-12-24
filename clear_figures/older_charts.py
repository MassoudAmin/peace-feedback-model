"""The older charts of The Coupled World (manuscript of December 23, 2026, version 57), brought to the rule of clear.py.

    python older_charts.py

Two figures are drawn again from their numbers: Figure 18.2 (fig/fig_18_2.png) and Figure 25.2 (fig/fig_25_2.png).
Twenty-three more keep their picture and gain the two lines above it: the finding in bold, and one gray line on how to read the chart.
HEADS holds those lines. band() sets them above a picture. The pictures themselves are in the book, not in this folder; put a copy named
fig_<chapter>_<number>.png in a folder book_pictures/ and band() writes the headed picture to fig/."""
import io, os, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image
from clear import header, MA
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(HERE, 'fig'), exist_ok=True)
plt.rcParams.update({'font.family': 'Liberation Serif', 'mathtext.fontset': 'stix', 'font.size': 10, 'axes.linewidth': .8, 'axes.spines.top': False, 'axes.spines.right': False, 'savefig.dpi': 300,
                     'text.hinting': 'no_hinting', 'legend.frameon': False})  # no hinting: the lettering, and so each line break, comes out the same on every machine

def fit(s, size, bold, w_in):
    """Break a line so that it fits the width of the picture, with lines of about equal length."""
    f = plt.figure(figsize=(w_in, 1), dpi=100); r = f.canvas.get_renderer()
    def wide(x):
        t = f.text(0, 0, x, fontsize=size, fontweight='bold' if bold else 'normal'); w = t.get_window_extent(r).width / 100; t.remove(); return w
    def wrap(words, lim):
        out = []; line = ''
        for w in words:
            if line and wide(line + ' ' + w) > lim: out.append(line); line = w
            else: line = (line + ' ' + w).strip()
        return out + [line]
    res = []
    for part in s.split('\n'):
        words = part.split(' '); full = w_in * .972; best = wrap(words, full); lim = full
        while len(best) > 1 and lim > full * .5:
            lim -= full * .02; t = wrap(words, lim)
            if len(t) > len(best): break
            best = t
        res += best
    plt.close(f); return '\n'.join(res)

def band(src, out, title, how, w_in):
    im = Image.open(src).convert('RGB'); W, H = im.size; dpi = W / w_in; title = fit(title, 11, True, w_in); how = fit(how, 9.2, False, w_in)
    nt = title.count('\n') + 1; nh = how.count('\n') + 1; add = .12 + .2 * nt + .19 * nh + .1
    f = plt.figure(figsize=(w_in, add), dpi=dpi); y = 1 - .09 / add
    f.text(.012, y, title, fontsize=11, fontweight='bold', va='top', ha='left', linespacing=1.02); f.text(.012, y - (.2 * nt + .03) / add, how, fontsize=9.2, color='#404040', va='top', ha='left', linespacing=1.3)
    b = io.BytesIO(); f.savefig(b, dpi=dpi, facecolor='white'); plt.close(f); top = Image.open(b).convert('RGB').resize((W, int(round(add * dpi))))
    c = Image.new('RGB', (W, top.size[1] + H), 'white'); c.paste(top, (0, 0)); c.paste(im, (0, top.size[1])); c.save(out); return title, how

# label: (width in the book in inches, the finding, how to read it)
HEADS = {
 '2.3': (5.2, 'Sampled too slowly, a fast swing looks like a slow one.', 'Gray: the true signal, 2.0 hertz. Dots: readings taken 2.5 times a second. Dashed: the 0.5 hertz swing that the readings show.'),
 '2.4': (5.2, 'With a short delay the loop settles. With a long one the swing grows.', 'Frequency after a step in load. Solid: a delay of 11 intervals. Dashed: 17 intervals. The limit is 15.'),
 '2.5': (6.15, 'With a short step, all three rules follow the response. With a long step, only the exact rule does.', 'Solid line: the true response. Marks: what each rule computes, step by step. A: a short step. B: a step five times as long.'),
 '2.6': (6.15, 'The rule used to compute can show a failure that the model does not predict.', 'Rotor angle after a fault. Solid: the reference. Circles: Runge-Kutta. Dashed: forward Euler, which leaves the plot. Dotted: backward Euler.'),
 '8.2': (6.15, 'Close to a loop gain of 1, a first loss is multiplied many times and takes far longer to settle.', 'A: the final loss for each unit of first loss, 1.67 at a gain of 0.4 and 10 at 0.9. B: the loss over time at three gains.'),
 '8.3': (6.5, 'Seen late, the same two people settle more slowly, or swing between love and hate without end.', 'Small multiples: one chart drawn four times. Solid: Romeo. Dashed: Juliet. Left panels: each sees the other soon. Right panels: each sees the other late.'),
 '8.4': (6.5, 'With a third person the pair keeps swinging, and two runs that start 0.001 apart end on different paths.', 'A: Romeo\u2019s feeling over time. Gray: the pair alone. Solid and dashed: with Julio, from two starts 0.001 apart. B: the smaller the error in the first reading, the longer the two runs stay together.'),
 '9.2': (5.6, 'Half of the kidney\u2019s capacity can be gone while the blood test stays in the normal range.', 'Curve: serum creatinine against the filtration rate. Shaded: the normal range of the test. A schematic.'),
 '9.3': (5.8, 'A rule that waits for the reading to cross the limit acts too late. A rule that forecasts acts in time.', 'Black: blood glucose. Maroon: the sensor reading, ten minutes behind. Arrows: the fifteen minutes a response takes.'),
 '11.2': (6.15, 'Lake Mead has fallen through two of its three shortage levels.', 'End-of-month elevation. Dashed: the three shortage levels. Maroon lines: the limit for power and the lowest outlet.'),
 '12.2': (6.15, 'In April 2020 the oil storage at Cushing was filling by 4.8 million barrels a week, with room for 16.3 million.', 'Line: crude oil in storage. Dashed: working capacity. Dotted: the day the May contract expired.'),
 '12.3': (5.41, 'The budget\u2019s response to debt moved from +0.28 to \u22120.06 as the window took in 2009 to 2012.', 'Each point: one 25-year window, placed at its last year. Above zero: budgets tightened as debt rose. Band: the response now required.'),
 '16.2': (6.15, 'Disconnections more than doubled from 2023 to 2025, and the past-due balance stayed above its earlier high.', 'A: homes disconnected for nonpayment in each year. B: the highest month of past-due balances in each year. Dashed: the earlier level.'),
 '16.4': (6.15, 'A correction made from old information can make a gap swing wider, and some decisions set output back first.', 'A: the gap over time; the black line settles and the maroon line grows. B: output after a decision, a schematic without scale.'),
 '17.4': (5.73, 'Each loop of the model stays quiet on one side of its condition and runs away on the other.', 'Small multiples. Panels a to d: solid, the quiet side; dashed, the other side; shading, the range of most plays. Panels e and f: the share of plays that fail.'),
 '19.3': (6.5, 'Before 1914 the arms budgets stayed on Richardson\u2019s line, and the computed chance of war rose for three pairs three to six years ahead.', 'A: the yearly increase in four arms budgets against their total. B: the chance of war within five years for four pairs. Britain and Russia were allies.'),
 '19.4': (6.5, 'A reading every quarter of an hour missed the peak of the day: 2.988 kilowatts kept, 5.560 recorded.', 'Gray line: the power recorded every minute. Dots: the 96 readings that a quarter-hour record would keep.'),
 '19.5': (6.5, 'Two years end at the same 2 percent. One took its risk before July, the other after.', 'Each line: the chance that a conflict has begun by that date. A yearly record keeps only the last point.'),
 '21.5': (6.15, 'With half the inertia, the same reserve comes too late to hold the frequency above 59.4 hertz.', 'Solid: an inertia constant of 4 seconds. Dashed: 2 seconds. Maroon: no response. Black: governors and fast reserve. A hypothetical event.'),
 '21.7': (6.5, 'At the computed time, the chance that the margin is already gone is above one half.', 'A: that chance against time, for three mixes of steady loss and chance. B: the chance of being too late against the time allowed for the response.'),
 '22.4': (6.5, 'The pipe equation puts the station below its 100-pound minimum at 10:00. The record at 10:00 was 97.7.', 'Upper panel: pressure at three points, with the computed station pressure dotted. Lower panel: the flow.'),
 '22.5': (6.5, 'The plant reaches its limit after 1 hour 37 minutes. Treating the pipe as one tank gives 5 hours 20 minutes.', 'A: pressure along the pipe before the loss and at the limit; shaded, gas still in the pipe and out of reach. B: pressure at the plant.'),
 '23.2': (5.4, 'A shared trench makes the double outage 100 times as likely. A model that leaves it out stays on the lower line.', 'Each mark: the share of time both feeders are down, as estimated from that many runs. Open mark: no failure seen. On both scales each step is ten times the one before.'),
}

def fig_25_2():
    """Equation (25.4): each period the result moves toward the target by the share K of the gap it is told about."""
    def run(K, n, late=False):
        y = [0.]
        for k in range(n): y.append(y[-1] + K * (10 - (y[-2] if late and k > 0 else (0. if late else y[-1]))))
        return y
    cases = [('K = 0.5', run(.5, 8), 'half the gap\neach period', 'k'), ('K = 1', run(1, 8), 'closed in\none period', 'k'), ('K = 1.5', run(1.5, 8), 'overshoots,\nthen settles', 'k'), ('K = 2', run(2, 8), 'swings between\n0 and 20', MA), ('K = 1', run(1, 12, True), 'cycles and\nnever settles', MA)]
    assert [round(v, 3) for v in cases[0][1][:4]] == [0, 5, 7.5, 8.75] and cases[3][1][:4] == [0, 20, 0, 20] and cases[4][1][:8] == [0, 10, 20, 20, 10, 0, 0, 10], cases[4][1][:8]
    f, ax = plt.subplots(1, 5, figsize=(6.5, 2.6), sharey=True, gridspec_kw={'width_ratios': [1, 1, 1, 1, 1.35]})
    for a, (name, y, verdict, c) in zip(ax, cases):
        a.axhline(10, color='#9a9a9a', lw=.9); a.plot(range(len(y)), y, color=c, lw=1.6, marker='o', ms=3.6); a.set_ylim(-1.5, 22); a.set_yticks([0, 10, 20]); a.set_xticks(range(0, len(y), 4)); a.tick_params(labelsize=8.5)
        a.set_title(name, fontsize=9.6, pad=26, fontweight='bold', linespacing=1.0); a.text(.5, 1.03, verdict, transform=a.transAxes, ha='center', va='bottom', fontsize=8.8, color=c, linespacing=1.0); a.set_xlabel('period', fontsize=9)
    ax[0].set_ylabel('result'); ax[0].text(8.2, 10.8, 'target', fontsize=8, color='#6b6b6b', ha='right'); f.subplots_adjust(left=.07, right=.99, top=.6, bottom=.18, wspace=.16)
    header(f, fit('A stronger correction closes the gap sooner, up to a point. Past that point, or with a late report, the result swings.', 11, True, 6.5), fit('Small multiples: one chart drawn five times. Each panel: the result, period by period, toward a target of 10. K is the share of the gap corrected in each period.', 9.2, False, 6.5))
    # the two groups keep the letters of the caption: A, the report is current; B, the report is one period old
    H = f.get_size_inches()[1]; top = ax[0].get_position().y1
    for i0, i1, lab, c in ((0, 3, 'A. The report is current', 'k'), (4, 4, 'B. The report is\none period old', MA)):
        x0, x1 = ax[i0].get_position().x0, ax[i1].get_position().x1; f.add_artist(plt.Line2D([x0, x1], [top + .6 / H] * 2, color=c, lw=.7)); f.text((x0 + x1) / 2, top + .64 / H, lab, ha='center', va='bottom', fontsize=10, color=c, linespacing=1.0)
    f.savefig(os.path.join(HERE, 'fig', 'fig_25_2.png')); plt.close(f)
    return {n + (', report one period old' if k == 4 else ''): [round(v, 3) for v in y] for k, (n, y, _, _) in enumerate(cases)}

def fig_18_2():
    """Table 18.4: onset or escalation in the following year, by rule of law and trust."""
    lab = ['Rule of law high\nTrust high', 'Rule of law high\nTrust low', 'Rule of law low\nTrust high', 'Rule of law low\nTrust low']; v = [0.0, 3.4, 6.8, 6.3]; n = [80, 58, 59, 79]
    f, a = plt.subplots(figsize=(6.5, 2.75)); a.bar(range(4), v, width=.6, color=['#8f8f8f'] * 4); a.set_xticks(range(4)); a.set_xticklabels(lab, fontsize=9.5); a.set_ylim(0, 8.6); a.set_yticks([0, 2, 4, 6, 8]); a.set_yticklabels(['0', '2%', '4%', '6%', '8%'])
    for i in range(4): a.text(i, v[i] + .25, f'{v[i]:.1f}%', ha='center', fontsize=11, fontweight='bold', color=MA if i == 0 else 'k'); a.text(i, v[i] + 1.05, f'{n[i]} country-years', ha='center', fontsize=8.8, color='#555555')
    a.set_ylabel('Followed by onset or\nescalation within a year', fontsize=9.5); f.subplots_adjust(left=.13, right=.985, top=.97, bottom=.2)
    header(f, fit('With high rule of law and high trust, no conflict began or grew in 80 country-years.', 11, True, 6.5), fit('Height of a bar: the share of country-years, 2020 to 2024, followed by onset or escalation. The zero is from one sample of 80, and another sample could differ.', 9.2, False, 6.5)); f.savefig(os.path.join(HERE, 'fig', 'fig_18_2.png')); plt.close(f)
    return dict(zip([s.replace('\n', ', ') for s in lab], zip(v, n)))

if __name__ == '__main__':
    for k, v in fig_25_2().items(): print('Figure 25.2 |', k, v)
    for k, v in fig_18_2().items(): print('Figure 18.2 |', k, v)
    for k, (w, t, h) in HEADS.items():
        src = os.path.join(HERE, 'book_pictures', 'fig_%s.png' % k.replace('.', '_'))
        if os.path.exists(src): band(src, os.path.join(HERE, 'fig', 'headed_%s.png' % k.replace('.', '_')), t, h, w)
        print('Figure', k, '|', t, '|', h)
