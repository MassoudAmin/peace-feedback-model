"""How good is a rising probability as a warning? Uses the real-time probabilities of five_years.py."""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
P=pd.read_pickle('five.pkl'); P=P[P['ties'].notna()].copy(); K='ties + arms'
for k in('ties','ties + arms'):
    s=P.set_index(['i','j','year'])[k]; P['r_'+k]=[a/s.get((i,j,y-4),np.nan) for i,j,y,a in zip(P.i,P.j,P.year,P[k])]
q=P[P['r_ties + arms'].notna()]; q=q[~q.year.between(1914,1922)]
for nm,z in(('all pairs, 1884-2002',q),('two major powers',q[q.two])):
    print(nm,'pair-years',len(z),'war within five years',round(z.y.mean(),4))
    for k in('ties','ties + arms'):
        for x in(1.5,2,3): u=z['r_'+k]>=x; print(f'   {k}: chance up at least {x} times in four years: {int(u.sum())} pair-years ({u.mean():.3f}), war followed in {z.y[u].mean():.3f}; otherwise {z.y[~u].mean():.3f}; share of pre-war pair-years with the signal {u[z.y==1].mean():.2f}')
        t=z[k]>=z[k].quantile(.9); print(f'   {k}: highest tenth: war followed in {z.y[t].mean():.3f}, holds {z.y[t].sum()/z.y.sum():.2f} of the pre-war pair-years')
# scores for pairs of major powers, and for wars between pairs that had a dispute before
for a,b in((1880,1913),(1923,1939),(1880,1939)):
    z=P[(P.year>=a)&(P.year<=b)&~P.year.between(1914,1922)]; m=z[z.two]; print(a,b,'major-power pairs: n',len(m),'pre-war',int(m.y.sum()),{k:round(roc_auc_score(m.y,m[k]),3) for k in('ties','ties + arms','arms alone','past disputes alone')})
rng=np.random.default_rng(2); st=np.unique(np.r_[P.i,P.j]); ix={s:n for n,s in enumerate(st)}; z=P[~P.year.between(1914,1922)]; a=z.i.map(ix).values; b=z.j.map(ix).values; D=[]
for r in range(400):
    c=np.bincount(rng.integers(0,len(st),len(st)),minlength=len(st)); w=(c[a]*c[b]).astype(float); D.append(roc_auc_score(z.y,z['ties + arms'],sample_weight=w)-roc_auc_score(z.y,z['ties'],sample_weight=w))
print('1880-2002 without 1914-1922: ties',round(roc_auc_score(z.y,z['ties']),3),'ties + arms',round(roc_auc_score(z.y,z['ties + arms']),3),'gain',np.percentile(D,[2.5,50,97.5]).round(3))
def tr(i,j,a,b,k=K): v=P[(P.i==i)&(P.j==j)&P.year.between(a,b)].set_index('year')[k]; return {int(y):round(100*x,1) for y,x in v.items()}
print('Austria-Hungary and Serbia',tr(300,345,1904,1913)); print('same, ties alone',tr(300,345,1904,1913,'ties'))
# joiners: pairs at war 1914-1918 and 1939-1945 by whether they had a dispute in the twenty years before
for a,b in((1909,1913),(1934,1938)): z=P[P.year.between(a,b)&(P.y==1)]; print(a,b,'pre-war pair-years',len(z),'share with no dispute in 20 years',round((z.past==0).mean(),2),'share with no land border',round((z.land==0).mean(),2),'share where an ally of one had fought the other',round((z.third>0).mean(),2))
z=P[P.year.isin([1913,1938])]
for yy,g in z.groupby('year'): print(yy,'pairs',len(g),'at war within five years',int(g.y.sum()),'AUC',round(float(roc_auc_score(g.y,g[K])),3),'of these, with no dispute in 20 years and no land border',int(((g.past==0)&(g.land==0)&(g.y==1)).sum()))
