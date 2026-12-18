"""silence_realtime.py
The count of war onsets preceded by months with zero recorded deaths (eleven of nineteen; Table C.1),
in release 26.1 and in the record as released.

code/silence_sensitivity.py counts, for each onset, the recorded deaths of the six months before the
onset month in release 26.1. Some of those deaths were entered only after the fighting pair reached
25 deaths in a calendar year, which is at or after the onset. Here the same count is taken on the
record as it stood in the month before the onset (code/realtime_monthly_lib.py). The onsets
themselves, which are outcomes, are defined on release 26.1 exactly as in silence_sensitivity.py.

The first column of the table reproduces outputs/silence_sensitivity_output.txt from the shipped
monthly panel; the next two give the silent count under the monthly rule and under the lenient
calendar-year rule. With the record as released the silence can only be equal or greater.

Reads panels/monthly_panel_ucdp.csv and panels/pre_entry_events.csv.
Run from the package root:  python3 code/silence_realtime.py
"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, 'code'); import realtime_monthly_lib as ml
K = {r: ml.Known(r) for r in ['recorded', 'month', 'year']}
cs = K['recorded'].countries; months = K['recorded'].months; N = months.index('2025-12') + 1          # silence_sensitivity.py stops at December 2025
def cm(kinds): return K['recorded'].series(kinds)[:, :N]
cm_sb, cm_all = cm(['sb']), cm(['sb', 'ns', 'os'])
def find(v_all, quiet_months, quiet, thr12, first, one_per_country=True):
    out = []
    for c in range(len(cs)):
        v = v_all[c]; t = quiet_months
        while t < len(v) - 12:
            if v[t - quiet_months:t].max() < quiet and v[t:t + 12].sum() >= thr12 and v[t] >= first:
                out.append((c, t))
                if one_per_country: break
                t += 12
            else: t += 1
    return out
def prior(rule, kinds, c, t, win):
    """Deaths in the win months before month t as on record in month t-1."""
    return K[rule].record_at(kinds, t - 1)[c, t - win:t].sum()
def row(label, onset_kinds, sil_kinds, qm=24, quiet=25, thr12=1000, first=25, win=6, one=True, show=False):
    on = find(cm(onset_kinds), qm, quiet, thr12, first, one)
    cnt = {r: sum(prior(r, sil_kinds, c, t, win) == 0 for c, t in on) for r in K}
    print(f'{label:78s} onsets {len(on):3d}   silent: release 26.1 {cnt["recorded"]:3d} ({cnt["recorded"] / len(on):.2f})   as released, monthly rule {cnt["month"]:3d} ({cnt["month"] / len(on):.2f})   calendar-year rule {cnt["year"]:3d} ({cnt["year"] / len(on):.2f})')
    if show:
        print(f"   {'country':24s} {'onset':8s} deaths in the six months before:  release 26.1   monthly rule   calendar-year rule")
        for c, t in on: print(f'   {cs[c]:24s} {months[t]:8s} {int(prior("recorded", sil_kinds, c, t, win)):40d} {int(prior("month", sil_kinds, c, t, win)):14d} {int(prior("year", sil_kinds, c, t, win)):20d}')
    return on
SB, ALL = ['sb'], ['sb', 'ns', 'os']
row('BASELINE: state-based, quiet 24 mo <25, floor 25, >=1000 in 12 mo, silence 6 mo', SB, SB, show=True)
print()
row('silence window 3 months', SB, SB, win=3)
row('silence window 12 months', SB, SB, win=12)
row('silence window 24 months (= the quiet window itself)', SB, SB, win=24)
row('quiet window 12 months', SB, SB, qm=12)
row('quiet window 36 months', SB, SB, qm=36)
row('floor 5 (quiet <5, first month >=5)', SB, SB, quiet=5, first=5)
row('floor 50', SB, SB, quiet=50, first=50)
row('floor 100', SB, SB, quiet=100, first=100)
row('war threshold 500 in 12 months', SB, SB, thr12=500)
row('war threshold 2000 in 12 months', SB, SB, thr12=2000)
row('conflict onset: quiet <5, >=300 in 12 mo, first >=25 (food3 second definition)', SB, SB, quiet=5, thr12=300)
row('all onsets per country (not only the first)', SB, SB, one=False)
row('silence judged on ALL violence types (non-state + one-sided counted)', SB, ALL)
row('onset AND silence on all violence types', ALL, ALL)
row('all types, silence 12 months', ALL, ALL, win=12)
def wilson(k, n):
    z = 1.96; p = k / n; den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den; return 100 * (c - h), 100 * (c + h)
print('\nWilson 95 percent intervals for the baseline share: ' + '; '.join(f'{k} of 19: {wilson(k, 19)[0]:.0f} to {wilson(k, 19)[1]:.0f} percent' for k in (11, 12, 13, 14, 15)))
