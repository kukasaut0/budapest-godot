"""The station houses of the map (building=train_station) but the three great termini of stations.py, each on its own outline,
built like the old pavilions of hospitals.py in the railway's yellow with a red tiled roof. No signs.
blender -b --factory-startup -P tools/blender/stationhouses.py [-- preview_folder]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import hospitals as H
from hospitals import *

HAND = {9906133, 24000268, 706621044, 187871845, 187871847, 224660467, 252576997, 96821985, 317775614}      # hand-made, inside Nyugati, or a cabin


def outline(e):
    g = e.get('geometry') or max((m['geometry'] for m in e.get('members', []) if m['role'] == 'outer' and 'geometry' in m), key=len)
    return [((q['lon']-19.055)*75206, (47.4975-q['lat'])*111320) for q in g]


def area(r): return abs(sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(r, r[1:]+r[:1])))/2


if __name__ == '__main__':
    E = [e for e in json.load(open(H.MAP))['elements'] if e.get('tags', {}).get('building') == 'train_station' and e['id'] not in HAND]
    info = H.facts()
    for el in sorted(E, key=lambda e: e['id']):
        ident = el['id']; t = info.setdefault(ident, {})
        if not 25 < area(outline(el)) < 6000: print('SKIP', ident, round(area(outline(el)))); continue
        levels = int(float(el['tags'].get('building:levels', 1) or 1))
        t.setdefault('building:levels', levels); t.setdefault('roof:height', 2.6)
        t.setdefault('height', levels*4.2+.8+float(t['roof:height']))
        t.setdefault('building:colour', '#cfaa62'); t.setdefault('roof:colour', '#94482f')
        stone.V.clear(); stone.C.clear()
        ring = H.build(el, info)
        cx, cz = (float(c) for c in np.mean(ring, axis=0))
        r = max(math.dist(p, (cx, cz)) for p in ring)
        views = [((cx+r*1.6, cz+r*1.6, r*.9+8), (cx, cz, 4))]
        print('AT', ident, round(cx), round(cz))
        save(f'stn_{ident}', views, (cx, cz))
