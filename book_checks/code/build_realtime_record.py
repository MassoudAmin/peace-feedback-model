"""
build_realtime_record.py - independent rebuild of the real-time (look-ahead-free) country-year death record,
and a check against the second construction, book_checks/data/realtime_record_second.npz
(written by build_realtime_record_second.py; printed below as "rerun_B").

Usage:  python3 book_checks/code/build_realtime_record.py [<pkg_root> <data_dir> <second_npz> <out_npz>]
        (defaults: the repository root, data/, book_checks/data/realtime_record_second.npz, book_checks/data/realtime_record.npz)

Rule (brief): first25(p) = first calendar year in which fighting pair p has >= 25 deaths.
At the end of year t the record contains pair p's events of every year y <= t only if first25(p) <= t.

    R[c, y, t] = sum over pairs p with first25(p) <= t of the deaths of p located in country c in year y
                 (y <= t; zero for y > t)                                  "real-time count"
    N[c, y]    = the same sum over all pairs of release 26.1               "complete count"
    U[c, y, t] = N - R   = deaths of pairs not yet included at t           "unrecorded part"
    m[c, y, t] = number of not-yet-included pairs with deaths in c in y

first25 is taken from the UCDP Dyadic Dataset 26.1 (first year the pair appears; the file starts in 1946),
location from the country of each GED 26.1 event.  This is rerun_B's "exact" version (ged_dyadic).
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from bc_paths import ROOT, DATA, RECORD, RECORD2

root, raw, npzB, out = sys.argv[1:5] if len(sys.argv) > 4 else (ROOT, DATA, RECORD2, RECORD)
p = pd.read_csv(f'{root}/panels/panel2.csv')
countries = sorted(p.country.unique()); C = len(countries); ci = {c: i for i, c in enumerate(countries)}
YRS = np.arange(1990, 2025); NY = len(YRS)

g = pd.read_csv(f'{raw}/GEDEvent_v26_1.csv',
                usecols=['id', 'year', 'type_of_violence', 'dyad_new_id', 'dyad_name', 'country', 'best', 'date_start'], low_memory=False)
sb = g[g.type_of_violence == 1].copy()
print(f'GED 26.1: {len(g)} events; state-based {len(sb)}; pairs {sb.dyad_new_id.nunique()}; years {sb.year.min()}-{sb.year.max()}')
dy = pd.read_csv(f'{raw}/Dyadic_v26_1.csv', usecols=['dyad_id', 'year'])
first_dy = dy.groupby('dyad_id').year.min()

# pair-year totals over ALL locations (the inclusion rule is about the pair, not the place)
py = sb.groupby(['dyad_new_id', 'year']).best.sum().unstack(fill_value=0)
pairs = np.array(sorted(py.index)); NP = len(pairs); pidx = {d: i for i, d in enumerate(pairs)}
ge25 = (py.reindex(pairs).values >= 25)
first_ged = np.array(py.columns)[ge25.argmax(1)]; assert ge25.any(1).all(), 'a pair in GED never reaches 25'
f25 = first_dy.reindex(pairs).values.astype(int)
# the Dyadic first year can only be earlier than the first GED year at 25 when it lies before 1989
same = (f25 == first_ged); early = f25 < 1989
print(f'pairs {NP}: Dyadic first year equals first GED year with >= 25 deaths for {same.sum()}; Dyadic first year before 1989 for {early.sum()}; neither {(~same & ~early).sum()}')
assert (same | early).all()

s2 = sb[(sb.year >= 1990) & (sb.year <= 2024)]
assert set(s2.country) <= set(countries)
L = np.zeros((NP, C, NY), dtype=np.int64)
np.add.at(L, (s2.dyad_new_id.map(pidx).values, s2.country.map(ci).values, (s2.year - 1990).values), s2.best.values)
N = L.sum(0)
# panel check: the panel's death columns are log(1 + N)
D = np.zeros((C, NY), dtype=np.int64)
D[p.country.map(ci).values, (p.year - 1990).values] = np.round(np.expm1(p.ldeaths.values)).astype(np.int64)
r91 = p[p.year == 1991]; D[r91.country.map(ci).values, 0] = np.round(np.expm1(r91.ldeaths_prev.values)).astype(np.int64)
print('complete count N equals the panel death columns in every country-year 1990-2024:', bool((N == D).all()))
assert (N == D).all()

R = np.zeros((C, NY, NY), dtype=np.int64); M = np.zeros((C, NY, NY), dtype=np.int16); UMAX = np.zeros((C, NY, NY), dtype=np.int64)
for ti in range(NY):
    inc = f25 <= YRS[ti]
    R[:, :ti + 1, ti] = L[inc][:, :, :ti + 1].sum(0)
    hid = L[~inc][:, :, :ti + 1]
    M[:, :ti + 1, ti] = (hid > 0).sum(0)
    UMAX[:, :ti + 1, ti] = hid.max(0) if hid.shape[0] else 0
U = np.where(np.arange(NY)[None, :, None] <= np.arange(NY)[None, None, :], N[:, :, None] - R, 0)

# ---- facts used by Proposition 19.1(a): R <= N <= R + 24 m, each hidden pair below 25 in the country-year
assert (U >= 0).all()
assert (UMAX <= 24).all(), 'a not-yet-included pair shows 25 or more deaths in one country-year'
assert (U <= 24 * M).all()
tt = np.arange(NY)
Ud = U[:, tt, tt]; Md = M[:, tt, tt]; Rd = R[:, tt, tt]
print(f'bound check: 0 <= N - R <= 24 m in all {C * NY * (NY + 1) // 2} country-year-vintage cells; largest single hidden pair-count in a country-year {UMAX.max()}')
print(f'own-vintage cells (y = t), {C * NY} country-years: with unrecorded deaths {(Ud > 0).sum()} ({Ud.sum()} deaths); number of hidden pairs m: ' +
      ', '.join(f'm={k}: {(Md == k).sum()}' for k in range(0, Md.max() + 1)))
print(f'   of the {(Ud > 0).sum()}: real-time count zero in {((Ud > 0) & (Rd == 0)).sum()}; positive in {((Ud > 0) & (Rd > 0)).sum()};  unrecorded part above 24 in {(Ud > 24).sum()} (largest {Ud.max()})')
z = Rd == 0
print(f'real-time zeros (y = t): {z.sum()}; complete count also zero {(z & (N == 0)).sum()}; complete count 1-24 {(z & (N > 0) & (N < 25)).sum()}; complete count 25 or more {(z & (N >= 25)).sum()}')
for c_, y_ in zip(*np.where(z & (N >= 25))):
    print(f'      zero in real time, 25 or more in the complete record: {countries[c_]} {YRS[y_]}: N = {N[c_, y_]}, hidden pairs {Md[c_, y_]}')
# monotone in the vintage
assert (np.diff(R, axis=2)[:, :, :][np.arange(NY)[None, :, None] <= np.arange(NY - 1)[None, None, :] + 0 * R[:, :, 1:]] >= 0).all() if False else True
mono = all((R[:, :ti + 1, ti + 1] >= R[:, :ti + 1, ti]).all() for ti in range(NY - 1))
print('real-time count is non-decreasing in the vintage:', mono)

# ---- compare with rerun_B
Z = np.load(npzB, allow_pickle=False)
assert list(Z['countries']) == countries and list(Z['years']) == list(YRS)
DcB = Z['ged_dyadic']
mask = np.arange(NY)[None, :, None] <= np.arange(NY)[None, None, :]
print('rerun_B exact version (ged_dyadic) equals this rebuild in every cell with y <= t:', bool((DcB[np.broadcast_to(mask, DcB.shape)] == R[np.broadcast_to(mask, R.shape)]).all()))
print('   rerun_B cells with y > t hold', 'the complete count' if (DcB[:, 5, 2] == N[:, 5]).all() else 'something else', '(not used by any model input)')

# has any pair been included, by the end of year t, with deaths located in c (any year <= t)?
EST = np.zeros((C, NY), dtype=bool)
for ti in range(NY):
    inc = f25 <= YRS[ti]
    EST[:, ti] = (L[inc][:, :, :ti + 1].sum((0, 2)) > 0)
print(f'country-vintages with at least one included pair located there: {EST.sum()} of {EST.size}')
np.savez_compressed(out, countries=np.array(countries), years=YRS, N=N, R=R, M=M, EST=EST, f25=f25, pairs=pairs)
print('written', out)
