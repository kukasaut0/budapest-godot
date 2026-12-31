"""Summits on the map that the surface model shows too low: satellite radar blunts sharp hilltops. Used by cityground.py; run alone it proposes points for altitude.json (core).
Each lift goes to the model's own top within 75 m of the mapped summit, so that a summit mapped a little off does not make a second top."""
import json
import numpy as np
import blocks
NEAR, LOW = 6, 4.      # cells searched for the top; lifts under 4 m are left alone


def mapped():
    seen = {}
    for e in json.loads((blocks.MAP/'p.json').read_text())['elements']:
        t = e.get('tags') or {}
        try: v = float(str(t.get('ele')).split()[0].replace(',', '.'))
        except ValueError: continue
        if t.get('natural') in ('peak', 'hill') and 'lat' in e: seen[e['id']] = (*blocks.proj(e['lat'], e['lon']), v, t.get('name') or 'summit')
    return list(seen.values())
def lifts(h, x0, z0, C, water=97.):
    """[(x, z, metres to add at the top, radius, name, metres above the sea)], highest lift first"""
    out = []
    for x, z, v, name in mapped():
        i, j = round((x-x0)/C), round((z-z0)/C)
        if not (NEAR < i < h.shape[1]-NEAR-1 and NEAR < j < h.shape[0]-NEAR-1): continue
        w = h[j-NEAR:j+NEAR+1, i-NEAR:i+NEAR+1]; q, p = np.unravel_index(int(np.argmax(w)), w.shape); a = v-water-float(w[q, p])
        if a >= LOW: out.append((x0+(i+p-NEAR)*C, z0+(j+q-NEAR)*C, a, float(np.clip(6*a, 120, 240)), name, v))
    out.sort(key=lambda q: -q[2]); keep = []
    for q in out:
        if all(np.hypot(q[0]-k[0], q[1]-k[1]) > 150 for k in keep): keep.append(q)
    return keep
def bump(q): q = np.minimum(q, 1); return (1-q)**4*(4*q+1)


if __name__ == '__main__':
    import smallways, castle
    m = json.loads((blocks.DATA/'meta.json').read_text()); h = np.fromfile(blocks.DATA/'height.bin', np.float32).reshape(m['nz'], m['nx'])
    for x, z, a, r, name, v in lifts(h, m['x0'], m['z0'], blocks.CELL):
        near = min(max(b[0]-x, x-b[2], b[1]-z, z-b[3], 0) if b[0] <= x <= b[2] or b[1] <= z <= b[3] else np.hypot(max(b[0]-x, x-b[2], 0), max(b[1]-z, z-b[3], 0)) for b in smallways.HAND)
        print(json.dumps(dict(name=name, lat=round(blocks.LAT0-z/blocks.KZ, 6), lon=round(blocks.LON0+x/blocks.KX, 6), asl=v, radius=round(r), source='OpenStreetMap peak, ele'), ensure_ascii=False), f'lift {a:.0f} m, {near:.0f} m from the nearest place made by hand')
