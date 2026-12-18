"""
resolution_limit.py - the resolution limit of the test design of Table 19.1: the smallest difference in mean test AUC
between two models scored on the same country-years that can be told from zero.

Usage:  python3 book_checks/code/resolution_limit.py [<pkg_root> <realtime_npz> <scores_npz> <results_json>]
        (defaults: the repository root, book_checks/data/realtime_record.npz, and in book_checks/outputs/
         realtime_observer_scores.npz and realtime_observer_results.json)

Standard results used:
  Hanley and McNeil (1982), Radiology 143:29-36: standard error of one AUC,
      SE^2 = [A(1-A) + (n_A - 1)(Q1 - A^2) + (n_N - 1)(Q2 - A^2)] / (n_A n_N),  Q1 = A/(2-A), Q2 = 2A^2/(1+A).
  Hanley and McNeil (1983), Radiology 148:839-843: two AUCs from the same cases,
      SE(A1 - A2)^2 = SE1^2 + SE2^2 - 2 rho SE1 SE2.
  DeLong, DeLong and Clarke-Pearson (1988), Biometrics 44:837-845: nonparametric covariance of correlated AUCs
      from the placements V10 (one per event row) and V01 (one per non-event row): S = S10/m + S01/n.
The statistic of Table 19.1 is the mean of four window AUCs. With windows treated as independent, its variance is
the sum of the four window variances divided by 16. The country bootstrap of realtime_observer.py makes no such assumption.
A difference is "told from zero" here when it exceeds 1.96 standard errors (two-sided 5 percent level).
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import observer_lib as o
from bc_paths import ROOT, RECORD, OUT

root, npz, scz, resj = sys.argv[1:5] if len(sys.argv) > 4 else (ROOT, RECORD, os.path.join(OUT, 'realtime_observer_scores.npz'), os.path.join(OUT, 'realtime_observer_results.json'))
d = o.load(root, npz); ON = d.ON; years = o.YEARS
Z = np.load(scz); R = json.load(open(resj)); boot = R['boot']['diffs']
TEs = [(years >= lo) & (years <= hi) for _, lo, hi in o.WIN]

print('== test design: rows at risk and onsets by window')
des = []
for (tr, lo, hi), TE in zip(o.WIN, TEs):
    m = TE[None, :] & ~np.isnan(ON); des.append((int(ON[m].sum()), int((ON[m] == 0).sum())))
    print(f'  {lo}-{hi}: {int(m.sum())} country-years at risk, {des[-1][0]} onsets, {des[-1][1]} without')
npos = sum(x[0] for x in des); nneg = sum(x[1] for x in des); print(f'  all four: {npos + nneg} country-years, {npos} onsets, {nneg} without')

print('\n== one AUC: Hanley-McNeil (1982) standard error, by window and for the mean of the four windows')
for nm, lab in [('rt_B', 'history alone'), ('rt_S', 'history + small violence'), ('rt_TKFp', 'package Tobit filter'), ('rt_I25', 'real-time observer')]:
    se = []; A_ = []; sd_ = []
    for wi, TE in enumerate(TEs):
        m = TE[None, :] & ~np.isnan(ON)
        A, _, va, _, _, mp, nn = o.delong_pair(Z[nm][wi], Z[nm][wi], ON, TE)
        se.append(o.hanley_mcneil_se(A, mp, nn)); A_.append(A); sd_.append(np.sqrt(va))
    hm = np.sqrt(np.sum(np.square(se))) / 4; dl = np.sqrt(np.sum(np.square(sd_))) / 4
    print(f'  {lab:28s} mean AUC {np.mean(A_):.4f}; Hanley-McNeil SE by window ' + ', '.join(f'{x:.3f}' for x in se) + f'; of the mean {hm:.4f}; DeLong SE of the mean {dl:.4f}; 95% half-width {1.96 * hm:.3f} (HM), {1.96 * dl:.3f} (DeLong)')
A = 0.85; print(f'  for reference, one pooled sample with {npos} onsets and {nneg} without at AUC {A}: Hanley-McNeil SE {o.hanley_mcneil_se(A, npos, nneg):.4f}')
print(f'  two unrelated models (rho = 0) at that SE: 1.96 * sqrt(2) * SE = {1.96 * np.sqrt(2) * o.hanley_mcneil_se(A, npos, nneg):.3f}')

def compare(a, b, label, key=None):
    va_, vb_, cv_, dA = [], [], [], []
    for wi, TE in enumerate(TEs):
        Aa, Ab, va, vb, cab, mp, nn = o.delong_pair(Z[a][wi], Z[b][wi], ON, TE)
        va_.append(va); vb_.append(vb); cv_.append(cab); dA.append(Aa - Ab)
    var = (np.sum(va_) + np.sum(vb_) - 2 * np.sum(cv_)) / 16; se = np.sqrt(max(var, 0)); dif = np.mean(dA)
    rho = np.sum(cv_) / np.sqrt(np.sum(va_) * np.sum(vb_))
    bsd = boot[key]['sd'] if key and key in boot else float('nan'); bci = boot[key]['ci'] if key and key in boot else [float('nan')] * 2
    z = dif / se if se > 0 else float('nan')
    clears_d = abs(dif) > 1.96 * se; clears_b = (bci[0] > 0) or (bci[1] < 0)
    print(f'  {label:62s} {dif:+.4f} | DeLong SE {se:.4f}, rho {rho:.2f}, limit {1.96 * se:.3f}, z {z:+.2f} {"CLEARS" if clears_d else "below "} | bootstrap sd {bsd:.4f}, limit {1.96 * bsd:.3f}, interval {bci[0]:+.3f} to {bci[1]:+.3f} {"CLEARS" if clears_b else "below "}')
    return dict(label=label, diff=float(dif), delong_se=float(se), rho=float(rho), delong_limit=float(1.96 * se), boot_sd=float(bsd), boot_limit=float(1.96 * bsd), boot_ci=bci, clears_delong=bool(clears_d), clears_boot=bool(clears_b))

out = []
print('\n== differences of mean test AUC between two models on the same country-years: real-time inputs')
print('   (difference | DeLong SE, correlation of the two AUCs, 1.96 SE, z | country-bootstrap sd, 1.96 sd, 95% interval)')
out.append(compare('rt_S', 'rt_B', 'small violence over history alone', 'S-B'))
out.append(compare('rt_A', 'rt_S', 'institutional levels over small violence', 'A-S'))
out.append(compare('rt_A', 'rt_B', 'logistic with all inputs over history alone', 'A-B'))
out.append(compare('rt_TKFp', 'rt_A', 'package Tobit filter over logistic on the same inputs', 'TKFp-A'))
out.append(compare('rt_KFp', 'rt_A', 'package Kalman filter over logistic on the same inputs', 'KFp-A'))
out.append(compare('rt_TKFp', 'rt_KFp', 'package Tobit filter over package Kalman filter', 'TKFp-KFp'))
out.append(compare('rt_TKFp', 'rt_S', 'package Tobit filter over small violence', 'TKFp-S'))
out.append(compare('rt_TKFp', 'rt_B', 'package Tobit filter over history alone', 'TKFp-B'))
out.append(compare('rt_I25', 'rt_TKFp', 'real-time observer (I25) over package Tobit filter', 'I25-TKFp'))
out.append(compare('rt_I25b', 'rt_TKFp', 'whole-interval observer (I25b) over package Tobit filter', 'I25b-TKFp'))
out.append(compare('rt_Ipi', 'rt_TKFp', 'soft-threshold observer (Ipi) over package Tobit filter', 'Ipi-TKFp'))
out.append(compare('rt_I25', 'rt_B', 'real-time observer (I25) over history alone', 'I25-B'))
print('\n== the same on the release-26.1 inputs (the published table; these carry the look-ahead)')
out.append(compare('pub_S', 'pub_B', 'published: small violence over history alone'))
out.append(compare('pub_A', 'pub_S', 'published: institutional levels over small violence'))
out.append(compare('pub_TKFp', 'pub_A', 'published: Tobit filter over logistic on the same inputs'))
out.append(compare('pub_TKFp', 'pub_KFp', 'published: Tobit filter over Kalman filter'))
print('\n== release 26.1 against real time, same model')
out.append(compare('pub_S', 'rt_S', 'small violence: release 26.1 over real time', 'S_pub-S'))
out.append(compare('pub_TKFp', 'rt_TKFp', 'package Tobit: release 26.1 over real time', 'TKFp_pub-TKFp'))

lims = [x['delong_limit'] for x in out[:12]]; blims = [x['boot_limit'] for x in out[:12]]
print(f'\nrange of the limit 1.96 SE over the twelve real-time comparisons: DeLong {min(lims):.3f} to {max(lims):.3f}; country bootstrap {min(blims):.3f} to {max(blims):.3f}')
ratio = [x['boot_sd'] / x['delong_se'] for x in out[:12]]
print(f'country-bootstrap sd over DeLong SE, twelve comparisons: {min(ratio):.2f} to {max(ratio):.2f} (median {np.median(ratio):.2f})')

# the last window alone (Table 18.2 has one window, eleven onsets)
print('\n== last window alone (2021-2024, 11 onsets), real-time inputs')
TE = TEs[3]
for a, b, lab in [('rt_S', 'rt_B', 'small violence over history alone'), ('rt_A', 'rt_S', 'institutional levels over small violence'), ('rt_TKFp', 'rt_A', 'package Tobit over logistic on the same inputs')]:
    Aa, Ab, va, vb, cab, mp, nn = o.delong_pair(Z[a][3], Z[b][3], ON, TE); se = np.sqrt(va + vb - 2 * cab)
    print(f'  {lab:50s} {Aa - Ab:+.4f} | DeLong SE {se:.4f}, limit {1.96 * se:.3f}; one AUC: Hanley-McNeil SE {o.hanley_mcneil_se(Aa, mp, nn):.3f}')
json.dump(out, open(os.path.join(os.path.dirname(resj), 'resolution_limit.json'), 'w'), indent=1)
