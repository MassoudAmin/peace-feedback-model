"""Shared parts of hybrid.py and identifier.py: inputs, learned model, and scores."""
import numpy as np
from sklearn.tree import DecisionTreeRegressor
lo=lambda p:np.log(np.clip(p,1e-7,1-1e-7)/(1-np.clip(p,1e-7,1-1e-7)))
def sub(ix,y,rng,k=30):
    a=ix[y[ix]==1]; b=ix[y[ix]==0]; n=min(len(b),max(4000,k*len(a))); c=rng.choice(b,n,replace=False); return np.r_[a,c],np.r_[np.ones(len(a)),np.full(n,len(b)/n)]
class Boost:
    """Newton boosting of the logistic loss with shallow trees, started from given log-odds."""
    def __init__(s,n=60,lr=.08,depth=3,l2=5.): s.n,s.lr,s.d,s.l2=n,lr,depth,l2; s.T=[]
    def fit(s,X,y,w,F0):
        F=F0.copy()
        for _ in range(s.n):
            p=1/(1+np.exp(-F)); g=w*(y-p); h=w*p*(1-p)+1e-9; t=DecisionTreeRegressor(max_depth=s.d,min_samples_leaf=40,random_state=0).fit(X,g/h,sample_weight=h); L=t.apply(X); t.v={l:g[L==l].sum()/(h[L==l].sum()+s.l2) for l in np.unique(L)}; F+=s.lr*np.array([t.v[l] for l in L]); s.T.append(t)
        return s
    def raw(s,X):
        F=np.zeros(len(X))
        for t in s.T: L=t.apply(X); u,i=np.unique(L,return_inverse=True); F+=s.lr*np.array([t.v[l] for l in u])[i]
        return F
