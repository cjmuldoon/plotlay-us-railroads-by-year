# US railroads by year: Atack (openings to 1911, free to use with credit), OpenHistoricalMap (CC0, dates that name a source or
# are not round placeholders) and today's network (FRA NARN, public domain).
import geopandas as g,pandas as pd,shapely,numpy as np,json,collections
from shapely import STRtree
P=5070; MI=1609.344
MAPS=[1826,1830,1835,1840,1845,1850,1852,1854,1856,1858,1861,1863,1868,1872,1877,1881,1889,1893,1898,1903,1911]
A0=g.read_file('src/atack/RR1826-1911Modified103123.shp').to_crs(P); A=A0; A['o']=np.where(A.ExactDate>0,A.ExactDate,A.InOpBy).astype(int); A['exact']=A.ExactDate>0
N=g.read_file('src/narn.json').to_crs(P); N=N[~N.STATEAB.isin(['AK','HI'])]
live=N[N.NET.isin(['M','O','I','S'])]; main=N[N.NET=='M']
O=pd.read_pickle('src/ohm.pkl').to_crs(P); 
ALBERS=shapely.box(-2400000,200000,2300000,3200000); O=O[O.intersects(ALBERS)]
bad=lambda s:isinstance(s,str) and any(w in s.lower() for w in('arbitrar','approx','uknown','unknown','guess'))
ROUND_S={1828,1804,1851,1900,1901,1885}; ROUND_E={1900,1901,1920,1940,1950,1960,1970,1980,1990,2000}
def okdate(raw,y,src,edtf,rnd):
    if y is None or y!=y: return False
    if bad(src): return False
    if y in rnd and not (isinstance(src,str) and src.strip()) and not (len(raw)>=7 and not raw.endswith(('-01-01','-01'))): return False
    if isinstance(edtf,str) and '/' in edtf: return False
    return True
O['sok']=[okdate(a,b,c,d,ROUND_S) for a,b,c,d in zip(O.s,O.sy,O.ssrc,O.sedtf)]
O['eok']=[okdate(a,b,c,d,ROUND_E) for a,b,c,d in zip(O.e,O.ey,O.esrc,O.eedtf)]
# the Milwaukee Road's lines west of Montana: freight ended in 1980 (HistoryLink essay 10999), the date OpenHistoricalMap has with no source
mw=O.op.fillna('').str.contains('Milwaukee, St. Paul')&(O.ey==1980); print('Milwaukee',O[mw].mi.sum()); O.loc[mw,'eok']=True
print('OHM miles',O.mi.sum(),'start ok',O[O.sok].mi.sum(),'ended',O[O.ey.notna()].mi.sum(),'end ok',O[O.eok].mi.sum())
# chop to pieces of about 2.5 km
def chop(df,step=2500):
    r=[];ix=[]
    for i,ge in zip(df.index,df.geometry):
        for ln in (ge.geoms if ge.geom_type=='MultiLineString' else [ge]):
            L=ln.length; n=max(1,int(round(L/step)))
            for k in range(n): r.append(shapely.ops.substring(ln,L*k/n,L*(k+1)/n) if n>1 else ln);ix.append(i)
    d=g.GeoDataFrame(df.drop(columns='geometry').loc[ix].reset_index().rename(columns={'index':'pid'}),geometry=r,crs=P); return d[d.length>0].reset_index(drop=True)
import shapely.ops
AP=chop(A); print('pieces',len(AP),AP.length.sum()/MI)
def bear(gs): b=shapely.get_coordinates(shapely.line_interpolate_point(gs,1,normalized=True))-shapely.get_coordinates(shapely.line_interpolate_point(gs,0,normalized=True)); return np.degrees(np.arctan2(b[:,1],b[:,0]))%180
def segs(df,cols=()):
    c=[];ix=[]
    for i,ge in enumerate(df.geometry):
        for ln in (ge.geoms if ge.geom_type=='MultiLineString' else [ge]):
            if ln.length<=0: continue
            q=shapely.get_coordinates(shapely.segmentize(ln,1500))
            for a,b in zip(q,q[1:]): c.append((a,b));ix.append(i)
    s=shapely.linestrings(np.array(c)); return s,np.array(ix)
def match(pieces,df,tol,ang=30):
    """share of 5 points along each piece within tol of a segment of df running its way; and the row matched most"""
    s,ix=segs(df); t=STRtree(s); sb=bear(s); pb=bear(pieces.geometry.values); hits=np.zeros(len(pieces)); got=[[] for _ in range(len(pieces))]
    for f in (.1,.3,.5,.7,.9):
        pt=shapely.line_interpolate_point(pieces.geometry.values,f,normalized=True)
        a,b=t.query(pt,predicate='dwithin',distance=tol)
        d=np.abs(sb[b]-pb[a]); d=np.minimum(d,180-d); k=(d<ang)|(pieces.length.values[a]<400); a,b=a[k],b[k]
        dist=shapely.distance(pt[a],s[b]); o=np.lexsort((dist,a)); a,b=a[o],b[o]; u,first=np.unique(a,return_index=True)
        hits[u]+=.2
        for x,y in zip(u,first): got[x].append(ix[b[y]])
    return hits,got
for tol in (200,400,800,1500):
    h,_=match(AP,live,tol); print(tol,'matched to today',round((AP.length*(h>=.6)).sum()/MI))
AP.to_pickle('src/ap.pkl')
