"""Theorem 6 (containment certificate) on two coupled networks: an electric network (DC law) and a gas network (Weymouth law).
The script (1) computes the certificate sets from topology, response sets and the dependency list, and
(2) runs random cascades with random trip thresholds, event order and magnitudes, and records the largest change
of flow on any edge outside the certificate sets and of potential at any node outside the level shadow."""
import numpy as np, networkx as nx, itertools
from scipy.optimize import minimize

def cyc(nodes, chord=None):
    e=[(nodes[i],nodes[(i+1)%len(nodes)]) for i in range(len(nodes))]
    return e+([chord] if chord else [])
# electric: blocks E1 (0-3), bridge 3-4, E2 (4-7), E3 (7-10, shares node 7), bridge 10-11, E4 (11-14)
EE = cyc([0,1,2,3],(0,2)) + [(3,4)] + cyc([4,5,6,7],(5,7)) + cyc([7,8,9,10],(8,10)) + [(10,11)] + cyc([11,12,13,14],(12,14))
# gas: blocks G1 (0-3), G2 (3-6, shares node 3), bridge 6-7, G3 (7-10)
GE = cyc([0,1,2,3],(1,3)) + cyc([3,4,5,6],(4,6)) + [(6,7)] + cyc([7,8,9,10],(7,9))
NET = {'E': dict(n=15, edges=EE, law='dc',  ref=13, R={0,1,2,5,7}),
       'G': dict(n=11, edges=GE, law='gas', ref=0,  R={0,6})}
rng0=np.random.default_rng(1)
for k,N in NET.items():
    N['c']=rng0.uniform(0.8,1.6,len(N['edges'])); p=rng0.uniform(-1,1,N['n']); N['p0']=p-p.mean()
# dependencies: (type, source network, source edge-or-node, target network, target node)
DEPS=[('flow','E',EE.index((5,6)),'G',5),     # dispatch change in E2 changes a gas offtake in G2
      ('flow','G',GE.index((4,5)),'E',6),     # compressor in G2 is an electric load in E2
      ('level','G',4,'E',5)]                  # gas-fired unit in E2 reacts to inlet pressure in G2
E0=[('E',EE.index((0,1)))]                    # initiating outage in E1

# ---------- certificate ----------
def tree(N):
    G=nx.Graph(N['edges']); blocks=[frozenset(b) for b in nx.biconnected_components(G)]; cuts=set(nx.articulation_points(G))
    T=nx.Graph()
    for i,b in enumerate(blocks):
        T.add_node(('B',i))
        for c in cuts & b: T.add_edge(('B',i),('C',c))
    rep=lambda v: ('C',v) if v in cuts else ('B',next(i for i,b in enumerate(blocks) if v in b))
    eblock=lambda e: next(i for i,b in enumerate(blocks) if e[0] in b and e[1] in b)
    return dict(T=T,blocks=blocks,cuts=cuts,rep=rep,eblock=eblock)
TR={k:tree(N) for k,N in NET.items()}
def span(T,S):
    S=list(S); out=set(S)
    for a in S[1:]: out|=set(nx.shortest_path(T,S[0],a))
    return out
def shadow(k,A):
    t=TR[k]; r=t['rep'](NET[k]['ref']); sh=set()
    for v in range(NET[k]['n']):
        path=nx.shortest_path(t['T'],r,t['rep'](v))
        inblock=any(('B',i) in A for i,b in enumerate(t['blocks']) if v in b)
        if inblock or any(x in A for x in path if x[0]=='B'): sh.add(v)
    return sh
def certificate():
    A={k:set() for k in NET}
    for k,e in E0: A[k].add(('B',TR[k]['eblock'](NET[k]['edges'][e])))
    while True:
        old={k:set(a) for k,a in A.items()}
        for k in NET:
            if A[k]: A[k]=span(TR[k]['T'], list(A[k])+[TR[k]['rep'](v) for v in NET[k]['R']])
        for typ,ks,src,kt,tgt in DEPS:
            hit = (('B',TR[ks]['eblock'](NET[ks]['edges'][src])) in A[ks]) if typ=='flow' else (src in shadow(ks,A[ks]))
            if hit: A[kt].add(TR[kt]['rep'](tgt))
        if A==old: return A
A=certificate()
prot={k:[i for i,e in enumerate(NET[k]['edges']) if ('B',TR[k]['eblock'](e)) not in A[k]] for k in NET}
unsh={k:[v for v in range(NET[k]['n']) if v not in shadow(k,A[k])] for k in NET}
for k in NET:
    t=TR[k]; print(f"{k}: blocks in the certificate set: {sorted(sorted(t['blocks'][x[1]]) for x in A[k] if x[0]=='B')}")
    print(f"   protected edges: {[NET[k]['edges'][i] for i in prot[k]]}; nodes outside the level shadow: {unsh[k]}")

