"""What a fifteen-minute reading misses: one household, one-minute power, December 2006 to November 2010.
Data: Hebrail and Berard (2006), UCI Machine Learning Repository, doi:10.24432/C58K54. File: data/household_power_consumption.txt (get_data.py)
1. The day of December 27, 2006.  2. Every complete day.  3. Crossings of a level between two quarter-hour readings that both lie below it,
against the Brownian-bridge formula exp(-2 m1 m2 / (s^2 D)); s fitted on the first year, tested on the rest."""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
d = pd.read_csv('data/household_power_consumption.txt', sep=';', na_values='?', usecols=['Date', 'Time', 'Global_active_power']); s = pd.Series(d.Global_active_power.values, index=pd.to_datetime(d.Date + ' ' + d.Time, format='%d/%m/%Y %H:%M:%S'))
print(f'{len(s)} minutes, {s.index[0]} to {s.index[-1]}, missing {s.isna().sum()}; largest reading {s.max():.3f} kW')
x = s['2006-12-27']; q = x[x.index.minute % 15 == 0]; a = x.resample('15min').mean()
print(f'December 27, 2006: one-minute maximum {x.max():.3f} kW at {x.idxmax():%H:%M}; at quarter-hour marks {q.max():.3f} at {q.idxmax():%H:%M}; quarter-hour averages {a.max():.3f} (block from {a.idxmax():%H:%M})')
g = s.groupby(s.index.normalize()); full = g.count() == 1440; full = full[full].index; S = s[s.index.normalize().isin(full)]; V = S.values.reshape(-1, 1440); print(f'complete days {len(V)}')
mx = V.max(1); print('Daily peak kept, as a share of the one-minute peak (median; tenth percentile; days with less than 60 percent kept)')
for D in [2, 5, 15, 30, 60]:
    m = V[:, ::D].max(1) / mx; av = V.reshape(len(V), -1, D).mean(2).max(1) / mx; print(f'  every {D:2d} min: reading at the mark {np.median(m):.2f}; {np.percentile(m,10):.2f}; {np.mean(m<.6):.3f}   average over the interval {np.median(av):.2f}; {np.percentile(av,10):.2f}; {np.mean(av<.6):.3f}')
k = np.where(full == pd.Timestamp('2006-12-27'))[0][0]; r15 = V[:, ::15].max(1) / mx; print(f'  December 27, 2006: {r15[k]:.2f} kept; days with a smaller share {np.mean(r15<r15[k]):.3f}')
v = s.values; n = len(v); off = (15 - s.index[0].minute % 15) % 15; m = (n - off - 1) // 15; blk = np.stack([v[off + 15 * i:off + 15 * i + 16] for i in range(m)]); ok = ~np.isnan(blk).any(1); t0 = s.index[off::15][:m]; blk = blk[ok]; t0 = t0[ok]
yr1 = t0 < pd.Timestamp('2007-12-17'); print(f'quarter-hour intervals {len(blk)}, first year {yr1.sum()}')
def bridge(b, L, sg): m1, m2 = L - b[:, 0], L - b[:, 15]; return np.exp(-2 * m1 * m2 / (sg ** 2 * 15))
sg1 = np.sqrt(np.mean((blk[yr1][:, 1:] - blk[yr1][:, :-1]) ** 2)); sg15 = np.sqrt(np.mean((blk[yr1][:, 15] - blk[yr1][:, 0]) ** 2) / 15); print(f'diffusion coefficient from one-minute steps {sg1:.3f}, from quarter-hour steps {sg15:.3f} kW per root minute')
for L in [3, 4, 5, 6]:
    for lab, sel in [('test years', ~yr1)]:
        b = blk[sel]; below = (b[:, 0] < L) & (b[:, 15] < L); b = b[below]; hit = b[:, 1:15].max(1) >= L; p1, p15 = bridge(b, L, sg1), bridge(b, L, sg15); seen = ((blk[sel][:, 0] >= L)).sum(); tot = ((blk[sel][:, :15] >= L).any(1)).sum()
        # empirical table: share crossed by margin (smaller of the two), from the first year
        b0 = blk[yr1]; b0 = b0[(b0[:, 0] < L) & (b0[:, 15] < L)]; e = np.quantile(np.minimum(L - b0[:, 0], L - b0[:, 15]), np.linspace(0, 1, 11)); c0 = np.clip(np.searchsorted(e, np.minimum(L - b0[:, 0], L - b0[:, 15]), 'right') - 1, 0, 9); h0 = b0[:, 1:15].max(1) >= L; tab = np.array([h0[c0 == i].mean() if (c0 == i).any() else h0.mean() for i in range(10)]); c = np.clip(np.searchsorted(e, np.minimum(L - b[:, 0], L - b[:, 15]), 'right') - 1, 0, 9); pt = tab[c]
        mm = np.minimum(L - b[:, 0], L - b[:, 15]); far = mm > 2
        print(f'level {L} kW: intervals with both readings below {len(b)}, crossed between {hit.sum()} ({hit.mean():.4f}); formula {p1.mean():.4f} (minute steps) {p15.mean():.4f} (quarter-hour steps); first-year table {pt.mean():.4f} | both readings more than 2 kW below: {far.sum()} intervals, crossed {hit[far].mean():.4f}, formula {p15[far].mean():.6f} (quarter-hour steps) {p1[far].mean():.4f} (minute steps) | share of intervals that reach the level and show it at neither mark {hit.sum()/((blk[sel].max(1)>=L).sum()):.3f}')
# Table 19.6, columns for the house: days and episodes above 4 kilowatts, seen by a reading every D minutes, averaged over the starting minute
up = V > 4; day = up.any(1); ep = []
for r_ in up: b = np.diff(np.r_[0, r_.astype(int), 0]); ep += list(np.where(b == -1)[0] - np.where(b == 1)[0])
ep = np.array(ep); print(f'above 4 kW: days {day.sum()}, episodes {len(ep)}, half last {np.median(ep):.0f} minutes or less')
for D in [5, 15, 30, 60]:
    miss = np.mean([(day & ~up[:, o::D].any(1)).sum() for o in range(D)]) / day.sum(); q = lambda d: 100 * np.minimum(np.maximum(ep - d, 0), D).sum() / D / len(ep)
    print(f'  every {D} min: days with no reading above {100*miss:.0f} percent; episodes shown {q(0):.0f} percent; shown with 2 minutes left to act {q(2):.0f}, with 5 minutes {q(5):.0f}')
