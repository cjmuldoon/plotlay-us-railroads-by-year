# The map's miles against the official ones, by year and by state
import pandas as pd,numpy as np,json,csv
D=pd.read_pickle('src/final_pieces.pkl'); off={int(k):v for k,v in json.load(open('src/official.json')).items()}
def at(y,q=D):
    o=q[q.opened<=y]; gone=o['last'].notna()&(o['last']<y); btw=o.seen.notna()&(o.seen<y)&~gone; return o[~gone&~btw].mi.sum(),o[gone].mi.sum(),o[btw].mi.sum()
T=[]
for y in [1830,1840,1850,1852,1854,1856,1858,1861,1863,1868,1870,1872,1877,1880,1881,1889,1890,1893,1898,1900,1903,1910,1911,1916,1920,1930,1940,1950,1960,1970,1980,2003,2026]:
    a,b,c=at(y); w=D[(D.opened>y)&D.before.notna()&(D.before<y)&(D.opened<2000)].mi.sum(); T.append(dict(year=y,map_open=round(a),opening_between_maps=round(w),map_closed=round(b),closed_date_not_recorded=round(c),official=off.get(y) or {2003:141509}.get(y),))
T=pd.DataFrame(T); T['map_share_pct']=(100*(T.map_open)/T.official).round(1); print(T.to_string(index=False)); T.to_csv('out/coverage_by_year.csv',index=False)
S=pd.read_csv('src/official_states.csv').set_index('state'); D['st']=D.state.replace({'Oklahoma Territory':'Oklahoma','Indian Territory':'Oklahoma'})
print(sorted(set(D.st)-set(S.index)))
R=pd.DataFrame({f'map_{m}':D[(D.opened<=m)&~(D['last']<m)&~((D.seen<m))].groupby('st').mi.sum().round() for m in (1861,1872,1881,1889,1898,1911)}).reindex(S.index)
for m,o in ((1861,'1860'),(1872,'1870'),(1881,'1880'),(1889,'1890'),(1898,'1900'),(1911,'1910')): R[f'official_{o}']=S[o].round()
R['share_1911_pct']=(100*R.map_1911/R.official_1910).round(); print(R[['map_1861','official_1860','map_1881','official_1880','map_1889','official_1890','map_1911','official_1910','share_1911_pct']].to_string()); R.to_csv('out/coverage_by_state.csv')
print((D.mi*(D.opened<=1911)*(D.before.isna())).sum(),'opening dated to a year')
