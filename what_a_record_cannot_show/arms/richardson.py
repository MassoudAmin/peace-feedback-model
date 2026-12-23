"""Richardson's fit of 1909-1913 and the same line fitted in real time, on his budgets and on the COW military-expenditure record, for the two World Wars and for the Cold War."""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pyreadr
n=list(pyreadr.read_r('../data/war/cow_nmc.rda').values())[0]; X={(int(c),int(y)):v/1000 for c,y,v in zip(n.ccode,n.year,n.milex)}
def line(S): S=np.array(S,float); m=(S[1:]+S[:-1])/2; d=np.diff(S); k,b=np.polyfit(m,d,1); r=np.corrcoef(m,d)[0,1] if len(m)>2 else np.nan; return k,b,r
def ahead(S,k,b): s=S[-1]; return (s*(1+k/2)+b)/(1-k/2)
R=[199.2,204.8,214.9,238.7,289.0]; k,b,r=line(R); print('Richardson 1909-1913: slope',round(k,3),'per year, crosses zero at',round(-b/k,1),'million pounds, correlation',round(r,4),'; increments',np.diff(R).round(1))
for j in(3,4): k,b,r=line(R[:j]); print(f'  fitted on 1909-{1908+j}: slope {k:.3f}; total computed for {1909+j}: {ahead(R[:j],k,b):.1f}, actual {R[j]}, straight extension of the last increment {R[j-1]+(R[j-1]-R[j-2]):.1f}, last growth rate {R[j-1]**2/R[j-2]:.1f}')
def tot(cs,y): return sum(X.get((c,y),np.nan) for c in cs)
for nm,cs,a,b_ in(('France+Russia+Germany+Austria-Hungary, COW',(220,365,255,300),1890,1913),('with Britain',(200,220,365,255,300),1890,1913),('Britain+France+Soviet Union+Germany+Italy, COW',(200,220,365,255,325),1920,1938),('United States+Soviet Union, COW',(2,365),1948,1991)):
    T=[(y,tot(cs,y)) for y in range(a,b_+1)]; print('\n'+nm); out=[]
    for y,s in T:
        w=[tot(cs,t) for t in range(y-4,y+1)]
        if np.isnan(w).any(): continue
        k,b,r=line(w); g=np.polyfit(np.arange(5),np.log(w),1)[0]; out.append(f'{y}: total {s:.0f}, growth {100*g:+.0f}%/yr, line {k:+.2f} (r {r:+.2f})')
    print('\n'.join(out))
