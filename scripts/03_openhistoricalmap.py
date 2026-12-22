# OpenHistoricalMap main lines in the US with dates, licences read, city transit and yard tracks left out
import json,re,collections,geopandas as g,shapely,numpy as np
E=json.load(open('src/ohm-us.json'))['elements']
yr=lambda s:int(s[:4]) if s and re.match(r'\d{4}',s) else None
R=[];drop=collections.Counter()
for w in E:
    t=w.get('tags',{});r=t.get('railway')
    if r not in('rail','narrow_gauge','abandoned','disused'):continue
    if t.get('service'):continue
    lic=(t.get('license')or'')
    if 'NC' in lic or lic.startswith('ODbL') or 'SA' in lic: drop[lic]+=1;continue
    c=[(q['lon'],q['lat']) for q in w.get('geometry',[]) if q]
    if len(c)<2: continue
    R.append(dict(id=w['id'],s=t.get('start_date'),e=t.get('end_date'),sy=yr(t.get('start_date')),ey=yr(t.get('end_date')),sedtf=t.get('start_date:edtf'),eedtf=t.get('end_date:edtf'),ssrc=t.get('start_date:source')or t.get('source:start_date')or t.get('start_date:source:name'),esrc=t.get('end_date:source')or t.get('source:end_date'),src=t.get('source'),name=t.get('name'),op=t.get('operator'),usage=t.get('usage'),lic=lic,geometry=shapely.LineString(c)))
D=g.GeoDataFrame(R,crs=4326);D['mi']=D.to_crs(5070).length/1609.344
D.to_pickle('src/ohm.pkl');print(len(D),D.mi.sum(),dict(drop))
print('undated',D[D.sy.isna()].mi.sum())
for k in('sy','ey'):
    x=D.groupby(k).mi.sum().sort_values(ascending=False);print(k,x.head(30).round().to_dict())
print(D[D.sy==1900].groupby(['sedtf'],dropna=False).mi.sum().sort_values(ascending=False).head(8)); 
for y in (1901,1940,1960,1980):
    q=D[D.ey==y];print(y,q.groupby(['e'],dropna=False).mi.sum().sort_values(ascending=False).head(5).round().to_dict(),q.groupby('esrc',dropna=False).mi.sum().sort_values(ascending=False).head(4).round().to_dict(),q.groupby('src',dropna=False).mi.sum().sort_values(ascending=False).head(4).round().to_dict())
print(D.groupby('ssrc',dropna=False).mi.sum().sort_values(ascending=False).head(25).round()); print(D[D.ey.notna()].groupby('esrc',dropna=False).mi.sum().sort_values(ascending=False).head(25).round())
