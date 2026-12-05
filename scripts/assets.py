# CC0 assets: Poly Haven (polyhaven.com, CC0) + ambientCG (ambientcg.com, CC0)
import json, urllib.request, os, zipfile, io, re
UA={'User-Agent':'songdo-map (github ArronKang/songdo-map)'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120).read()
os.makedirs('assets/tex',exist_ok=True); os.makedirs('assets/hdri',exist_ok=True)
log=[]
# --- Poly Haven HDRI: overcast skies
hd=json.loads(get('https://api.polyhaven.com/assets?t=hdris&c=skies'))
over=[k for k,v in hd.items() if 'overcast' in (v.get('name','')+' '.join(v.get('tags',[]))+k).lower()]
log.append('overcast hdris: '+', '.join(sorted(over)[:40]))
for slug in sorted(over, key=lambda k:-hd[k].get('download_count',0))[:2]:
  f=json.loads(get(f'https://api.polyhaven.com/files/{slug}'))
  u=f['hdri']['2k']['hdr']['url']; open(f'assets/hdri/{slug}_2k.hdr','wb').write(get(u)); log.append('HDRI '+slug)
# --- Poly Haven textures
tx=json.loads(get('https://api.polyhaven.com/assets?t=textures'))
want={'asphalt':['asphalt'],'paving':['paving','pavement','sidewalk','brick_floor'],'concrete':['concrete'],'grass':['grass'],'curb':['concrete_wall','concrete_tiles'],'bark':['bark']}
for key,pats in want.items():
  cands=[k for k in tx if any(p in k for p in pats)]
  cands.sort(key=lambda k:-tx[k].get('download_count',0))
  log.append(f'{key}: '+', '.join(cands[:12]))
  for slug in cands[:2]:
    f=json.loads(get(f'https://api.polyhaven.com/files/{slug}'))
    for m,names in (('Diffuse',['Diffuse','diff']),('nor_gl',['nor_gl']),('Rough',['Rough','rough'])):
      for n in names:
        if n in f and '1k' in f[n] and 'jpg' in f[n]['1k']:
          open(f'assets/tex/{slug}_{m.lower()}_1k.jpg','wb').write(get(f[n]['1k']['jpg']['url'])); break
# --- ambientCG facades & paving
for q in ['Facade','PavingStones','Asphalt','Tiles']:
  try:
    j=json.loads(get(f'https://ambientcg.com/api/v2/full_json?type=Material&q={q}&limit=40&include=downloadData&sort=Popular'))
    ids=[a['assetId'] for a in j.get('foundAssets',[])]
    log.append(f'acg {q}: '+', '.join(ids[:40]))
    pick = ids[:8] if q=='Facade' else ids[:2]
    for a in j['foundAssets']:
      if a['assetId'] not in pick: continue
      dl=[d for c in a['downloadFolders']['default']['downloadFiletypeCategories']['zip']['downloads'] for d in [c] if d['attribute']=='1K-JPG']
      if not dl: continue
      z=zipfile.ZipFile(io.BytesIO(get(dl[0]['fullDownloadPath'])))
      for n in z.namelist():
        if re.search(r'_(Color|NormalGL|Roughness|Metalness|Opacity)\.jpg$',n):
          open('assets/tex/acg_'+os.path.basename(n),'wb').write(z.read(n))
  except Exception as e: log.append(f'acg {q} error {e}')
open('assets/ASSETS.txt','w').write('All assets CC0: Poly Haven (polyhaven.com) and ambientCG (ambientcg.com)\n\n'+'\n'.join(log))
print('\n'.join(log))
