import pandas as pd,geopandas as g,shapely,numpy as np,json,sys
sys.argv=['x'];exec(open('scripts/match.py').read().split("for tol in")[0].replace("AP=chop(A)","AP=pd.read_pickle('src/ap.pkl')"))
h,_=match(AP,live,500); AP['live']=h
# exact openings from OHM inside the window of the two maps; closings from OHM
Os=O[O.sok].reset_index(drop=True); hs,gs=match(AP,Os,700); Oe=O[O.eok].reset_index(drop=True); he,ge=match(AP,Oe,700)
prev={}; 
import bisect
def pm(y): i=bisect.bisect_left(MAPS,y); return MAPS[i-1] if i>0 else None
oy=Os.sy.values.astype(int); ey=Oe.ey.values.astype(int)
o2=[];ob=[]
for i,(o,ex) in enumerate(zip(AP.o,AP.exact)):
    b=pm(o); v=None
    if not ex and hs[i]>=.6:
        c=[oy[k] for k in gs[i] if b<oy[k]<=o]
        if len(c)>=2: v=int(np.median(c))
    o2.append(v if v else o); ob.append(None if (ex or v or o not in MAPS) else b)
AP['open']=o2; AP['before']=ob
AP['cl']=[int(np.median([ey[k] for k in ge[i]])) if he[i]>=.6 and len(ge[i])>=3 else None for i in range(len(AP))]
AP['mi']=AP.length/MI
print('exact/ohm-dated opening',AP[AP.before.isna()].mi.sum(),'window',AP[AP.before.notna()].mi.sum())
d=AP[AP.live<.6]; print('gone today',d.mi.sum(),'dated',d[d.cl>=1880].mi.sum()); a=AP[AP.live>=.6]; print('live but ohm says ended',a[a.cl.notna()].mi.sum())
AP.to_pickle('src/ap2.pkl')
