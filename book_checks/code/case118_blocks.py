"""IEEE 118-bus test of Theorems 3 and 5 with blocks defined by cut vertices (biconnected components).
Every single-branch outage that leaves the network connected, under DC, lossless AC (sine) and Weymouth laws."""
import numpy as np, networkx as nx, pandapower.networks as pn, warnings
from scipy.optimize import minimize
warnings.filterwarnings('ignore')
net=pn.case118()
idx={b:i for i,b in enumerate(net.bus.index)}; n=len(idx)
E=[]; w=[]
for _,r in net.line.iterrows():
    if r.in_service: E.append((idx[r.from_bus],idx[r.to_bus])); w.append(1.0/max(r.x_ohm_per_km*r.length_km,1e-3))
for _,r in net.trafo.iterrows():
    if r.in_service: E.append((idx[r.hv_bus],idx[r.lv_bus])); w.append(1.0/max(r.vk_percent,1e-3)*100)
w=np.array(w); w=w/np.median(w)
p=np.zeros(n)
for _,r in net.load.iterrows(): p[idx[r.bus]]-=r.p_mw
for _,r in net.gen.iterrows(): p[idx[r.bus]]+=r.p_mw
p-=p.mean(); p=p/np.abs(p).max()
S=nx.Graph(); S.add_nodes_from(range(n)); S.add_edges_from(E)
# blocks = biconnected components of the simple graph; parallel branches share the block of their node pair
blk_of_pair={}
comps=list(nx.biconnected_component_edges(S))
for c,ce in enumerate(comps):
    for a,b in ce: blk_of_pair[frozenset((a,b))]=c
blkE=[blk_of_pair[frozenset(e)] for e in E]
mult={}
for e in E: mult[frozenset(e)]=mult.get(frozenset(e),0)+1
sizes=sorted([len({v for e in ce for v in e}) for ce in comps],reverse=True)
nbridge=sum(1 for ce in comps if len(ce)==1 and mult[frozenset(next(iter(ce)))]==1)
cutv=list(nx.articulation_points(S))
print(f"branches {len(E)}, blocks {len(comps)} (single-branch blocks, i.e. bridges: {nbridge}), cut vertices {len(cutv)}, largest blocks by buses {sizes[:5]}")
I=np.array([e[0] for e in E]); J=np.array([e[1] for e in E])
def solve(mask,law,inj,x0=None):
    Ii,Jj,ww=I[mask],J[mask],w[mask]
    def obj(t):
        th=np.r_[0.0,t]; s=th[Ii]-th[Jj]
        if law=='dc': v=0.5*ww*s**2; g=ww*s
        elif law=='ac': v=ww*(1-np.cos(s)); g=ww*np.sin(s)
        else: v=(2/3)*ww*np.abs(s)**1.5; g=ww*np.sign(s)*np.sqrt(np.abs(s))
        gr=np.zeros(n); np.add.at(gr,Ii,g); np.add.at(gr,Jj,-g); gr-=inj
        return v.sum()-inj@th, gr[1:]
    r=minimize(obj,np.zeros(n-1) if x0 is None else x0,jac=True,method='L-BFGS-B',options={'gtol':1e-12,'ftol':1e-15,'maxiter':50000,'maxcor':30})
    th=np.r_[0.0,r.x]; s=th[Ii]-th[Jj]
    f=ww*s if law=='dc' else (ww*np.sin(s) if law=='ac' else ww*np.sign(s)*np.sqrt(np.abs(s)))
    return f,np.abs(s).max(),r.x
for law,scale in [('dc',1.0),('ac',0.2),('gas',1.0)]:
    inj=p*scale; full=np.ones(len(E),bool)
    x0=solve(full,'dc',inj)[2] if law=='ac' else None
    f0,m0,xb=solve(full,law,inj,x0)
    outs=0; worst_out=0; inblock=[]; maxang=m0
    for k in range(len(E)):
        mask=full.copy(); mask[k]=False
        Gk=nx.MultiGraph(); Gk.add_nodes_from(range(n)); Gk.add_edges_from([E[j] for j in range(len(E)) if mask[j]])
        if not nx.is_connected(Gk): continue
        x1=solve(mask,'dc',inj)[2] if law=='ac' else None
        f1,m1,_=solve(mask,law,inj,x1); maxang=max(maxang,m1); outs+=1
        d=np.abs(f1-f0[mask]); ids=np.where(mask)[0]
        outside=[d[i] for i,j in enumerate(ids) if blkE[j]!=blkE[k]]
        inside=[d[i] for i,j in enumerate(ids) if blkE[j]==blkE[k]]
        worst_out=max(worst_out,max(outside) if outside else 0)
        if inside: inblock.append(np.mean(np.array(inside)>1e-6))
    extra=f", largest angle difference {np.degrees(maxang):.0f} deg" if law=='ac' else ""
    print(f"{law}: {outs} outages; largest flow change outside the outage's block {worst_out:.1e}; share of same-block lines that changed (mean) {np.mean(inblock):.3f}{extra}",flush=True)
