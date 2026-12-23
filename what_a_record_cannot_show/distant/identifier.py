"""A stochastic state estimator, wavelets, and principal components as the identifier, on the question of dyad_forecast.py.
State: hidden tension z of each pair, z(t+1)=phi z(t)+w, w~N(0,q). Reading: number of disputes begun in the year ~ Poisson(exp(eta+z)), eta from the ties of the pair (equations without its own past disputes).
Filter: one Newton step to the mode of the posterior each year (Laplace), for all pairs at once. phi and q maximize the predictive likelihood on the years to 1978, with nothing from the test years."""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, sys, warnings; warnings.filterwarnings('ignore')
sys.argv=[sys.argv[0]]
import distant_wars as W
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.metrics import roc_auc_score
from hybrid_lib import Boost, sub, lo
P=pd.read_pickle('panel.pkl').reset_index(drop=True); y=P.y.values.astype(int); yr=P.year.values; far=((P.land==0)&(P.water==0)).values; T0=1978; tr=yr<T0+1
m=W.rd('cow_mid_ddydisps'); m=m[(m.ccode1<m.ccode2)&(m.cowmidonset==1)]
def series(q): return q.groupby(['ccode1','ccode2','year']).size()
nd=series(m); nf=series(m[m.hostlev>=4])
pairs=P[['ccode1','ccode2']].drop_duplicates().astype(int).values; pi={tuple(p):i for i,p in enumerate(pairs)}; ip=np.array([pi[(int(a),int(b))] for a,b in zip(P.ccode1,P.ccode2)]); Y0,Y1=1930,2014
def mat(s):
    M=np.zeros((len(pairs),Y1-Y0+1),'f4')
    for (a,b,t),v in s.items():
        k=pi.get((int(a),int(b)))
        if k is not None and Y0<=t<=Y1: M[k,int(t)-Y0]+=v
    return M
D=mat(nd); F=mat(nf); tie=['land','water','km','majors','strong','weak','pact','third']; X=P[tie].values.astype('f4')
# eta: yearly rate of new disputes from the ties, fitted on pairs-years to 1978 (reading in year t+1 against ties at t)
yn=D[ip,np.clip(yr+1-Y0,0,Y1-Y0)]; from sklearn.linear_model import PoissonRegressor
sc=StandardScaler().fit(X[tr]); pr=PoissonRegressor(alpha=1e-6,max_iter=500).fit(sc.transform(X[tr]),np.minimum(yn[tr],3)); eta=np.log(pr.predict(sc.transform(X))+1e-9)
E=np.full((len(pairs),Y1-Y0+2),np.nan); E[ip,np.clip(yr+1-Y0,0,Y1-Y0+1)]=eta; E=pd.DataFrame(E).bfill(axis=1).ffill(axis=1).values
def filt(phi,q,upto=None,ll_from=1946):
    n=len(pairs); z=np.zeros(n); v=np.full(n,q/(1-phi**2)); Z=np.zeros((n,Y1-Y0+2)); V=np.zeros_like(Z); L=0.
    for k in range(0,(upto or Y1)-Y0+1):
        zp=phi*z; vp=phi**2*v+q; Z[:,k]=zp; V[:,k]=vp; r=D[:,k]; e=E[:,k]; act=~np.isnan(e)
        if k+Y0>ll_from: lam=np.exp(np.clip(e+zp+vp/2,-20,3)); L+=np.where(act,r*np.log(np.maximum(lam,1e-12))-lam,0).sum()      # predictive score with the mean rate
        x=zp.copy()
        for _ in range(4): lam=np.exp(np.clip(e+x,-20,3)); g=(r-lam)-(x-zp)/vp; h=lam+1/vp; x=x+np.clip(g/h,-2,2)
        lam=np.exp(np.clip(e+x,-20,3)); z=np.where(act,x,zp); v=np.where(act,1/(lam+1/vp),vp)
    Z[:,-1]=phi*z; V[:,-1]=phi**2*v+q; return Z,V,L
