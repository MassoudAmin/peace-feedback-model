"""
Figure 14.2: the worked problem of Chapter 14 on one time axis.
An update every 30 s, 5 s to block, harm after 20 s; then an update every 14 s; then a gate. Every number is in the
problem and its solution. No data files.
Run: python figures_added_december_24/fig_14_2.py   (writes figures_added_december_24/fig/fig_14_2.png)
"""
import os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, 'fig'), exist_ok=True)
FONT = 'Liberation Serif' if any('Liberation Serif' in f.name for f in fm.fontManager.ttflist) else 'DejaVu Serif'
plt.rcParams.update({'font.family':FONT,'font.size':9.5,'axes.linewidth':1.0})
M='#7a0019'; G='#9a9a9a'; D='#333333'
fig=plt.figure(figsize=(6.5,3.35),dpi=300)
fig.text(0.012,0.965,'The monitor needs up to 35 seconds. The harm is done in 20.',fontsize=11,fontweight='bold',va='top')
fig.text(0.012,0.885,'Seconds after an unsafe command, issued just after the monitor’s last update',fontsize=10.3,va='top')
ax=fig.add_axes([0.335,0.13,0.64,0.60])
rows=[('As designed:\nan update every 30 s',30,5,'15 s too late',M),
      ('An update every 14 s',14,5,'1 s to spare',D),
      ]
y=[2,1]
for (lab,w,b,note,c),yy in zip(rows,y):
    ax.barh(yy,w,left=0,height=0.42,color=G,edgecolor='none')
    ax.barh(yy,b,left=w,height=0.42,color=D,edgecolor='none')
    ax.text(min(w/2,9.5),yy,'waits for an update',ha='center',va='center',fontsize=8.8,color='black')
    ax.text(max(w+b,20)+0.7,yy,note,ha='left',va='center',fontsize=9.2,color=c,fontweight='bold')
    ax.text(-1.0,yy,lab,ha='right',va='center',fontsize=9.3,linespacing=1.05)
ax.text(32.5,2.33,'blocks, 5 s',ha='center',va='bottom',fontsize=8.6,color=D)
# gate row
ax.barh(0,35,left=0,height=0.42,color='white',edgecolor=D,lw=0.9,hatch='////')
ax.text(-1.0,0,'A gate: each command\nwaits for the check',ha='right',va='center',fontsize=9.3,linespacing=1.05)
ax.text(35.7,0,'held until\nchecked',ha='left',va='center',fontsize=9.2,color=D,fontweight='bold',linespacing=1.0)
ax.axvline(20,color=M,lw=1.6,ymin=0.0,ymax=0.93)
ax.text(20,2.72,'harm cannot be undone, 20 s',ha='center',va='bottom',fontsize=9.2,color=M)
ax.set_xlim(0,42); ax.set_ylim(-0.45,2.95)
ax.set_yticks([]); ax.set_xticks([0,10,20,30,35,40]); ax.set_xticklabels(['0','10','20','30','35','40 s'])
for s in ['top','right','left']: ax.spines[s].set_visible(False)
ax.tick_params(length=3)
fig.savefig(os.path.join(HERE, 'fig', 'fig_14_2.png'),dpi=300,facecolor='white')

print('wrote', os.path.join('fig', 'fig_14_2.png'))
