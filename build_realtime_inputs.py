"""build_realtime_inputs.py
Builds the inputs for the look-ahead-free ("as released") reruns from the UCDP source files.
This is the one script of the set that needs downloads; the panels it writes are shipped, so every
other script of the set runs from the shipped panels alone.

Why. UCDP enters a state-based fighting pair (dyad) in its event record once the pair has reached
25 battle deaths in a calendar year, and then records the pair's earlier events as well. Release
26.1 therefore shows small death counts before a pair's first 25-death year that no release
available at the time contained. A forecast for year t+1 made from release 26.1 uses them.

The annual-release rule. Let first25(p) be the first calendar year in which pair p has 25 or more
deaths. For a predictor year t, the deaths of pair p in every year y <= t count only if
first25(p) <= t. (Deaths in year t of a pair with first25(p) = t count: the release that covers
year t contains them.) A pair's deaths go to the country in which each event took place, the way
the UCDP Country-Year file assigns them.

Source files (ucdp.uu.se/downloads; see README_additions.md for the URLs and checksums):
  data/GEDEvent_v26_1.csv                  UCDP GED 26.1 (events, 1989-2025)
  data/Dyadic_v26_1.csv                    UCDP Dyadic Dataset 26.1 (active pair-years from 1946)
  data/OrganizedViolenceCYDataSet26_1.csv  UCDP Country-Year file 26.1 (used only as a check)
  data/_downloads/ged50-csv.zip, ged171-, ged181-, ged191-, ged201-, ged211-, ged221-, ged231-,
      ged241-, ged251-csv.zip              the earlier global GED releases, as published

Writes
  panels/pair_country_year.csv    state-based deaths of release 26.1 by pair, country of the event and
                                  year, with each pair's first 25-death year under three definitions
  panels/deaths_by_release.csv    state-based deaths by country and year in each global release
                                  from 5.0 (data to 2015) to 26.1 (data to 2025)
Run from the package root:  python3 code/build_realtime_inputs.py
"""
import zipfile, numpy as np, pandas as pd
RELEASES = [('5.0', 'ged50-csv.zip', 2015), ('17.1', 'ged171-csv.zip', 2016), ('18.1', 'ged181-csv.zip', 2017),
            ('19.1', 'ged191-csv.zip', 2018), ('20.1', 'ged201-csv.zip', 2019), ('21.1', 'ged211-csv.zip', 2020),
            ('22.1', 'ged221-csv.zip', 2021), ('23.1', 'ged231-csv.zip', 2022), ('24.1', 'ged241-csv.zip', 2023),
            ('25.1', 'ged251-csv.zip', 2024)]

# ---------------------------------------------------------------- release 26.1, state-based events
g = pd.read_csv('data/GEDEvent_v26_1.csv', usecols=['year', 'active_year', 'type_of_violence', 'dyad_new_id', 'dyad_name', 'country', 'country_id', 'best'])
sb = g[g.type_of_violence == 1]
print(f'GED 26.1: {len(g)} events, {len(sb)} state-based, years {g.year.min()}-{g.year.max()}, {sb.dyad_new_id.nunique()} state-based pairs')

# check 1: the sum of event deaths by country of the event reproduces the Country-Year file
cy = pd.read_csv('data/OrganizedViolenceCYDataSet26_1.csv', usecols=['country', 'country_id', 'year', 'sb_total_deaths_best'])
agg = sb.groupby(['country', 'year']).best.sum().rename('ged').reset_index()
m = cy.merge(agg, on=['country', 'year'], how='outer'); m['ged'] = m.ged.fillna(0)
print(f'check 1. Country-Year file 26.1: {len(cy)} country-years, {int((cy.sb_total_deaths_best > 0).sum())} with state-based deaths; '
      f'event sums by country of the event equal sb_total_deaths_best in {int((m.ged == m.sb_total_deaths_best).sum())} of {len(m)}; '
      f'event country-years missing from the file: {int(m.sb_total_deaths_best.isna().sum())}')
p2 = pd.read_csv('panels/panel2.csv'); p2['d'] = np.expm1(p2.ldeaths).round()
q = p2.merge(agg, on=['country', 'year'], how='left'); q['ged'] = q.ged.fillna(0)
print(f'         shipped panel2.csv: exp(ldeaths) - 1 equals the event sum in {int((q.d == q.ged).sum())} of {len(q)} country-years')

