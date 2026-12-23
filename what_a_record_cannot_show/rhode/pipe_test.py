"""Test of the pipe law on the Rhode Island event. Law of steady friction-dominated flow: p_up^2 - p_gate^2 = K q^2 (absolute pressures).
K is fitted on the two quiet days before the event and used, unchanged, to compute the gate pressure on January 21 from the upstream pressure and the flow."""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
d=pd.read_csv('rhode_curves.csv').dropna(); t=d.iloc[:,0].values; a=14.7; u=d.up.values+a; g=d.gate.values+a; q=d.flow.values
fit=t<24; y=(u**2-g**2); K=(y[fit]*q[fit]**2).sum()/(q[fit]**4).sum(); Ks=y/q**2
pred=np.sqrt(np.maximum(u**2-K*q**2,0))-a; obs=g-a
print('K fitted on',fit.sum(),'readings before midnight, January 21:',K, '| ratio to K by period: before',np.percentile(Ks[fit]/K,[10,50,90]).round(2),' event 3:45 am to noon',np.percentile(Ks[(t>27.75)&(t<36)]/K,[10,50,90]).round(2),' after noon',np.percentile(Ks[t>=36]/K,[10,50,90]).round(2))
for nm,m in(('before',fit),('Jan 21, midnight to noon',(t>=24)&(t<36)),('Jan 21, noon on',t>=36)): e=pred[m]-obs[m]; print(nm,'mean error',e.mean().round(1),'typical size',np.sqrt((e**2).mean()).round(1),'largest',np.abs(e).max().round(1),'psi')
for h in(27.75,30.35,32,33,34,35.3,38,40): i=np.abs(t-h).argmin(); print('CST hour',h-24,'upstream',(u[i]-a).round(0),'flow',q[i].round(0),'gate read',obs[i].round(0),'computed',pred[i].round(0))
i=np.argmax((t>24)&(obs<100)); j=np.argmax((t>24)&(pred<100)); print('gate below 100 psig: read',round(t[i]-24,1),'computed',round(t[j]-24,1),'CST'); k=np.argmin(np.where((t>24)&(t<48),obs,999)); print('lowest gate',obs[k].round(0),'at',round(t[k]-24,1),'upstream then',(u[k]-a).round(0)); 
# physical check of K: 4 miles, 6.065 in inside diameter, gas at about 275 K
L=4*1609.344; D=6.065*.0254; A=np.pi*D*D/4; psi=6894.757; HHV=1.055056e9/54.4e6                       # kg per dekatherm at 54.4 MJ/kg
qk=HHV/86400; Kp=K*psi**2/qk**2                                                                        # Pa^2 per (kg/s)^2
for z in(.92,): c2=z*8.314*275/.0171; print('friction factor implied',(Kp*D*A*A/(L*c2)).round(4),' sound speed term c',np.sqrt(c2).round(0))
# own stock of the pipe against its flow
pm=2/3*(u+g-u*g/(u+g))*psi; st=A*L*pm/c2; fl=q*qk; m=(t>27)&(t<33); print('gas in the 4-mile pipe',np.interp([27.75,33],t,st).round(2),'t'if 0 else 'kg','flow kg/s',np.interp([27.75,33],t,fl).round(2),'minutes of flow in it',(np.interp([27.75,33],t,st)/np.interp([27.75,33],t,fl)/60).round(1))
# equation (22.14): the upstream pressure needed to keep 100 psi at the station, and the pressure at the head of the branch line
for f in(12000,23000): print('flow',f,'dekatherms a day: upstream pressure needed',round(np.sqrt((100+a)**2+K*f**2)-a),'psi')
h=pd.read_csv('head.csv').dropna(); x=h.iloc[:,0].values; y=h['head'].values; print('head of the branch line, psi, Eastern Time:',{l:round(float(np.interp(t_,x,y))) for l,t_ in(('4:45',3.75),('7:21',6.35),('8:26',7.43),('10:00',9))},'lowest',round(float(y.min())))
