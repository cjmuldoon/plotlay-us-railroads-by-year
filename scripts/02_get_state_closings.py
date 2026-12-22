# Closed lines with a year from two states' own CC0 data: Iowa DOT (Rail Lines, the 2026 edition) and Kentucky KYTC (Abandoned Railroads)
import json,urllib.request,urllib.parse
def q(u,**k):
    k={'f':'geojson','outSR':4326,'geometryPrecision':5,'resultRecordCount':1000,**k};R=[];o=0
    while 1:
        d=json.load(urllib.request.urlopen(u+'/query?'+urllib.parse.urlencode({**k,'resultOffset':o}),timeout=100)); R+=d['features'];o+=len(d['features'])
        if len(d['features'])<1: return R
A=[dict(f,properties={'last':f['properties']['YearAbandoned'],'built':f['properties']['YearBuilt'],'state':'Iowa'}) for f in q('https://services.arcgis.com/8lRhdTsQyJpO52F1/arcgis/rest/services/Iowa_Rail_Lines/FeatureServer/1',where='DataYear=2026',outFields='YearBuilt,YearAbandoned',maxAllowableOffset=0.0005)]
K=[dict(f,properties={'last':f['properties']['RR_Year_Abandoned'],'built':f['properties']['RR_Year_Built'],'state':'Kentucky'}) for f in q('https://services2.arcgis.com/CcI36Pduqd0OR4W9/arcgis/rest/services/Abandoned_Railroad_in_Kentucky/FeatureServer/0',where='RR_Year_Abandoned>1826',outFields='RR_Year_Built,RR_Year_Abandoned')]
print(len(A),len(K),A[0]['properties'],sum(1 for f in A if f['properties']['last'])); json.dump({'type':'FeatureCollection','features':[f for f in A+K if f['geometry'] and f['properties']['last'] and 1840<int(f['properties']['last'])<2027]},open('src/states_closed.json','w'))