# ---------------------------------------------------------------- first 25-death year of each pair
dy = pd.read_csv('data/Dyadic_v26_1.csv', usecols=['dyad_id', 'year'])
first_dyadic = dy.groupby('dyad_id').year.min()                            # first active year, from 1946
py = sb.groupby(['dyad_new_id', 'year']).best.sum().unstack(fill_value=0)
first_ged = py.apply(lambda r: next((y for y in py.columns if r[y] >= 25), np.nan), axis=1)
t = pd.DataFrame({'first25_dyadic': first_dyadic.reindex(py.index), 'first25_ged': first_ged})
new = t[t.first25_dyadic >= 1989]
print(f'check 2. Dyadic Dataset 26.1: {dy.dyad_id.nunique()} pairs, active pair-years {dy.year.min()}-{dy.year.max()}. All {int(t.first25_dyadic.notna().sum())} of {len(t)} state-based pairs of GED 26.1 are in it; '
      f'{int((t.first25_dyadic < 1989).sum())} were first active before 1989. For the {len(new)} first active in 1989 or later, the first active year equals the first year '
      f'with 25 or more deaths in the event sums in {int((new.first25_dyadic == new.first25_ged).sum())} of {len(new)}')
# the same year from the shipped pair panel (1989 on), and the lenient variant
pp = pd.read_csv('panels/pair_year_panel.csv')
s = pd.concat([pp[['dyad_new_id', 'year', 'best']], pp[pp.year == 1990].assign(year=1989, best=lambda d: d.best_prev)[['dyad_new_id', 'year', 'best']],
               pp[pp.year == 2024].assign(year=2025, best=lambda d: d.best_next)[['dyad_new_id', 'year', 'best']]])
ps = s.groupby(['dyad_new_id', 'year']).best.sum().unstack(fill_value=0).reindex(columns=range(1989, 2026), fill_value=0)
print(f'         shipped pair_year_panel.csv, 1989-2025: {len(ps)} pairs; pair-year sums equal the event sums in {int((ps.reindex(py.index).values == py.reindex(columns=ps.columns, fill_value=0).values).all(axis=1).sum())} of {len(py)} pairs')
first_panel = ps.apply(lambda r: next((y for y in ps.columns if r[y] >= 25), np.nan), axis=1)
early = (ps[1989] > 0) | (ps[1990] > 0)                                     # recorded deaths in the panel's first two years
t['first25_strict'] = first_panel.reindex(t.index)
t['first25_lenient'] = np.where(early.reindex(t.index).fillna(False), 1989, t.first25_strict)
print(f'         pairs with recorded deaths in 1989 or 1990: {int(early.sum())}; of the {int((t.first25_dyadic < 1989).sum())} pairs first active before 1989, '
      f'{int(((t.first25_dyadic < 1989) & (t.first25_lenient == 1989)).sum())} are treated as established from the start by the lenient version; '
      f'pairs the lenient version treats as established that were first active in 1989 or later: {int(((t.first25_dyadic >= 1989) & (t.first25_lenient == 1989) & (t.first25_strict > 1989)).sum())}')

out = sb.groupby(['dyad_new_id', 'country', 'year']).best.sum().reset_index()
out = out.merge(sb.groupby('dyad_new_id').dyad_name.first().reset_index(), on='dyad_new_id').merge(t.reset_index(), on='dyad_new_id')
out = out[['dyad_new_id', 'dyad_name', 'country', 'year', 'best', 'first25_dyadic', 'first25_strict', 'first25_lenient']].sort_values(['dyad_new_id', 'year', 'country'])
for c in ['first25_dyadic', 'first25_strict', 'first25_lenient']: out[c] = out[c].astype(int)
out.to_csv('panels/pair_country_year.csv', index=False)
pre = out[out.year < out.first25_dyadic]
print(f'wrote panels/pair_country_year.csv: {len(out)} pair-country-years. Before the pair\'s first 25-death year (Dyadic): {pre.groupby(["dyad_new_id", "year"]).ngroups} pair-years, '
      f'{int(pre.best.sum())} deaths, in {pre.groupby(["country", "year"]).ngroups} country-years; strict panel-only: {out[out.year < out.first25_strict].groupby(["dyad_new_id", "year"]).ngroups} pair-years, {int(out[out.year < out.first25_strict].best.sum())} deaths; '
      f'lenient: {out[out.year < out.first25_lenient].groupby(["dyad_new_id", "year"]).ngroups} pair-years, {int(out[out.year < out.first25_lenient].best.sum())} deaths')

