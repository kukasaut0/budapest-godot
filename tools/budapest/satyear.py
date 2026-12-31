"""Colours of each kind of surface through the year, as Sentinel-2 measured them on cloudless days: median red, green, blue (shares of light) of the points that lie well inside the mapped areas.
  python satyear.py [new]      reads ../budapest_source/city/sentinel/year/<date>/B02.npz B03.npz B04.npz (20 m); new: draws the areas again. The tables in season.gdshaderinc are the monthly means."""
import json, sys, glob, math; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw; from scipy import ndimage
import satellite as sat
R=str(Path(__file__).resolve().parents[2])+'/'; S=R+'../budapest_source/city/sentinel/'; X0,Y1,W,H=340000,5276000,3600,3200      # 10 m points
def put(m, geo, v):
    d=ImageDraw.Draw(m); d.polygon([((sat.utm(p['lat'],p['lon'])[0]-X0)/10,(Y1-sat.utm(p['lat'],p['lon'])[1])/10) for p in geo],fill=v)
KIND={'wood':lambda t:t.get('natural')=='wood' or t.get('landuse')=='forest','meadow':lambda t:t.get('landuse')=='meadow' or t.get('natural')=='grassland','grass':lambda t:t.get('landuse')=='grass','airfield':lambda t:t.get('aeroway')=='aerodrome','field':lambda t:t.get('landuse')=='farmland','golf':lambda t:t.get('leisure')=='golf_course','pitch':lambda t:t.get('leisure')=='pitch' and t.get('surface')=='grass','railway':lambda t:t.get('landuse')=='railway','allotments':lambda t:t.get('landuse')=='allotments','scrub':lambda t:t.get('natural')=='scrub','cemetery':lambda t:t.get('landuse')=='cemetery','apron':lambda t:t.get('aeroway')=='apron','sand':lambda t:t.get('natural')=='sand'}
import os
if not os.path.exists(S+'masks.npz') or 'new' in sys.argv:
    E=[e for e in json.load(open(R+'../budapest_source/city/osm/u.json'))['elements'] if e['type']=='way' and 'geometry' in e and len(e['geometry'])>3]; M={}
    allm=Image.new('L',(W,H),0)
    for k,f in KIND.items():
        m=Image.new('L',(W,H),0); n=0
        for e in E:
            if f(e['tags']): put(m,e['geometry'],1); n+=1
        M[k]=np.asarray(m)>0; print(k,n,int(M[k].sum()/100),'ha',end='; ')
    print()
    for k in ('meadow','grass','airfield','field','railway'):
        for o in ('wood','scrub'): M[k]=M[k]&~ndimage.binary_dilation(M[o],iterations=2)
    for k in ('meadow','grass'): M[k]=M[k]&~ndimage.binary_dilation(M['airfield'],iterations=2)
    pure={k:ndimage.binary_erosion(m,iterations=3 if k in('wood','meadow','field','airfield') else 2)[::2,::2] for k,m in M.items()}; print({k:int(v.sum()) for k,v in pure.items()})
    np.savez_compressed(S+'masks.npz',**pure)
pure={k:v for k,v in np.load(S+'masks.npz').items()}
n=np.load(S+'2025-06-20/B08.npz')['a'][::2,::2]*1e-4-.1; w=ndimage.binary_opening(n<.075,iterations=3); lab,c=ndimage.label(w); sz=ndimage.sum(w,lab,range(1,c+1)); o=np.argsort(sz)[::-1]; pure['danube']=ndimage.binary_erosion(lab==o[0]+1,iterations=4); print('water bodies',sz[o[:6]])
if len(o)>1: pure['rackeve']=ndimage.binary_erosion(lab==o[1]+1,iterations=2)
rows={}
for d in sorted(glob.glob(S+'year/*/B02.npz')):
    day=Path(d).parent.name
    a=np.clip(np.stack([np.load(Path(d).parent/f'{b}.npz')['a'].astype('f4')*1e-4-.1 for b in ('B04','B03','B02')],-1),0,1.5)@sat.bands().T; rows[day]={k:np.median(a[v],0) for k,v in pure.items() if v.sum()>20}
import datetime
print('day of year, date: red green blue as shares of light'); ks=['wood','meadow','grass','airfield','golf','pitch','allotments','danube','rackeve']
print(' '*15+''.join(f'{k:20s}' for k in ks))
for day in sorted(rows,key=lambda s:s[5:]): print(datetime.date.fromisoformat(day).timetuple().tm_yday,day,''.join(('%.3f %.3f %.3f'%tuple(rows[day][k])).ljust(20) if k in rows[day] else ' '*20 for k in ks))
