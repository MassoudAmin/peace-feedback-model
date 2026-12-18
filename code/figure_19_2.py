import os, re, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
_have = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams['font.family'] = next((n for n in ('Liberation Serif', 'Times New Roman', 'DejaVu Serif') if n in _have), 'serif')   # falls back if Liberation Serif is missing
src = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'outputs', 'estimator_ranking_realtime_dyadic_output.txt')   # recorded output of estimator_ranking_realtime.py dyadic
names = {'Ensemble (mean rank of all estimators)': 'Ensemble of all estimators', 'Logistic, same inputs as the filters': 'Logistic regression: all inputs',
         'Neural network (feed-forward)': 'Feed-forward neural network', 'Particle filter (censored likelihood)': 'Particle filter',
         'Logistic, history and recorded deaths below the threshold': 'Logistic regression: history + low-level deaths',
         'Hidden Markov model, three regimes': 'Hidden Markov model', 'Logistic, conflict history (baseline)': 'Logistic regression: conflict history',
         'Recurrent network (GRU)': 'Gated recurrent network'}
rows = []
for l in open(src, encoding='utf8'):
    m = re.match(r'^(\d+)\s+(.+?)\s+(0\.\d{3})\s+(0\.\d{3})\s+(0\.\d{3})\s+(0\.\d{3})\s+(0\.\d{3})\s+\d+ of 58', l)
    if m:
        rows.append((int(m.group(1)), names.get(m.group(2).strip(), m.group(2).strip()), float(m.group(3)), [float(m.group(k)) for k in (4, 5, 6, 7)]))
assert len(rows) == 20, len(rows)
fig, ax = plt.subplots(figsize=(12, 10), dpi=300)
for rk, name, mean, w in rows:
    y = 21 - rk
    ax.plot([min(w), max(w)], [y, y], color='black', lw=2.2, solid_capstyle='butt')
    filled = name.startswith('Logistic regression')
    ax.plot([mean], [y], 'o', ms=13, mfc='black' if filled else 'white', mec='black', mew=2.6, zorder=3)
    ax.text(1.028, y, '%.2f' % mean, va='center', ha='right', fontsize=18)
ax.set_yticks([21 - r[0] for r in rows]); ax.set_yticklabels(['%d. %s' % (r[0], r[1]) for r in rows], fontsize=19)
ax.set_xlim(0.65, 1.0); ax.set_ylim(0.4, 20.6)
ax.set_xticks([0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 1.00]); ax.set_xticklabels(['0.65', '0.70', '0.75', '0.80', '0.85', '0.90', '0.95', '1.00'], fontsize=18)
ax.set_xlabel('Mean out-of-sample AUC for new onsets, four test windows\n(bar: lowest and highest window; 58 onsets)', fontsize=18)
for s in ('top', 'right'): ax.spines[s].set_visible(False)
for s in ('left', 'bottom'): ax.spines[s].set_linewidth(2)
ax.tick_params(width=2, length=7)
fig.subplots_adjust(left=0.47, right=0.93, top=0.985, bottom=0.115)
fig.savefig('figure_19_2.png', dpi=300)
print([(r[0], r[1], r[2], min(r[3]), max(r[3])) for r in rows][:3])
