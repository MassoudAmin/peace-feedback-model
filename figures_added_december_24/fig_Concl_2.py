"""
Figure Concl.2: the book on one page. Band 1, earlier work the book builds on, with the year of each; band 2, the six
contributions of Table Concl.2; band 3, the author's other books; band 4, five of the twenty-five open problems of
Table 26.5. The text is that of the book. No data files.
Run: python figures_added_december_24/fig_Concl_2.py   (writes figures_added_december_24/fig/fig_Concl_2.png)
"""
import os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, 'fig'), exist_ok=True)
FONT = 'Liberation Serif' if any('Liberation Serif' in f.name for f in fm.fontManager.ttflist) else 'DejaVu Serif'
plt.rcParams.update({'font.family':FONT,'font.size':10})
M='#7a0019'
W,H=6.5,7.74
fig=plt.figure(figsize=(W,H),dpi=300)
ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,W); ax.set_ylim(0,H); ax.axis('off')
rend=fig.canvas.get_renderer()
def tw(t):
    bb=t.get_window_extent(renderer=rend); return bb.width/300.0
ax.text(0.06,H-0.07,'This book in one picture: what it builds on, what it adds, where the\nideas go next, and what is open.',fontsize=11.4,fontweight='bold',va='top',linespacing=1.15)
ax.text(0.06,H-0.53,'Read from the top down. A name and a year mark earlier work by others.',fontsize=9.8,va='top',color='#444444')

def box(x,y,w,h,head,lines,face='#f1f1f1',edge='#9a9a9a',lw=0.8):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0,rounding_size=0.05',facecolor=face,edgecolor=edge,lw=lw))
    yy=y+h-0.085
    for l in head.split('\n'):
        ax.text(x+0.09,yy,l,fontsize=10.2,fontweight='bold',va='top'); yy-=0.165
    yy-=0.035
    for l in lines:
        ax.text(x+0.09,yy,l,fontsize=9.6,va='top',color='#222222'); yy-=0.165
def band(x,y,num,label):
    ax.text(x,y,num,fontsize=10.5,fontweight='bold',color='white',va='center',ha='left',bbox=dict(boxstyle='circle,pad=0.18',facecolor=M,edgecolor=M))
    ax.text(x+0.30,y,label,fontsize=11,fontweight='bold',color=M,va='center')
def arrow(x,y1,y2):
    ax.add_patch(FancyArrowPatch((x,y1),(x,y2),arrowstyle='-|>',mutation_scale=15,lw=1.6,color=M,shrinkA=0,shrinkB=0))

bw,gx=2.06,0.10
xs=[0.06+i*(bw+gx) for i in range(3)]
y=H-0.92
band(0.06,y,'1','Foundations laid by others')
F=[('Feedback and stability',['Maxwell 1868 · Lyapunov 1892','Zames 1966']),
   ('State and measurement',['Kalman 1960, 1963','Schweppe 1968']),
   ('Keeping within limits',['Bertsekas and Rhodes 1971','Aubin 1991']),
   ('Losses that add',['Berman and Plemmons 1994','Farina and Rinaldi 2000']),
   ('Systems that depend\non one another',['Perrow 1984 · Rinaldi,','Peerenboom, and Kelly 2001']),
   ('Adaptation, institutions,\nand conflict',['Richardson 1960 · Rodin 1988','North 1990 · Starr and Amin 2003'])]
h1=0.69; y-=0.19+h1
for i in range(3): box(xs[i],y,bw,h1,*F[i])
h2=0.85; y-=0.08+h2
for i in range(3): box(xs[i],y,bw,h2,*F[3+i])
arrow(W/2,y-0.04,y-0.30)
y-=0.46
band(0.06,y,'2','What this book adds')
A=[('The seam as the unit\nof analysis',['Chapters 3 and 6']),
   ('Three conditions as one test,\neach proved necessary',['Chapters 7, 15, 21, and 22']),
   ('One notation\nacross fields',['Tables I.1 and A.1 to A.5']),
   ('A model of peace\ntested on data',['Chapters 17 to 20']),
   ('Twenty failures at seams,\nfrom the inquiries',['Table 26.1']),
   ('What a record\ncannot show',['Chapters 13 and 19'])]
h3=0.69; y-=0.19+h3
for i in range(3): box(xs[i],y,bw,h3,*A[i],face='white',edge=M,lw=1.1)
y-=0.08+h3
for i in range(3): box(xs[i],y,bw,h3,*A[3+i],face='white',edge=M,lw=1.1)
ax.text(0.06,y-0.06,'The theorems behind these, and the earlier result each one builds on, are in Figure 26.1.',fontsize=9.6,va='top',color='#444444')
lw_=3.52; rx=0.06+lw_+0.10; rw=W-0.06-rx
arrow(0.06+lw_/2,y-0.28,y-0.52); arrow(rx+rw/2,y-0.28,y-0.52)
y-=0.68
band(0.06,y,'3','Where the ideas go next'); band(rx,y,'4','Open for others to take up')
top=y-0.19; bot=0.05
ax.add_patch(FancyBboxPatch((0.06,bot),lw_,top-bot,boxstyle='round,pad=0,rounding_size=0.05',facecolor='#f1f1f1',edgecolor='#9a9a9a',lw=0.8))
ax.add_patch(FancyBboxPatch((rx,bot),rw,top-bot,boxstyle='round,pad=0,rounding_size=0.05',facecolor='white',edgecolor=M,lw=1.1,linestyle=(0,(4,2.5))))
L=[([('Smart Power',1),(': the grid at book length',0)],),
   ([('Technological Leadership',1),(': the methods, for managers',0)],),
   ([('The Line That Holds',1),(': leadership when plans fail',0)],),
   ([('Integrity By Design',1),(' and ',0),('The Integrity Compass',1),(':',0)],[('the same ideas in conduct and ethics',0)]),
   ([('Both Your Houses',1),(': Iran and the United States',0)],),
   ([('Roots of Light',1),(', ',0),('The Empty Cup',1),(', ',0),('Resonant Threads',1),(':',0)],[('the life behind the work',0)])]
yy=top-0.085
ax.text(0.15,yy,'My other books',fontsize=10.2,fontweight='bold',va='top'); yy-=0.225
for item in L:
    for k,line in enumerate(item):
        x=0.15+(0.14 if k else 0)
        for s,it in line:
            t=ax.text(x,yy,s,fontsize=9.6,va='top',style='italic' if it else 'normal',color='black' if it else '#333333')
            x+=tw(t)
        yy-=0.165
    yy-=0.045
R=['When are the three conditions enough?','Opponents who act on purpose','A learned part with unknown drift','The two times, measured in institutions','Human oversight, measured in real use']
yy=top-0.085
ax.text(rx+0.09,yy,'Five of twenty-five problems',fontsize=10.2,fontweight='bold',va='top'); yy-=0.235
for r in R:
    ax.plot([rx+0.13],[yy-0.075],marker='s',ms=3.0,color=M)
    ax.text(rx+0.24,yy,r,fontsize=9.6,va='top',color='#222222'); yy-=0.215
ax.text(rx+0.09,yy-0.05,'All twenty-five, each with a place\nto start, are in Table 26.5.',fontsize=9.6,va='top',color='#444444',linespacing=1.12)
fig.savefig(os.path.join(HERE,'fig','fig_Concl_2.png'),dpi=300,facecolor='white')
