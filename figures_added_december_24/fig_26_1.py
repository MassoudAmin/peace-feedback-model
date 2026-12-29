"""
Figure 26.1: a map of the theorems, propositions and lemmas of the book, the earlier work each family builds on,
and the open problems each leaves. The text is that of the book. No data files.
Run: python figures_added_december_24/fig_26_1.py   (writes figures_added_december_24/fig/fig_26_1.png)
"""
import os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, 'fig'), exist_ok=True)
FONT = 'Liberation Serif' if any('Liberation Serif' in f.name for f in fm.fontManager.ttflist) else 'DejaVu Serif'
from matplotlib.patches import Rectangle, FancyArrowPatch
plt.rcParams.update({'font.family':FONT,'font.size':8.4})
M='#7a0019'; G='#555555'
W,H=6.5,7.33
fig=plt.figure(figsize=(W,H),dpi=300)
ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,W); ax.set_ylim(0,H); ax.axis('off')
rend=fig.canvas.get_renderer()
def tw(s,fs,weight='normal',style='normal'):
    t=ax.text(0,0,s,fontsize=fs,fontweight=weight,fontstyle=style); w=t.get_window_extent(rend).width/fig.dpi; t.remove(); return w
def wrap(s,width,fs,style='normal'):
    words=s.split(' '); lines=[]; cur=''
    for w in words:
        t=(cur+' '+w).strip()
        if tw(t,fs,style=style)<=width or not cur: cur=t
        else: lines.append(cur); cur=w
    if cur: lines.append(cur)
    return lines
FS=8.3; LH=0.127; FSB=7.6; LHB=0.116
def box(x,y_top,w,title,chap,items,builds,opn,minh=None,draw=True):
    """items: list of (label,name,indent) ; returns bottom y"""
    pad=0.07; y=y_top-pad
    out=[]
    out.append(('t',x+pad,y-0.11,title)); y-=0.155
    out.append(('c',x+pad,y-0.10,chap)); y-=0.165
    for lab,name,ind in items:
        if lab is None:
            out.append(('s',x+pad,y-0.10,name)); y-=LH+0.02; continue
        xi=x+pad+ind*0.11
        lw=tw(lab+' ',FS,weight='bold')
        lines=wrap(name,w-2*pad-ind*0.11-lw,FS)
        out.append(('l',xi,y-0.10,lab))
        for k,ln in enumerate(lines):
            out.append(('n',xi+lw,y-0.10,ln)); y-=LH
        y-=0.012
    y-=0.035
    out.append(('rule',x+pad,y,w-2*pad)); y-=0.03
    bl=wrap('Builds on: '+builds,w-2*pad,FSB,style='italic')
    for ln in bl: out.append(('b',x+pad,y-0.095,ln)); y-=LHB
    if opn:
        y-=0.02
        for ln in wrap(opn,w-2*pad,FSB): out.append(('o',x+pad,y-0.095,ln)); y-=LHB
    y-=pad-0.02
    if minh and y_top-y<minh: y=y_top-minh
    if draw:
        ax.add_patch(Rectangle((x,y),w,y_top-y,facecolor='white',edgecolor='#222222',lw=0.9))
        for k,xx,yy,s in out:
            if k=='t': ax.text(xx,yy,s,fontsize=9.0,fontweight='bold',va='baseline')
            elif k=='c': ax.text(xx,yy,s,fontsize=7.9,color=G,va='baseline')
            elif k=='s': ax.text(xx,yy,s,fontsize=FS,fontstyle='italic',va='baseline')
            elif k=='l': ax.text(xx,yy,s,fontsize=FS,fontweight='bold',va='baseline')
            elif k=='n': ax.text(xx,yy,s,fontsize=FS,va='baseline')
            elif k=='b': ax.text(xx,yy,s,fontsize=FSB,fontstyle='italic',color=G,va='baseline')
            elif k=='o': ax.text(xx,yy,s,fontsize=FSB,color=M,va='baseline')
            elif k=='rule': ax.plot([xx,xx+s],[yy,yy],color='#bdbdbd',lw=0.6)
    return y
