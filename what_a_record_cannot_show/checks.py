"""Simulation checks of the results used in Chapters 21 and 22."""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq
rng=np.random.default_rng(3)
def late(T,m,f,s): return norm.cdf((f*T-m)/(s*np.sqrt(T)))+np.exp(2*f*m/s**2+norm.logcdf(-(m+f*T)/(s*np.sqrt(T))))
# 1. exact law of the time to exhaustion, by simulation with the between-step correction
def mc(m,f,s,T,n=400,N=200000):
    dt=T/n; x=np.full(N,float(m)); alive=np.ones(N,bool); lp=np.zeros(N)
    for _ in range(n):
        y=x-f*dt+s*np.sqrt(dt)*rng.standard_normal(N); ok=(x>0)&(y>0); lp=np.where(ok,lp+np.log1p(-np.exp(-2*np.maximum(x*y,1e-12)/(s*s*dt))),-np.inf); x=np.where(np.isfinite(lp),y,x)
    return 1-np.exp(lp).mean()
for a in [(10,1,1,10),(10,1,5,10),(10,0,5,4),(90.9,7.7,12.65,90.9/7.7)]: print('exact',round(late(a[3],*a[:3]),4),'simulated',round(mc(*a),4),a)
# 2. the last term of the bound (21.21) against the exact chance when loss and noise are steady
bound=lambda d,m: 2*norm.cdf(-(m-d)/np.sqrt(d))
for d in (4,5,6): print('response',d,'h: bound',round(bound(d,10),4),'exact',round(late(d,10,1,1),4))
# dependence between storm and response: the same shock lengthens the response
N=400000; z=rng.standard_normal(N); n=300; 
for rho in (0,.9):
    D=np.exp(np.log(3)+.14*(rho*(-z)+np.sqrt(1-rho**2)*rng.standard_normal(N))); d0=np.quantile(D,.98); hit=np.zeros(N,bool); W=np.zeros(N); dt=d0/n
    inc=rng.standard_normal((n,1)); 
    # path conditioned so that its end value is z*sqrt(d0): bridge
    t=0.; 
    for k in range(n):
        rem=d0-t; W=W+(z*np.sqrt(d0)-W)*dt/rem+np.sqrt(dt*max(rem-dt,0)/rem)*rng.standard_normal(N); t+=dt; hit|=(4.8-t+W<=0)&(t<=D)
    print('dependence',rho,'98 percent response time',round(d0,2),'late',round(hit.mean(),4),'bound',round(.02+bound(d0,4.8),4))
# 3. several margins, cooperative dynamics, one shared storm
N=100000; n=200; dt=.02; A=np.array([[-.3,.2,0],[.1,-.4,.2],[.2,0,-.3]]); x=np.tile([.75,.75,.75],(N,1)); alive=np.ones((N,3),bool)
for k in range(n): x=x+dt*(x@A.T-.05)+np.sqrt(dt)*(.35*rng.standard_normal((N,1))+.35*rng.standard_normal((N,3))); alive&=x>0
q=alive.mean(0); print('margins kept',q.round(3),'product',q.prod().round(3),'all kept',alive.all(1).mean().round(3),'smallest',q.min().round(3)); print('all lost: product',(1-q).prod().round(3),'simulated',(~alive).all(1).mean().round(3),'smallest',(1-q).min().round(3))
# 4. Lake Mead with runs of dry years
def q5(f,s,m): return brentq(lambda T: late(T,m,f,s)-.05,1e-2,500)
s=12.65; r=.29; s2=s*np.sqrt((1+r)/(1-r)); f,m=7.70,90.92
for S in (s,s2): print('s',round(S,1),'Pe',round(f*m/S**2,2),'5 percent time',round(q5(f,S,m),1),'chance gone by the computed time',round(late(m/f,m,f,S),2),'within 3.4 years',round(late(3.4,m,f,S),3),'median',round(brentq(lambda T: late(T,m,f,S)-.5,1e-2,500),1))
print('silence: six months, 95 percent limit per month',-np.log(.05)/6)
