"""train_test_gap_check.py
Why the test AUC is above the training AUC in every row of Table 18.2 of The Coupled World.
Reads panels/panel2.csv alone (no source downloads) and uses the posted fit of
table_11_2_from_panels.py: scikit-learn's default L2 penalty on raw inputs,
fitted on country-years 1991-2020 and tested on 2021-2024 (onsets of 2022-2025).
It prints, for each of the five models:
  - the AUC of the fitted model on its own training rows, in five-year blocks;
  - the same AUC on the later training years alone, 2006-2020, beside the test AUC;
  - the difference between the two, with a 95 percent interval from 2,000 resamples of countries;
and, for the onsets of 1991-1995 and of the test years, how many had a conflict year since 1946.
Run from the repository root:  python3 code/train_test_gap_check.py
"""
import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
d = pd.read_csv('panels/panel2.csv')
inst = ['v2x_polyarchy', 'v2x_rule', 'v2x_corr', 'v2x_freexp_altinf']; dinst = [c + '_d3' for c in inst]
MODELS = [('Conflict history from 1989', ['since', 'hist']),
          ('Conflict history from 1946', ['since46', 'ever46']),
          ('+ institutional level', ['since46', 'ever46'] + inst),
          ('+ institutional 3-year change', ['since46', 'ever46'] + inst + dinst),
          ('+ military share of GDP', ['since46', 'ever46'] + inst + dinst + ['mil', 'mil3'])]
BLOCKS = [(a, a + 4) for a in range(1991, 2021, 5)]
def auc(y, p):
    return roc_auc_score(y, p) if 0 < y.sum() < len(y) else np.nan
print('== AUC of each fitted model on its own training rows, by five-year block')
print(' ' * 32 + '  '.join(f'{a}-{str(z)[2:]}' for a, z in BLOCKS))
fits = []
for label, feats in MODELS:
    dd = d.dropna(subset=['onset'] + feats); tr, te = dd[dd.year <= 2020], dd[dd.year >= 2021]
    lr = LogisticRegression(max_iter=3000).fit(tr[feats], tr.onset)
    ptr, pte = lr.predict_proba(tr[feats])[:, 1], lr.predict_proba(te[feats])[:, 1]
    fits.append((label, tr, te, ptr, pte))
    print(f'{label:32s}' + '  '.join(f'{auc(tr.onset.values[(tr.year >= a) & (tr.year <= z)], ptr[(tr.year >= a) & (tr.year <= z)]):7.2f}' for a, z in BLOCKS))
print('\n== Training years 2006-2020 against the test years 2021-2024')
print(f'{"":32s}train 1991-2020  train 2006-2020   test   test minus 2006-2020 (95 percent interval, 2,000 resamples of countries)')
for label, tr, te, ptr, pte in fits:
    late = (tr.year >= 2006).values
    yl, pl, cl = tr.onset.values[late], ptr[late], tr.country.values[late]
    yt, pt, ct = te.onset.values, pte, te.country.values
    a_all, a_late, a_test = auc(tr.onset.values, ptr), auc(yl, pl), auc(yt, pt)
    cs = np.unique(np.concatenate([cl, ct])); il = {c: np.where(cl == c)[0] for c in cs}; it = {c: np.where(ct == c)[0] for c in cs}
    rng = np.random.default_rng(0); diffs = []
    for _ in range(2000):
        s = rng.choice(cs, len(cs)); sl = np.concatenate([il[c] for c in s]); st = np.concatenate([it[c] for c in s])
        a, b = auc(yl[sl], pl[sl]), auc(yt[st], pt[st])
        if not (np.isnan(a) or np.isnan(b)): diffs.append(b - a)
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    print(f'{label:32s}{a_all:10.3f}{a_late:17.3f}{a_test:10.3f}{a_test - a_late:+10.3f}  ({lo:+.3f} to {hi:+.3f})')
print('\n== Onsets with a conflict year since 1946 (ever46 > 0)')
dd = d.dropna(subset=['onset', 'since46', 'ever46'])
for name, m in [('1991-1995', (dd.year >= 1991) & (dd.year <= 1995)), ('test years 2021-2024', dd.year >= 2021)]:
    e = dd[m & (dd.onset == 1)]; print(f'{name:22s}{int((e.ever46 > 0).sum())} of {len(e)}')
