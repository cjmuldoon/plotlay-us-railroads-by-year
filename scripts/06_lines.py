# final lines: pieces with the same dates joined end to end, short date flickers folded into their neighbours, simplified for a
# national map. Writes out/us-railroads-lines.geojson (WGS 84) and the check of what the folding and simplifying lost.
import pandas as pd,geopandas as g,shapely,numpy as np,json,collections
P=5070;MI=1609.344
D=pd.read_pickle('src/final_pieces.pkl').reset_index(drop=True); F=['opened','before','last','seen']
D[F]=D[F].astype(float).fillna(-1).astype(int)
lab=lambda d:list(zip(*[d[c].values for c in F]))
def endpoints(gs): return shapely.get_coordinates(shapely.get_point(gs,0)).round(-1),shapely.get_coordinates(shapely.get_point(gs,-1)).round(-1)
def join(D):
    out=[]
    for k,q in D.groupby(F,sort=False):
        gs=[x for x in q.geometry.values if x.length>1]
        if not gs: continue
        m=shapely.line_merge(shapely.multilinestrings(shapely.set_precision(np.array(gs),5))) if len(gs)>1 else gs[0]
        for ln in (m.geoms if hasattr(m,'geoms') else [m]):
            if ln.length>1: out.append((*k,ln))
    r=g.GeoDataFrame(out,columns=[*F,'geometry'],crs=P); r['mi']=r.length/MI; return r
R=join(D); t0=R.mi.sum(); print('joined',len(R),round(t0))
# a run under 2 miles between longer runs takes the dates of the longer line it touches (three passes): the date maps of two sources
# disagree over a mile or two at a junction, not in history. Miles moved are counted.
moved=0
for rnd,(lim) in enumerate((0.7,1.3,2.0)):
    a,b=endpoints(R.geometry.values); at=collections.defaultdict(list)
    for i,(p,q) in enumerate(zip(a,b)): at[tuple(p)].append(i); at[tuple(q)].append(i)
    L=lab(R); mi=R.mi.values; new=list(L)
    for i in np.where(mi<lim)[0]:
        c=[j for p in (tuple(a[i]),tuple(b[i])) for j in at[p] if j!=i and mi[j]>=lim and mi[j]>2*mi[i]]
        if c: j=max(c,key=lambda j:mi[j]); new[i]=L[j]; moved+=mi[i]*(new[i]!=L[i])
    R[F]=np.array(new); R=join(R); print(lim,len(R),round(R.mi.sum()))
print('miles whose dates were taken from the line they join',round(moved))
s=R.mi<0.45; print('dropped bits',s.sum(),round(R.mi[s].sum())); R=R[~s]
R['true_mi']=R.mi
from shapely import STRtree
mid=shapely.line_interpolate_point(R.geometry.values,.5,normalized=True); ix=STRtree(D.geometry.values).nearest(mid); R['state']=D.state.values[ix]; R['src']=D.src.values[ix]
R['geometry']=R.geometry.simplify(260); R['mi']=R.length/MI
R=R.sort_values('mi',ascending=False).reset_index(drop=True); print(len(R),round(R.mi.sum()),'vertices',shapely.get_num_coordinates(R.geometry.values).sum())
def at_(y,q): o=q[(q.opened>=0)&(q.opened<=y)]; gone=(o['last']>=0)&(o['last']<y); btw=(o.seen>=0)&(o.seen<y)&~gone; return [round(x) for x in (o[~gone&~btw].mi.sum(),o[gone].mi.sum(),o[btw].mi.sum())]
for y in (1861,1889,1911,1960,2026): print(y,at_(y,D),at_(y,R))
R=R.to_crs(4326); R['geometry']=shapely.set_precision(R.geometry.values,0.0001)
n=lambda v:None if v<0 else int(v)
SRC={'Atack':'Atack railroads 1826-1911','OpenHistoricalMap':'OpenHistoricalMap','FRA':'FRA North American Rail Network','Documented':'Florida East Coast Railway history'}
fc=[{'type':'Feature','properties':{'id':f'R{i+1:05}','state':r.state,'opened':n(r.opened),'not_there_in':n(r.before),'last_year':n(r['last']),'last_recorded':n(r.seen),'miles':round(r.true_mi,2),'source':SRC[r.src]},'geometry':{'type':'LineString','coordinates':[[round(x,4),round(y,4)] for x,y in shapely.get_coordinates(r.geometry)]}} for i,r in R.iterrows() if len(shapely.get_coordinates(r.geometry))>1]
json.dump({'type':'FeatureCollection','features':fc},open('out/us-railroads-lines.geojson','w'),separators=(',',':')); print(len(fc))
