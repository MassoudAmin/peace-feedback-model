"""ladders_realtime.py
The persistence and escalation ladders (Table 18.1 and the yearly figures of Chapter 18), in release
26.1 and on the record as released.

A ladder gives, for each band of deaths in the current period, the share of cases followed by a
period above a threshold. The current count is what a reader of the record saw; the next period is the
outcome. Release 26.1 fills in small counts of pairs that crossed 25 deaths later, so some periods it
shows with 1 to 9 or 1 to 24 deaths showed none at the time. This script recomputes the ladders with
the current count taken from the record as it stood (code/realtime_monthly_lib.py, code/realtime_lib.py).

  A. country-months (code/fit2.py): P(25 or more deaths next month), by deaths this month
  B. pair-months (code/pair.py): the same by pair; under the rule a pair is in the record from the
     month its deaths within a calendar year reach 25, so its earlier months are not rows
  C. country-years (code/fit1.py): P(1,000 or more next year), by deaths this year

Reads panels/monthly_panel_ucdp.csv, panels/pre_entry_events.csv, panels/pair_month.csv,
panels/panel2.csv and the yearly realtime panels. Run from the package root:  python3 code/ladders_realtime.py
"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, 'code'); import realtime_monthly_lib as ml, realtime_lib as rl
BINS = [(0, 0, '0'), (1, 9, '1-9'), (10, 49, '10-49'), (50, 199, '50-199'), (200, 1e12, '200+')]
def ladder(d0, d1, thr=25):
    return [(nm, int(((d0 >= lo) & (d0 <= hi)).sum()), float(np.mean(d1[(d0 >= lo) & (d0 <= hi)] >= thr))) for lo, hi, nm in BINS]
def show(title, rows):
    print(title); print(f"   {'deaths this month':18s}" + ''.join(f'{lab:>34s}' for lab, _ in rows))
    for i, (_, _, nm) in enumerate(BINS): print(f'   {nm:18s}' + ''.join(f'{f"{100 * r[i][2]:.1f}% of {r[i][1]:,}":>34s}' for _, r in rows))

# ---------------------------------------------------------------- A. country-months, as fit2.py
K = {r: ml.Known(r) for r in ['recorded', 'month', 'year']}; months = K['recorded'].months; N = months.index('2025-12') + 1
x = K['recorded'].series(['sb'])[:, :N]; has = x.sum(1) > 0                              # fit2.py keeps the countries with state-based events
out = []
for r, lab in [('recorded', 'release 26.1 (published)'), ('month', 'as released, monthly rule'), ('year', 'as released, calendar-year rule')]:
    k1 = K[r].known(['sb'], 1)[:, :N]                                                    # deaths of month m as on record in month m
    out.append((lab, ladder(k1[has][:, :-1].ravel(), x[has][:, 1:].ravel())))
show(f'A. Country-months, 1989-2025, {int(has.sum())} countries with state-based deaths: share followed by a month with 25 or more deaths', out)
b = lambda d0, d1: np.polyfit(np.log1p(d0), np.log1p(d1), 1)[0]
print(f'   pooled monthly persistence of log(1 + deaths), release 26.1: {b(x[has][:, :-1].ravel(), x[has][:, 1:].ravel()):.3f} (fit2.py prints 0.854); this coefficient describes the record and is not a forecast input')

# ---------------------------------------------------------------- B. pair-months, as pair.py
pm = pd.read_csv('panels/pair_month.csv'); mi = {m: i for i, m in enumerate(months)}
def pair_ladder(rule):
    d0, d1 = [], []
    for i, s in pm.groupby('dyad_new_id'):
        a, z = mi[s.ym.min()], mi[s.ym.max()]; v = np.zeros(z - a + 1); v[s.ym.map(mi).values - a] = s.best.values
        start = 0
        if rule != 'recorded':
            e = s.entry.iloc[0] if rule == 'month' else s.entry.iloc[0][:4] + '-01'
            start = max(0, mi.get(e, 0) - a) if e >= months[0] else 0
        d0.append(v[start:-1] if len(v) - 1 > start else np.array([])); d1.append(v[start + 1:] if len(v) - 1 > start else np.array([]))
    return ladder(np.concatenate(d0), np.concatenate(d1))
show(f'\nB. Pair-months, {pm.dyad_new_id.nunique()} pairs, first to last event of each pair: share followed by a month with 25 or more deaths',
     [('release 26.1 (published)', pair_ladder('recorded')), ('as released, monthly rule', pair_ladder('month')), ('as released, calendar-year rule', pair_ladder('year'))])

# ---------------------------------------------------------------- C. country-years, as fit1.py
p = pd.read_csv('panels/panel2.csv'); YB = [(-1, 0, '0'), (0, 24, '1-24'), (24, 99, '25-99'), (99, 499, '100-499'), (499, 999, '500-999')]
print('\nC. Country-years below 1,000 deaths in the year and the year before: share at 1,000 or more the next year')
print(f"   {'deaths this year':18s}" + ''.join(f'{lab:>30s}' for lab in ['release 26.1 (published)', 'rule (Dyadic)', 'releases as published']))
cols = []
for v in ['recorded', 'dyadic', 'vintage']:
    q = rl.panel(v); q = q[q.onset1000.notna()]; d = np.expm1(q.ldeaths).round()
    cols.append([(int(((d > lo) & (d <= hi)).sum()), float(q.onset1000[(d > lo) & (d <= hi)].mean())) for lo, hi, _ in YB])
for i, (_, _, nm) in enumerate(YB): print(f'   {nm:18s}' + ''.join(f'{f"{100 * c[i][1]:.1f}% of {c[i][0]:,}":>30s}' for c in cols))
