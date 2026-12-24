"""Figures 19.3, 19.4, 19.5, 20.1, 21.8, 22.4, 22.5, and 26.3, written to run/fig/. The figures as printed in the book are in fig/. Run pipe_reserve.py and arms/five_years.py first; they write the two files read here."""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
os.makedirs('run/fig',exist_ok=True)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.stats import norm
from matplotlib import font_manager as fm
FONT=next((n for n in('Liberation Serif','Times New Roman','DejaVu Serif') if n in {x.name for x in fm.fontManager.ttflist}),'serif')
plt.rcParams.update({'font.family':FONT,'mathtext.fontset':'stix','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.8,'xtick.major.width':.8,'ytick.major.width':.8})
MA='#7A0019'; GR='#6b6b6b'; LG='#bdbdbd'
def late(r,P): r=np.maximum(r,1e-9); return norm.cdf((r-1)*np.sqrt(P/r))+np.exp(2*P+norm.logcdf(-(1+r)*np.sqrt(P/r)))
# 19.4: one house, December 27, 2006
d=pd.read_csv('data/household_power_consumption.txt',sep=';',na_values='?',usecols=['Date','Time','Global_active_power'],nrows=30000); d=d[d.Date=='27/12/2006']; y=d.Global_active_power.values; h=np.arange(1440)/60
f,a=plt.subplots(figsize=(6.5,2.55)); a.plot(h,y,color=GR,lw=.7); q=np.arange(0,1440,15); a.plot(h[q],y[q],'o',color=MA,ms=3.4)
a.axhline(4,color='k',lw=.8,ls=(0,(5,4))); a.text(23.9,4.1,'4 kW, a level chosen for the test',ha='right',fontsize=10)
a.annotate('5.560 kW at 7:09 a.m.',xy=(7.15,5.56),xytext=(8.6,5.42),fontsize=10.5,va='center',arrowprops=dict(arrowstyle='-',lw=.8)); a.annotate('2.988 kW, the highest of the 96 readings',xy=(19.5,2.988),xytext=(18.9,3.5),fontsize=10.5,ha='right',va='center',color=MA,arrowprops=dict(arrowstyle='-',lw=.8,color=MA))
a.set_xlim(0,24); a.set_ylim(0,6); a.set_xticks(range(0,25,3)); a.set_xticklabels(['midnight','3','6','9','noon','3','6','9','midnight']); a.set_ylabel('Power, kW'); f.tight_layout(pad=.4); f.savefig('run/fig/fig_19_4.png',dpi=300); plt.close(f)
# 19.5: two years with the same risk
H=-np.log(.98); t=np.linspace(0,1,201); c=lambda w: 100*(1-np.exp(-H*np.where(t<=.5,2*w*t,w+2*(1-w)*(t-.5))))
f,a=plt.subplots(figsize=(6.5,2.45)); a.plot(12*t,c(.9),color=MA,lw=1.8); a.plot(12*t,c(.1),color='k',lw=1.8); a.plot([6,6],[c(.9)[100],c(.1)[100]],'o',color='k',ms=0); a.plot(6,c(.9)[100],'o',color=MA,ms=5); a.plot(6,c(.1)[100],'o',color='k',ms=5)
a.text(6.2,1.63,'1.80 percent by the end of June',color=MA,fontsize=10.5); a.text(6.35,.12,'0.20 percent by the end of June',fontsize=10.5); a.text(.45,1.42,'risk early\nin the year',color=MA,fontsize=10.5); a.text(8.3,1.02,'risk late in the year',fontsize=10.5,ha='right'); a.text(11.9,2.04,'2 percent',ha='right',fontsize=10.5)
a.set_xlim(0,12); a.set_ylim(0,2.2); a.set_xticks([0,3,6,9,12]); a.set_xticklabels(['January 1','April 1','July 1','October 1','December 31']); a.set_ylabel('Chance of onset so far, %'); f.tight_layout(pad=.4); f.savefig('run/fig/fig_19_5.png',dpi=300); plt.close(f)
# 21.8 (the file keeps the name fig_21_7.png)
f,(a,b)=plt.subplots(1,2,figsize=(6.5,2.75)); r=np.linspace(.01,2,400)
for P,col,ls in ((1,LG,'-'),(4.4,MA,'-'),(25,'k','-')): a.plot(r,100*late(r,P),color=col,lw=1.8,ls=ls,label=f'Pe = {P}')
a.legend(frameon=False,loc='upper left',handlelength=1.3,fontsize=10,borderpad=0,labelspacing=.3)
a.axvline(1,color='k',lw=.8,ls=(0,(5,4))); a.text(1.03,4,'time from\nequation (21.3)',fontsize=9.5)
a.set_xlim(0,2); a.set_ylim(0,102); a.set_xticks([0,.5,1,1.5,2]); a.set_xlabel('Time, as a multiple of the computed time'); a.set_ylabel('Chance the margin is gone, %'); a.set_title('A',loc='left',fontweight='bold',fontsize=11)
x=np.linspace(2,6.5,300); ub=lambda x:3+200*norm.cdf(-(10-x)/np.sqrt(x)); ex=lambda x:3+100*(norm.cdf((x-10)/np.sqrt(x))+np.exp(20+norm.logcdf(-(10+x)/np.sqrt(x)))); b.plot(x,ub(x),color=MA,lw=1.8); b.plot(x,ex(x),color='k',lw=1.4,ls=(0,(1.5,1.5)))
b.axhline(5,color='k',lw=.8,ls=(0,(5,4))); T5=4.868; b.plot([T5,T5],[0,5],color='k',lw=.8); b.plot(T5,5,'o',color='k',ms=4.5); b.text(T5-.1,5.6,'4 h 52 min',ha='right',fontsize=10); b.text(2.05,5.25,'5 percent',fontsize=9.5); b.text(6.0,17.2,'bound\n(21.21)',color=MA,ha='right',va='center',fontsize=10); b.annotate('steady loss,\nsteady noise',xy=(6.2,ex(6.2)),xytext=(5.9,3.2),fontsize=9.5,va='center',ha='center',arrowprops=dict(arrowstyle='-',lw=.7))
b.set_xlim(2,6.5); b.set_ylim(0,20); b.set_yticks([0,5,10,15,20]); b.set_xlabel('Time allowed for the response, hours'); b.set_ylabel('Chance of being too late, %'); b.set_title('B',loc='left',fontweight='bold',fontsize=11)
f.tight_layout(pad=.4,w_pad=1.6); f.savefig('run/fig/fig_21_7.png',dpi=300); plt.close(f)
# 22.5
z=np.load('pipe_case_60.npz'); f,(a,b)=plt.subplots(1,2,figsize=(6.5,2.75)); x=z['x']/1e3; P=z['P']/1e5
a.plot(x,P[0],color='k',lw=1.8); a.plot(x,P[-1],color=MA,lw=1.8); a.axhline(35,color='k',lw=.8,ls=(0,(5,4))); a.fill_between(x,35,P[-1],color='#e9d3d7',lw=0)
a.text(68,56.5,'before the loss',fontsize=10); a.text(34,39.6,'gas still in the pipe,\nout of reach at the gate',color=MA,fontsize=9.5,ha='left',va='center'); a.text(5,46.6,'1 h 37 min later',color=MA,fontsize=10,va='center'); a.text(3,33.2,'lowest pressure the plant can use',fontsize=9.5,va='center')
a.set_xlim(0,160); a.set_ylim(31,62); a.set_xlabel('Distance from the inlet, km'); a.set_ylabel('Pressure, bar'); a.set_title('A',loc='left',fontweight='bold',fontsize=11)
t=z['t']/3600; g=z['g']/1e5; T=float(z['T'])/3600; b.plot(t,g,color=MA,lw=1.8); b.axhline(35,color='k',lw=.8,ls=(0,(5,4))); b.plot(T,35,'o',color=MA,ms=5); i=np.argmax(g<.99*g[0]); b.plot(t[i],g[i],'o',mfc='w',mec=MA,ms=5.5)
b.annotate('down 1 percent\nafter 47 min',xy=(t[i],g[i]),xytext=(1.5,37.55),fontsize=9.5,va='center',arrowprops=dict(arrowstyle='-',lw=.7)); L=float(z['lump'])/3600; b.plot([L,L],[34.4,35.6],color='k',lw=1.4); b.text(L-.05,36.0,'one-tank answer,\n5 h 20 min',ha='right',fontsize=9.5,va='center'); b.text(T+.15,34.55,'limit at 1 h 37 min',fontsize=9.5,color=MA,va='center')
b.set_xlim(0,5.7); b.set_ylim(34,38); b.set_xlabel('Hours after the loss of supply'); b.set_ylabel('Pressure at the plant, bar'); b.set_title('B',loc='left',fontweight='bold',fontsize=11)
f.tight_layout(pad=.4,w_pad=1.6); f.savefig('run/fig/fig_22_5.png',dpi=300); plt.close(f)

# 22.4: Rhode Island, January 21, 2019 (Eastern Time)
d=pd.read_csv('rhode/rhode_curves.csv'); h=pd.read_csv('rhode/head.csv'); t=d.iloc[:,0].values-24+1; K=0.00021181679450874092; pr=np.sqrt(np.maximum((d.up+14.7)**2-K*d.flow**2,0))-14.7; m=(t>=1)&(t<=16)
f,(a,b)=plt.subplots(2,1,figsize=(6.5,4.0),sharex=True,gridspec_kw=dict(height_ratios=[3.2,1.1]))
a.plot(h.iloc[:,0]+1,h['head'],color='k',lw=1.8); a.plot(t[m],d.up.interpolate()[m],color=GR,lw=1.8); a.plot(t[m],d.gate[m],color=MA,lw=2.0); a.plot(t[m],pr.interpolate()[m],color='k',lw=1.2,ls=(0,(1.5,1.5))); a.axhline(100,color='k',lw=.8,ls=(0,(5,4)))
a.text(1.2,752,'head of the branch line',fontsize=10.5,va='bottom'); a.text(1.2,612,'four miles from the station',color=GR,fontsize=10.5,va='bottom'); a.text(5.0,285,'Portsmouth station',color=MA,fontsize=10.5,ha='left',va='center'); a.text(1.2,108,'minimum, 100 psi',fontsize=10,va='bottom'); a.annotate('computed from\nequation (22.13)',xy=(12.6,float(np.interp(12.6,t[m],pr.interpolate()[m]))),xytext=(13.9,160),fontsize=10,va='center',ha='center',arrowprops=dict(arrowstyle='-',lw=.7))
for x,l in((4.75,'Providence plant\nstops, 4:45'),): a.plot([x,x],[0,565],color='k',lw=.7,ls=':'); a.text(x+.08,8,l,fontsize=9.5,va='bottom')
a.axvline(10,color='k',lw=.7,ls=':'); a.text(9.92,8,'below 100\nat 10:00',fontsize=9.5,ha='right',va='bottom') ; a.set_ylim(0,810); a.set_ylabel('Pressure, psi (gauge)'); a.set_yticks(range(0,801,200))
b.plot(t[m],d.flow[m]/1000,color=MA,lw=1.6); b.set_ylabel('Flow'); b.text(15.9,12.4,'flow at Portsmouth, thousand dekatherms a day',fontsize=10,ha='right',va='bottom'); b.set_ylim(11.5,26); b.set_yticks([15,20,25]); b.set_xlim(1,16); b.set_xticks(range(2,17,2)); b.set_xticklabels(['2 a.m.','4','6','8','10','noon','2 p.m.','4'])
f.align_ylabels(); f.tight_layout(pad=.4,h_pad=.6); f.savefig('run/fig/fig_22_4.png',dpi=300); plt.close(f)

# 19.3: Richardson's line stopped at 1912; chance of war within five years, computed in real time
T=np.array([199.2,204.8,214.9,238.7,289.0]); mid=(T[1:]+T[:-1])/2; inc=np.diff(T); k,b0=np.polyfit(mid[:3],inc[:3],1); s13=(T[3]*(1+k/2)+b0)/(1-k/2)
f,(a,b)=plt.subplots(1,2,figsize=(6.5,2.95),gridspec_kw=dict(width_ratios=[1,1.18])); x=np.linspace(190,275,10); a.plot(x,k*x+b0,color='k',lw=1.3); a.plot(mid[:3],inc[:3],'o',color='k',ms=5); a.plot((s13+T[3])/2,s13-T[3],'o',mfc='w',mec=MA,mew=1.6,ms=9); a.plot(mid[3],inc[3],'o',color=MA,ms=4.5)
for x_,y_,l in zip(mid[:3],inc[:3],('1909 to 1910','1910 to 1911','1911 to 1912')): a.text(x_+3.2,y_-1.0,l,fontsize=9.5,va='top')
a.text(258,53,'1912 to 1913:\nring, computed\ndot, actual',color=MA,fontsize=9.5,ha='right',va='center'); a.set_xlim(190,275); a.set_ylim(0,62); a.set_xlabel('Four budgets together, million pounds'); a.set_ylabel('Increase in the year, million pounds'); a.set_title('A',loc='left',fontweight='bold',fontsize=11)
P=pd.read_pickle('arms/five.pkl'); g=lambda i,j: 100*P[(P.i==i)&(P.j==j)&P.year.between(1900,1913)].set_index('year')['ties']
for (i,j),c,ls,l,(tx,ty) in (((300,345),MA,'-','Austria-Hungary\nand Serbia',(1908.9,6.75)),((220,255),'k','-','France and\nGermany',(1900.2,4.2)),((200,255),GR,'-','Britain and\nGermany',(1900.1,.35)),((200,365),'k',(0,(1.5,1.5)),'Britain and Russia',(1905.4,8.5))):
    v=g(i,j); b.plot(v.index,v.values,color=c,lw=1.9 if ls=='-' else 1.4,ls=ls); b.lines[-1].set_label(l.replace('\n',' '))
b.set_xlim(1900,1913.3); b.set_ylim(0,14.5); b.legend(frameon=False,loc='upper left',fontsize=9.5,handlelength=1.5,borderpad=0,labelspacing=.25); b.set_yticks([0,2,4,6,8,10]); b.set_xticks([1900,1904,1908,1912]); b.set_xlabel('End of the year'); b.set_ylabel('Chance of war in five years, %'); b.set_title('B',loc='left',fontweight='bold',fontsize=11)
f.tight_layout(pad=.4,w_pad=1.4); f.savefig('run/fig/fig_19_3.png',dpi=300); plt.close(f); print('fit through 1912: slope',k,'1913 computed',s13)

# 26.3 (the picture file keeps the name fig_26_2.png): the share of the time to the limit that had passed before anyone saw the trouble (Table 26.4)
C=[('Ohio, August 14, 2003','112 minutes',81),('Aquidneck Island, January 21, 2019','5 hours 15 minutes',70),('A person on insulin, worked example','15 minutes',67),('A new armed conflict, read from monthly deaths','the six months before it',100),('Maersk, June 2017','hours',100),
   ('Texas, February 15, 2021','9 minutes',0),('Silicon Valley Bank, March 2023','one day',0),('Heathrow, March 2025','6 years 8 months',0)]
f,a=plt.subplots(figsize=(6.5,3.35)); Y=[8.3,7.3,6.3,5.3,4.3,2.4,1.4,0.4]
for (n,w,s),y in zip(C,Y):
    a.barh(y,100,height=.6,color='#e4e4e4',lw=0); a.barh(y,s,height=.6,color=MA,lw=0)
    a.text(-3,y+.14,n,ha='right',va='center',fontsize=10); a.text(-3,y-.26,w,ha='right',va='center',fontsize=8.5,color=GR)
    if s: a.text(s-2,y,'all' if s==100 else f'{s}%',ha='right',va='center',fontsize=10.5,color='w')
    else: a.text(2,y,'0   seen from the start',ha='left',va='center',fontsize=10)
a.text(0,8.86,'Sight failed',fontsize=10,style='italic',va='bottom'); a.text(0,2.96,'Sight was good, and the time went afterward',fontsize=10,style='italic',va='bottom')
a.set_xlim(0,100); a.set_ylim(-.1,9.5); a.set_yticks([]); a.set_xticks([0,25,50,75,100]); a.set_xticklabels(['0','25','50','75','100%']); a.spines['left'].set_visible(False)
a.set_xlabel('Share of the whole time that passed before anyone saw'); f.tight_layout(pad=.4); f.savefig('run/fig/fig_26_2.png',dpi=300); plt.close(f)

# 20.1: what the record says about each coupling of the peace model (Tables 20.1 and C.7; Chapter 19)
COL=['Confirmed\non later\nyears','Seen, weak or\nunconfirmed','Looked for,\nnot found','No public\nrecord']
ROW=[('Inside one society',None),('Violence feeds later violence (R2)',0),('Institutions hear and answer grievance (B1)',1),('Trust and enforcement together hold violence down',1),('Arms spending draws down reserves',1),('Reserves hold violence down',2),('Fear and hoarding (R1)',3),('The delays of the loops, and how trust changes',3),
     ('Between societies',None),('Deaths across a border raise the risk next door',0),('Pacts and reach carry force to distant states',0),('One state\u2019s arms answer its neighbor\u2019s (R3)',1),('Agreements and outside management (B2)',1)]
f,a=plt.subplots(figsize=(6.5,4.0)); X=[0,1.25,2.5,3.75]; n=len(ROW); E=[-.62,.62,1.87,3.12,4.37]
for k,(lab,c) in enumerate(ROW):
    y=n-1-k
    if c is None: a.text(-.8,y-.08,lab,fontsize=10.5,style='italic',ha='right',va='center'); continue
    a.plot([E[0],E[-1]],[y,y],color='#dddddd',lw=.6,zorder=1); a.text(-.8,y,lab,ha='right',va='center',fontsize=10)
    a.plot(X[c],y,'o',ms=9,zorder=3,**[dict(mfc=MA,mec=MA),dict(mfc='#8c8c8c',mec='#8c8c8c'),dict(mfc='w',mec='k',mew=1.3),dict(mfc='w',mec='#8c8c8c',mew=1.3)][c])
    if c==3: a.plot([X[c]-.11,X[c]+.11],[y,y],color='#8c8c8c',lw=1.3,zorder=4)
for x,t in zip(X,COL): a.text(x,n-.3,t,ha='center',va='bottom',fontsize=9.5,linespacing=1.05)
for x in E: a.plot([x,x],[-.5,n-.5],color='#cfcfcf',lw=.6,zorder=0)
a.set_xlim(-5.45,4.45); a.set_ylim(-.6,n+1.3); a.axis('off'); f.tight_layout(pad=.3); f.savefig('run/fig/fig_20_1.png',dpi=300); plt.close(f)
