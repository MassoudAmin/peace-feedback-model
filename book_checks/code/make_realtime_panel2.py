"""Cross-check for Check 1: write a copy of panels/panel2.csv whose death columns hold the real-time series,
so that the package's own scripts can be run on it without any change to the code.
Usage: python3 book_checks/code/make_realtime_panel2.py [<pkg_root> <inputs_npz> <scenario key> <out_csv>]
       (defaults: the repository root, book_checks/data/realtime_record_second.npz, ged_dyadic,
        book_checks/work/realtime_pkg/panels/panel2.csv; package_scores_realtime.py reads that copy)
ldeaths[c, t] = log1p(deaths of year t as seen at the end of year t); ldeaths_prev[c, t] = log1p(deaths of t-1 as seen at the end of t).
Every other column is untouched. (The package's models take y[t-1] as the previous row's ldeaths, so in this
cross-check y[t-1] is the count as seen at the end of t-1, not at the end of t.)
"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bc_paths import ROOT, RECORD2, WORK
root, inp, key, out = sys.argv[1:5] if len(sys.argv) > 4 else (ROOT, RECORD2, 'ged_dyadic', os.path.join(WORK, 'realtime_pkg', 'panels', 'panel2.csv'))
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
Z = np.load(inp, allow_pickle=False); Dc = Z[key]; ci = {c: i for i, c in enumerate(Z['countries'])}
p = pd.read_csv(f'{root}/panels/panel2.csv')
c = p.country.map(ci).values; t = (p.year - 1990).values
old = p.ldeaths.values.copy(); oldp = p.ldeaths_prev.values.copy()
p['ldeaths'] = np.log1p(Dc[c, t, t].astype(float)); p['ldeaths_prev'] = np.log1p(Dc[c, t - 1, t].astype(float))
print(f'{key}: rows {len(p)}; ldeaths changed in {int((~np.isclose(old, p.ldeaths)).sum())}; ldeaths_prev changed in {int((~np.isclose(oldp, p.ldeaths_prev)).sum())}')
p.to_csv(out, index=False)
