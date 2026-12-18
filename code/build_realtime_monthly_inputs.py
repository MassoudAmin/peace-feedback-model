"""build_realtime_monthly_inputs.py
Monthly inputs for the look-ahead-free reruns, from the UCDP source files. Needs downloads; the two
panels it writes are shipped, so the monthly realtime scripts run without them (the province part of
within_country_realtime.py reads the event file, as the shipped within_country.py does).

UCDP records an event once the unit it belongs to is in the record: a state-based pair, a non-state
pair, or an actor of one-sided violence that has reached 25 deaths in a calendar year. Release 26.1
then also holds the unit's earlier events. This script finds, for each unit, the month in which its
deaths within one calendar year first reach 25 (the entry month), and lists every event of release
26.1 that is dated before its unit's entry month.

The monthly rule. An event of unit u counts for a predictor month m only if u has reached 25 deaths
in a calendar year by the end of month m. A state-based pair first active before 1989 (UCDP Dyadic
Dataset) counts from the start. The non-state and one-sided records begin in 1989, so every such unit
is entered in the month it first reaches 25 in a year from 1989 on. Events of the Candidate file
(January-September 2026) were published month by month and count in their month.
A lenient variant (the annual rule carried to months) lets an event count from January of the
unit's first 25-death year; the entry year is kept in the file for it.

Reads  data/GEDEvent_v26_1.csv, data/GEDEvent_v26_01_26_09.csv, data/Dyadic_v26_1.csv,
       data/NonState_v26_1.csv, data/OneSided_v26_1.csv (the last two only as a check), panels/panel2.csv
Writes panels/monthly_panel_ucdp.csv   the country-month panel of monthly_panel.py with the UCDP columns
                                       (sb, ns, os) and the yearly covariates; the ACLED and food
                                       columns are present and empty, so the shipped monthly scripts
                                       run on a copy named monthly_panel.csv for their UCDP-only rows
       panels/pre_entry_events.csv     deaths of release 26.1 dated before their unit's entry month,
                                       by kind, unit, country, province and month, with the entry month
       panels/pair_month.csv           state-based deaths by pair and month, with the pair's entry month
Run from the package root:  python3 code/build_realtime_monthly_inputs.py
"""
import numpy as np, pandas as pd
idx = pd.period_range('1989-01', '2026-09', freq='M')
p = pd.read_csv('panels/panel2.csv'); countries = sorted(p.country.unique())
use = ['country', 'date_start', 'type_of_violence', 'best']
g = pd.read_csv('data/GEDEvent_v26_1.csv', usecols=use + ['year', 'dyad_new_id', 'dyad_name', 'side_a_new_id', 'adm_1', 'where_prec'], low_memory=False)
cand = pd.read_csv('data/GEDEvent_v26_01_26_09.csv', usecols=use)

# ---------------------------------------------------------------- the UCDP columns of monthly_panel.py
a = pd.concat([g[use], cand], ignore_index=True); a['ym'] = pd.to_datetime(a.date_start).dt.to_period('M')
def monthly(k):
    return a[a.type_of_violence == k].groupby(['country', 'ym']).best.sum().unstack(fill_value=0).reindex(index=countries, columns=idx, fill_value=0)
sb, ns, os_ = monthly(1), monthly(2), monthly(3)
cov = ['since46', 'ever46', 'v2x_rule', 'v2x_polyarchy']
out = pd.DataFrame({'country': np.repeat(countries, len(idx)), 'ym': np.tile(idx.astype(str), len(countries))})
for nm, m in [('sb', sb), ('ns', ns), ('os', os_)]: out[nm] = m.values.reshape(-1)
for nm in ['a_pv', 'a_fat', 'a_demo', 'food']: out[nm] = np.nan                           # ACLED and food prices: not rebuilt here
yr = np.tile(idx.year.values, len(countries)) - 1
pp = p.set_index(['country', 'year'])[cov]
full = pp.reindex(pd.MultiIndex.from_product([countries, range(1990, 2026)], names=['country', 'year'])).groupby(level=0).ffill().groupby(level=0).bfill()
out[cov] = full.reindex(list(zip(out.country, yr))).values
out.to_csv('panels/monthly_panel_ucdp.csv', index=False)
print(f'wrote panels/monthly_panel_ucdp.csv: countries {len(countries)}, months {len(idx)}, rows {len(out)}; share of country-months with zero state-based deaths {float((out.sb == 0).mean()):.3f}')
print(f'event countries outside the panel: {sorted(set(a.country) - set(countries))}')

