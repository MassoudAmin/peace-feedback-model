"""Theorems 2-4 with blocks defined by cut vertices: two cycles that share one node (no bridge between them).
Block A: 0-1-2-3-0 with chord 1-3.  Block B: 3-4-5-6-3 with chord 4-6.  Node 3 is the cut vertex.
Remove edge (0,1) in A; flows in B must not change, under DC, Weymouth and lossless AC laws."""
import numpy as np
from scipy.optimize import minimize
E=[(0,1),(1,2),(2,3),(3,0),(1,3),(3,4),(4,5),(5,6),(6,3),(4,6)]
blk=['A']*5+['B']*5; n=7
p=np.array([0.9,-0.5,0.4,-0.2,-0.6,0.3,-0.3]); p-=p.mean()
c=np.linspace(0.8,1.6,len(E))
def solve(ed,cv,inj,law):
    I=np.array([e[0] for e in ed]); J=np.array([e[1] for e in ed])
    def obj(t):
        th=np.r_[0.0,t]; s=th[I]-th[J]
        if law=='dc': v=0.5*cv*s**2; g=cv*s
        elif law=='ac': v=cv*(1-np.cos(s)); g=cv*np.sin(s)
        else: v=(2/3)*cv*np.abs(s)**1.5; g=cv*np.sign(s)*np.sqrt(np.abs(s))
        gr=np.zeros(n); np.add.at(gr,I,g); np.add.at(gr,J,-g); gr-=inj
        return v.sum()-inj@th, gr[1:]
    r=minimize(obj,np.zeros(n-1),jac=True,method='BFGS',options={'gtol':1e-13,'maxiter':20000})
    th=np.r_[0.0,r.x]; s=th[I]-th[J]
    f=cv*s if law=='dc' else (cv*np.sin(s) if law=='ac' else cv*np.sign(s)*np.sqrt(np.abs(s)))
    return f,th,np.abs(s).max()
for law,sc in [('dc',1.0),('gas',1.0),('ac',0.5)]:
    f0,th0,m0=solve(E,c,p*sc,law)
    keep=[k for k in range(len(E)) if E[k]!=(0,1)]
    f1,th1,m1=solve([E[k] for k in keep],c[keep],p*sc,law)
    dA=max(abs(f1[i]-f0[k]) for i,k in enumerate(keep) if blk[k]=='A')
    dB=max(abs(f1[i]-f0[k]) for i,k in enumerate(keep) if blk[k]=='B')
    sh=th1[[4,5,6]]-th0[[4,5,6]]
    extra=f"; largest angle difference {np.degrees(max(m0,m1)):.0f} deg" if law=='ac' else ""
    print(f"{law}: largest flow change in A {dA:.3f}, in B {dB:.1e}; potentials of B shift by {sh.mean():+.4f} (spread {np.ptp(sh):.1e}){extra}")
