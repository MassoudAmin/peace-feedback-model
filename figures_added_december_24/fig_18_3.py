"""
Figure 18.3: why the test scores are above the training scores.
The AUC of each model of Table 18.2 on its own training years, by five-year block, and on the test years 2021 to 2024.
Reads outputs/train_test_gap_check_output.txt, the recorded output of code/train_test_gap_check.py.
Run: python figures_added_december_24/fig_18_3.py   (writes figures_added_december_24/fig/fig_18_3.png)
"""
import os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, 'fig'), exist_ok=True)
FONT = 'Liberation Serif' if any('Liberation Serif' in f.name for f in fm.fontManager.ttflist) else 'DejaVu Serif'
plt.rcParams.update({'font.family':FONT,'font.size':9.5,'axes.linewidth':1.0})
M='#7a0019'
blocks=['1991–\n1995','1996–\n2000','2001–\n2005','2006–\n2010','2011–\n2015','2016–\n2020']
OUT = os.path.join(HERE, '..', 'outputs', 'train_test_gap_check_output.txt')
lines = open(OUT, encoding='utf-8').read().split('\n')
i0 = next(i for i, l in enumerate(lines) if l.startswith('== AUC of each fitted model on its own training rows'))
i1 = next(i for i, l in enumerate(lines) if l.startswith('== Training years 2006-2020'))
names = ['Conflict history from 1989', 'Conflict history from 1946', '+ institutional level', '+ institutional 3-year change', '+ military share of GDP']
rows = {}
for n in names:
    vals = [float(v) for v in next(l for l in lines[i0:i1] if l.startswith(n))[len(n):].split()]
    test = float(next(l for l in lines[i1:] if l.startswith(n))[len(n):].split()[2])
    assert len(vals) == 6
    rows[n] = (vals, test)
fig=plt.figure(figsize=(6.5,3.7),dpi=300)
fig.text(0.012,0.968,'The models ranked the test years about as well as the training years since 2001.\nThe 1990s were the hard years.',fontsize=11,fontweight='bold',va='top',linespacing=1.15)
fig.text(0.012,0.815,'AUC of each model of Table 18.2 on its own training years, by five-year block, and on the test years',fontsize=10,va='top')
ax=fig.add_axes([0.075,0.155,0.905,0.575])
x=list(range(6))
for k,(v,t) in rows.items():
    if '1946' in k: continue
    ax.plot(x,v,color='#b5b5b5',lw=1.2,marker='o',ms=3)
    ax.plot([7],[t],'o',ms=4,color='#b5b5b5')
v,t=rows['Conflict history from 1946']
ax.plot(x,v,color='#222222',lw=2.4,marker='o',ms=5)
for xi,vi in zip(x,v):
    ax.text(xi,vi-0.03,'%.2f'%vi,ha='center',va='top',fontsize=9,color='#222222',bbox=dict(facecolor='white',edgecolor='none',pad=0.6,alpha=0.9))
ax.plot([7],[t],'o',ms=8,color=M)
ax.text(7.22,t,'0.83',ha='left',va='center',fontsize=9.6,color=M,fontweight='bold')
ax.axvspan(6.45,7.75,color=M,alpha=0.07,lw=0)
ax.axhline(0.5,color='#666666',lw=0.9,ls=(0,(4,3)))
ax.text(-0.35,0.507,'0.5: a coin toss',fontsize=8.8,color='#555555',va='bottom')
ax.text(0.35,0.94,'heavy line: the model on conflict history since 1946; gray: the other four models',fontsize=8.8,color='#444444',va='center')
ax.set_xlim(-0.45,7.75); ax.set_ylim(0.45,1.0)
ax.set_xticks(x+[7]); ax.set_xticklabels(blocks+['test years\n2021–2024'])
ax.set_yticks([0.5,0.6,0.7,0.8,0.9,1.0]); ax.set_yticklabels(['0.5','0.6','0.7','0.8','0.9','1.0'])
for s in ['top','right']: ax.spines[s].set_visible(False)
ax.tick_params(length=3)
fig.text(0.075+0.905*(3.0/8.2),0.02,'training years',fontsize=9.2,ha='center',color='#333333')
fig.savefig(os.path.join(HERE, 'fig', 'fig_18_3.png'),dpi=300,facecolor='white')

print('wrote', os.path.join('fig', 'fig_18_3.png'))