# ---------------------------------------------------------------- entry month of each unit
g['ym'] = g.date_start.str[:7]; g['mon'] = g.date_start.str[5:7].astype(int)
assert (g.year == g.date_start.str[:4].astype(int)).all()
uy = g.groupby(['type_of_violence', 'dyad_new_id', 'year']).best.sum().rename('ysum').reset_index()
first = uy[uy.ysum >= 25].groupby(['type_of_violence', 'dyad_new_id']).year.min().rename('first_year').reset_index()
units = g.groupby(['type_of_violence', 'dyad_new_id']).size().reset_index()[['type_of_violence', 'dyad_new_id']].merge(first, how='left')
print(f'units in release 26.1: state-based {int((units.type_of_violence == 1).sum())}, non-state {int((units.type_of_violence == 2).sum())}, one-sided {int((units.type_of_violence == 3).sum())}; units that never reach 25 deaths in a calendar year: {int(units.first_year.isna().sum())}')
dy = pd.read_csv('data/Dyadic_v26_1.csv', usecols=['dyad_id', 'year']).groupby('dyad_id').year.min()
sbu = units[units.type_of_violence == 1].copy(); sbu['dyadic'] = sbu.dyad_new_id.map(dy)
print(f'state-based: first active year in the Dyadic Dataset before 1989 for {int((sbu.dyadic < 1989).sum())} pairs; for the other {int((sbu.dyadic >= 1989).sum())} it equals the first 25-death year of the event sums in {int(((sbu.dyadic >= 1989) & (sbu.dyadic == sbu.first_year)).sum())}')
try:
    nsd = pd.read_csv('data/NonState_v26_1.csv', usecols=['dyad_id', 'year']).groupby('dyad_id').year.min(); osd = pd.read_csv('data/OneSided_v26_1.csv', usecols=['actor_id', 'year']).groupby('actor_id').year.min()
    nsu = units[units.type_of_violence == 2]; osu = units[units.type_of_violence == 3].merge(g[g.type_of_violence == 3].groupby('dyad_new_id').side_a_new_id.first().reset_index())
    print(f'non-state: first active year in the Non-State Dataset equals the first 25-death year of the event sums for {int((nsu.dyad_new_id.map(nsd) == nsu.first_year).sum())} of {len(nsu)} pairs; one-sided (One-sided Dataset, by actor): {int((osu.side_a_new_id.map(osd) == osu.first_year).sum())} of {len(osu)} actors')
except FileNotFoundError:
    print('NonState_v26_1.csv / OneSided_v26_1.csv not found; the check of the non-state and one-sided first years is skipped')
units.loc[units.type_of_violence == 1, 'first_year'] = units[units.type_of_violence == 1].dyad_new_id.map(dy).values       # from 1946 for state-based pairs
# month of entry: the month of the first year in which the year-to-date sum reaches 25
e = g.merge(units, on=['type_of_violence', 'dyad_new_id']); fy = e[e.year == e.first_year]
cm = fy.groupby(['type_of_violence', 'dyad_new_id', 'mon']).best.sum().groupby(level=[0, 1]).cumsum().rename('ytd').reset_index()
em = cm[cm.ytd >= 25].groupby(['type_of_violence', 'dyad_new_id']).mon.min().rename('entry_mon').reset_index()
units = units.merge(em, how='left')
units['entry'] = np.where(units.first_year < 1989, '1989-01', units.first_year.astype(int).astype(str) + '-' + units.entry_mon.fillna(1).astype(int).astype(str).str.zfill(2))
assert units[units.first_year >= 1989].entry_mon.notna().all()
e = g.merge(units[['type_of_violence', 'dyad_new_id', 'first_year', 'entry']], on=['type_of_violence', 'dyad_new_id'])
pm = e[e.type_of_violence == 1].groupby(['dyad_new_id', 'ym', 'entry']).best.sum().reset_index()
pm.to_csv('panels/pair_month.csv', index=False)                                                    # state-based deaths by pair and month, with the pair's entry month
print(f'wrote panels/pair_month.csv: {len(pm)} pair-months with state-based deaths, {pm.dyad_new_id.nunique()} pairs')
pre = e[e.ym < e.entry].copy()
pre['province'] = np.where(pre.adm_1.notna() & (pre.where_prec <= 4), pre.adm_1, '')              # as within_country.py places events
pre = pre.groupby(['type_of_violence', 'dyad_new_id', 'dyad_name', 'country', 'province', 'ym', 'entry', 'first_year']).best.sum().reset_index()
pre['first_year'] = pre.first_year.astype(int)
pre.rename(columns={'type_of_violence': 'kind'}).to_csv('panels/pre_entry_events.csv', index=False)
print(f'wrote panels/pre_entry_events.csv: {len(pre)} rows')
for k, nm in [(1, 'state-based'), (2, 'non-state'), (3, 'one-sided')]:
    q = pre[pre.type_of_violence == k]; allk = g[g.type_of_violence == k]
    qy = q[q.ym.str[:4].astype(int) < q.first_year]
    print(f'  {nm:11s}: deaths before the unit\'s entry month {int(q.best.sum())} in {q.groupby(["country", "ym"]).ngroups} country-months ({100 * q.best.sum() / allk.best.sum():.2f} percent of all {nm} deaths; '
          f'{100 * q.groupby(["country", "ym"]).ngroups / allk.groupby(["country", "ym"]).ngroups:.1f} percent of country-months with {nm} deaths); of these, before the first 25-death year {int(qy.best.sum())}, inside it before the month of entry {int(q.best.sum() - qy.best.sum())}')
