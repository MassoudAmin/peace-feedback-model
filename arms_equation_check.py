"""arms_equation_check.py
The arms equation of code/two_more_equations.py, checked for the influence of single observations.

    mil[t+1] - mil[t] = g_i - m mil[t] + k nbr[t] + c v[t]        (country constants g_i; fitted on changes 1991-2020)

    m restraint, k reaction to the mean military burden of land neighbors, v log(1 + battle deaths).

Steps
  1. the shipped estimate, with the shipped bootstrap (500 resamples of countries, same seed);
  2. leave one observation out, exactly, for all country-years (the within estimator's leverage and
     the change in m and k when the row is dropped);
  3. leave one country out, for all countries;
  4. the estimate without Kuwait 1991 (117 percent of GDP in the year of the Gulf War, 32 in 1992),
     without Kuwait, and without every country-year above 20 percent of GDP, each with the same bootstrap;
  5. cross-checks that do not rest on single rows: a median regression and a Huber robust regression
     on the same within-country deviations;
  6. the arms row of code/coupled_system.py, whose sample needs a reserves figure;
  7. the neighbor mean. panels/borders.csv lists each border once (320 pairs, the alphabetically
     earlier country in the first column). two_more_equations.py reads the first column as the
     country and the second as its neighbors, so each country is given only the neighbors that
     follow it in the alphabet, and a country with none drops out. precursor_pathways.py and
     within_country.py read the list in both directions. The fit is repeated with both directions.
The death input (violence at home) is also replaced by the as-released count, to show that the
look-ahead in the death record does not move this equation.

Reads panels/panel2.csv, panels/panel4.csv, panels/borders.csv (and the realtime panels for the last line).
Run from the package root:  python3 code/arms_equation_check.py
"""
import sys, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
import statsmodels.api as sm
XS = ['mil', 'nbr', 'ldeaths']

def build(p, both=False, drop_pairs=()):
    """The regression table of two_more_equations.py. both=True reads the border list in both directions."""
    r = pd.read_csv('panels/panel4.csv')[['country', 'year', 'res_mo']]; b = pd.read_csv('panels/borders.csv')
    for a_, b_ in drop_pairs: b = b[~(((b.country == a_) & (b.neighbour == b_)) | ((b.country == b_) & (b.neighbour == a_)))]
    if both: b = pd.concat([b, b.rename(columns={'country': 'neighbour', 'neighbour': 'country'})]).drop_duplicates()
    m = p.merge(b, on='country').merge(p.rename(columns={'country': 'neighbour', 'mil': 'nmil'})[['neighbour', 'year', 'nmil']], on=['neighbour', 'year'])
    nbr = m.groupby(['country', 'year']).nmil.mean().rename('nbr').reset_index()
    d = p.merge(nbr, on=['country', 'year'], how='left').merge(r, on=['country', 'year'], how='left').sort_values(['country', 'year'])
    nx = d[['country', 'year', 'mil', 'res_mo']].copy(); nx['year'] -= 1
    d = d.merge(nx.rename(columns={'mil': 'mil1', 'res_mo': 'res1'}), on=['country', 'year'], how='left')
    d['dmil'] = d.mil1 - d.mil; d['dres'] = d.res1 - d.res_mo
    return d
def fit(df, y='dmil', xs=XS):
    df = df.dropna(subset=[y] + xs); g = df.groupby('country')
    Yd = df[y] - g[y].transform('mean'); Xd = df[xs] - g[xs].transform('mean')
    return np.linalg.lstsq(Xd.values, Yd.values, rcond=None)[0], df
def boot(used, n=500, seed=20261112):
    rng = np.random.default_rng(seed); cs = used.country.unique(); out = []
    for _ in range(n):
        pick = rng.choice(cs, len(cs)); out.append(fit(pd.concat([used[used.country == c].assign(country=f'{c}_{i}') for i, c in enumerate(pick)]))[0])
    return np.array(out)
def report(label, tr):
    beta, used = fit(tr); B = boot(used); lo, hi = np.percentile(B, [2.5, 97.5], axis=0); m_, k_ = -B[:, 0], B[:, 1]
    print(f'{label:58s} n {len(used):4d}, {used.country.nunique():3d} countries: restraint m {-beta[0]:.3f} ({-hi[0]:.3f} to {-lo[0]:.3f}); reaction k {beta[1]:+.3f} ({lo[1]:+.3f} to {hi[1]:+.3f}); '
          f'violence {beta[2]:+.3f} ({lo[2]:+.3f} to {hi[2]:+.3f}); m > k in {100 * np.mean(m_ > k_):.0f}%, k > 0 in {100 * np.mean(k_ > 0):.0f}%, m > 0 in {100 * np.mean(m_ > 0):.0f}% of resamples')
    return beta, used

