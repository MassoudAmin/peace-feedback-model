"""realtime_inputs_check.py
How closely does the annual-release rule reproduce the releases as published?

For each predictor year t from 2015 to 2024 a global GED release exists whose last data year is t
(5.0, 17.1, ..., 25.1). This script compares, country by country, the state-based deaths of year t
and of year t-1
    in that release (what a forecaster held),
    under the rule applied to release 26.1 (code/realtime_lib.py, version dyadic), and
    in release 26.1 itself (the shipped panel).
Syria is left out for 2015-2018, when the global releases did not carry it.

Reads panels/panel2.csv, panels/pair_country_year.csv, panels/deaths_by_release.csv.
Run from the package root:  python3 code/realtime_inputs_check.py
"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, 'code'); import realtime_lib as rl
cs = rl.countries(); p = pd.read_csv('panels/panel2.csv'); T0 = rl.YEARS[0]
D = {v: rl.deaths(v) for v in ['recorded', 'dyadic', 'vintage']}
rows = []
for yr in range(2015, 2025):
    t = yr - T0
    for lag, s in (('t', t + 1), ('t-1', t)):
        for c, name in enumerate(cs):
            if name == 'Syria' and yr in rl.NO_SYRIA: continue
            rows.append(dict(country=name, year=yr, lag=lag, rec=D['recorded'][c, t, s], rule=D['dyadic'][c, t, s], rel=D['vintage'][c, t, s]))
d = pd.DataFrame(rows).merge(p[['country', 'year', 'onset']], on=['country', 'year'], how='left'); d['at_risk'] = d.onset.notna()
def block(q, label):
    n = len(q)
    print(f'{label}: {n} country-year counts')
    print(f'   release equals the rule {int((q.rel == q.rule).sum())} ({100 * (q.rel == q.rule).mean():.1f}%); release equals release 26.1 {int((q.rel == q.rec).sum())} ({100 * (q.rel == q.rec).mean():.1f}%)')
    print(f'   same on "any recorded deaths": with the rule {100 * ((q.rel > 0) == (q.rule > 0)).mean():.1f}%, with release 26.1 {100 * ((q.rel > 0) == (q.rec > 0)).mean():.1f}%')
    print(f'   mean absolute difference in log(1 + deaths): rule {np.abs(np.log1p(q.rel) - np.log1p(q.rule)).mean():.4f}, release 26.1 {np.abs(np.log1p(q.rel) - np.log1p(q.rec)).mean():.4f}')
    print(f'   release below the rule {int((q.rel < q.rule).sum())}, above the rule {int((q.rel > q.rule).sum())}; release below release 26.1 {int((q.rel < q.rec).sum())}, above {int((q.rel > q.rec).sum())}')
print('Counts of year t and year t-1 for predictor years t = 2015-2024')
block(d, 'all countries'); block(d[d.at_risk], 'at-risk rows (below 25 deaths in t and t-1)')
ch = d[d.rule != d.rec]
print(f'\nCounts that the rule changes (release 26.1 differs from the rule): {len(ch)}; among at-risk rows {int(ch.at_risk.sum())}')
print(f'   the release as published equals the rule in {int((ch.rel == ch.rule).sum())}, equals release 26.1 in {int((ch.rel == ch.rec).sum())}, lies between in {int(((ch.rel > ch.rule) & (ch.rel < ch.rec)).sum())}, lies below the rule in {int((ch.rel < ch.rule).sum())}, above release 26.1 in {int((ch.rel > ch.rec).sum())}')
z = ch[ch.rule == 0]
print(f'   counts the rule sets to zero: {len(z)}; zero in the release as published: {int((z.rel == 0).sum())}')
for r in ch[ch.at_risk].sort_values(['year', 'country']).itertuples():
    print(f'      {r.country:24s} predictor year {r.year}, deaths of year {r.lag:3s}: release 26.1 {int(r.rec):3d}, rule {int(r.rule):3d}, release as published {int(r.rel):3d}')
lt = d[(d.rel < d.rule) & d.at_risk & (d.rule < 25)]
print(f'\nAt-risk counts where the release as published is below the rule (later additions and revisions the rule does not model): {len(lt)}; of them zero in the release and positive under the rule: {int(((lt.rel == 0) & (lt.rule > 0)).sum())}')
gt = d[(d.rel > d.rule) & d.at_risk]
print(f'At-risk counts where the release as published is above the rule (counts revised down later): {len(gt)}')
# by release
print('\nBy predictor year: at-risk counts with any recorded deaths in release 26.1, under the rule, in the release as published')
for yr in range(2015, 2025):
    q = d[(d.year == yr) & d.at_risk]
    print(f'   {yr} ({rl.REL[yr][1:].replace("_", ".")}): {int((q.rec > 0).sum()):3d} {int((q.rule > 0).sum()):3d} {int((q.rel > 0).sum()):3d}   of {len(q)} counts')
