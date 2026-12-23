"""Equations, learning, and the two together, on the same question: which pairs of states will use force against each other next year (dyad_forecast.py)?
equations  logistic hazard in the ten known ties (eleven numbers)
learning   gradient-boosted trees on the same inputs, no equation
hybrid     trees fitted only to what the equations leave unexplained: they start from the equations' log-odds
loop       the hybrid refitted at the end of every year, older years weighted down with a half-life of ten years
Training is cut to the last 2, 5, 10, or all years before each forecast year to see what each needs."""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, sys
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import roc_auc_score
P=pd.read_pickle('panel.pkl').reset_index(drop=True); V=['land','water','km','majors','strong','weak','pact','third','past20','since']; X=P[V].values.astype('f4'); y=P.y.values.astype(int); yr=P.year.values; far=((P.land==0)&(P.water==0)).values
rng=np.random.default_rng(0)
def sub(ix,k=30):                                      # keep every onset and 30 quiet pair-years for each; weights restore the base rate
    a=ix[y[ix]==1]; b=ix[y[ix]==0]; n=min(len(b),max(4000,k*len(a))); c=rng.choice(b,n,replace=False); return np.r_[a,c],np.r_[np.ones(len(a)),np.full(n,len(b)/n)]
lo=lambda p:np.log(np.clip(p,1e-7,1-1e-7)/(1-np.clip(p,1e-7,1-1e-7)))
def eq(ix,w,te):
    sc=StandardScaler().fit(X[ix]); m=LogisticRegression(C=1.,max_iter=2000).fit(sc.transform(X[ix]),y[ix],sample_weight=w); f=lambda j: m.predict_proba(sc.transform(X[j]))[:,1]; return f
class Boost:                                            # Newton boosting of the logistic loss with shallow trees; start = log-odds offset
    def __init__(s,n=60,lr=.08,depth=3,leaf=8.,l2=5.): s.n,s.lr,s.d,s.leaf,s.l2=n,lr,depth,leaf,l2; s.T=[]
    def fit(s,X,y,w,F0):
        from sklearn.tree import DecisionTreeRegressor
        F=F0.copy()
        for _ in range(s.n):
            p=1/(1+np.exp(-F)); g=w*(y-p); h=w*p*(1-p)+1e-9; t=DecisionTreeRegressor(max_depth=s.d,min_samples_leaf=40,random_state=0).fit(X,g/h,sample_weight=h); L=t.apply(X); v={l:g[L==l].sum()/(h[L==l].sum()+s.l2) for l in np.unique(L)}; t.v=v; F+=s.lr*np.array([v[l] for l in L]); s.T.append(t)
        return s
    def raw(s,X):
        F=np.zeros(len(X)); 
        for t in s.T: L=t.apply(X); u,i=np.unique(L,return_inverse=True); F+=s.lr*np.array([t.v[l] for l in u])[i]
        return F
S={}; tests=range(1979,2014)
def put(k,te,p): S.setdefault(k,np.full(len(P),np.nan)); S[k][te]=p
for t in tests:
    te=np.where(yr==t)[0]
    for span in(2,5,10,99):
        for every in((t%1==0),):
            tr=np.where((yr<=t-1)&(yr>=t-span))[0]; ix,w=sub(tr)
            f=eq(ix,w,te); pe=f(te); put(('equations',span),te,pe)
            b0=np.log(w[y[ix]==1].sum()/w[y[ix]==0].sum()); m=Boost(n=100).fit(X[ix],y[ix],w,np.full(len(ix),b0)); put(('learning',span),te,1/(1+np.exp(-(b0+m.raw(X[te])))))
            m=Boost().fit(X[ix],y[ix],w,lo(f(ix))); put(('hybrid',span),te,1/(1+np.exp(-(lo(pe)+m.raw(X[te])))))
    tr=np.where(yr<=t-1)[0]; ix,w=sub(tr); wa=w*.5**((t-yr[ix])/10); f=eq(ix,wa,te); m=Boost().fit(X[ix],y[ix],wa,lo(f(ix))); put(('loop',99),te,1/(1+np.exp(-(lo(f(te))+m.raw(X[te])))))
# frozen versions: fitted once on the years to 1978 and never again
tr=np.where(yr<=1978)[0]; ix,w=sub(tr); f=eq(ix,w,None); m=Boost().fit(X[ix],y[ix],w,lo(f(ix))); te=np.where(yr>=1979)[0]; put(('equations, never refitted',99),te,f(te)); put(('hybrid, never refitted',99),te,1/(1+np.exp(-(lo(f(te))+m.raw(X[te])))))
pd.to_pickle(S,'hybrid.pkl')
T=yr>=1979; ny=y.copy()
def sc(k,q): p=S[k][q]; return roc_auc_score(ny[q],p),np.mean((p-ny[q])**2)*1e3,-np.mean(np.where(ny[q]==1,np.log(np.clip(p,1e-9,1)),np.log(1-np.clip(p,0,1-1e-9))))*1e3,p.mean()/ny[q].mean()
for nm,q in(('all pairs',T),('distant pairs',T&far)):
    print('\n'+nm,'pair-years',q.sum(),'onsets',ny[q].sum()); print('   model, years of training | AUC | Brier x1000 | log score x1000 | forecast over observed')
    for k in S: a=sc(k,q); print(f'   {str(k):42s} {a[0]:.3f}  {a[1]:.4f}  {a[2]:.3f}  {a[3]:.2f}')
st=np.unique(np.r_[P.ccode1,P.ccode2]); mp={s:i for i,s in enumerate(st)}; i1=P.ccode1.map(mp).values; i2=P.ccode2.map(mp).values
print('\ndifferences, 95 percent intervals from resampling states')
for nm,q in(('all',T),('distant',T&far)):
    for A,B in((('hybrid',99),('equations',99)),(('hybrid',99),('learning',99)),(('hybrid',5),('learning',5)),(('hybrid',5),('equations',5)),(('equations',2),('learning',2)),(('loop',99),('hybrid',99)),(('hybrid',99),('hybrid, never refitted',99))):
        D=[];E=[]; ll=lambda k:-np.where(ny[q]==1,np.log(np.clip(S[k][q],1e-9,1)),np.log(1-np.clip(S[k][q],0,1-1e-9))); la,lb=ll(A),ll(B)
        for r in range(100): c=np.bincount(rng.integers(0,len(st),len(st)),minlength=len(st)); w=(c[i1[q]]*c[i2[q]]).astype(float); D.append(roc_auc_score(ny[q],S[A][q],sample_weight=w)-roc_auc_score(ny[q],S[B][q],sample_weight=w)); E.append(1-(w*la).sum()/(w*lb).sum())
        print(f'   {nm:8s}{A} minus {B}: AUC {roc_auc_score(ny[q],S[A][q])-roc_auc_score(ny[q],S[B][q]):+.3f} ({np.percentile(D,2.5):+.3f} to {np.percentile(D,97.5):+.3f}); log score better by {100*(1-la.sum()/lb.sum()):+.1f}% ({100*np.percentile(E,2.5):+.1f} to {100*np.percentile(E,97.5):+.1f})')