def heldout(label, trn, full):
    """Held-out changes 2021-2024, as in two_more_equations.py."""
    b_, u_ = fit(trn); cs_ = u_.country.unique(); te = full[(full.year >= 2020) & (full.year <= 2023)].dropna(subset=['dmil'] + XS); te = te[te.country.isin(cs_)]
    mu = u_.groupby('country')[['dmil'] + XS].mean(); pred = mu.loc[te.country, 'dmil'].values + ((te[XS].values - mu.loc[te.country, XS].values) @ b_)
    e1 = np.mean((te.dmil.values - pred) ** 2); e0 = np.mean((te.dmil.values - mu.loc[te.country, 'dmil'].values) ** 2)
    print(f'   {label}: held-out changes 2021-2024, {len(te)} country-years; squared error {e1:.3f} against {e0:.3f} for no change beyond the country mean ({100 * (1 - e1 / e0):+.0f} percent)')

p = pd.read_csv('panels/panel2.csv')[['country', 'year', 'mil', 'ldeaths']]
d = build(p); tr = d[d.year <= 2019]
print('== 1. As shipped (two_more_equations.py prints restraint 0.660, -0.742 to -0.072 on own spending; reaction +0.072, -0.025 to +0.291)')
beta, used = report('all country-years', tr)

# ---------------------------------------------------------------- 2. leave one observation out (exact)
g = used.groupby('country'); X = (used[XS] - g[XS].transform('mean')).values; y = (used.dmil - g.dmil.transform('mean')).values
XtXi = np.linalg.inv(X.T @ X); e = y - X @ beta; h = 1 / g.dmil.transform('size').values + np.einsum('ij,jk,ik->i', X, XtXi, X)
dfb = (X @ XtXi) * (e / (1 - h))[:, None]                                    # beta(all) - beta(without row i)
u = used.assign(lev=h, m_without=-(beta[0] - dfb[:, 0]), k_without=beta[1] - dfb[:, 1])
print('\n== 2. Leave one observation out: all', len(u), 'rows. Range of restraint m without one row: %.3f to %.3f; of reaction k: %+.3f to %+.3f' % (u.m_without.min(), u.m_without.max(), u.k_without.min(), u.k_without.max()))
print('   rows that move restraint by more than 0.02 or reaction by more than 0.01 when dropped:')
big = u[(np.abs(u.m_without + beta[0]) > 0.02) | (np.abs(u.k_without - beta[1]) > 0.01)].sort_values('m_without')
print('   ' + f"{'country':24s} year   mil[t]  mil[t+1]  neighbors  leverage  m without  k without")
for r in big.itertuples(): print(f'   {r.country:24s} {r.year}  {r.mil:7.2f}  {r.mil1:8.2f}  {r.nbr:9.2f}  {r.lev:8.3f}  {r.m_without:9.3f}  {r.k_without:+9.3f}')
chk = fit(tr[~((tr.country == big.country.iloc[0]) & (tr.year == big.year.iloc[0]))])[0]
print(f'   check by refitting without {big.country.iloc[0]} {big.year.iloc[0]}: m {-chk[0]:.3f}, k {chk[1]:+.3f}')
print('   largest leverages: ' + '; '.join(f'{r.country} {r.year} {r.lev:.3f}' for r in u.sort_values('lev', ascending=False).head(6).itertuples()) + f'; median leverage {np.median(h):.4f}')
med = u[np.abs(u.m_without + beta[0]) <= 0.02]
print(f'   without the listed rows, no single row moves restraint by more than {np.abs(med.m_without + beta[0]).max():.3f} or reaction by more than {np.abs(med.k_without - beta[1]).max():.3f}')

