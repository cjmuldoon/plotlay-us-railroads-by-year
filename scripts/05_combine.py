import json,pandas as pd,geopandas as g,shapely,numpy as np
exec(open('scripts/match.py').read().split("AP=chop(A)")[0]); exec("def bear"+open('scripts/match.py').read().split("def bear")[1].split("for tol in")[0])
AP=pd.read_pickle('src/ap2.pkl'); rep={}
S=g.read_file('src/states_closed.json').to_crs(P); S=S[S.length>0].reset_index(drop=True); S['last']=S['last'].astype(int); print('state closed miles',S.groupby('state').apply(lambda d:d.length.sum()/MI).to_dict())
hs,gs=match(AP,S,500); sl=S['last'].values
AP['srcl']=np.where(AP.cl.notna(),'OpenHistoricalMap',None)
n=0
for i in range(len(AP)):
    if hs[i]>=.6 and len(gs[i])>=3: AP.at[i,'cl']=int(np.median(sl[gs[i]])); AP.at[i,'srcl']='State DOT'
AP['alive']=AP.live>=.6
def smooth(v,pid,k=2):
    v=v.astype(object).copy()
    for w in range(1,k+1):
        for i in range(w,len(v)-w):
            if pid[i-w]==pid[i+w]==pid[i] and v[i-w]==v[i+w] and v[i]!=v[i-w]: v[i]=v[i-w]
    return v
pid=AP.pid.values
AP['alive']=smooth(AP.alive.values,pid).astype(bool)
AP['cl']=smooth(AP.cl.fillna(-1).values,pid); AP['open']=smooth(AP.open.values,pid); 
# (an opening read exactly has no window; a map-dated one keeps the map before it)
AP['before']=[b if o in MAPS and b==b and b is not None else None for o,b in zip(AP.open,AP.before)]
AP.loc[(AP.cl>0)&(AP.cl<AP.open),'cl']=-1
D=pd.DataFrame(dict(opened=AP.open.astype(int),before=AP.before,last=np.where(AP.alive,np.nan,np.where(AP.cl>0,AP.cl,2025)).astype(float),seen=np.where(AP.alive|(AP.cl>0),np.nan,1911).astype(float),state=AP.STATENAM,src='Atack')); D=g.GeoDataFrame(D,geometry=AP.geometry.values,crs=P)
# lines OpenHistoricalMap dates that the 1911 maps leave out, one of any parallel tracks kept
def single(X,tol=160):
    s,ix=segs(X); t=STRtree(s); sb=bear(s); pb=bear(X.geometry.values); cnt=np.zeros(len(X))
    for f in(.1,.3,.5,.7,.9):
        pt=shapely.line_interpolate_point(X.geometry.values,f,normalized=True); a,b=t.query(pt,predicate='dwithin',distance=tol)
        d=np.abs(sb[b]-pb[a]);d=np.minimum(d,180-d);k=(d<25)&(ix[b]<a); cnt[np.unique(a[k])]+=1
    return X[cnt<3].reset_index(drop=True)
st=g.read_file('src/states.json').to_crs(P)
OP=chop(O[O.sok&(O.sy>=1826)].reset_index(drop=True)); h,_=match(OP,A,700); OP=OP[h<.4].reset_index(drop=True); print('OHM not in Atack',OP.length.sum()/MI); OP=single(OP.sort_values('sy').reset_index(drop=True)); print('one track',OP.length.sum()/MI)
hl,_=match(OP,live,500); al=hl>=.6; eo=OP.eok.values.astype(bool)&~al
E1=g.GeoDataFrame(dict(opened=OP.sy.astype(int),before=None,last=np.where(al,np.nan,np.where(eo,OP.ey,2025)),seen=np.where(al|eo,np.nan,OP.sy),src='OpenHistoricalMap'),geometry=OP.geometry.values,crs=P)
E1=E1[~(E1['last']<E1.opened)]
# today's main lines on neither: in use now, not on the 1911 maps
NP=chop(main.reset_index(drop=True)); h1,_=match(NP,A,700); NP=NP[h1<.4].reset_index(drop=True); h2,_=match(NP,OP,500); NP=NP[h2<.4].reset_index(drop=True); NP=single(NP); print('today only',NP.length.sum()/MI)
E2=g.GeoDataFrame(dict(opened=2026,before=1911,last=np.nan,seen=np.nan,src='FRA'),index=range(len(NP)),geometry=NP.geometry.values,crs=P)
E=pd.concat([E1,E2],ignore_index=True); E=g.GeoDataFrame(E,crs=P)
c=g.GeoDataFrame(geometry=shapely.line_interpolate_point(E.geometry.values,.5,normalized=True),crs=P); E['state']=g.sjoin_nearest(c,st[['name','geometry']],how='left').groupby(level=0).first()['name'].values
usa=st.union_all() if hasattr(st,'union_all') else st.unary_union; E=E[shapely.dwithin(c.geometry.values,usa,15000)]
D=g.GeoDataFrame(pd.concat([D,E],ignore_index=True),crs=P); D['mi']=D.length/MI
D['state']=D.state.replace({'Arizona Territory':'Arizona','New Mexico Territory':'New Mexico','Oklahoma Territory':'Oklahoma','Indian Territory':'Oklahoma'})
# the Key West Extension: first train to Key West 22 January 1912, wrecked by the hurricane of 2 September 1935 and never rebuilt
keys=g.GeoSeries([shapely.box(-82,24.4,-80.42,25.17)],crs=4326).to_crs(P)[0]; k=D.intersects(keys)&(D.state=='Florida')&(D.src!='FRA'); print('Keys',D[k].mi.sum()); D.loc[k,'before']=np.nan; D.loc[k,'opened']=1912; D.loc[k,'last']=1935; D.loc[k,'seen']=np.nan; D.loc[k,'src']='Documented'; D=D[~(D.intersects(keys)&(D.src=='FRA'))]
for c in('before',): D[c]=pd.to_numeric(D[c])
D.to_pickle('src/final_pieces.pkl'); print(D.groupby('src').mi.sum()); print('closed',D[D['last'].notna()].mi.sum(),'dated',D[D['last'].notna()&D.seen.isna()].mi.sum(),'open',D[D['last'].isna()].mi.sum())
