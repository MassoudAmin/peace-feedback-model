"""Readings of a power-grid frequency record: Continental Europe, one value a second, January 2017 to April 2019 (TransnetBW, cleaned copy by L. Rydin Gorjao).
How many excursions below a level does a slower reading show, and does q=min(n,(L-d)+)/n of equation (19.5) give the share?"""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import zipfile, numpy as np
F=[(z,n) for y in(2017,2018,2019) for z in [f'data/frequency/{y}.zip'] for n in sorted(zipfile.ZipFile(z).namelist()) if n.endswith('.txt')]; ex={-.05:[],-.075:[],-.1:[]}; days={k:{} for k in ex}; N=0; B={}; low=[]
for z,f in F:
    x=np.fromstring(zipfile.ZipFile(z).read(f).decode(),sep='\n').astype('f4'); N+=len(x); i=int(np.argmin(x)); low.append((round(float(x[i]),4),f[-11:-4],i))
    for lv in ex:
        b=np.r_[False,x<lv,False].astype(np.int8); d=np.diff(b); s=np.where(d==1)[0]; e=np.where(d==-1)[0]; ex[lv].append(e-s)
        for n in(10,60,300,900,1800,3600):
            m=len(x)//86400*86400; day=x[:m].reshape(-1,86400).min(1)<lv
            miss=[]; X=x[:m].reshape(-1,86400)
            for o in range(0,n,max(1,n//20)): miss.append((day&~(X[:,o::n].min(1)<lv)).sum())
            a=days[lv].setdefault(n,[0,0.]); a[0]+=day.sum(); a[1]+=np.mean(miss)
    # bridge test: level -0.05, both readings above it
    for n in(10,60,300):
        m=(len(x)-1)//n*n; a=x[:m+1:n]; mn=x[:m].reshape(-1,n).min(1); m1=a[:-1]+.05; m2=a[1:]+.05; ok=(m1>0)&(m2>0); B.setdefault(n,[]).append((m1[ok],m2[ok],mn[ok]<-.05,np.diff(a)))
print(len(F),'months',N/86400,'days; lowest readings',sorted(low)[:3])
for lv,L in ex.items():
    L=np.concatenate(L); print(f'below {50+lv:.3f} Hz: {len(L)} excursions, median {np.median(L):.0f} s, longest {L.max()} s, share of time {L.sum()/N:.5f}')
    for n in(10,60,300,900,1800,3600): print(f'   every {n} s: excursions shown {np.minimum(L,n).sum()/n/len(L):.4f}; with 30 s to act {np.minimum(np.maximum(L-30,0),n).sum()/n/len(L):.4f}; days with an excursion {days[lv][n][0]}, none shown {days[lv][n][1]/max(days[lv][n][0],1):.3f}')
for n,v in B.items():
    k=len(v)//2; s2=np.mean(np.concatenate([q[3] for q in v[:k]])**2); m1,m2,c=[np.concatenate([q[i] for q in v[k:]]) for i in range(3)]; p=np.exp(-2*m1*m2/s2); print(f'bridge, readings every {n} s, sigma from the first {k} months: intervals {len(c)}, crossed {c.mean():.5f}, formula {p.mean():.5f}; by formula class', [(round(float(p[g].mean()),3),round(float(c[g].mean()),3),int(g.sum())) for g in [(p>=a)&(p<b) for a,b in((0,.001),(.001,.01),(.01,.1),(.1,.3),(.3,.6),(.6,1.01))] if g.sum()>50])