# ---------------------------------------------------------------- 3. leave one country out
print('\n== 3. Leave one country out:', used.country.nunique(), 'countries')
loco = [(c, *fit(tr[tr.country != c])[0][:2]) for c in used.country.unique()]
L = pd.DataFrame(loco, columns=['country', 'b', 'k']); L['m'] = -L.b
print('   restraint m without one country: %.3f to %.3f; reaction k: %+.3f to %+.3f' % (L.m.min(), L.m.max(), L.k.min(), L.k.max()))
for r in L[(np.abs(L.m + beta[0]) > 0.02) | (np.abs(L.k - beta[1]) > 0.01)].sort_values('m').itertuples(): print(f'   without {r.country:24s} m {r.m:.3f}  k {r.k:+.3f}')
kw = tr[tr.country != 'Kuwait']; bk = fit(kw)[0]; loco2 = pd.DataFrame([(c, *fit(kw[kw.country != c])[0][:2]) for c in kw.dropna(subset=['dmil'] + XS).country.unique()], columns=['country', 'b', 'k'])
loco2['m'] = -loco2.b; lo_, hi_ = loco2.loc[loco2.m.idxmin()], loco2.loc[loco2.m.idxmax()]
print(f'   with Kuwait already out, leaving out one more country: m {lo_.m:.3f} (without {lo_.country}) to {hi_.m:.3f} (without {hi_.country}); k {loco2.k.min():+.3f} to {loco2.k.max():+.3f}')

# ---------------------------------------------------------------- 4. the estimate with and without Kuwait 1991
print('\n== 4. Kuwait. Military spending as a share of GDP, 1989-1995 rows of the panel:')
kk = p[(p.country == 'Kuwait') & (p.year <= 1996)]; print('   ' + '; '.join(f'{r.year}: {r.mil:.1f}' for r in kk.itertuples()))
nb = pd.read_csv('panels/borders.csv'); print('   land neighbors of Kuwait in panels/borders.csv:', sorted(nb[nb.country == 'Kuwait'].neighbour))
isk = (tr.country == 'Kuwait')
report('all country-years', tr)
report('without Kuwait 1991 (the row with mil = 117)', tr[~(isk & (tr.year == 1991))])
report('without Kuwait', tr[~isk])
tr2 = build(p[~((p.country == 'Kuwait') & (p.year == 1991))]); tr2 = tr2[tr2.year <= 2019]
report('Kuwait 1991 removed from the data (own rows and neighbors\' mean)', tr2)
report('without country-years above 20 percent of GDP', tr[(tr.mil <= 20) & (tr.mil1 <= 20)])
heldout('as shipped, all country-years', tr, d); heldout('as shipped, without Kuwait', tr[~isk], d[d.country != 'Kuwait'])
print(f'   country-years above 20 percent of GDP in the fitted sample: ' + '; '.join(f'{r.country} {r.year} ({r.mil:.0f})' for r in used[used.mil > 20].itertuples()))

# ---------------------------------------------------------------- 5. estimators that do not rest on single rows
print('\n== 5. Median and Huber regressions on the same within-country deviations (all country-years, Kuwait included)')
Xc = sm.add_constant(X)
q = sm.QuantReg(y, Xc).fit(q=0.5); hb = sm.RLM(y, Xc, M=sm.robust.norms.HuberT()).fit()
print(f'   median regression: restraint m {-q.params[1]:.3f} ({-q.conf_int()[1][1]:.3f} to {-q.conf_int()[1][0]:.3f}); reaction k {q.params[2]:+.3f} ({q.conf_int()[2][0]:+.3f} to {q.conf_int()[2][1]:+.3f}); violence {q.params[3]:+.3f}')
print(f'   Huber regression:  restraint m {-hb.params[1]:.3f} ({-hb.conf_int()[1][1]:.3f} to {-hb.conf_int()[1][0]:.3f}); reaction k {hb.params[2]:+.3f} ({hb.conf_int()[2][0]:+.3f} to {hb.conf_int()[2][1]:+.3f}); violence {hb.params[3]:+.3f}')
def boot_stat(used, f, n=500, seed=20261112):
    rng = np.random.default_rng(seed); cs = used.country.unique(); out = []
    for _ in range(n):
        s = pd.concat([used[used.country == c].assign(country=f'{c}_{i}') for i, c in enumerate(rng.choice(cs, len(cs)))])
        gg = s.groupby('country'); out.append(f((s[XS] - gg[XS].transform('mean')).values, (s.dmil - gg.dmil.transform('mean')).values))
    return np.percentile(np.array(out), [2.5, 97.5], axis=0)
lo, hi = boot_stat(used, lambda X_, y_: sm.QuantReg(y_, sm.add_constant(X_)).fit(q=0.5).params[1:3])
print(f'   median regression, intervals from 500 resamples of countries: restraint m {-q.params[1]:.3f} ({-hi[0]:.3f} to {-lo[0]:.3f}); reaction k {q.params[2]:+.3f} ({lo[1]:+.3f} to {hi[1]:+.3f})')

