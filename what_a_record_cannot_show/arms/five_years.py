"""Does the computed probability of war rise four to five years ahead? Pairs of states with a common border or at least one major power, 1816-2007.
Outcome at the end of year t: a COW inter-state war between the two begins in years t+1 to t+5. For every year t the model is fitted only on pair-years s <= t-5, whose outcomes were known by the end of t.
Inputs, all known at the end of year t: border or water; major powers in the pair; defense pacts; allies of one side in a forceful dispute with the other in the last ten years; the pair's own disputes in the last 20 years;
capabilities; and arms: the growth of each side's military expenditure over the last five years, less the median growth of all states in the same years, which takes out inflation and the change of currency unit in 1914."""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,'../distant'); sys.argv=[sys.argv[0]]
import numpy as np, pandas as pd, distant_wars as W
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score
rd=W.rd; H=5
dd=rd('cow_ddy'); dd=dd[(dd.ccode1<dd.ccode2)&(dd.year>=1816)&(dd.year<=2007)].astype(int)
mj=rd('cow_majors'); mj=[(int(r.ccode),int(r.styear),int(r.endyear) if r.endyear<2016 else 2100) for r in mj.itertuples()]; maj=lambda c,y: any(k==c and a<=y<=b for k,a,b in mj)
MJ={(c,y) for c in {k for k,_,_ in mj} for y in range(1816,2010) if maj(c,y)}
nm=rd('cow_nmc'); nm=nm[nm.year<=2010]; me=nm.pivot(index='year',columns='ccode',values='milex').astype(float); me=me.where(me>0); me.loc[:1913]*=4.86; L=np.log(me.interpolate(limit=2,limit_area='inside')); 
g=(L-L.shift(4))/4; g=g.sub(g.median(axis=1),axis=0).clip(-.6,.6); G={(int(c),int(y)):g.at[y,c] for c in g for y in g.index if g.at[y,c]==g.at[y,c]}
cin={(int(c),int(y)):v for c,y,v in zip(nm.ccode,nm.year,nm.cinc)}
m=rd('cow_mid_ddydisps'); m=m[m.ccode1<m.ccode2]; an=m[m.cowmidonset==1]; hist={}
for a,b,y in zip(an.ccode1.astype(int),an.ccode2.astype(int),an.year.astype(int)): hist.setdefault((a,b),[]).append(y)
fh={}; f=an[an.hostlev>=4]
for a,b,y in zip(f.ccode1.astype(int),f.ccode2.astype(int),f.year.astype(int)): fh.setdefault(a,{}).setdefault(b,[]).append(y); fh.setdefault(b,{}).setdefault(a,[]).append(y)
al=rd('atop_alliance'); al=al[al.atop_defense==1]; AL={}
for a,b,y in zip(al.ccode1.astype(int),al.ccode2.astype(int),al.year.astype(int)): AL.setdefault((a,y),set()).add(b); AL.setdefault((b,y),set()).add(a)
w=rd('cow_war_inter'); w=w[(w.sidea1!=w.sidea2)&(w.ccode1<w.ccode2)]; ons={}; at=set()
for (a,b,k),q in w.groupby(['ccode1','ccode2','warnum']): ons.setdefault((int(a),int(b)),[]).append(int(q.year.min())); at|={(int(a),int(b),int(y)) for y in q.year}
rows=[]; memo={}
def foes(c,y):
    if (c,y) not in memo: memo[(c,y)]={b for b,t in fh.get(c,{}).items() if any(y-10<v<=y for v in t)}
    return memo[(c,y)]
