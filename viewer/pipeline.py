import json, math
F=json.load(open('/home/claude/songdo-map/data/songdo.geojson'))['features']
OV=json.load(open('overrides.json'))
W,E,S,N=126.590,126.700,37.350,37.430
LON0,LAT0=126.6375,37.390
KX=111320*math.cos(math.radians(LAT0)); KY=110574
def P(c): return [round((c[0]-LON0)*KX,1), round(-(c[1]-LAT0)*KY,1)]   # x east, z south
def inb(c): return W<c[0]<E and S<c[1]<N
def num(v):
  try: return float(str(v).replace('m','').split(';')[0].split()[0])
  except: return None
B=[];R=[];WAT=[];PARK=[];LU=[];PTS={'sig':[],'cross':[],'bus':[],'lamp':[],'tree':[]};SCH=[]
FH={'apartments':2.9,'residential':2.9,'house':3.0,'hotel':3.2,'commercial':4.0,'retail':4.5,'office':4.0,'school':3.6}
unver=0
for f in F:
  p=f['properties'];g=f['geometry'];t=g['type']
  if t=='Point':
    c=g['coordinates']
    if not inb(c): continue
    hw=p.get('highway')
    if hw=='traffic_signals': PTS['sig'].append(P(c))
    elif hw=='crossing': PTS['cross'].append(P(c)+[1 if p.get('crossing')=='traffic_signals' else 0])
    elif hw=='bus_stop': PTS['bus'].append(P(c))
    elif hw=='street_lamp': PTS['lamp'].append(P(c))
    elif p.get('natural')=='tree': PTS['tree'].append(P(c))
    if p.get('amenity') in('school','kindergarten'): SCH.append(P(c))
    continue
  polys=[g['coordinates']] if t=='Polygon' else g['coordinates'] if t=='MultiPolygon' else None
  if t=='LineString':
    cs=g['coordinates']
    if not any(inb(c) for c in cs): continue
    hw=p.get('highway')
    if hw:
      R.append({'h':hw,'l':num(p.get('lanes')),'w':num(p.get('width')),'o':1 if p.get('oneway')=='yes' else 0,'n':p.get('name',''),'b':1 if p.get('bridge') else 0,'c':1 if (p.get('footway')=='crossing' or p.get('cycleway')=='crossing' or p.get('path')=='crossing') else 0,'lv':int(num(p.get('layer')) or 0),'p':[P(c) for c in cs]})
    elif p.get('waterway'): pass
    continue
  if not polys: continue
  outer=polys[0][0]
  if not any(inb(c) for c in outer): continue
  if p.get('amenity') in('school','kindergarten') or p.get('building')=='school':
    SCH.append(P([sum(c[0] for c in outer)/len(outer),sum(c[1] for c in outer)/len(outer)]))
  if 'building' in p or 'building:part' in p:
    h=num(p.get('height')); lv=num(p.get('building:levels')); mh=num(p.get('min_height')) or 0
    src='osm'
    o=OV.get(p.get('name','')) or OV.get('@'+p.get('addr:street','')+' '+p.get('addr:housenumber',''))
    if o and h is None and lv is None:
      lv=o['levels']; h=o.get('height'); src=o['src']
    typ=p.get('building') or p.get('building:part')
    if h is None and lv is not None: h=lv*FH.get(typ,3.5); 
    ver=1
    if h is None: h=3.5; ver=0; unver+=1
    for poly in polys:
      B.append({'h':round(h,1),'m':mh,'t':typ,'n':p.get('name',''),'v':ver,'s':src if src!='osm' else '','r':[P(c) for c in poly[0][:-1]],'hl':[[P(c) for c in hole[:-1]] for hole in poly[1:]]})
  elif p.get('natural')=='water' or p.get('water') or p.get('landuse')=='reservoir':
    for poly in polys: WAT.append([P(c) for c in poly[0][:-1]])
  else:
    cls=None
    lu=p.get('landuse');le=p.get('leisure');na=p.get('natural');am=p.get('amenity')
    if le=='golf_course': cls='golf'
    elif na in('wood','scrub','heath') or lu=='forest': cls='wood'
    elif le in('park','garden','recreation_ground') or lu in('grass','greenfield','meadow','recreation_ground','village_green') or na=='grassland': cls='grass'
    elif le in('pitch','track','stadium','pitch_area'): cls='pitch'
    elif lu in('construction','brownfield'): cls='soil'
    elif na=='wetland': cls='wet'
    elif am=='parking': cls='park_lot'
    elif lu=='residential': cls='resi'
    elif lu in('commercial','retail','industrial','education','railway') or am in('school','university','kindergarten'): cls='paved'
    elif na=='bare_rock': cls='rock'
    if cls:
      for poly in polys:
        r=[P(c) for c in poly[0][:-1]]
        a=abs(sum(r[i][0]*r[(i+1)%len(r)][1]-r[(i+1)%len(r)][0]*r[i][1] for i in range(len(r))))/2
        LU.append({'c':cls,'a':round(a),'r':r})
import os
LAND=[]
if os.path.exists('/home/claude/songdo-map/data/land.geojson'):
  for f in json.load(open('/home/claude/songdo-map/data/land.geojson'))['features']:
    g=f['geometry'];ps=[g['coordinates']] if g['type']=='Polygon' else g['coordinates']
    for poly in ps: LAND.append([P(c) for c in poly[0][:-1]])
LU.sort(key=lambda o:-o['a'])
out={'origin':[LON0,LAT0],'land':LAND,'LU':LU,'B':B,'R':R,'W':WAT,'K':PARK,'pts':PTS,'sch':SCH}
json.dump(out,open('build/songdo_core.json','w'),separators=(',',':'),ensure_ascii=False)
import os
print('land',len(LAND),'landuse',len(LU),'buildings',len(B),'unverified',unver,'roads',len(R),'water',len(WAT),'parks',len(PARK),{k:len(v) for k,v in PTS.items()},'schools',len(SCH),os.path.getsize('build/songdo_core.json')//1024,'KB')