# ---------- cascade simulation ----------
def solve(N,alive,p):
    n=N['n']; f=np.zeros(len(N['edges'])); psi=np.zeros(n)
    G=nx.Graph(); G.add_nodes_from(range(n)); G.add_edges_from(N['edges'][i] for i in alive)
    for comp in nx.connected_components(G):
        comp=sorted(comp); r=N['ref'] if N['ref'] in comp else comp[0]
        ix={v:a for a,v in enumerate(comp)}; ed=[i for i in alive if N['edges'][i][0] in ix]
        if not ed: continue
        I=np.array([ix[N['edges'][i][0]] for i in ed]); J=np.array([ix[N['edges'][i][1]] for i in ed]); c=N['c'][ed]; q=p[comp]
        free=[a for a,v in enumerate(comp) if v!=r]
        if N['law']=='dc':
            L=np.zeros((len(comp),)*2)
            for a,b,cc in zip(I,J,c): L[a,a]+=cc; L[b,b]+=cc; L[a,b]-=cc; L[b,a]-=cc
            th=np.zeros(len(comp)); th[free]=np.linalg.solve(L[np.ix_(free,free)],q[free]); fl=c*(th[I]-th[J])
        else:
            def obj(t):
                th=np.zeros(len(comp)); th[free]=t; s=th[I]-th[J]
                g=c*np.sign(s)*np.sqrt(np.abs(s)); gr=np.zeros(len(comp)); np.add.at(gr,I,g); np.add.at(gr,J,-g)
                return (2/3)*(c*np.abs(s)**1.5).sum()-q@th, (gr-q)[free]
            res=minimize(obj,np.zeros(len(free)),jac=True,method='BFGS',options={'gtol':1e-12,'maxiter':5000})
            th=np.zeros(len(comp)); th[free]=res.x; s=th[I]-th[J]; fl=c*np.sign(s)*np.sqrt(np.abs(s))
        f[ed]=fl; psi[comp]=th
    return f,psi
def islands(N,alive):
    G=nx.Graph(); G.add_nodes_from(range(N['n'])); G.add_edges_from(N['edges'][i] for i in alive)
    return [sorted(c) for c in nx.connected_components(G)]
def feasible(N,alive): return all(set(c)&N['R'] for c in islands(N,alive))
def rebalance(N,alive,p,rng):
    for comp in islands(N,alive):
        Rn=sorted(set(comp)&N['R']); w=rng.uniform(0.2,1,len(Rn)); p[Rn]-=p[comp].sum()*w/w.sum()
base={k:solve(N,list(range(len(N['edges']))),N['p0']) for k,N in NET.items()}
TOL=1e-6; worst_f=0; worst_l=0; inside=0; nev=[]; gas_events=0; trips=0
for seed in range(200):
    rng=np.random.default_rng(seed)
    alive={k:list(range(len(N['edges']))) for k,N in NET.items()}; p={k:N['p0'].copy() for k,N in NET.items()}
    for k,e in E0: alive[k].remove(e)
    for k in NET: rebalance(NET[k],alive[k],p[k],rng)
    fired=set(); ev=0; touched_gas=False
    for step in range(40):
        st={k:solve(NET[k],alive[k],p[k]) for k in NET}
        for k in NET:
            worst_f=max(worst_f,max(abs(st[k][0][i]-base[k][0][i]) for i in prot[k]))
            if unsh[k]: worst_l=max(worst_l,max(abs(st[k][1][v]-base[k][1][v]) for v in unsh[k]))
            inside=max(inside,np.abs(st[k][0]-base[k][0]).max())
        cand=[]
        for k in NET:
            for i in alive[k]:
                if abs(st[k][0][i]-base[k][0][i])>TOL and feasible(NET[k],[j for j in alive[k] if j!=i]): cand.append(('trip',k,i))
        for d,(typ,ks,src,kt,tgt) in enumerate(DEPS):
            ch = (abs(st[ks][0][src]-base[ks][0][src])>TOL or src not in alive[ks]) if typ=='flow' else abs(st[ks][1][src]-base[ks][1][src])>TOL
            if ch and (d,step//4) not in fired: cand.append(('dep',d,kt,tgt))
        if not cand or rng.random()<0.08: break
        c=cand[rng.integers(len(cand))]; ev+=1
        if c[0]=='trip': alive[c[1]].remove(c[2]); trips+=1; touched_gas|=(c[1]=='G'); rebalance(NET[c[1]],alive[c[1]],p[c[1]],rng)
        else:
            fired.add((c[1],step//4)); p[c[2]][c[3]]+=rng.uniform(-0.5,0.5); touched_gas|=(c[2]=='G'); rebalance(NET[c[2]],alive[c[2]],p[c[2]],rng)
    nev.append(ev); gas_events+=touched_gas
print(f"200 random cascades: events per cascade mean {np.mean(nev):.1f}, max {max(nev)}; trips in total {trips}; cascades that reached the gas network {gas_events}")
print(f"largest flow change inside the certificate sets {inside:.2f}")
print(f"largest flow change on a protected edge {worst_f:.1e}; largest potential change outside the level shadow {worst_l:.1e}")