for i,j,y in dd.itertuples(index=False):
    c=W.ct(i,j,y); mm=((i,y) in MJ)+((j,y) in MJ)
    if not(c==1 or c<=5 or mm) or (i,j,y) in at: continue
    a,b=G.get((i,y)),G.get((j,y)); ci,cj=cin.get((i,y),np.nan),cin.get((j,y),np.nan)
    if a is None or b is None or not(ci==ci and cj==cj): continue
    h=[t for t in hist.get((i,j),()) if y-20<t<=y]; third=len((AL.get((i,y),set())-{j})&foes(j,y))+len((AL.get((j,y),set())-{i})&foes(i,y))
    rows.append((i,j,y,c==1,2<=c<=5,mm==1,mm==2,np.log(max(ci,cj)+1e-5),np.log(min(ci,cj)+1e-5),j in AL.get((i,y),()),np.log1p(third),np.log1p(len(h)),min(a,b),max(a,b),any(y<t<=y+H for t in ons.get((i,j),()))))
P=pd.DataFrame(rows,columns='i j year land water one two strong weak pact third past gmin gmax y'.split()).astype({'y':float}); print('pair-years',len(P),'pairs',len(P.drop_duplicates(['i','j'])),'pair-years followed by war within five years',int(P.y.sum()))
allon=sum(len(v) for v in ons.values()); cov=sum(any((P.i.values==k[0])&(P.j.values==k[1])&(P.year.values==t-1)) for k,v in ons.items() for t in v); print('pairs that went to war',allon,'covered in the year before',cov)
T0=['land','water','one','two','strong','weak','pact','third','past']; M={'ties':T0,'ties + arms':T0+['gmin','gmax'],'arms alone':['gmin','gmax'],'past disputes alone':['past']}
S={k:np.full(len(P),np.nan) for k in M}
for t in range(1880,2003):
    tr=(P.year<=t-H).values; te=(P.year==t).values
    if not te.any(): continue
    for k,v in M.items(): sc=StandardScaler().fit(P.loc[tr,v].astype(float)); lr=LogisticRegression(C=.5,max_iter=3000).fit(sc.transform(P.loc[tr,v].astype(float)),P.y[tr]); S[k][te]=lr.predict_proba(sc.transform(P.loc[te,v].astype(float)))[:,1]
for k in M: P[k]=S[k]
P.to_pickle('five.pkl')
print('\nscores, forecasts made in real time'); 
for a,b in((1880,1913),(1919,1939),(1946,1975),(1976,2002),(1880,2002)):
    q=P[(P.year>=a)&(P.year<=b)]; print(a,b,'pair-years',len(q),'followed by war',int(q.y.sum()),{k:(round(roc_auc_score(q.y,q[k]),3),round(float(((q[k]-q.y)**2).mean()),5)) for k in M})
for nm_,pairs,yrs in(('1914',[(220,255,'France-Germany'),(200,255,'Britain-Germany'),(255,365,'Germany-Russia'),(300,365,'Austria-Hungary-Russia'),(300,345,'Austria-Hungary-Serbia'),(2,255,'United States-Germany'),(2,200,'United States-Britain'),(220,365,'France-Russia'),(200,365,'Britain-Russia'),(365,740,'Russia-Japan')],range(1895,1914)),
    ('1939-1941',[(220,255,'France-Germany'),(200,255,'Britain-Germany'),(255,365,'Germany-Soviet Union'),(2,740,'United States-Japan'),(710,740,'China-Japan'),(2,200,'United States-Britain'),(200,220,'Britain-France')],range(1925,1940)),
    ('Korea and Vietnam',[(2,710,'United States-China'),(2,816,'United States-North Vietnam'),(2,365,'United States-Soviet Union'),(200,365,'Britain-Soviet Union')],range(1946,1976))):
    print('\n'+nm_+': computed chance of war within five years, percent (ties + arms | ties alone)')
    for i,j,l in pairs:
        q=P[(P.i==i)&(P.j==j)&P.year.isin(yrs)].set_index('year'); print(f'  {l:30s}',' '.join(f'{y%100:02d}:{100*r["ties + arms"]:.1f}|{100*r["ties"]:.1f}' for y,r in q.iterrows()))