# ---------------------------------------------------------------- the earlier releases, as published
idname = cy.drop_duplicates('country').set_index('country_id').country        # Gleditsch-Ward number -> panel name
fix = {'Rumania': 'Romania', 'Macedonia, FYR': 'North Macedonia', 'Swaziland': 'Kingdom of eSwatini (Swaziland)'}
tab = agg.rename(columns={'ged': 'r26_1'}); rule_rows = []; nm = sb.groupby('dyad_new_id').dyad_name.first()
print('\ncheck 3. The rule against the releases as published. "Later pairs" are pairs whose first 25-death year (release 26.1) is after the release\'s last data year and that have earlier events in release 26.1.')
for rel, z, last in RELEASES:
    zf = zipfile.ZipFile('data/_downloads/' + z); name = [n for n in zf.namelist() if n.lower().endswith('.csv') and not n.startswith('__MACOSX')][0]
    hdr = pd.read_csv(zf.open(name), nrows=0).columns.tolist(); best = 'best' if 'best' in hdr else 'best_est'; cid = 'country_id' if 'country_id' in hdr else 'gwno'
    v = pd.read_csv(zf.open(name), usecols=['year', 'type_of_violence', 'dyad_new_id', 'country', cid, best], low_memory=False).rename(columns={best: 'best', cid: 'cid'})
    v = v[v.type_of_violence == 1]; v['country'] = v.cid.map(idname).fillna(v.country.replace(fix))
    col = 'r' + rel.replace('.', '_')
    tab = tab.merge(v.groupby(['country', 'year']).best.sum().rename(col).reset_index(), on=['country', 'year'], how='outer')
    ids = set(v.dyad_new_id); ref = out[out.year <= last]
    later = ref[ref.first25_dyadic > last].groupby('dyad_new_id').best.sum(); present = [d for d in later.index if d in ids]
    known = ref[ref.first25_dyadic <= last].groupby('dyad_new_id').best.sum(); absent = [d for d in known.index if d not in ids]
    line = f'  release {rel:>4s} (data to {last}): {len(v)} state-based events, {len(ids)} pairs, {v.country.nunique()} countries. Later pairs: {len(later)} ({int(later.sum())} deaths); present in the release: {len(present)}.'
    if rel != '5.0':                                                             # pair numbers changed with release 17.1
        line += f' Pairs first active by {last} but not yet in the release: {len(absent)}.'
        for d in present: print(f'      present: {nm[d]} (first 25-death year {int(t.first25_dyadic[d])} in release 26.1; deaths by year in the release {v[v.dyad_new_id == d].groupby("year").best.sum().to_dict()})')
    else:
        line += ' (Pair numbers differ before release 17.1; presence is judged by the country-year sums in realtime_inputs_check.py.)'
    print(line)
    print(f'      countries with state-based deaths through {last} in release 26.1 and none in this release: ' + ', '.join(sorted(set(ref.country) - set(v.country))))
years = range(1989, 2026); cols = ['r5_0', 'r17_1', 'r18_1', 'r19_1', 'r20_1', 'r21_1', 'r22_1', 'r23_1', 'r24_1', 'r25_1', 'r26_1']
full = pd.MultiIndex.from_product([sorted(p2.country.unique()), years], names=['country', 'year'])
tab = tab.set_index(['country', 'year']).reindex(full).fillna(0)[cols].astype(int).reset_index()
for (rel, z, last), col in zip(RELEASES, cols): tab.loc[tab.year > last, col] = -1          # -1: year not covered by the release
tab.to_csv('panels/deaths_by_release.csv', index=False)
print(f'wrote panels/deaths_by_release.csv: {len(tab)} country-years, columns {", ".join(cols)} (-1 where the release does not cover the year)')
print('Syria is absent from the global releases before 20.1 (UCDP published it separately); the vintage runs take Syria from the rule-based counts for those years.')
