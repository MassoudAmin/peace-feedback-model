# SPDX-License-Identifier: MIT  (code only; see CREDITS.md for the scored matrices)
import numpy as np
CARLSON_NAMES=["Nanotechnology","Biotechnology","Software","Medical devices","Advanced materials","Microelectronics"]
CARLSON=np.array([[10,0,3,0,10,3],[10,0,10,3,10,3],[0,0,3,0,0,3],[3,10,3,0,3,3],[3,3,3,0,3,3],[10,0,3,0,10,0]],float)
G10_NAMES=["Advanced materials","Nanotechnology","Meso- and micro-scale devices","Advanced information science","Bio-science","Enviromatics","Advanced sensors","Computing systems","Economics","Policy"]
G10=np.array([[0,3,3,10,3,0,0,3,3,0],[10,10,3,10,3,0,0,3,3,3],[10,10,3,3,3,0,0,3,3,0],[0,0,0,3,0,0,0,3,0,0],[3,10,10,10,0,3,3,3,0,3],[0,3,3,10,10,0,10,3,3,10],[3,10,10,3,3,0,0,0,0,0],[3,3,0,3,0,0,0,0,0,0],[3,3,0,3,3,3,0,3,3,3],[0,0,0,3,3,10,0,0,10,0]],float)
G17_NAMES=["Safety products","Environmentally friendly devices","Hardened appliances","Microgrids","Power quality technologies","Efficient appliances","Electrotechnologies","Increased power flow","Storage","Distributed generation","Power electronics","Grid interface","Control hierarchy","DC systems","Sensors","Computational ability","Communications"]
_r={0:{1:3,14:3,15:3},1:{2:10,6:3,11:3,15:3},2:{3:10,5:10,6:3,7:10,9:10,10:3,11:10,14:10},3:{4:3,5:3,7:3,8:3,9:3,10:10,11:10,12:10,13:10,15:10,16:10,17:10},
4:{3:10,4:10,5:10,7:3,9:3,10:10,11:10,12:3,13:3,14:10,15:3,17:3},5:{2:3,5:3,6:10,7:10,11:3},6:{6:10,7:3,9:3,10:3,11:10,14:3},7:{4:3,8:10,9:3,10:3,11:10,12:10,13:3,14:3,15:10,16:10,17:10},
8:{3:3,4:10,5:3,8:3,9:10,10:10,11:10,12:3,13:3,14:10,15:3,16:3,17:10},9:{8:3,9:10,10:10,11:10,12:10,13:10,14:10,15:10,16:10,17:10},10:{4:10,5:3,6:3,7:3,8:10,10:3,11:10,12:10,13:10,14:10,15:3,16:10,17:3},
11:{4:3,10:3,11:3,12:10,13:3,15:3,16:10,17:10},12:{8:3,10:3,11:3,12:10,13:10,15:3,16:10,17:10},13:{3:3,4:3,5:3,6:10,7:10,9:3,10:10,11:3,12:3,13:3,14:10,17:3},14:{1:3,8:3,12:10,13:10,14:3,15:10,16:3,17:10},15:{4:3,8:3,12:10,13:10,15:3,16:10,17:10},16:{6:3,8:3,12:10,13:10,15:10,16:10,17:10}}
G17=np.zeros((17,17))
for i,d in _r.items():
    for j,v in d.items(): G17[i,j-1]=v
G17_REGION={"Safety products":"Pre-production","Environmentally friendly devices":"Pre-production","Hardened appliances":"Pre-production","Microgrids":"Application","Power quality technologies":"Application","Efficient appliances":"Synergy","Electrotechnologies":"Synergy","Increased power flow":"Synergy","Storage":"Feeder","Distributed generation":"Feeder","Power electronics":"Feeder","Grid interface":"Feeder","Control hierarchy":"Feeder","DC systems":"Feeder","Sensors":"Foundation","Computational ability":"Foundation","Communications":"Foundation"}
ONC_NAMES=["BioMEMS","Photolithography","Biopsy technique","Genetic analysis","SNP analysis","Electrochemical sensors","Microactuators","Battery","Cytometry","Big data analysis"]
ONC=np.array([[10,0,0,3,3,10,10,10,3,3],[10,0,0,0,0,10,3,0,0,3],[3,0,0,3,3,10,0,3,0,0],[10,10,10,3,10,3,10,0,10,10],[10,10,3,10,0,3,3,0,10,3],[3,3,3,3,0,10,10,10,3,0],[3,0,0,0,3,3,0,3,10,0],[0,0,0,3,0,0,3,10,0,0],[3,3,3,10,10,10,10,3,0,3],[10,0,0,10,10,0,0,0,0,10]],float)
CGM_NAMES=["Monitor","Transmitter","Sensor","Application software","Contact lens sensing","Sweat sensing","Trend analysis software","Data management","Implantable sensor","Lifestyle application"]
CGM_TRENDS=["Rising public cost of diabetes","Adoption of technology in health care","Payment for value","Personalized medicine"]
CGM=np.array([[-2,2,1,2],[-2,0,1,2],[-2,0,1,2],[-2,2,1,2],[-2,2,-1,0],[-2,1,-1,0],[0,2,2,2],[0,2,2,2],[-1,2,1,2],[0,2,0,2]],float)
# printed totals used as checks
assert list(G10.sum(0))==[32,52,32,58,28,16,13,21,25,19] and list(G10.sum(1))==[25,45,35,6,45,52,29,9,24,26]
assert list(G17.sum(0))==[6,13,26,45,35,42,42,41,45,68,95,99,85,72,74,86,99]
for i,v in {0:9,1:19,2:66,3:85,10:88,11:45,12:52,13:64,14:52,15:49,16:56}.items(): assert G17.sum(1)[i]==v
assert CARLSON.sum()==128 and ONC.sum()==406 and list(ONC.sum(0))==[62,26,19,45,39,59,49,39,36,32]
