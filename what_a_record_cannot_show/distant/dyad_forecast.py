"""Which pairs of states will use force against each other next year? All pairs of states, 1946-2014. The outcome is the start, in year t+1, of a militarized dispute (COW MID 5.0) in which at least one side used force.
Inputs known at the end of year t only. Map: land border, water up to 400 miles, distance between borders. Reach: number of major powers in the pair, capabilities of the stronger and weaker side.
Commitment: defense pact between the two; number of states, allied to one, that had a forceful dispute with the other in the last ten years. History: disputes of the pair in the last 20 years and years since the last one.
Logistic regressions are fitted on the years before each test window and scored on the window. Intervals resample states."""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.argv=[sys.argv[0]]
import numpy as np, pandas as pd, distant_wars as W
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score
rd=W.rd
dd=rd('cow_ddy'); dd=dd[(dd.ccode1<dd.ccode2)&(dd.year>=1946)&(dd.year<=2013)].astype(int).reset_index(drop=True)
m=rd('cow_mid_ddydisps'); m=m[m.ccode1<m.ccode2]; f=m[(m.cowmidonset==1)&(m.hostlev>=4)]; on=set(zip(f.ccode1.astype(int),f.ccode2.astype(int),f.year.astype(int))); fat=set(zip(*[f[f.fatality>=1][c].astype(int) for c in('ccode1','ccode2','year')])); 
an=m[m.cowmidonset==1]; hist={}
for a,b,y in zip(an.ccode1.astype(int),an.ccode2.astype(int),an.year.astype(int)): hist.setdefault((a,b),[]).append(y)
fh={}
for a,b,y in on: fh.setdefault(a,{}).setdefault(b,[]).append(y); fh.setdefault(b,{}).setdefault(a,[]).append(y)
al=rd('atop_alliance'); al=al[(al.atop_defense==1)&(al.year>=1945)]; AL={}
for a,b,y in zip(al.ccode1.astype(int),al.ccode2.astype(int),al.year.astype(int)): AL.setdefault((a,y),set()).add(b); AL.setdefault((b,y),set()).add(a)
mj=rd('cow_majors'); mj=[(int(r.ccode),int(r.styear),int(r.endyear) if r.endyear<2016 else 2100) for r in mj.itertuples()]; maj=lambda c,y: any(k==c and a<=y<=b for k,a,b in mj)
nm=rd('cow_nmc'); cin={(int(c),int(y)):v for c,y,v in zip(nm.ccode,nm.year,nm.cinc)}
rows=np.empty((len(dd),12),dtype='f4'); memo={}
for n,(i,j,y) in enumerate(dd.itertuples(index=False)):
    c=W.ct(i,j,y); d=W.dist(i,j,y); h=[t for t in hist.get((i,j),()) if t<=y]
    k=(i,y); 
    if k not in memo: memo[k]={b for b,t in fh.get(i,{}).items() if any(y-10<v<=y for v in t)}
    k2=(j,y)
    if k2 not in memo: memo[k2]={b for b,t in fh.get(j,{}).items() if any(y-10<v<=y for v in t)}
    third=len((AL.get((i,y),set())-{j})&memo[k2])+len((AL.get((j,y),set())-{i})&memo[k])
    ci,cj=cin.get((i,y),np.nan),cin.get((j,y),np.nan)
    rows[n]=[c==1,2<=c<=5,d,maj(i,y)+maj(j,y),max(ci,cj) if ci==ci and cj==cj else np.nan,min(ci,cj) if ci==ci and cj==cj else np.nan,j in AL.get((i,y),()),third,sum(1 for t in h if t>y-20),y-max(h) if h else 60,(i,j,y+1) in on,(i,j,y+1) in fat]
