"""Who joins? Militarized disputes 1816-2014 (COW MID 5.0) in which force was used or war followed. For each, every state in the system that was not an originator is a candidate.
Ties at the start of the year of the dispute (alliances of the year before): defense pact with an originator, land border or water up to 400 miles with an originator, major power."""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.argv=[sys.argv[0]]
import numpy as np, pandas as pd, distant_wars as W
rd=W.rd; m=rd('cow_mid_ddydisps'); st=rd('cow_states'); print(st.columns.tolist())
dd=rd('cow_ddy'); SY=dd.groupby('year').ccode1.unique().to_dict(); SY={int(y):set(map(int,v)) for y,v in SY.items()}
al=rd('atop_alliance'); al=al[al.atop_defense==1]; AL={}
for a,b,y in zip(al.ccode1.astype(int),al.ccode2.astype(int),al.year.astype(int)): AL.setdefault((a,y),set()).add(b); AL.setdefault((b,y),set()).add(a)
mj=rd('cow_majors'); mj=[(int(r.ccode),int(r.styear),int(r.endyear) if r.endyear<2016 else 2100) for r in mj.itertuples()]; maj=lambda c,y: any(k==c and a<=y<=b for k,a,b in mj)
rows=[]
for k,g in m.groupby('dispnum'):
    h=g.hostlev.max(); 
    if h<4: continue
    y=int(g.year.min()); O={}; J={}
    for r in g.itertuples():
        for c,o,s in((int(r.ccode1),r.orig1,r.sidea1),(int(r.ccode2),r.orig2,r.sidea2)): (O if o==1 else J)[c]=s
    J={c:s for c,s in J.items() if c not in O}
    for c in SY.get(y,())-set(O):
        pact=any(o in AL.get((c,y-1),()) for o in O); t=min(W.ct(c,o,y) for o in O); rows.append((k,y,h,c,pact,t==1,2<=t<=5,maj(c,y),c in J))
D=pd.DataFrame(rows,columns='disp year host c pact land water major joined'.split()); D['border']=D.land
def tab(D,nm):
    print(f'\n{nm}: disputes {D.disp.nunique()}, with a joiner {D[D.joined].disp.nunique()}, candidates {len(D)}, joined {D.joined.sum()}')
    for lab,q in(('pact and land border',D.pact&D.land),('pact, no land border',D.pact&~D.land),('   of these, not a major power',D.pact&~D.land&~D.major),('   of these, a major power',D.pact&~D.land&D.major),('land border, no pact',~D.pact&D.land),('neither',~D.pact&~D.land),('   neither, a major power',~D.pact&~D.land&D.major),('   neither, not a major power',~D.pact&~D.land&~D.major)):
        z=D[q]; print(f'   {lab:34s} candidates {len(z):7d} joined {int(z.joined.sum()):4d}  {100*z.joined.mean():.2f}%   share of all joiners {z.joined.sum()/D.joined.sum():.2f}')
tab(D,'force used'); tab(D[D.host==5],'war')
nw=D[(D.host==5)&~D.disp.isin([257,258])]; tab(nw,'war, without the disputes that became the two world wars'); 
for a,b in((1816,1913),(1914,1945),(1946,2014)): tab(D[(D.year>=a)&(D.year<=b)],f'force used, {a}-{b}')
# intervals by resampling disputes
rng=np.random.default_rng(4)
for nm,Q in(('force used',D),('war',D[D.host==5]),('war without the world wars',nw)):
    ids=Q.disp.unique(); G={}
    for lab,q in(('pact and border',Q.pact&Q.land),('pact, no border',Q.pact&~Q.land),('border, no pact',~Q.pact&Q.land),('neither',~Q.pact&~Q.land)):
        a=Q[q].groupby('disp').joined.agg(['sum','count']).reindex(ids).fillna(0).values; G[lab]=a
    B={l:[] for l in G}
    for r in range(1000):
        s=rng.integers(0,len(ids),len(ids))
        for l,a in G.items(): B[l].append(a[s,0].sum()/a[s,1].sum())
    print(nm,{l:np.round(100*np.percentile(v,[2.5,97.5]),2).tolist() for l,v in B.items()},'ratio pact without border to neither',np.percentile(np.array(B['pact, no border'])/np.array(B['neither']),[2.5,50,97.5]).round(1))