# ---------------------------------------------------------------- 6. the arms row of the coupled system
print('\n== 6. The arms row of coupled_system.py (the sample needs a reserves figure)')
V3 = ['ldeaths', 'mil', 'res_mo']; r4 = pd.read_csv('panels/panel4.csv')[['country', 'year', 'res_mo']]
c = p.merge(r4, on=['country', 'year']).dropna().sort_values(['country', 'year']); nx = c.copy(); nx['year'] -= 1
c = c.merge(nx.rename(columns={v: v + '1' for v in V3}), on=['country', 'year']); c = c[c.year <= 2019]
gg = c.groupby('country'); A = np.linalg.lstsq((c[V3] - gg[V3].transform('mean')).values, (c['mil1'] - gg['mil1'].transform('mean')).values, rcond=None)[0]
print(f'   {len(c)} country-years, {c.country.nunique()} countries: persistence of military spending {A[1]:.3f}, so restraint {1 - A[1]:.3f}')
print(f'   Kuwait rows in that sample: {sorted(c[c.country == "Kuwait"].year.tolist())[:8]} ... ; Kuwait 1990 or 1991 present: {bool(((c.country == "Kuwait") & c.year.isin([1990, 1991])).any())}; largest mil in the sample {c.mil.max():.1f} ({c.loc[c.mil.idxmax(), "country"]} {int(c.loc[c.mil.idxmax(), "year"])})')

# ---------------------------------------------------------------- 7. the neighbor mean read in both directions
print('\n== 7. The border list read in both directions (each country gets all its land neighbors)')
bl = pd.read_csv('panels/borders.csv'); fwd = set(zip(bl.country, bl.neighbour))
print(f'   panels/borders.csv: {len(bl)} rows; pairs listed in both directions: {sum((b_, a_) in fwd for a_, b_ in fwd)}; countries in the first column {bl.country.nunique()}, in either column {len(set(bl.country) | set(bl.neighbour))}')
print(f'   neighbors of Kuwait as two_more_equations.py reads the list: {sorted(bl[bl.country == "Kuwait"].neighbour)}; in both directions: {sorted(set(bl[bl.country == "Kuwait"].neighbour) | set(bl[bl.neighbour == "Kuwait"].country))}')
print('   the list has Iran - Kuwait, which share no land border; the fits below are given with and without that pair')
for lab, kwargs in [('both directions', dict(both=True)), ('both directions, Iran - Kuwait pair removed', dict(both=True, drop_pairs=[('Iran', 'Kuwait')]))]:
    db = build(p, **kwargs); trb = db[db.year <= 2019]
    report(f'{lab}: all country-years', trb)
    report(f'{lab}: without Kuwait 1991', trb[~((trb.country == 'Kuwait') & (trb.year == 1991))])
    report(f'{lab}: without Kuwait', trb[trb.country != 'Kuwait'])
    dbx = build(p[p.country != 'Kuwait'], **kwargs); trx = dbx[dbx.year <= 2019]
    report(f'{lab}: Kuwait out of the data (also as a neighbor)', trx)
    report(f'{lab}: without country-years above 20 percent of GDP', trb[(trb.mil <= 20) & (trb.mil1 <= 20)])
    bb, ub = fit(trb); gb = ub.groupby('country'); Xb = (ub[XS] - gb[XS].transform('mean')).values; yb = (ub.dmil - gb.dmil.transform('mean')).values
    qb = sm.QuantReg(yb, sm.add_constant(Xb)).fit(q=0.5); lo, hi = boot_stat(ub, lambda X_, y_: sm.QuantReg(y_, sm.add_constant(X_)).fit(q=0.5).params[1:3])
    print(f'   {lab}: median regression, all country-years: restraint m {-qb.params[1]:.3f} ({-hi[0]:.3f} to {-lo[0]:.3f}); reaction k {qb.params[2]:+.3f} ({lo[1]:+.3f} to {hi[1]:+.3f})')
    heldout(f'{lab}, all country-years', trb, db); heldout(f'{lab}, without Kuwait', trb[trb.country != 'Kuwait'], db[db.country != 'Kuwait'])

# ---------------------------------------------------------------- as-released death input
try:
    sys.path.insert(0, 'code'); import realtime_lib as rl
    print('\n== The same fit with violence at home taken from the death record as released (annual-release rule, Dyadic)')
    pr = rl.panel('dyadic')[['country', 'year', 'mil', 'ldeaths']]; dr = build(pr); trr = dr[dr.year <= 2019]
    report('all country-years, as-released deaths', trr); report('without Kuwait, as-released deaths', trr[trr.country != 'Kuwait'])
except Exception as ex:
    print('realtime panels not found:', ex)