P=pd.DataFrame(rows,columns='land water km majors strong weak pact third past20 since y fatal'.split()); P=pd.concat([dd,P],axis=1).dropna(); P['km']=np.log1p(P.km); P['strong']=np.log(P.strong+1e-5); P['weak']=np.log(P.weak+1e-5); P['third']=np.log1p(P.third); P['past20']=np.log1p(P.past20); P['since']=np.exp(-P.since/8); P['pact']=P.pact.astype(float)
me=nm.pivot(index='year',columns='ccode',values='milex').astype(float); me=me.where(me>0); L=np.log(me.interpolate(limit=2,limit_area='inside')); g=(L-L.shift(4))/4; g=g.sub(g.median(axis=1),axis=0).clip(-.6,.6); G={(int(c),int(y)):g.at[y,c] for c in g for y in g.index if y>=1940 and g.at[y,c]==g.at[y,c]}
ga=np.array([G.get((i,y),0.) for i,y in zip(P.ccode1,P.year)]); gb=np.array([G.get((j,y),0.) for j,y in zip(P.ccode2,P.year)]); P['gmin']=np.minimum(ga,gb); P['gmax']=np.maximum(ga,gb)
M={'map':['land','water','km'],'map + arms growth':['land','water','km','gmin','gmax'],'map + reach':['land','water','km','majors','strong','weak'],'map + commitments':['land','water','km','pact','third'],'map + past disputes':['land','water','km','past20','since'],'map + reach + commitments + past disputes':['land','water','km','majors','strong','weak','pact','third','past20','since'],'all of these + arms growth':['land','water','km','majors','strong','weak','pact','third','past20','since','gmin','gmax'],'ties without the map':['majors','strong','weak','pact','third','past20','since']}
P.to_pickle('panel.pkl')
if 'PANEL' in __import__('os').environ: raise SystemExit
WN=[(1980,1989),(1990,1999),(2000,2013)]; far=((P.land==0)&(P.water==0)).values; S={k:np.full(len(P),np.nan) for k in M}
for a,b in WN:
    tr=(P.year<a-1).values; te=((P.year>=a-1)&(P.year<=b)&(P.year<=2013)).values
    if b!=2013: te=te&(P.year<b).values
    for k,v in M.items():
        sc=StandardScaler().fit(P.loc[tr,v]); lr=LogisticRegression(C=1.,max_iter=3000).fit(sc.transform(P.loc[tr,v]),P.y[tr]); S[k][te]=lr.predict_proba(sc.transform(P.loc[te,v]))[:,1]
win=np.zeros(len(P),int)
for w,(a,b) in enumerate(WN): win[((P.year>=a-1)&(P.year<(b if b!=2013 else 2014))).values]=w+1
def auc(k,sub,w=None): return np.mean([roc_auc_score(P.y[(win==q)&sub],S[k][(win==q)&sub],sample_weight=None if w is None else w[(win==q)&sub]) for q in(1,2,3)])
def rep(name,sub):
    print(f'\n{name}: pair-years {int(((win>0)&sub).sum())}, onsets of force {int(P.y[(win>0)&sub].sum())}, of these with a death {int(P.fatal[(win>0)&sub].sum())}, distinct pairs {len(P[(win>0)&sub&(P.y==1)].drop_duplicates(["ccode1","ccode2"]))}')
    for k in M:
        top=[]
        for q in(1,2,3): g=(win==q)&sub; t=np.quantile(S[k][g],.99); top.append(P.y[g&(S[k]>=t)].sum())
        print(f'   {k:45s} AUC {auc(k,sub):.3f}   share of onsets in the top 1 percent of pairs {sum(top)/P.y[(win>0)&sub].sum():.2f}')
allp=np.ones(len(P),bool); rep('all pairs',allp); rep('pairs with no land border and more than 400 miles of water',far)
q=(win>0)&(P.y==1); print('\nshare of onsets of force, in the test years, between such distant pairs',round(far[q].mean(),3),'; with a death',round(far[(win>0)&(P.fatal==1)].mean(),3),'; distant onsets with at least one major power',round((P.majors[q&far]>0).mean(),2),'; share of distant pairs with one',round((P.majors[(win>0)&far]>0).mean(),3))
states=np.unique(np.r_[P.ccode1,P.ccode2]); ix={s:n for n,s in enumerate(states)}; i1=P.ccode1.map(ix).values; i2=P.ccode2.map(ix).values; rng=np.random.default_rng(5)
base='map'; F={}
for r in range(200):
    c=np.bincount(rng.integers(0,len(states),len(states)),minlength=len(states)); w=(c[i1]*c[i2]).astype(float)
    for sub,nm_ in((far,'distant'),(allp,'all')):
        try: b0=auc(base,sub,w); [F.setdefault((nm_,k),[]).append(auc(k,sub,w)-b0) for k in M if k!=base]
        except ValueError: pass
print()
for (nm_,k),v in F.items(): print(f'{nm_:8s} {k} minus the map alone: {auc(k,far if nm_=="distant" else allp)-auc("map",far if nm_=="distant" else allp):+.3f} (95 percent {np.percentile(v,2.5):+.3f} to {np.percentile(v,97.5):+.3f})')
# the same without major powers in the pair
rep('distant pairs without a major power',far&(P.majors==0).values)
P[['ccode1','ccode2','year','y','fatal']].assign(far=far,win=win,**{k:S[k] for k in('map','map + reach + commitments + past disputes')})[win>0].to_pickle('scores.pkl')
