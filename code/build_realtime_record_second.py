"""
Check 1, step 2: build the look-ahead-free ("cleaned") country-year death inputs.

Usage:  python3 book_checks/code/build_realtime_record_second.py [<pkg_root> <data_dir> <out_npz>]
        (defaults: the repository root, data/, book_checks/data/realtime_record_second.npz)

Reads panels/panel2.csv and panels/pair_year_panel.csv of the package, and from <data_dir>:
  GEDEvent_v26_1.csv, OrganizedViolenceCYDataSet26_1.csv, Dyadic_v26_1.csv

Rule (from the brief): first25(p) = first calendar year in which pair p has >= 25 deaths.
For predictor year t, pair p's deaths in any year y <= t count only if first25(p) <= t.

Hidden deaths of country c in year y at vintage t:  Hid[c, y, t] = deaths located in c in year y that
belong to pairs with first25(p) > t (zero for y > t).  Cleaned deaths = max(0, D[c, y] - Hid[c, y, t]).

Location rules
  home   panel-only: every death of a pair is put in the country of the first government named on
         side A of the pair's name (the pair panel carries no location)
  ged    exact: the country of each GED 26.1 event
first25 variants
  strict     first year with >= 25 deaths in the shipped pair panel (1989-2025)
  lenient    pairs with recorded deaths in 1989 or 1990 are treated as established from the start
  lenient91  the same with 1990 or 1991 (first two row-years of the shipped csv); sensitivity only
  dyadic     exact: first year of the pair in the UCDP Dyadic Dataset 26.1 (which starts in 1946)
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from bc_paths import ROOT, DATA, RECORD2

root, raw, out = sys.argv[1:4] if len(sys.argv) > 3 else (ROOT, DATA, RECORD2)
q = pd.read_csv(f'{root}/panels/pair_year_panel.csv')
p = pd.read_csv(f'{root}/panels/panel2.csv')

# ---------------- pair-year matrix 1989-2025 from the shipped panel (1989 and 2025 from the _prev / _next columns)
M = q.pivot(index='dyad_new_id', columns='year', values='best')
M[1989] = q[q.year == 1990].set_index('dyad_new_id').best_prev
M[2025] = q[q.year == 2024].set_index('dyad_new_id').best_next
M = M[sorted(M.columns)].astype(int)
pairs = M.index.values; PY = np.array(M.columns); NP = len(pairs); pidx = {d: i for i, d in enumerate(pairs)}
names = q.groupby('dyad_new_id').dyad_name.first().reindex(pairs)

# ---------------- country-year deaths from the panel, 1990-2024 (the death columns the models use)
countries = sorted(p.country.unique()); C = len(countries); ci = {c: i for i, c in enumerate(countries)}
YRS = np.arange(1990, 2025); NY = len(YRS)
D = np.zeros((C, NY), dtype=int)
rawd = np.expm1(p.ldeaths.values); assert np.abs(rawd - np.round(rawd)).max() < 1e-6
D[p.country.map(ci).values, (p.year - 1990).values] = np.round(rawd).astype(int)
r91 = p[p.year == 1991]; D[r91.country.map(ci).values, 0] = np.round(np.expm1(r91.ldeaths_prev.values)).astype(int)
# ldeaths_prev equals the previous row's ldeaths wherever both exist
pp = p.sort_values(['country', 'year']); lagv = pp.groupby('country').ldeaths.shift(1); ok = lagv.notna()
assert np.allclose(lagv[ok], pp.ldeaths_prev[ok])
Mx = M[list(YRS)].values
assert (D.sum(0) == Mx.sum(0)).all()
print(f'[panel] pairs {NP}, countries {C}; pair deaths and panel deaths have the same world total in every year 1990-2024 (sum {D.sum()})')

# ---------------- panel-only location: home country of the pair
def govs(s):
    return [x.replace('Government of ', '').strip() for x in s.split(', ')] if s.startswith('Government of') else []
side = names.str.extract(r'^(.*?) - (.*)$'); ga = side[0].map(govs); gb = side[1].map(govs)
assert all(len(g) > 0 for g in ga) and set(x for g in list(ga) + list(gb) for x in g) <= set(countries)
home = np.array([ci[g[0]] for g in ga])
inter = np.array([len(g) > 0 for g in gb])
print(f'[panel] every pair name starts with "Government of <country>"; pairs with a government on both sides: {inter.sum()}; side A with more than one government: {sum(len(g) > 1 for g in ga)}')
S = np.zeros((C, NY), dtype=int); np.add.at(S, home, Mx)
low = (D > 0) & (D < 25)
print(f'[panel] country-years 1990-2024: {C * NY}; panel deaths equal the sum of home-mapped pair deaths in {(S == D).sum()}; panel larger in {(D > S).sum()}; smaller in {(D < S).sum()}')
print(f'[panel] country-years with 1-24 panel deaths: {low.sum()}; reconciled exactly by the home rule: {((S == D) & low).sum()}')

# ---------------- raw files: GED 26.1, Country-Year 26.1, Dyadic 26.1
g = pd.read_csv(f'{raw}/GEDEvent_v26_1.csv', usecols=['id', 'year', 'type_of_violence', 'dyad_new_id', 'country', 'best'], low_memory=False)
sb = g[g.type_of_violence == 1]
cy = pd.read_csv(f'{raw}/OrganizedViolenceCYDataSet26_1.csv', usecols=['country', 'year', 'sb_total_deaths_best'])
agg = sb.groupby(['country', 'year']).best.sum().rename('ged').reset_index()
mm = cy.merge(agg, on=['country', 'year'], how='outer', indicator=True); mm['ged'] = mm.ged.fillna(0)
assert (mm._merge != 'right_only').all()
print(f'[raw] GED 26.1: {len(g)} events, {len(sb)} state-based (type_of_violence 1), {sb.dyad_new_id.nunique()} pairs, {int(sb.best.sum())} deaths (best), years {sb.year.min()}-{sb.year.max()}')
print(f'[raw] Country-Year 26.1 rows {len(cy)}; my GED aggregation (state-based, sum of best by country and year) equals sb_total_deaths_best in {(mm.sb_total_deaths_best == mm.ged).sum()} of {len(mm)} rows; totals {int(cy.sb_total_deaths_best.sum())} and {int(sb.best.sum())}')
x = p.merge(cy, on=['country', 'year'], how='left'); pd_ = np.round(np.expm1(x.ldeaths)).astype(int)
print(f'[raw] panel2 rows {len(p)}: with a Country-Year row {int(x.sb_total_deaths_best.notna().sum())}, all equal: {bool((pd_[x.sb_total_deaths_best.notna()] == x.sb_total_deaths_best[x.sb_total_deaths_best.notna()]).all())}; '
      f'without a Country-Year row {int(x.sb_total_deaths_best.isna().sum())}, panel deaths in those rows sum to {int(pd_[x.sb_total_deaths_best.isna()].sum())}')
assert set(sb.country) <= set(countries)
# located deaths L[pair, country, year] 1990-2024
s2 = sb[(sb.year >= 1990) & (sb.year <= 2024)]
assert set(s2.dyad_new_id) <= set(pairs)
L = np.zeros((NP, C, NY), dtype=int)
np.add.at(L, (s2.dyad_new_id.map(pidx).values, s2.country.map(ci).values, (s2.year - 1990).values), s2.best.values)
assert (L.sum(1) == Mx).all(), 'GED pair-year sums differ from the shipped pair panel'
assert (L.sum(0) == D).all(), 'GED country-year sums differ from the panel death columns'
print('[raw] GED pair-year sums equal the shipped pair panel in every cell, and GED country-year sums equal the panel death columns in every cell 1990-2024')
athome = L[np.arange(NP), home, :].sum(); print(f'[raw] share of deaths 1990-2024 that GED locates in the pair\'s home country: {athome / L.sum():.4f} ({L.sum() - athome} deaths elsewhere)')

dy = pd.read_csv(f'{raw}/Dyadic_v26_1.csv', usecols=['dyad_id', 'year', 'intensity_level'])
fdy = dy.groupby('dyad_id').year.min()
assert set(pairs) <= set(fdy.index)
gy = sb.groupby(['dyad_new_id', 'year']).best.sum(); act = set(gy[gy >= 25].index); dk = set(zip(dy[dy.year >= 1989].dyad_id, dy[dy.year >= 1989].year))
print(f'[raw] Dyadic 26.1: {len(dy)} pair-years, {dy.dyad_id.nunique()} pairs, {dy.year.min()}-{dy.year.max()}; pair-years from 1989 on: {len(dk)}; GED pair-years with >= 25 deaths: {len(act)}; the two sets are identical: {dk == act}')

# ---------------- first25
ge = M.values >= 25; assert ge.any(1).all()
f_strict = PY[ge.argmax(1)]
f_len = np.where((M[1989].values > 0) | (M[1990].values > 0), 1989, f_strict)
f_len91 = np.where((M[1990].values > 0) | (M[1991].values > 0), 1989, f_strict)
f_dy = fdy.reindex(pairs).values.astype(int)
F25 = {'strict': f_strict, 'lenient': f_len, 'lenient91': f_len91, 'dyadic': f_dy}
print(f'[first25] Dyadic first year before 1989: {(f_dy < 1989).sum()} pairs; equal to the panel-strict year: {(f_dy == f_strict).sum()}; other: {((f_dy >= 1989) & (f_dy != f_strict)).sum()}')
def pre_deaths(f): return np.array([Mx[i, :max(0, min(NY, f[i] - 1990))].sum() for i in range(NP)])
for k, f in F25.items():
    pre = pre_deaths(f)
    print(f'[first25] {k:9s}: pairs with deaths in 1990-2024 before first25: {(pre > 0).sum()}, such deaths {pre.sum()}; pairs treated differently from dyadic: {((pre > 0) != (pre_deaths(f_dy) > 0)).sum()}')
# which pairs separate strict / lenient from the exact rule
pre_s, pre_l, pre_d = pre_deaths(f_strict), pre_deaths(f_len), pre_deaths(f_dy)
print('[first25] pairs hidden for some years under strict but established before 1989 in the Dyadic file:')
for i in np.where((pre_s > 0) & (pre_d == 0))[0]: print(f'     {pairs[i]:6d} {names.iloc[i][:60]:60s} dyadic first year {f_dy[i]}, panel-strict {f_strict[i]}, deaths before {pre_s[i]}')
print('[first25] pairs that lenient treats as established from the start but the Dyadic file first lists in 1989 or later (their early deaths are look-ahead that lenient leaves in):')
for i in np.where((pre_l == 0) & (pre_d > 0))[0]: print(f'     {pairs[i]:6d} {names.iloc[i][:60]:60s} dyadic first year {f_dy[i]}, deaths before {pre_d[i]}')

# ---------------- hidden deaths by country-year and vintage
def hid(f, loc):
    H = np.zeros((C, NY, NY), dtype=int)
    for ti in range(NY):
        hidden = f > YRS[ti]
        if not hidden.any(): continue
        if loc == 'home':
            tmp = np.zeros((C, NY), dtype=int); np.add.at(tmp, home[hidden], Mx[hidden])
        else:
            tmp = L[hidden].sum(0)
        tmp[:, ti + 1:] = 0; H[:, :, ti] = tmp
    return H

save = dict(countries=np.array(countries), years=YRS, D=D, pairs=pairs, pair_names=np.array([str(x) for x in names.values], dtype='U'), M=Mx, home=home, L=L)
ti = np.arange(NY)
for k, f in F25.items():
    save[f'first25_{k}'] = f
    for loc in ['home', 'ged']:
        H = hid(f, loc); neg = (H > D[:, :, None])
        Dc = np.maximum(0, D[:, :, None] - H)
        save[f'{loc}_{k}'] = Dc
        diag = (D - Dc[:, ti, ti])
        print(f'[build] location {loc:4s} first25 {k:9s}: country-year-vintage cells where the hidden deaths exceed the panel count (cleaned count set to 0): {int(neg.sum())}, in {int(neg.any(2).sum())} country-years; '
              f'country-years whose own-year count changes at its own vintage: {(diag > 0).sum()} (deaths removed {diag.sum()})')
        if loc == 'ged': assert not neg.any()
np.savez_compressed(out, **save)
print('written', out)

# ---------------- how far the home rule is from the event locations, for the hidden pair-years
for k in ['strict', 'dyadic']:
    f = F25[k]; tot = 0; away = 0; rows = []
    for i in range(NP):
        for yi in range(NY):
            if YRS[yi] < f[i] and Mx[i, yi] > 0:
                tot += Mx[i, yi]; a = Mx[i, yi] - L[i, home[i], yi]; away += a
                if a > 0: rows.append((pairs[i], names.iloc[i][:55], YRS[yi], Mx[i, yi], a, ', '.join(f'{countries[c]} {L[i, c, yi]}' for c in np.where(L[i, :, yi] > 0)[0] if c != home[i])))
    print(f'[location] first25 {k}: deaths 1990-2024 recorded before the pair\'s first25: {tot}; GED locates {away} of them outside the home country ({len(rows)} pair-years)')
    if k == 'dyadic':
        for r in rows: print('     ', r)
