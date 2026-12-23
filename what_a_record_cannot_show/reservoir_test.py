"""The recipe used for Lake Mead, unchanged, on other reservoirs. At the end of each month: rate of loss and spread of twelve-month changes from the preceding five years;
question: does the reservoir touch a given lower level within 12 or 24 months? Four forecasts are scored by the mean squared error (Brier score):
first passage (21.19); the single computed time (21.3) read as yes or no; the average frequency of the whole record (known only afterward); and how often a fall of that size followed within the horizon in the months already past."""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, json, glob, re, sys
from scipy.stats import norm
def late(T,m,f,s):
    s=np.maximum(s,1e-9); return norm.cdf((f*T-m)/(s*np.sqrt(T)))+np.exp(np.minimum(2*f*m/s**2+norm.logcdf(-(m+f*T)/(s*np.sqrt(T))),0))
R='data/reservoirs/'
def powell():
    a=pd.read_csv(R+'Elevation_TimeSeries.csv',parse_dates=['date']); a=a.set_index('date').Elevation/.3048
    j=json.load(open(R+'basin_daily.json'))['reservoirs']['Lake Powell']['daily']; b=pd.Series(j['elevation_ft'],index=pd.to_datetime(j['date'])); return a,b
def recl(n):
    j=json.load(open(R+'basin_daily.json'))['reservoirs'][n]['daily']; return pd.Series(j['elevation_ft'],index=pd.to_datetime(j['date']))
def month(s): m=s.resample('ME').last(); return m
def huc(k):
    d=pd.read_csv(R+f'HUC{k}monthly_averages.csv'); d=d[d.normalized.notna()]; i=pd.to_datetime(d.year_mon+'-1',format='%Y-%m-%d')+pd.offsets.MonthEnd(0); s=pd.Series(d.normalized.values,index=i).sort_index(); s=s[~s.index.duplicated()]; return s['1980':'2020-09'].asfreq('ME')*100
def run(series,step,top,H,W=60):
    out=[]
    for z in series:                                       # one or more unbroken stretches
        v=z.values
        for i in range(W,len(v)-H):
            w=v[i-W:i+1]
            if np.isnan(w).any() or np.isnan(v[i:i+H+1]).any(): continue
            dy=w[12:]-w[:-12]; f=-(w[-1]-w[0])/W*12; s=dy.std(ddof=1); lo=v[i+1:i+H+1].min()
            past=np.array([v[j]-v[j+1:j+H+1].min() for j in range(max(0,i-240),i-H+1)])
            for m0 in np.arange(np.ceil((v[i]-top)/step),np.ceil(v[i]/step))*step:
                m=v[i]-m0
                if 0<m<=top: out.append((z.index[i],m,lo<=m0,late(H/12,m,f,s),float(f>0 and m/f<=H/12),(past>=m).mean() if len(past)>=36 else np.nan))
    d=pd.DataFrame(out,columns=['t','m','y','p','c','e']).dropna(); d.y=d.y.astype(float); return d
def score(d):
    b=lambda x:((x-d.y)**2).mean(); low=d[d.p<.05]
    return dict(n=len(d),reached=d.y.mean(),first_passage=b(d.p),single_time=b(d.c),average=b(d.y.mean()),past=b(d.e),missed=1-d.c[d.y==1].mean(),mean_p=d.p.mean(),low_n=len(low),low_reached=low.y.mean() if len(low) else np.nan)
if __name__=='__main__':
    a,b=powell(); q=pd.read_csv('mead.csv',header=None).set_index(0).stack().values.astype(float); q=q[~np.isnan(q)]
    mead=pd.Series(q,index=pd.date_range('2000-01-31',periods=len(q),freq='ME'))
    S={'Lake Mead 2000-2026 (feet)':([mead],10,60),'Lake Powell 1980-2013, 2015-2026 (feet)':([month(a['1980':]).asfreq('ME'),month(b['2015':'2026-07'])],10,60)}
    for n in('Flaming Gorge','Navajo Reservoir','Blue Mesa'): S[n+' 2015-2026 (feet)']=([month(recl(n)['2015':'2026-07'])],10,60)
    rows=[]
    for H in(12,24):
        for k,(z,st,tp) in S.items(): rows.append(dict(H=H,series=k,**score(run(z,st,tp,H))))
        al=[]
        for f in sorted(glob.glob(R+'HUC*monthly_averages.csv'),key=lambda x:int(re.findall(r'HUC(\d+)m',x)[0])):
            k=int(re.findall(r'HUC(\d+)m',f)[0]); d=run([huc(k)],5,30,H)
            if len(d)>200: rows.append(dict(H=H,series=f'Basin {k}, percent full, 1980-2020',**score(d))); al.append(d)
        rows.append(dict(H=H,series=f'{len(al)} basins together',**score(pd.concat(al))))
    for H in(12,24):
        d=run([mead],10,60,H); x=d[(d.p<.05)&(d.y==1)]; print(f'Lake Mead, {H} months: {len(x)} forecasts below 5 percent were followed by the fall, made from {x.t.min():%B %Y} to {x.t.max():%B %Y}')
    r=pd.DataFrame(rows); pd.set_option('display.width',250,'display.max_columns',20); print(r.round(3).to_string())
    for H in(12,24): q=r[(r.H==H)&~r.series.str.contains('together')]; print(f'{H} months: series {len(q)}; first passage better than the single computed time in {(q.first_passage<q.single_time).sum()}; count of past falls better than first passage in {(q.past<q.first_passage).sum()}')
