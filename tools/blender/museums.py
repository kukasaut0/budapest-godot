"""The museums that are ordinary houses (palaces, villas, village houses), each on its own outline from the map,
built like the old pavilions of hospitals.py with the floors and colours facts.py knows. No signs.
blender -b --factory-startup -P tools/blender/museums.py [-- preview_folder]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import hospitals as H
from hospitals import *

# id: floors above the ground
IDS = {24322702: 4, 3482601: 4, 250066956: 3, 247913789: 4, 165909: 3, 143209202: 3, 143209199: 3, 257779259: 2, 256796563: 3,
       25228706: 2, 422419398: 2, 251713886: 3, 438902164: 1, 2586811: 2, 589303565: 2, 549794933: 1, 390602940: 2, 312902403: 2,
       387805424: 2, 291675669: 1, 785426409: 1, 331486047: 2, 203150162: 2, 671990591: 1, 292416462: 1, 292417623: 1, 206186169: 1,
       285827269: 1, 285827265: 1, 151750042: 1, 916852717: 1, 481666836: 1, 684490436: 1}

if __name__ == '__main__':
    E = {e['id']: e for e in json.load(open(H.MAP))['elements'] if e['id'] in IDS}
    info = H.facts()
    for ident, levels in IDS.items():
        if ident not in E: print('MISSING', ident); continue
        stone.V.clear(); stone.C.clear()
        t = info.setdefault(ident, {})
        t.setdefault('building:levels', E[ident].get('tags', {}).get('building:levels', levels))
        if levels == 1: t.setdefault('roof:height', 3.0); t.setdefault('height', 4.2+float(t['roof:height']))
        ring = H.build(E[ident], info)
        cx, cz = (float(c) for c in np.mean(ring, axis=0))
        r = max(math.dist(p, (cx, cz)) for p in ring)
        views = [((cx+r*1.6, cz+r*1.6, r*.9+8), (cx, cz, 5)), ((cx-r*1.7, cz-r*.9, r*.9+8), (cx, cz, 5))]
        print('AT', ident, round(cx), round(cz))
        save(f'mus_{ident}', views, (cx, cz))
