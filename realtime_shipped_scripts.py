"""realtime_shipped_scripts.py
Reruns the shipped scripts that read the yearly death counts, unchanged, on the death record as released.

For each version of the inputs (code/realtime_lib.py) the script builds a scratch copy of the package
in which only two files differ:
  panels/panel2.csv           ldeaths and ldeaths_prev replaced by the counts of year t and t-1 as known in year t
  panels/pair_year_panel.csv  pair-years before the pair's first 25-death year removed (rule versions)
and runs, from that copy, the shipped
  table_11_2_from_panels.py  robustness_checks.py  trust_pair_from_panels.py  trust_forecast_check.py
  two_more_equations.py      coupled_system.py     behavior_reproduction.py
The outcomes, the at-risk sample and every other column are as shipped. The output of each run is
written to outputs/realtime_<script>_<version>.txt, and the lines that differ from the run on
release 26.1 are printed. A last block counts the new conflicts that follow a year with zero
recorded deaths, in release 26.1 and in the record as released.

Usage, from the package root:  python3 code/realtime_shipped_scripts.py [version ...]
(default: recorded dyadic vintage)
"""
import os, sys, shutil, subprocess, tempfile, difflib
import numpy as np, pandas as pd
sys.path.insert(0, 'code'); import realtime_lib as rl
SCRIPTS = ['table_11_2_from_panels', 'robustness_checks', 'trust_pair_from_panels', 'trust_forecast_check', 'two_more_equations', 'coupled_system', 'behavior_reproduction']
versions = sys.argv[1:] or ['recorded', 'dyadic', 'vintage']
root = os.getcwd(); out = {}
for v in versions:
    tmp = tempfile.mkdtemp(prefix=f'pkg_{v}_'); os.symlink(os.path.join(root, 'code'), os.path.join(tmp, 'code')); os.makedirs(os.path.join(tmp, 'panels')); os.makedirs(os.path.join(tmp, 'outputs'))
    for f in os.listdir('panels'):
        if f not in ('panel2.csv', 'pair_year_panel.csv', 'monthly_panel.csv'): os.symlink(os.path.join(root, 'panels', f), os.path.join(tmp, 'panels', f))
    rl.panel(v).to_csv(os.path.join(tmp, 'panels', 'panel2.csv'), index=False)
    pp = pd.read_csv('panels/pair_year_panel.csv')
    if v != 'recorded':
        key = 'first25_' + (v if v in ('strict', 'lenient') else 'dyadic')
        first = pd.read_csv('panels/pair_country_year.csv').groupby('dyad_new_id')[key].first()
        n0 = len(pp); pp = pp[pp.year >= pp.dyad_new_id.map(first)]
        print(f'[{v}] pair-year panel: {n0 - len(pp)} of {n0} rows are before the pair\'s first 25-death year and are removed')
    pp.to_csv(os.path.join(tmp, 'panels', 'pair_year_panel.csv'), index=False)
    for s in SCRIPTS:
        r = subprocess.run([sys.executable, f'code/{s}.py'], cwd=tmp, capture_output=True, text=True, env=dict(os.environ, PYTHONWARNINGS='ignore'))
        out[v, s] = r.stdout
        open(f'outputs/realtime_{s}_{v}.txt', 'w').write(r.stdout)
        if r.returncode: print(f'[{v}] {s} failed: {r.stderr[-300:]}')
    shutil.rmtree(tmp)
for s in SCRIPTS:
    if ('recorded', s) in out:
        same = open(f'outputs/{s}_output.txt').read().strip() == out['recorded', s].strip() if os.path.exists(f'outputs/{s}_output.txt') else None
        print(f'\n=== {s}.py: run on release 26.1 inputs ' + ('equals the recorded output of the package' if same else 'differs from the recorded output of the package in the lines listed in README_additions.md (numerical noise of the libraries, or the monthly block that needs the monthly panel)'))
    for v in versions:
        if v == 'recorded' or ('recorded', s) not in out: continue
        a, b = out['recorded', s].splitlines(), out[v, s].splitlines()
        d = [l for l in difflib.unified_diff(a, b, lineterm='', n=0) if not l.startswith(('---', '+++', '@@'))]
        print(f'--- {s}.py, {v}: {len([l for l in d if l.startswith("+")])} lines differ from the run on release 26.1 (- release 26.1, + {v})')
        for l in d: print('   ' + l)

# ---------------------------------------------------------------- new conflicts that follow a year with zero recorded deaths
print('\n=== New conflicts that follow a year with zero recorded deaths (yearly panel; the count of behavior_reproduction.py)')
print('A new conflict is a country-year at 25 or more deaths after two years below 25 in release 26.1 (for 1991 the year 1990 stands for both, as in behavior_reproduction.py).')
print('"Silent" means zero recorded deaths in the year before, as the record stood at the end of that year.')
rel = pd.read_csv('panels/deaths_by_release.csv'); pc = pd.read_csv('panels/pair_country_year.csv'); cs = rl.countries()
y26 = rel.pivot(index='country', columns='year', values='r26_1').reindex(cs)
def prev_as_known(version):
    """Deaths of each country-year as the record stood at the end of that same year."""
    if version == 'recorded': return y26
    key = 'first25_' + (version if version in ('strict', 'lenient') else 'dyadic')
    pre = pc[pc.year < pc[key]].groupby(['country', 'year']).best.sum().unstack(fill_value=0).reindex(index=cs, columns=y26.columns, fill_value=0)
    out = y26 - pre
    if version == 'vintage':                                                    # the release whose last data year is the year itself
        for yr, col in rl.REL.items():
            r = rel[rel.year == yr].set_index('country')[col].reindex(cs)
            if yr in rl.NO_SYRIA: r['Syria'] = out.loc['Syria', yr]
            out[yr] = r
    return out
for lo, hi, lab in [(1991, 2020, 'first year 1991-2020 (the 113 of the book)'), (1991, 2024, 'first year 1991-2024'), (2016, 2024, 'first year 2016-2024 (the year before has a release as published)')]:
    line = f'{lab}: '
    for v in ['recorded', 'dyadic', 'strict', 'lenient', 'vintage']:
        K = prev_as_known(v); n = k = 0; names = []
        for c in cs:
            for yr in range(lo, hi + 1):
                p1 = yr - 1; p2 = max(yr - 2, 1990)
                if y26.loc[c, yr] >= 25 and y26.loc[c, p1] < 25 and y26.loc[c, p2] < 25:
                    n += 1; z = K.loc[c, p1] == 0; k += z
                    if z and y26.loc[c, p1] > 0: names.append(f'{c} {yr}')
        line += f'{v} {k} of {n} ({100 * k / n:.1f}%); '
        if v == 'dyadic' and lo == 1991 and hi == 2020: keep = names
    print(line)
print('New conflicts of 1991-2020 that follow a year with recorded deaths in release 26.1 and none in the record as it stood (rule, Dyadic): ' + '; '.join(keep))
