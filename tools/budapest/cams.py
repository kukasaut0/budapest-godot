"""Camera places that see a wall freely, for check pictures of new fronts. Run from the project folder:
  python tools/budapest/cams.py name:id:edge:hour ...        writes data/next_views.json
then  Godot --path . -s scripts/budapest/shots.gd -- <label> views=data/next_views.json quick  ->  shots/<label>/tmp_<name>.jpg
It keeps clear of other houses; trees only lower the score, so look at the picture."""
import json, sys, numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely import STRtree
bs=json.load(open('data/buildings.json')); G=[Polygon(np.array(b['r'][0]).reshape(-1,2)).buffer(0) for b in bs]; T=STRtree(G); g=lambda p:[round(47.4975-p[1]/111320,6), round(19.055+p[0]/75206,6)]
tr=np.fromfile('data/trees.bin',np.float32).reshape(-1,4)[:,[0,2]] ; V=[]
for a in sys.argv[1:]:
    name,i,k,hour=a.split(':'); i=int(i); k=int(k); b=max((b for b in bs if b['id']==i),key=lambda b:b['a']); P=np.array(b['r'][0]).reshape(-1,2); A,B=P[k],P[(k+1)%len(P)]; L=np.hypot(*(B-A)); d=(B-A)/L; n=np.array((d[1],-d[0])); n=-n if Polygon(P).contains(Point(*((A+B)/2+n*.5))) else n; best=[]
    near=tr[np.hypot(*(tr-(A+B)/2).T)<90]
    for u in np.linspace(-.1,1.1,13):
        for e in range(8,34,2):
            q=A+d*u*L+n*e; m=(A+B)/2+n*.6
            if len(T.query(Point(*q).buffer(1.5),predicate='intersects')) or len(T.query(LineString([q,m]),predicate='intersects')): continue
            t=sum(1 for s in np.linspace(.05,.95,10) if (lambda l:any(abs((l[1]-l[0])[0]*(w-l[0])[1]-(l[1]-l[0])[1]*(w-l[0])[0])/np.linalg.norm(l[1]-l[0])<2.5 and 0<(w-l[0])@(l[1]-l[0])<(l[1]-l[0])@(l[1]-l[0]) for w in near))((q,A+d*s*L+n*.6))) if len(near) else 0
            best.append((t*3-min(e,L*.6)+abs(u-.5)*2,q,m))
    if not best: print(name,'no free place'); continue
    s,q,m=min(best,key=lambda r:r[0]); print(name,q.round(1),'score',round(s,1)); V.append(dict(name='tmp_'+name,hour=float(hour),**{'from':g(q)+[4],'to':g(m)+[b['h']*.48]}))
json.dump(V,open('data/next_views.json','w'))
