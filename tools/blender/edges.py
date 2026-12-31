import json, sys, numpy as np
from shapely.geometry import Polygon, Point
bs=json.load(open('data/buildings.json'))
from shapely.geometry import LineString
WAYS=[(e['tags']['name'],LineString([((p['lon']-19.055)*75206,(47.4975-p['lat'])*111320) for p in e['geometry'] if p])) for e in json.load(open('../budapest_source/city/osm/r.json'))['elements'] if e.get('tags',{}).get('name') and len([p for p in e.get('geometry') or [] if p])>1]
def street(m,n):
    r=[(w.distance(Point(*m)),k) for k,w in WAYS if w.distance(Point(*m))<32 and w.intersects(LineString([m,m+n*32]))]
    return min(r)[1] if r else ''
def ends(P,k,n,code):
    # what is at the left and right end as seen from the street: helps to tell which wall a photograph shows
    N=len(P); a,d=P[k],P[(k+1)%N]; left=(d-a)@np.array((n[1],-n[0]))>0; r=[]
    for j,step in ((k-1,-1),(k+1,1)):
        j%=N; q,w=P[j],P[(j+1)%N]; far=(q if step<0 else w)-(a if step<0 else d); L=np.hypot(*(w-q)); r.append(f"edge {j} ({L:.1f} m, {'turns back: corner' if far@n<-.2*L else 'comes forward' if far@n>.2*L else 'goes on nearly straight'}, code {code[j]})")
    if not left: r.reverse()
    return f" | seen from the street: left end {r[0]}, right end {r[1]}"
for i in map(int, sys.argv[1:]):
    R=[b for b in bs if b['id']==i]
    if not R: print('\nid',i,'NOT IN CORE')
    for b in R:
        P=np.array(b['r'][0]).reshape(-1,2); c=P.mean(0); print(f"\nid {i} {b['n']} type {b['t']} wall height {b['h']} roof {b['rh']} shape {b['shape']} area {b['a']:.0f} lat/lon {47.4975-c[1]/111320:.5f},{19.055+c[0]/75206:.5f}")
        pg=Polygon(P).buffer(0); near=[(q['id'],q['n'],Polygon(np.array(q['r'][0]).reshape(-1,2)).buffer(0)) for q in bs if q is not b and np.hypot(*(np.array(q['r'][0][:2])-c))<200]
        for k in range(len(P)):
            a,d=P[k],P[(k+1)%len(P)]; L=np.hypot(*(d-a))
            if L<6: continue
            n=np.array((d-a)[::-1])*(1,-1)/L
            if pg.contains(Point(*((a+d)/2+n*.3))): n=-n
            t,q=next(((t,q) for t in range(1,40) for q in near if q[2].contains(Point(*((a+d)/2+n*t)))),(40,('','')))
            print(f"  edge {k}: {a.round(1).tolist()} -> {d.round(1).tolist()} length {L:.1f} outward {n.round(3).tolist()} code {b['e'][0][k]} next house after {t} m {q[0]} {q[1]} street: {street((a+d)/2,n)}"+ends(P,k,n,b['e'][0]))
