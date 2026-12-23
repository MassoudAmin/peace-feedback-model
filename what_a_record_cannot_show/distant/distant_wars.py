"""Wars between states that share no land border. Records: COW inter-state wars 1816-2007 (v4), COW direct contiguity (v3.2), minimum distance between borders 1886-2019, major powers, material capabilities, ATOP alliances,
COW militarized disputes 1816-2014 (v5), and the UCDP/PRIO armed conflict dataset 1946-2024, all as packaged in peacesciencer 1.2.9 (Miller 2022)."""
import os, pyreadr, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data','war',''); rd=lambda n: list(pyreadr.read_r(D+n+'.rda').values())[0]
con=rd('cow_contdir'); con['a']=pd.to_datetime(con.stdate).dt.year; con['b']=pd.to_datetime(con.enddate).dt.year; con.loc[con.b==2016,'b']=2100
con=con[con.conttype>0]          # 0 marks a stretch with no direct contiguity
C={}
for r in con.itertuples():
    for i,j in((r.ccode1,r.ccode2),(r.ccode2,r.ccode1)): C.setdefault((int(i),int(j)),set()).add((int(r.conttype),int(r.a),int(r.b)))
def ct(i,j,y):
    v=[k for k,a,b in C.get((int(i),int(j)),()) if a<=y<=b]; return min(v) if v else 6     # 1 land border, 2-5 water up to 12, 24, 150, 400 miles, 6 none of these
md=rd('cow_mindist'); MD={(int(a),int(b),int(y)):d for a,b,y,d in md.itertuples(index=False)}
def dist(i,j,y): i,j=int(i),int(j); return MD.get((i,j,int(y)),MD.get((j,i,int(y)),np.nan))
def wars():
    w=rd('cow_war_inter'); w=w[w.sidea1!=w.sidea2]; w['ct']=[ct(i,j,y) for i,j,y in zip(w.ccode1,w.ccode2,w.year)]; w['km']=[dist(i,j,y) for i,j,y in zip(w.ccode1,w.ccode2,w.year)]
    R=[]
    for k,g in w.groupby('warnum'):
        dead=g.groupby('ccode1').batdeath1.max().clip(lower=0).sum(); f=g[g.year==g.year.min()]
        R.append(dict(war=int(k),start=int(g.year.min()),end=int(g.year.max()),states=g.ccode1.nunique(),dead=dead,border_first_year=(f.ct==1).any(),border_ever=(g.ct==1).any(),near_ever=(g.ct<=5).any(),
            no_border_pair=(g.ct>1).any(),far_pair=(g.ct==6).any(),far_state=any((g[g.ccode1==c].ct==6).all() for c in g.ccode1.unique()),no_border_state=any((g[g.ccode1==c].ct>1).all() for c in g.ccode1.unique()),maxkm=g.km.max()))
    return pd.DataFrame(R),w
if __name__=='__main__':
    R,w=wars(); n=len(R); T=R.dead.sum(); print('COW inter-state wars in the file',n,'from',R.start.min(),'to',R.end.max(),'; battle deaths',int(T))
    for nm,m in(('no opposing pair ever shared a land border',~R.border_ever),('no opposing pair within 400 miles of water or a border',~R.near_ever),('at least one state fought with no land border to any opponent',R.no_border_state),('at least one state fought more than 400 miles of water from every opponent, with no border',R.far_state),('... began with a bordering pair and had such a distant state',R.border_first_year&R.far_state)):
        print(f'{nm}: {m.sum()} wars ({100*m.mean():.0f}%), battle deaths {100*R.dead[m].sum()/T:.1f}%; without the two world wars {100*R.dead[m&~R.war.isin([106,139])].sum()/R.dead[~R.war.isin([106,139])].sum():.1f}%')
        for a,b in((1816,1899),(1900,1945),(1946,2010)): q=(R.start>=a)&(R.start<=b); print(f'     {a}-{b}: {(m&q).sum()} of {q.sum()}')
    print(R.sort_values('dead',ascending=False).head(14).to_string())
    print('wars since 1946'); print(R[R.start>=1946].to_string())
    # UCDP
    u=rd('ucdp_acd'); print(u.type_of_conflict.value_counts().to_dict(), u.year.max()); L=lambda v:[] if pd.isna(v) else [int(float(x)) for x in str(v).split(',') if x.strip() not in('','nan')]
    it=u[u.type_of_conflict.str.contains('interstate')]; seen={}
    for r in it.itertuples():
        for i in L(r.gwno_a):
            for j in L(r.gwno_b): seen.setdefault((min(i,j),max(i,j)),[]).append((int(r.year),ct(i,j,r.year)))
    far={k:v for k,v in seen.items() if all(c==6 for _,c in v)}; nob={k:v for k,v in seen.items() if all(c>1 for _,c in v)}; print('UCDP interstate primary pairs',len(seen),'never a land border',len(nob),'never within 400 miles',len(far),sorted((k,v[0][0]) for k,v in far.items()))
    ii=u[u.type_of_conflict.str.contains('internationalized|II|internationali',regex=True)]; tot=nb=fr=0; cy=set(); cyf=set(); cyn=set(); sy=set(); syn=set(); syf=set()
    for r in ii.itertuples():
        host=L(r.gwno_a)[0]
        for j in L(r.gwno_a_2nd)+L(r.gwno_b_2nd):
            if j==host: continue
            c=ct(host,j,r.year); tot+=1; nb+=c>1; fr+=c==6; cy.add((r.conflict_id,r.year)); sy.add((r.conflict_id,r.year,j)); syn|={(r.conflict_id,r.year,j)} if c>1 else set(); syf|={(r.conflict_id,r.year,j)} if c==6 else set()
            if c>1: cyn.add((r.conflict_id,r.year))
            if c==6: cyf.add((r.conflict_id,r.year))
    print('UCDP internal conflicts with foreign troops: conflict-years',len(cy),'with a state that has no border with the host',len(cyn),'with a state beyond 400 miles',len(cyf),'; foreign-state-years',len(sy),'no border',len(syn),'beyond 400 miles',len(syf))
    on=u.sort_values('year').drop_duplicates('conflict_id'); 
    for a,b in((1946,1988),(1989,2024)): q=on[(on.year>=a)&(on.year<=b)]; print(a,b,'conflicts first active',len(q),q.type_of_conflict.value_counts().to_dict())
