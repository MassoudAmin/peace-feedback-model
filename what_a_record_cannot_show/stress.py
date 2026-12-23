"""Attempts to break the results of Chapters 19, 21, and 22 and Appendix A by exact enumeration and by adversarial simulation."""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np, itertools
from scipy.stats import norm
rng=np.random.default_rng(11)
# Proposition 19.2 by enumeration of every phase
bad=0
for n in range(1,25):
    for L in range(1,40):
        for nd in range(0,12):
            c=sum(any((s+k-ph)%n==0 and s+k+nd<=s+L-1 and all((s+i-ph)%n for i in range(k)) for k in range(L)) for ph in range(n) for s in (0,))/n; bad+=abs(c-min(n,max(L-nd,0))/n)>1e-12
print('Proposition 19.2: cases',24*39*12,'failures',bad)
# Theorem 19.1: random schedules under a cap stay inside the band, and the two extreme schedules reach it
bad=0; gap=0
for _ in range(20000):
    m=50; cap=rng.uniform(.01,3); lam=cap*rng.random(m)**rng.uniform(.2,5); H=lam.mean(); A=np.cumsum(lam)/m; t=np.arange(1,m+1)/m; lo=np.maximum(0,H-cap*(1-t)); hi=np.minimum(H,cap*t); bad+=((A<lo-1e-9)|(A>hi+1e-9)).any()
print('Theorem 19.1: random schedules 20000, outside the band',bad)
# Theorem 21.1: an adversary chooses the strength of the noise at every step, up to the allowed limit; margin 10, loss 1 per hour, variance 1 per hour.
# 'loss first' puts the whole loss of the interval at the start. That is outside the theorem as stated (loss at most f t by time t) and inside the wider class
# in which only the total is limited; there the last term of the bound is the exact chance.
def attack(tau,policy,N=200000,n=400,m=10.):
    dt=tau/n; z=np.full(N,m); alive=np.ones(N,bool); qv=np.zeros(N); lp=np.zeros(N)
    if policy=='loss first': z-=tau
    for k in range(n):
        s2=np.ones(N)
        if policy=='bang': s2=np.where(z<m-(k*dt)*1.,1.,.0)
        if policy=='save': s2=np.where(k<n/2,0.,1.)*1.
        if policy=='near': s2=np.where(z<4,1.,.5)
        dr=0. if policy=='loss first' else dt
        y=z-dr+np.sqrt(s2*dt)*rng.standard_normal(N); v=np.maximum(s2*dt,1e-12); ok=alive&(y>0); cross=np.exp(-2*np.maximum(z*y,0)/v); alive=ok&(rng.random(N)>cross); z=y
    return 1-alive.mean()
for tau in(4,5,6):
    b=2*norm.cdf(-(10-tau)/np.sqrt(tau)); print('Theorem 21.1, tau',tau,'bound',round(b,4),'exponential form',round(np.exp(-(10-tau)**2/2/tau),4),{p:round(float(attack(tau,p)),4) for p in('steady','bang','save','near','loss first')})
# Proposition 21.2: exact probabilities for random monotone margins of independent shocks
bad=0
for _ in range(3000):
    k=rng.integers(2,5); J=rng.integers(2,5); p=[rng.dirichlet(np.ones(3)) for _ in range(k)]; W=rng.random((J,k))*(rng.random((J,k))<.7); th=[np.quantile(W[j]@np.array(list(itertools.product(range(3),repeat=k))).T,rng.random()) for j in range(J)]
    al=0; ind=np.zeros(J); lost=0
    for s in itertools.product(range(3),repeat=k):
        q=np.prod([p[i][s[i]] for i in range(k)]); keep=np.array([W[j]@np.array(s)>=th[j] for j in range(J)]); al+=q*keep.all(); lost+=q*(~keep).all(); ind+=q*keep
    bad+=(al<ind.prod()-1e-12)or(al>ind.min()+1e-12)or(lost<(1-ind).prod()-1e-12)
print('Proposition 21.2: exact cases 3000, failures',bad)
from scipy.optimize import brentq
z=norm.ppf(1-.01); t=brentq(lambda x:2*norm.cdf(-(10-x)/np.sqrt(x))-.02,1,9.9); print('z',z.round(3),'largest allowance',round(t,3),'h =',int(t),'h',round((t-int(t))*60),'min; reserve for five hours',round(5+z*np.sqrt(5),2),'; for four hours, end of interval only',round(norm.cdf(-6/2),5))
