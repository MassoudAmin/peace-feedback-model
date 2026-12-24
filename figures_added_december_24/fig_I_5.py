"""
Figure I.5: twelve routes through the book, by the reader's purpose.
The routes follow the section "The order of reading" and Table I.3 of How to Read This Book. No data files.
Run: python figures_added_december_24/fig_I_5.py   (writes figures_added_december_24/fig/fig_I_5.png)
"""
import os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, 'fig'), exist_ok=True)
FONT = 'Liberation Serif' if any('Liberation Serif' in f.name for f in fm.fontManager.ttflist) else 'DejaVu Serif'
from matplotlib.patches import Rectangle
plt.rcParams.update({'font.family':FONT,'font.size':9})
M='#7a0019'; D='#333333'
cols=['']+[str(i) for i in range(1,27)]+['','A','B','C','D']
routes=[
 ('Every reader: the words and the framework',[1,2,3],1),
 ('Run or plan a power system',[4,5,7,21],4),
 ('Protect infrastructures that depend on one another',[6,7,8,21,22],6),
 ('Health: the bedside, the hospital, an epidemic',[9,10,15],9),
 ('Water, energy, food, and markets',[3,11,12],11),
 ('Build or oversee AI and automation',[13,14,15,23],13),
 ('Institutions, regulation, and governing',[4,12,16,25],16),
 ('Peace and conflict',[17,18,19,20,'B','Cx'],17),
 ('Decide before the couplings can be measured',[3,15,23,24],23),
 ('A two-day workshop for operators and planners',[3,7,15,21,22],3),
 ('The theorems and their proofs',[1,7,8,13,15,19,21,22,23,26,'A'],26),
 ('Check the book’s claims in my own field',[26,'Concl','B'],26),
]
idx={'I':0,'Concl':27,'A':28,'B':29,'Cx':30,'D':31}
for i in range(1,27): idx[i]=i
W,H=6.5,4.7
fig=plt.figure(figsize=(W,H),dpi=300)
fig.text(0.012,0.972,'Twelve routes through the book. Every route begins with Chapters 1 to 3.',fontsize=11,fontweight='bold',va='top')
fig.text(0.012,0.918,'Each row is one purpose. A dot marks a chapter on that route. The large dot marks where to go after Chapters 1 to 3.',fontsize=9.6,va='top',color='#444444')
ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,W); ax.set_ylim(0,H); ax.axis('off')
x0=2.50; cw=(W-0.08-x0)/32; ytop=3.62; rh=0.262
X=lambda c: x0+(c+0.5)*cw
# part bands
parts=[('Part I',1,3,'#f1f1f1'),('Part II',4,14,'#e4e4e4'),('Part III',15,21,'#f1f1f1'),('Part IV',22,26,'#e4e4e4'),('App.',28,31,'#f1f1f1')]
ybot=ytop-rh*len(routes)-0.04
for name,a,b,c in parts:
    ax.add_patch(Rectangle((x0+a*cw,ybot),(b-a+1)*cw,ytop+0.50-ybot,facecolor=c,edgecolor='none',zorder=0))
    ax.text(x0+(a+b+1)/2*cw,ytop+0.40,name,ha='center',va='center',fontsize=8.6,color='#222222')
for i,c in enumerate(cols):
    ax.text(X(i),ytop+0.16,c,ha='center',va='center',fontsize=7.4,color='#222222')
ax.text(X(27),ytop+0.04,'Conclusion',ha='center',va='bottom',fontsize=6.9,color='#222222',rotation=90)
# start band
ax.add_patch(Rectangle((x0+1*cw,ybot),3*cw,ytop+0.02-ybot,facecolor='none',edgecolor=M,lw=0.9,zorder=1))
for r,(lab,stops,start) in enumerate(routes):
    y=ytop-rh*(r+0.5)
    if r>0: ax.plot([0.06,W-0.08],[y+rh/2]*2,color='#cfcfcf',lw=0.5,zorder=1)
    ax.text(0.08,y,lab,ha='left',va='center',fontsize=8.9,color='black')
    xs=[X(idx[s]) for s in stops]
    ax.plot([min(xs),max(xs)],[y,y],color='#8a8a8a',lw=1.1,zorder=2)
    for s in stops:
        big=(s==start)
        ax.plot([X(idx[s])],[y],'o',ms=6.4 if big else 3.9,color=M if big else D,zorder=3,mec='white' if big else D,mew=0.6 if big else 0)
ax.text(0.08,ybot-0.13,'Chapters 1 to 3, in the frame, are for every reader. Appendix A holds the notation and the proofs, B the standard of evidence,\nC the record of the peace model, and D the term projects.',fontsize=8.2,color='#444444',va='top',linespacing=1.15)
fig.savefig(os.path.join(HERE, 'fig', 'fig_I_5.png'),dpi=300,facecolor='white')

print('wrote', os.path.join('fig', 'fig_I_5.png'))