best=max(((filt(p,q,upto=T0)[2],p,q) for p in(.85,.9,.95,.97,.985) for q in(.05,.1,.2,.4,.8)),key=lambda a:a[0]); print('filter fitted on the years to 1978: phi',best[1],'q',best[2],'; half-life of tension',round(np.log(.5)/np.log(best[1]),1),'years')
Z,V,_=filt(best[1],best[2]); col=np.clip(yr+1-Y0,0,Y1-Y0+1); z=Z[ip,col]; v=V[ip,col]                                      # prediction for year t+1 from readings through t
# Haar wavelets on the last 16 years of disputes and of uses of force, and on military spending of each side (already as growth): averages over 16, 8, 4, 2 years and the change between halves
def haar(M):
    C=np.cumsum(np.c_[np.zeros(len(M)),M],1); k=yr+1-Y0; s=lambda a,b: C[ip,np.clip(k-a,0,M.shape[1])]-C[ip,np.clip(k-b,0,M.shape[1])]       # sum over years t-b+1..t-a
    out=[s(0,16)/16]
    for w in(16,8,4,2): out.append((s(0,w//2)-s(w//2,w))/w)
    return np.stack(out,1)
nm=W.rd('cow_nmc'); me=nm.pivot(index='year',columns='ccode',values='milex').astype(float); me=me.where(me>0); L=np.log(me.interpolate(limit=2,limit_area='inside')); 
def dl(w): g=(L-L.shift(w))/w; g=g.sub(g.median(axis=1),axis=0).clip(-.6,.6); return {(int(c),int(t)):g.at[t,c] for c in g for t in g.index if t>=1945 and g.at[t,c]==g.at[t,c]}
GR=[dl(w) for w in(1,2,4,8)]; ga=np.stack([[d.get((int(a),int(t)),0.) for a,t in zip(P.ccode1,yr)] for d in GR],1); gb=np.stack([[d.get((int(b),int(t)),0.) for b,t in zip(P.ccode2,yr)] for d in GR],1); arms=np.c_[np.minimum(ga,gb),np.maximum(ga,gb)]
wav=np.c_[haar(D),haar(F),arms]; hist=P[['past20','since']].values
allp=np.c_[X,hist,wav,z,v]; sp=StandardScaler().fit(allp[tr]); U=PCA(n_components=6,svd_solver='full').fit(sp.transform(allp[tr])); pc=U.transform(sp.transform(allp)); print('principal components of',allp.shape[1],'inputs: share of variance',U.explained_variance_ratio_.round(2))
sets={'ties + own past disputes':np.c_[X,hist],'ties + filter':np.c_[X,z,v],'ties + past disputes + filter':np.c_[X,hist,z,v],'ties + past disputes + wavelets':np.c_[X,hist,wav],'ties + past disputes + filter + wavelets':np.c_[X,hist,z,v,wav],'six principal components of everything':pc}
rng=np.random.default_rng(0); S={'filter alone (rate from ties, state from readings)':1-np.exp(-np.exp(np.clip(eta+z+v/2,-20,2)))}; 
for t in range(1979,2014,5):
    a=np.where(yr<t)[0]; te=np.where((yr>=t)&(yr<min(t+5,2014)))[0]; ix,w=sub(a,y,rng)
    for k,Q in sets.items():
        s=StandardScaler().fit(Q[ix]); lr=LogisticRegression(C=.3,max_iter=3000).fit(s.transform(Q[ix]),y[ix],sample_weight=w); pe=lr.predict_proba(s.transform(Q[te]))[:,1]; S.setdefault('equations: '+k,np.full(len(P),np.nan))[te]=pe
        if k!='six principal components of everything' or True: b=Boost().fit(Q[ix],y[ix],w,lo(lr.predict_proba(s.transform(Q[ix]))[:,1])); S.setdefault('hybrid: '+k,np.full(len(P),np.nan))[te]=1/(1+np.exp(-(lo(pe)+b.raw(Q[te]))))
# filter alone gives any dispute; bring it to uses of force by one factor from the years to 1978
k0='filter alone (rate from ties, state from readings)'; S[k0]=S[k0]*y[tr].mean()/S[k0][tr].mean()
T=(yr>=1979)&(yr<=2013); ll=lambda p,q:-np.where(y[q]==1,np.log(np.clip(p[q],1e-9,1)),np.log(1-np.clip(p[q],0,1-1e-9)))
quiet=(P.past20==0).values
for nm_,q in(('all pairs',T),('distant pairs',T&far),('distant pairs with no dispute in 20 years',T&far&quiet)):
    print('\n'+nm_,q.sum(),'onsets',y[q].sum()); 
    for k in S: th=np.quantile(S[k][q],.99); print(f'   {k:62s} AUC {roc_auc_score(y[q],S[k][q]):.3f}  log score x1000 {1e3*ll(S[k],q).mean():.3f}  top 1% holds {y[q][S[k][q]>=th].sum()/y[q].sum():.2f}  forecast/observed {S[k][q].mean()/y[q].mean():.2f}')
pd.to_pickle(S,'identifier.pkl')
st=np.unique(np.r_[P.ccode1,P.ccode2]); mp={s:i for i,s in enumerate(st)}; i1=P.ccode1.map(mp).values; i2=P.ccode2.map(mp).values; B0='equations: ties + own past disputes'
print('\nagainst',B0)
for nm_,q in(('all',T),('distant',T&far)):
    l0=ll(S[B0],q)
    for k in S:
        if k==B0: continue
        l=ll(S[k],q); A=[];G=[]
        for r in range(80): c=np.bincount(rng.integers(0,len(st),len(st)),minlength=len(st)); w=(c[i1[q]]*c[i2[q]]).astype(float); A.append(roc_auc_score(y[q],S[k][q],sample_weight=w)-roc_auc_score(y[q],S[B0][q],sample_weight=w)); G.append(1-(w*l).sum()/(w*l0).sum())
        print(f'   {nm_:8s}{k:62s} AUC {roc_auc_score(y[q],S[k][q])-roc_auc_score(y[q],S[B0][q]):+.3f} ({np.percentile(A,2.5):+.3f} to {np.percentile(A,97.5):+.3f}); log score better by {100*(1-l.sum()/l0.sum()):+.1f}% ({100*np.percentile(G,2.5):+.1f} to {100*np.percentile(G,97.5):+.1f})')
