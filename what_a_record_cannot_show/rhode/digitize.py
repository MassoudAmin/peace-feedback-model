"""Read the three curves of Figure 7 of the federal (PHMSA) report on the Rhode Island gas outage of January 21, 2019: pressure at both ends of the
4-mile, 6-inch feed to the Portsmouth station, and energy flow at the station. Output: rhode_curves.csv, one row for each 6 minutes, Central Standard Time."""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np, glob, pandas as pd
from PIL import Image
f=lambda k: np.array(Image.open(glob.glob(f'*{k}*.png')[0]).convert('RGB')).astype(float)
A,B,C,D=f('98hbs3'),f('k8zq1w'),f('r30ws1'),f('ajwftd')
PY=np.polyfit([125,212,301,389,473,562],[600,500,400,300,200,100],1); FY=np.polyfit([90,158,224,289.5,357,425,491,557],[24000,22000,20000,18000,16000,14000,12000,10000],1)
t20=505.5/4+480; t21=111/4+735; t22=738/4+735; HX=np.polyfit([t20,t21,t22],[0,24,48],1); hour=lambda x,o: np.polyval(HX,x/4+o)
print('scale errors: pressure',np.abs(np.polyval(PY,[125,212,301,389,473,562])-[600,500,400,300,200,100]).max().round(1),'psi; flow',np.abs(np.polyval(FY,[90,158,224,289.5,357,425,491,557])-[24000,22000,20000,18000,16000,14000,12000,10000]).max().round(0))
def trace(im,score,lo,hi,x0,x1,start,jump=60):
    out={}; y=start
    for x in range(x0,x1):
        w=score(im[lo:hi,x]); w=np.where(w>0,w,0); yy=np.arange(lo,hi); m=np.abs(yy-y)<jump; w=w*m
        if w.max()<8: continue
        k=np.argmax(w); a=max(0,k-3); b=k+4; y=(w[a:b]*yy[a:b]).sum()/w[a:b].sum(); out[x]=y
    return out
blue=lambda p: p[:,2]-np.maximum(p[:,0],p[:,1])-6; green=lambda p: p[:,1]-np.maximum(p[:,0],p[:,2])-6
red=lambda p: np.where((p[:,0]<235)&(p[:,0]-p[:,1]>18),p[:,0]-p[:,1],0)
def midline(im,lo,hi,x0,x1):                                  # the flow trace is a noisy band: take the median height of its pixels
    out={}
    for x in range(x0,x1):
        w=red(im[lo:hi,x]); y=np.where(w>0.35*max(w.max(),40))[0]
        if len(y): out[x]=np.median(y)+lo
    return out
S={}
for nm,sc,s1,s2 in(('up',blue,146,103),('gate',green,166,133)):
    a=trace(A,sc,55,630,102,1036,s1); b=trace(B,sc,55,630,4,960,s2); S[nm]=np.array([[hour(x,480),np.polyval(PY,y)] for x,y in a.items()]+[[hour(x,735),np.polyval(PY,y)] for x,y in b.items()])
a=midline(C,370,615,102,1038); b=midline(D,60,615,2,958); S['flow']=np.array([[hour(x,480),np.polyval(FY,y)] for x,y in a.items()]+[[hour(x,735),np.polyval(FY,y)] for x,y in b.items()])
g=np.arange(-15,56,.1); d=pd.DataFrame({'hour_after_midnight_Jan_20_CST':g.round(1)})
for k,v in S.items():
    v=v[np.argsort(v[:,0])]; d[k]=[np.median(v[np.abs(v[:,0]-h)<.12,1]) if (np.abs(v[:,0]-h)<.12).any() else np.nan for h in g]
d.to_csv('rhode_curves.csv',index=False)
if __name__=='__main__':
    print(d.isna().sum().to_dict())
    for h,l in((24+3.75,'3:45'),(24+4.23,'4:14'),(24+4.78,'4:47'),(24+6.35,'6:21'),(24+7.43,'7:26'),(24+7.97,'7:58'),(24+9,'9:00'),(24+9.75,'9:45'),(24+11.37,'11:22')): print(l,d.iloc[(d.iloc[:,0]-h).abs().idxmin()].round(0).to_dict())
