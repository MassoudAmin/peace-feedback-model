"""onset_coding_check.py
The panel's onset coding against UCDP's onset dataset (25.1, intrastate), on unduplicated country-years.

code/ucdp_family_tests2.py (block F) left-merges the panel with the conflict-level onset file, in
which a country-year has one row for each conflict. The merge repeats panel rows, and the printed
counts (85 of 109 and so on) are counts of repeated rows. The panel has 103 onsets on rows 1991-2020.
This script
  A. reproduces the printed counts from the conflict-level file, to show where they come from;
  B. redoes the comparison with one row for each country-year, three ways:
       B1 the conflict-level file collapsed to country-years (an onset if any conflict in the
          country-year is coded as one), matched by name as in the shipped script;
       B2 the same, matched by Gleditsch-Ward country number, which brings in the countries whose
          names differ between the two files (Sri Lanka, Yemen);
       B3 the country-level onset file (one row for each country-year by construction), matched by number.
The panel codes an onset in the row of year t when a conflict begins in t+1 after two years below
25 deaths; UCDP's year t+1 is aligned with it. onset2 is UCDP's code for a new episode after at
least two inactive years; onset1 for any new episode.

Needs the two UCDP files in data/ (ucdp.uu.se/downloads/onset/): ucdp-intrastate-conflict-onset-251.csv
and ucdp-intrastate-country-onset-251.csv, and data/OrganizedViolenceCYDataSet26_1.csv for the country numbers.
Run from the package root:  python3 code/onset_coding_check.py
"""
import numpy as np, pandas as pd
def wilson(k, n):
    z = 1.96; p = k / n; den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0, c - h), min(1, c + h)
def fmt(k, n):
    lo, hi = wilson(k, n); return f'{k}/{n} = {100 * k / n:.1f}% [{100 * lo:.0f}-{100 * hi:.0f}]'
pan = pd.read_csv('panels/panel2.csv'); pan = pan[(pan.year >= 1991) & (pan.year <= 2020)]
conf = pd.read_csv('data/ucdp-intrastate-conflict-onset-251.csv'); ctry = pd.read_csv('data/ucdp-intrastate-country-onset-251.csv')
ctry.columns = [c.strip() for c in ctry.columns]; conf.columns = [c.strip() for c in conf.columns]
gw = pd.read_csv('data/OrganizedViolenceCYDataSet26_1.csv', usecols=['country', 'country_id']).drop_duplicates().set_index('country').country_id
print(f'panel rows 1991-2020: {len(pan)}; at-risk rows {int(pan.onset.notna().sum())}; onsets {int((pan.onset == 1).sum())}')
print(f'conflict-level onset file: {len(conf)} rows, years {conf.year.min()}-{conf.year.max()}, {conf.groupby(["gwno_a", "year"]).ngroups} country-years, '
      f'{int((conf.groupby(["gwno_a", "year"]).size() > 1).sum())} country-years with more than one row; country-level file: {len(ctry)} rows, {ctry.groupby(["gwno_a", "year"]).ngroups} country-years')

def compare(label, m):
    mm = m.dropna(subset=['onset', 'onset2']); a = mm[mm.onset == 1]; b2 = mm[mm.onset2 == 1]; b1 = mm[mm.onset1 == 1]
    print(f'\n{label}')
    print(f'  rows after the merge {len(m)} (panel rows {len(pan)}); at-risk rows matched {len(mm)}; panel onsets among them {len(a)}')
    print(f'  panel onsets coded by UCDP as onset2 in the same year: {fmt(int((a.onset2 == 1).sum()), len(a))}; as onset1: {fmt(int((a.onset1 == 1).sum()), len(a))}')
    print(f'  UCDP onset2 years among matched at-risk rows: {len(b2)}; coded as onsets in the panel: {fmt(int((b2.onset == 1).sum()), len(b2))}')
    print(f'  UCDP onset1 years among matched at-risk rows: {len(b1)}; coded as onsets in the panel: {fmt(int((b1.onset == 1).sum()), len(b1))}')
    return mm

# A. the shipped merge
x = conf.assign(country=conf.name)[['country', 'year', 'onset1', 'onset2', 'newconf']].copy(); x['year'] -= 1
mA = compare('A. As shipped (conflict-level file, merged by name; panel rows repeat where a country-year has several conflicts)', pan.merge(x, on=['country', 'year'], how='left'))
print(f'  panel countries with no row in the onset file under the same name: {sorted(set(pan.country) - set(conf.name))}')
dup = pan.merge(x, on=['country', 'year'], how='left'); dup = dup[dup.duplicated(['country', 'year'], keep=False)]
print(f'  repeated panel rows: {len(dup)} rows for {dup.groupby(["country", "year"]).ngroups} country-years; among panel onsets: {int((dup.onset == 1).sum())} rows for {dup[dup.onset == 1].groupby(["country", "year"]).ngroups} country-years')

# B1. conflict-level file collapsed to country-years, by name
xc = x.groupby(['country', 'year'])[['onset1', 'onset2', 'newconf']].max().reset_index()
compare('B1. Conflict-level file collapsed to one row for each country-year, merged by name', pan.merge(xc, on=['country', 'year'], how='left'))
# B2. the same by country number
pan2 = pan.assign(gwno_a=pan.country.map(gw))
xg = conf[['gwno_a', 'year', 'onset1', 'onset2', 'newconf']].copy(); xg['year'] -= 1; xg = xg.groupby(['gwno_a', 'year']).max().reset_index()
mB2 = compare('B2. Conflict-level file collapsed to one row for each country-year, merged by Gleditsch-Ward number', pan2.merge(xg, on=['gwno_a', 'year'], how='left'))
# B3. country-level file
xk = ctry[['gwno_a', 'year', 'onset1', 'onset2', 'newconf']].copy(); xk['year'] -= 1
assert not xk.duplicated(['gwno_a', 'year']).any()
mB3 = compare('B3. Country-level onset file (one row for each country-year), merged by Gleditsch-Ward number', pan2.merge(xk, on=['gwno_a', 'year'], how='left'))
un = pan2.merge(xg, on=['gwno_a', 'year'], how='left'); un = un[un.onset.notna() & un.onset2.isna()]
print(f'\nat-risk panel rows with no UCDP row by number: {len(un)}, in {sorted(un.country.unique())}; panel onsets among them: {int((un.onset == 1).sum())}')
miss = mB2[(mB2.onset == 1) & (mB2.onset2 != 1)]
print(f'\nThe {len(miss)} panel onsets not coded as onset2 by UCDP (B2), with the year the conflict begins:')
print('  ' + '; '.join(f'{r.country} {r.year + 1}' + (' (onset1)' if r.onset1 == 1 else '') for r in miss.itertuples()))
extra = mB2[(mB2.onset2 == 1) & (mB2.onset != 1)]
print(f'The {len(extra)} UCDP onset2 years on at-risk rows that the panel does not code as onsets (B2):')
print('  ' + '; '.join(f'{r.country} {r.year + 1}' for r in extra.itertuples()))