ax.text(0.03,H-0.05,'Three conditions are necessary. In three classes of systems a guarantee is possible.',fontsize=11,fontweight='bold',va='top')
ax.text(0.03,H-0.265,'Each box lists results of this book. In italic under them: the earlier work they build on. Last line: what is still open.',fontsize=8.9,color='#444444',va='top')
gap=0.09; x1=0.03; w1=2.08; w2=2.22; w3=W-0.06-w1-w2-2*gap
xA,xB,xC=x1,x1+w1+gap,x1+w1+gap+w2+gap
A=dict(title='What a record can show',chap='Chapters 1 and 19',items=[
 ('Thm 1.1','Kalman’s rank test: when the readings determine the state',0),
 ('Prop 19.1','a record filled in later, read as a sensor',0),
 ('Prop 19.2','an episode between two readings',0),
 ('Thm 19.1','what a yearly record leaves open',0)],
 builds='Kalman (1963), the rank test. Croushore and Stark (2001), data as they were on each date. Karatzas and Shreve (1991), Brownian motion fixed at both ends.',
 opn='Open: problems 12 and 13 of the fourteen.')
B=dict(title='How much time is left',chap='Chapters 15, 21, and 23',items=[
 ('Prop 15.1','changing the goal under delay',0),
 ('Prop 21.1','the computed time is usually too long',0),
 ('Thm 21.1','a bound on being too late',0),
 ('Cor 21.1','the reserve a response time requires',1),
 ('Prop 21.2','several margins with shared shocks',0),
 ('Prop 23.1','a forecast as a negative delay',0)],
 builds='Redner (2001), first-passage times. Karatzas and Shreve (1991), Brownian motion. Esary, Proschan, and Walkup (1967), association. Liu and Ozay (2025), preview.',
 opn='Open in the mathematics: 7.')
C=dict(title='How long a reserve lasts',chap='Chapters 2, 5, and 22',items=[
 ('Prop 22.1','the endurance of a pipe',0),
 ('Thm A.11','an average that hides the deadline',0),
 ('Prop A.2','energy of a ramp-limited hand-off',0),
 ('Thm A.3','the protection rule keeps the floor',0),
 ('Thm A.6','contract sets for a battery and a generator',0),
 ('Lemma A.1','with Props A.4, A.5: the sampled loop',0)],
 builds='Himpe, Grundel, and Benner (2021), flow in a pipe. Ha (2026, forthcoming), the microgrid controller.',
 opn='Open: problem 2 of the fourteen.')
ytop1=H-0.50
hA=ytop1-box(xA,ytop1,w1,draw=False,**A); hB=ytop1-box(xB,ytop1,w2,draw=False,**B); hC=ytop1-box(xC,ytop1,w3,draw=False,**C)
h1=max(hA,hB,hC)
for x,w,b in [(xA,w1,A),(xB,w2,B),(xC,w3,C)]: box(x,ytop1,w,minh=h1,**b)
ybot1=ytop1-h1
# conditions band
yb_top=ybot1-0.21; bh=0.86
ax.add_patch(Rectangle((x1,yb_top-bh),W-0.06,bh,facecolor='#efe6e8',edgecolor=M,lw=1.1))
ax.text(W/2,yb_top-0.15,'The three conditions, each necessary  (Proposition 15.2)',fontsize=9.6,fontweight='bold',ha='center',va='center',color='black')
for x,w,s in [(xA,w1,'Sight and authority\nat the seam'),(xB,w2,'Correction before\npropagation'),(xC,w3,'Reserve outlasts\nrepair')]:
    ax.add_patch(Rectangle((x+0.12,yb_top-0.62),w-0.24,0.36,facecolor='white',edgecolor=M,lw=0.8))
    ax.text(x+w/2,yb_top-0.44,s,fontsize=8.8,ha='center',va='center',linespacing=1.12)
    ax.add_patch(FancyArrowPatch((x+w/2,ybot1-0.02),(x+w/2,yb_top+0.02),arrowstyle='-|>',mutation_scale=9,lw=1.1,color='#222222'))
