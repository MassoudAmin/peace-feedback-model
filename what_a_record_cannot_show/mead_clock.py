"""Lake Mead as a margin with a steady loss and a random part. Data: U.S. Bureau of Reclamation, end-of-month elevation, mead.csv.
1. The margin of July 2022 above the power limit, with its spread.  2. A retrospective test: at every month-end, the chance that the lake
falls to a given level within H months, from the preceding ten years only, against what happened."""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from scipy.stats import norm
from scipy.optimize import brentq
from sklearn.metrics import roc_auc_score
d = pd.read_csv('mead.csv', header=None); z = d.iloc[:, 1:].values.ravel(); z = z[~np.isnan(z)]; t = pd.period_range('2000-01', periods=len(z), freq='M'); s = pd.Series(z, index=t); print(len(s), s.index[0], s.index[-1])
def late(T, m, f, sg):                                                      # Pr(margin exhausted by T)
    T = np.asarray(T, float); return norm.cdf((f * T - m) / (sg * np.sqrt(T))) + np.exp(np.minimum(2 * f * m / sg ** 2, 700)) * norm.cdf(-(m + f * T) / (sg * np.sqrt(T)))
def q(a, m, f, sg): return brentq(lambda T: late(T, m, f, sg) - a, 1e-3, 1e4)
jul = s[(s.index.month == 7)]; ch = jul.diff().dropna(); c22 = ch[:'2022-07']; print('July-to-July changes 2000-2022:', len(c22), 'mean', round(c22.mean(), 2), 'sd', round(c22.std(), 2), 'lag-1 correlation', round(np.corrcoef(c22[:-1], c22[1:])[0, 1], 2))
f0 = (1214.26 - 1040.92) / 22.5; m0 = 1040.92 - 950
for lab, sg in [('sd of yearly changes', c22.std())]:
    Pe = f0 * m0 / sg ** 2; print(f'{lab}: loss {f0:.2f} ft a year, s {sg:.1f} ft per root year, margin {m0:.1f} ft, Pe {Pe:.2f}; computed time {m0/f0:.1f} years; chance gone by then {late(m0/f0, m0, f0, sg):.2f}; 5, 25, 50 percent times {q(.05,m0,f0,sg):.1f} {q(.25,m0,f0,sg):.1f} {q(.5,m0,f0,sg):.1f} years; chance within 3.4 years {late(3.4,m0,f0,sg):.3f}, 5 years {late(5,m0,f0,sg):.3f}')
print('\nRetrospective test: levels every 10 ft from 1,180 to 1,040, parameters from the preceding ten years of month-end levels')
rng = np.random.default_rng(0)
for W in [60, 120]:
  for H in [12, 24, 36]:
    R = []
    for i in range(W, len(s) - H):
        w = z[i - W:i + 1]; dy = w[12:] - w[:-12]; f = -(w[-1] - w[0]) / W * 12; sg = dy.std(ddof=1)
        for Lv in range(1040, 1181, 10):
            m = z[i] - Lv
            if m <= 0: continue
            R.append((i, Lv, m, late(H / 12, m, f, sg), norm.cdf((f * H / 12 - m) / (sg * np.sqrt(H / 12))), float(f > 0 and m / f <= H / 12), float(z[i + 1:i + H + 1].min() <= Lv), float(z[i+H] <= Lv)))
    R = pd.DataFrame(R, columns=['i', 'L', 'm', 'p', 'pend', 'det', 'y', 'yend']); R = R[R.m <= 60]; b = R.y.mean()
    br = lambda p: np.mean((R.y - p) ** 2)
    print(f'record {W//12:2d} years, horizon {H} months: {len(R)} pairs, {R.i.nunique()} months; reached {b:.3f}, at or below at the end {R.yend.mean():.3f}; first passage mean {R.p.mean():.3f} AUC {roc_auc_score(R.y,R.p):.3f} Brier {br(R.p):.4f}; end only {R.pend.mean():.3f} Brier {br(R.pend):.4f}; single computed time says yes {R.det.mean():.3f}, Brier {br(R.det):.4f}, misses {((R.det==0)&(R.y==1)).sum()/R.y.sum():.2f} of the arrivals, false {((R.det==1)&(R.y==0)).sum()/max(R.det.sum(),1):.2f}; base rate {b*(1-b):.4f}')
    if H == 24: g = pd.cut(R.p, [0, .05, .2, .4, .6, .8, 1]); print(R.groupby(g, observed=True).agg(n=('y', 'size'), said=('p', 'mean'), happened=('y', 'mean')).round(3).to_string())
