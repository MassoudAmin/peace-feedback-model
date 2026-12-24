"""
Figure 21.6: the outage record in the United States.
A: counts of large outages by period, as printed in Chapter 21 from the NERC and EIA records (Amin 2008, 2011).
B: hours without power for the average customer, with and without major event days, 2015 to 2025, from Table 11.1 of the
Electric Power Annual of the U.S. Energy Information Administration (a work of the U.S. government). The values are in this file.
Run: python figures_added_december_24/fig_21_6.py   (writes figures_added_december_24/fig/fig_21_6.png)
"""
import os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, 'fig'), exist_ok=True)
FONT = 'Liberation Serif' if any('Liberation Serif' in f.name for f in fm.fontManager.ttflist) else 'DejaVu Serif'
plt.rcParams.update({'font.family':FONT,'font.size':9.5,'axes.linewidth':1.0})
MAR='#7a0019'; G1='#555555'; G2='#b4b4b4'; GB='#969696'
fig=plt.figure(figsize=(6.5,3.78),dpi=300)
fig.text(0.012,0.955,'The count of large outages grew. The time without power now comes\nmostly on a few large days.',fontsize=11,fontweight='bold',va='top',ha='left',linespacing=1.15)
# Panel A
axA=fig.add_axes([0.03,0.20,0.43,0.47])
per=['1991–\n1995','1996–\n2000','2001–\n2005','2000–\n2004','2005–\n2009']
mw=[66,76,140,156,264]; cu=[41,58,92,149,349]
xs=[0,1,2,3.5,4.5]; w=0.38
axA.bar([x-w/2 for x in xs],mw,w,color=G1); axA.bar([x+w/2 for x in xs],cu,w,color=G2)
for x,a,b in zip(xs,mw,cu):
    axA.text(x-w/2-0.04,a+6,str(a),ha='center',va='bottom',fontsize=8.5)
    axA.text(x+w/2+0.04,b+6,str(b),ha='center',va='bottom',fontsize=8.5)
axA.set_xticks(xs); axA.set_xticklabels(per,fontsize=8.4,linespacing=0.95)
axA.set_ylim(0,400); axA.set_yticks([]); 
for s in ['top','right','left']: axA.spines[s].set_visible(False)
axA.tick_params(axis='x',length=3)
axA.text(1,-0.27,'NERC records',transform=axA.get_xaxis_transform(),ha='center',va='top',fontsize=9,color='#333333')
axA.text(4,-0.27,'EIA records',transform=axA.get_xaxis_transform(),ha='center',va='top',fontsize=9,color='#333333')
axA.plot([2.75,2.75],[0,300],color='#bbbbbb',lw=0.8,ls=(0,(3,3)))
fig.text(0.012,0.775,'A. Outages counted in five-year periods',fontsize=10.5,va='top')
axA.bar([-0.35],[0],color=G1); 
axA.add_patch(plt.Rectangle((-0.42,352),0.22,24,color=G1,clip_on=False)); axA.text(-0.12,364,'more than 100 megawatts',va='center',fontsize=8.8)
axA.add_patch(plt.Rectangle((-0.42,310),0.22,24,color=G2,clip_on=False)); axA.text(-0.12,322,'more than 50,000 customers',va='center',fontsize=8.8)
# Panel B
axB=fig.add_axes([0.565,0.20,0.425,0.47])
yr=list(range(2015,2026))
tot=[209,268.4,505.9,349.2,295.5,456.1,475.8,333,366.6,662.6,269.2]
wo=[117,119.8,117,121.4,122.2,116,125.7,131.1,123.9,131.6,125.3]
wo_h=[v/60 for v in wo]; med_h=[(t-v)/60 for t,v in zip(tot,wo)]
axB.bar(yr,wo_h,0.68,color=GB); axB.bar(yr,med_h,0.68,bottom=wo_h,color=MAR)
axB.set_ylim(0,12.4); axB.set_yticks([0,2,4,6,8,10]); axB.set_yticklabels(['0','2','4','6','8','10 hours'],fontsize=8.6)
axB.set_xticks([2015,2017,2019,2021,2023,2025]); axB.set_xticklabels(['2015','2017','2019','2021','2023','2025'],fontsize=8.6)
for s in ['top','right']: axB.spines[s].set_visible(False)
axB.tick_params(length=3)
axB.text(2024,tot[9]/60+0.2,'11 hours',ha='center',va='bottom',fontsize=8.8,color=MAR)
axB.text(2014.55,11.9,'major event days',color=MAR,fontsize=9.3,va='center',ha='left')
axB.text(2014.55,10.35,'all other days: about two\nhours in every year',color='#444444',fontsize=9.3,va='center',ha='left',linespacing=1.05)
fig.text(0.495,0.775,'B. Hours without power in a year, average customer',fontsize=10.5,va='top')
fig.savefig(os.path.join(HERE, 'fig', 'fig_21_6.png'),dpi=300,facecolor='white')

print('wrote', os.path.join('fig', 'fig_21_6.png'))
