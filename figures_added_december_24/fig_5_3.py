"""
Figure 5.3: one battery on two time scales.
A: the school battery of Chapter 5 (800 kWh, floor 80 kWh, efficiency 0.95, shelter load 40 kW from 8 p.m.), spent on the
evening peak at 100 kW or kept full, from equation (5.2). B: the hand-off of equation (5.3) with the step and the ramp of
the test in Chapter 5 (1.925 MW, 0.30 MW a second). Every number is in the chapter. No data files.
Run: python figures_added_december_24/fig_5_3.py   (writes figures_added_december_24/fig/fig_5_3.png)
"""
import os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, 'fig'), exist_ok=True)
FONT = 'Liberation Serif' if any('Liberation Serif' in f.name for f in fm.fontManager.ttflist) else 'DejaVu Serif'
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np
plt.rcParams.update({'font.family':FONT,'font.size':9.5,'axes.linewidth':1.0})
M='#7a0019'; G='#555555'
fig=plt.figure(figsize=(6.5,4.25),dpi=300)
fig.text(0.012,0.972,'A battery has two limits: the energy for the hours, and the energy for the seconds.',fontsize=11,fontweight='bold',va='top')
# ---- Panel A
fig.text(0.012,0.905,'A. The school’s battery through an outage that begins at 8 p.m.',fontsize=10.3,va='top')
ax=fig.add_axes([0.085,0.115,0.50,0.66])
dr=40/0.95
# spent on evening peak
t1=[0,4,4+299/dr]; e1=[800,800-400/0.95,80]
t2=[0,4,4+720/dr]; e2=[800,800,80]
ax.plot(t2,e2,color='#222222',lw=2.4,solid_capstyle='round')
ax.plot(t1,e1,color=M,lw=2.6,solid_capstyle='round')
ax.axhline(80,color=G,lw=0.9,ls=(0,(4,3)))
ax.text(12.3,92,'floor, 80 kWh',fontsize=8.8,color=G,ha='left',va='bottom')
ax.axvline(4,color='#999999',lw=0.8)
ax.text(4.25,880,'8 p.m.: the feeder fails;\nthe shelter needs 40 kW',fontsize=8.8,color='#333333',va='top',linespacing=1.05)
ax.plot([t1[2]],[80],'o',ms=5,color=M); ax.plot([t2[2]],[80],'o',ms=5,color='#222222')
ax.text(4.5,478,'spent on the peak:\n7.1 hours, to 3:06 a.m.',fontsize=9,color=M,ha='left',va='top',linespacing=1.05)
ax.text(12.6,800,'kept full:\nlasts 17.1 hours,\npast noon',fontsize=9,color='#222222',ha='left',va='top',linespacing=1.05)
ax.set_xlim(0,22.5); ax.set_ylim(0,900)
ax.set_xticks([0,4,8,12,16,20]); ax.set_xticklabels(['4 p.m.','8 p.m.','midnight','4 a.m.','8 a.m.','noon'])
ax.set_yticks([0,200,400,600,800]); ax.set_ylabel('Energy stored (kWh)',fontsize=9.5)
for s in ['top','right']: ax.spines[s].set_visible(False)
ax.tick_params(length=3)
# ---- Panel B
fig.text(0.655,0.905,'B. A hand-off in seconds',fontsize=10.3,va='top')
bx=fig.add_axes([0.715,0.115,0.27,0.66])
dP=1.925; r=0.30; T=dP/r
tt=np.linspace(0,T,50)
bx.fill_between(tt,r*tt,dP,color=M,alpha=0.22,lw=0)
bx.plot([-1,0,0,9],[0,0,dP,dP],color='#222222',lw=2.2)
bx.plot([0,T,9],[0,dP,dP],color=G,lw=2.2,ls=(0,(5,2)))
bx.text(0.35,2.02,'load, +1.925 MW',fontsize=8.8,color='#222222',va='bottom')
bx.text(3.1,0.62,'engine rises\n0.30 MW a second',fontsize=8.8,color=G,va='top',linespacing=1.05)
bx.text(0.45,1.50,'battery fills\nthe triangle:\n1.72 kWh',fontsize=9,color=M,va='top',linespacing=1.05)
bx.set_xlim(-1,9); bx.set_ylim(0,2.45)
bx.set_xticks([0,2,4,6.4]); bx.set_xticklabels(['0','2','4','6.4 s'])
bx.set_yticks([0,1,2]); bx.set_ylabel('Power (MW)',fontsize=9.5)
for s in ['top','right']: bx.spines[s].set_visible(False)
bx.tick_params(length=3)
fig.text(0.655,0.835,'In the test the batteries\ncould deliver 1.53 kWh.',fontsize=8.9,color='#333333',va='top',linespacing=1.05)
fig.savefig(os.path.join(HERE, 'fig', 'fig_5_3.png'),dpi=300,facecolor='white')

print('wrote', os.path.join('fig', 'fig_5_3.png'))
