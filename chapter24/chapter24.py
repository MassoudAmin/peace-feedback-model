# SPDX-License-Identifier: MIT  (code only; see CREDITS.md for the scored matrices)
"""Reproduces every computed number in Chapter 24, 'Scoring the Couplings', of The Coupled World.
Run: python chapter24.py   (needs numpy). Output is written to chapter24_output.txt as well."""
import numpy as np, sys
from data import *
out=[]
def P(*a):
    s=' '.join(str(x) for x in a); print(s); out.append(s)
def totals(A): return A.sum(0),A.sum(1)          # source (column), utilization (row)
def total_influence(A):
    S,U=totals(A); s=max(S.max(),U.max()); N=A/s
    rho=max(abs(np.linalg.eigvals(N))); T=N@np.linalg.inv(np.eye(len(A))-N)
    return s,rho,T.sum(0),T.sum(1)
def rank(v): return [1+int((v>x+1e-12).sum()) for x in v]
def one_group(A):
    n=len(A); R=(A>0); reach=R.copy()
    for k in range(n): reach=reach|(reach[:,[k]]&reach[[k],:])
    return all(reach[i,j] and reach[j,i] for i in range(n) for j in range(n) if i!=j)
LV=[0,3,10]
def perturb(A,p,rng):
    B=A.copy(); n=len(A); m=rng.random((n,n))<p; d=rng.choice([-1,1],(n,n))
    for i,j in zip(*np.nonzero(m)):
        k=LV.index(int(A[i,j]))+d[i,j]
        if 0<=k<=2: B[i,j]=LV[k]
    return B
def stability(A,tests,M=20000,seed=20261221):
    res={}
    for p in (0.1,0.2,0.3):
        rng=np.random.default_rng(seed); c=[0]*len(tests)
        for _ in range(M):
            B=perturb(A,p,rng); S,U=totals(B)
            for t,(_,f) in enumerate(tests): c[t]+=bool(f(S,U))
        res[p]=[round(100*x/M) for x in c]
    return res
def report(name,names,A,tests):
    S,U=totals(A); s,rho,TS,TU=total_influence(A)
    P('\n==',name,'=='); P('grand total',int(A.sum()),'| scale s',int(s),'| largest eigenvalue of N',round(float(rho),2),'| one feedback group:',one_group(A))
    P(f"{'element':34s} S  rank  totalS rank   U  rank  totalU rank  indirect share of S")
    rS,rT,rU,rV=rank(S),rank(TS),rank(U),rank(TU)
    for i,n in enumerate(names): P(f"{n:34s}{int(S[i]):3d} {rS[i]:3d}  {TS[i]:6.2f} {rT[i]:3d}  {int(U[i]):3d} {rU[i]:3d}  {TU[i]:6.2f} {rV[i]:3d}   {1-(S[i]/s)/TS[i]:.2f}")
    for p,v in stability(A,tests).items(): P(f"chance of a one-level move per cell {p}: "+'; '.join(f"{t[0]} {x}%" for t,x in zip(tests,v)))
report('Table 24.1 six broad technologies (Carlson 2004)',CARLSON_NAMES,CARLSON,[('nanotechnology and advanced materials are the two leading sources',lambda S,U:set(np.argsort(-S,kind='stable')[:2])=={0,4}),('medical devices are the weakest source',lambda S,U:S[3]==S.min())])
report('Table 24.2 one team, Galvin workshop 2005 (Table 3-1 of the report)',G10_NAMES,G10,[('advanced information science is the leading source',lambda S,U:S.argmax()==3 and (S==S.max()).sum()==1),('enviromatics is the heaviest user',lambda S,U:U.argmax()==5 and (U==U.max()).sum()==1),('nanotechnology is second source',lambda S,U:rank(S)[1]==2)])
report('Galvin combined matrix, 17 elements (Table 3-2 of the report)',G17_NAMES,G17,[('communications or grid interface is the leading source',lambda S,U:S.argmax() in (11,16))])
report('Genetic analysis on a chip, course example (calculator only; title changed, team not identified)',ONC_NAMES,ONC,[('BioMEMS is the single leading source',lambda S,U:S.argmax()==0 and (S==S.max()).sum()==1),('Genetic analysis is the heaviest user',lambda S,U:U.argmax()==3 and (U==U.max()).sum()==1)])
P('\n== Table 24.5 trend coupling, continuous glucose monitoring ==')
st=np.abs(CGM).sum(1); ne=CGM.sum(1); P('rows: strength',st.astype(int).tolist(),'net',ne.astype(int).tolist(),'tension',(st-np.abs(ne)).astype(int).tolist())
st=np.abs(CGM).sum(0); ne=CGM.sum(0); P('columns: strength',st.astype(int).tolist(),'net',ne.astype(int).tolist(),'tension',(st-np.abs(ne)).astype(int).tolist())
P('\n== Measured gains ==')
for g in (0.215,0.43): P('Texas loop gain',g,'amplification',round(1/(1-g),2))
for k,m in ((0.03,0.27),(0.12,0.27)): r=(k*k)/(m*m); P('arms: reaction',k,'restraint',m,'ratio',round(r,3),'multiplier',round(1/(1-r),2))
x=0.3+0.2/2; y=(3**0.5/2)*0.2; P('space map point for shares 0.5, 0.3, 0.2:',round(x,2),round(y,2))
open('chapter24_output.txt','w').write('\n'.join(out)+'\n')