ax.text(W/2,yb_top-0.745,'Builds on: Aubin (1991), viability. Schweppe (1968), the states consistent with bounded errors. Bertsekas and Rhodes (1971), target tubes.',fontsize=FSB,fontstyle='italic',color=G,ha='center',va='center')
ybandbot=yb_top-bh
ax.text(W/2,ybandbot-0.165,'Necessary is not sufficient. In three classes of systems the book proves a guarantee.   Open in the mathematics: 4.',fontsize=8.6,ha='center',va='center',color='black')
# row 3
ytop3=ybandbot-0.37
wD=2.04; wE=2.68; wF=W-0.06-wD-wE-2*gap
xD,xE,xF=x1,x1+wD+gap,x1+wD+gap+wE+gap
Dd=dict(title='Where a failure can travel',chap='Chapter 7: flows set by physics',items=[
 ('Lemma A.7','one pattern of flows',0),
 ('Thm 7.1','a failure stays in its block',1),
 ('Thm 7.2','where a change of supply travels',1),
 ('Prop 7.1','flows stay local, levels change everywhere',1),
 ('Thm 7.3','a containment certificate',1),
 ('Prop 7.2','the certificate with probabilities',2),
 ('Thm 7.4','alternating current, lossless lines',0),
 ('Prop 7.3','blocks that share a node',0)],
 builds='Guo, Liang, Zocca, Low, and Wierman (2021a, 2021b), the blocks for direct-current power flow. Birkhoff and Diaz (1956), one pattern of flows.',
 opn='Open in the mathematics: 2, 6, 8.')
Ee=dict(title='When losses add',chap='Chapters 8 and 26: cooperative systems',items=[
 (None,'The exact test',0),
 ('Lemmas A.8 to A.10','tests by a positive vector',0),
 ('Thm 8.1','exact condition for a positive pair',1),
 ('Cor 8.1 to 8.3','one state each, amplification, delay',2),
 ('Cor 8.4','couplings of any sign',2),
 ('Thm 8.2','the test in continuous time',1),
 (None,'With an operator and a limit on one side',0),
 ('Thm 8.3','when a sensor cannot help',0),
 ('Cor 8.5','promises between operators',1),
 ('Thm 26.1','the recoverable set',1),
 ('Thm 8.4','one common cause',0)],
 builds='Zames (1966), small gain. Berman and Plemmons (1994) and Farina and Rinaldi (2000), positive systems. Angeli and Sontag (2003) and Sadraddini and Belta (2016), cooperative systems. Witsenhausen (1968), separate information. Bertsekas and Rhodes (1971), target tubes.',
 opn='Open in the mathematics: 1, 3, 6, 9, 10.')
Ff=dict(title='A learned model',chap='in the loop: Chapter 13',items=[
 ('Thm 13.1','a loop that stays close to its data',0),
 ('Thm 13.2','a local bound',0),
 ('Thm 13.3','several loops together',0),
 ('Prop 13.1','drift between retrainings',0)],
 builds='Zames (1966), Jiang, Teel, and Praly (1994), and Dashkovskiy, Rüffer, and Wirth (2007), small gain.',
 opn='Open in the mathematics: 5, 11.')
hs=[ytop3-box(x,ytop3,w,draw=False,**b) for x,w,b in [(xD,wD,Dd),(xE,wE,Ee),(xF,wF,Ff)]]
h3=max(hs)
for x,w,b in [(xD,wD,Dd),(xE,wE,Ee),(xF,wF,Ff)]:
    box(x,ytop3,w,minh=h3,**b)
    ax.add_patch(FancyArrowPatch((x+w/2,ybandbot-0.28),(x+w/2,ytop3+0.02),arrowstyle='-|>',mutation_scale=9,lw=1.1,color='#222222'))
fig.savefig(os.path.join(HERE, 'fig', 'fig_26_1.png'),dpi=300,facecolor='white')

print('wrote', os.path.join('fig', 'fig_26_1.png'))
