# Today's network: FRA North American Rail Network lines (NTAD, public domain), United States, by object id.
import json,urllib.request,urllib.parse,sys,time,concurrent.futures as cf
B='https://services.arcgis.com/xOi1kZaI0eWDREZv/arcgis/rest/services/NTAD_North_American_Rail_Network_Lines/FeatureServer/0/query?'
def q(**k):
    k.setdefault('f','json')
    for t in range(6):
        try:
            d=json.load(urllib.request.urlopen(B+urllib.parse.urlencode(k),timeout=120))
            if 'error' in d: raise Exception(d['error'])
            return d
        except Exception as e: err=e; time.sleep(2+4*t)
    raise err
print(q(where="COUNTRY='US'",groupByFieldsForStatistics='NET',outStatistics=json.dumps([{'statisticType':'sum','onStatisticField':'MILES','outStatisticFieldName':'mi'},{'statisticType':'count','onStatisticField':'OBJECTID','outStatisticFieldName':'n'}]))['features'])
W="COUNTRY='US' AND NET NOT IN ('Y')"
ids=q(where=W,returnIdsOnly='true')['objectIds'];ids.sort();print(len(ids),flush=True)
ch=[ids[i:i+2000] for i in range(0,len(ids),2000)]
def g(c): return q(where=f'{W} AND OBJECTID>={c[0]} AND OBJECTID<={c[-1]}',outFields='OBJECTID,STATEAB,NET,MILES,PASSNGR,TRACKS,RROWNER1',outSR=4326,maxAllowableOffset=0.0005,geometryPrecision=5,f='geojson')['features']
with cf.ThreadPoolExecutor(4) as ex: R=[f for r in ex.map(g,ch) for f in r]
print(len(R)); json.dump({'type':'FeatureCollection','features':R},open('src/narn.json','w'))
