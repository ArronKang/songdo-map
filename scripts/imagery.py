# Sentinel-2 cloudless 2023 (EOX, CC BY-NC-SA 4.0) → 송도 범위 정사영상 한 장으로 합치기
import math, io, urllib.request, numpy as np
from PIL import Image
W,E,S,N=126.590,126.700,37.350,37.430
LON0,LAT0=126.6375,37.390
KX=111320*math.cos(math.radians(LAT0)); KY=110574
Z=15; URL='https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2023_3857/default/g/{z}/{y}/{x}.jpg'
def t(lon,lat,z):
  n=2**z; x=(lon+180)/360*n; y=(1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*n; return x,y
x0,y0=t(W,N,Z); x1,y1=t(E,S,Z)
tiles={}
for ty in range(int(y0),int(y1)+1):
  for tx in range(int(x0),int(x1)+1):
    req=urllib.request.Request(URL.format(z=Z,x=tx,y=ty),headers={'User-Agent':'songdo-map research (github ArronKang/songdo-map)'})
    tiles[(tx,ty)]=np.array(Image.open(io.BytesIO(urllib.request.urlopen(req,timeout=60).read())).convert('RGB'))
print('tiles',len(tiles))
# 출력: 로컬 미터 좌표(동=+x, 남=+z) 2m/px
xm0=(W-LON0)*KX; xm1=(E-LON0)*KX; zm0=-(N-LAT0)*KY; zm1=-(S-LAT0)*KY
R=2.0; w=int((xm1-xm0)/R); h=int((zm1-zm0)/R)
out=np.zeros((h,w,3),np.uint8)
xs=xm0+(np.arange(w)+0.5)*R; zs=zm0+(np.arange(h)+0.5)*R
lon=LON0+xs/KX; lat=LAT0-zs/KY
n=2**Z
fx=(lon+180)/360*n
fy=(1-np.log(np.tan(np.radians(lat))+1/np.cos(np.radians(lat)))/math.pi)/2*n
for j in range(h):
  ty=int(fy[j]); py=min(255,int((fy[j]-ty)*256))
  for tx in set(fx.astype(int)):
    m=(fx.astype(int)==tx); px=np.minimum(255,((fx[m]-tx)*256).astype(int))
    out[j,m]=tiles[(tx,ty)][py,px]
img=Image.fromarray(out); print(img.size)
img.save('data/s2_2023_2m.jpg',quality=88)
open('data/s2_2023_2m.json','w').write('{"x0":%f,"z0":%f,"x1":%f,"z1":%f,"src":"Sentinel-2 cloudless 2023 by EOX IT Services GmbH (CC BY-NC-SA 4.0), contains modified Copernicus Sentinel data 2023"}'%(xm0,zm0,xm0+w*R,zm0+h*R))
