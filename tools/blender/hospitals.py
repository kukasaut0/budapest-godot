"""The hospitals and university clinics, each on its own outline from the map with what facts.py knows of its
height and colours: the old pavilions with their rows of hooded windows, cornices, middle gable, door and sloped roof,
the newer ones with flat roofs and bands. No signs.
blender -b --factory-startup -P tools/blender/hospitals.py [-- preview_folder]"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *
from museum import inside, window
import stone

MAP = Path(__file__).resolve().parents[3]/'budapest_source/city/osm/b.json'
FACTS = Path(__file__).parents[1]/'budapest'/'facts.py'
IDS = [81244494, 261352617, 249386092, 249341399, 201175241, 241560643, 1550304128, 201173099, 249443568, 37126197, 312374460,
       741740066, 250845471, 42825349, 126100930, 1463533034, 183619166, 198780352, 201173105, 201175242, 201173098, 279369633,
       310166322, 249341402]
MODERN = {1550304128: 10, 249443568: 10, 312374460: 3, 42825349: 3, 1463533034: 2, 310166322: 3, 126100930: 2}
# wall, trim, roof for the old ones the facts say nothing of
OLD = [((.78, .66, .44), (.88, .84, .74), (.60, .30, .20)), ((.66, .40, .29), (.82, .77, .66), (.45, .47, .50)),
       ((.82, .76, .62), (.90, .87, .79), (.58, .28, .19)), ((.72, .60, .46), (.86, .82, .72), (.42, .40, .38))]
DARK, DOOR, FLAT, STEEL = (.16, .17, .18), (.22, .14, .09), (.46, .45, .43), (.60, .62, .64)


def facts():
    src = FACTS.read_text(); ns = {}
    exec(src[src.index('GLASSY ='):src.index('UJLIPOT =')], ns)     # our own tables, without the imports
    return ns['F']


def colour(s, other):
    return tuple(int(s[i:i+2], 16)/255 for i in (1, 3, 5)) if s and s.startswith('#') and len(s) == 7 else other


def simplify(p, tol):
    if len(p) < 3: return p
    a, b = np.array(p[0]), np.array(p[-1]); d = b-a; L = np.linalg.norm(d)
    far = [np.linalg.norm(np.array(q)-a) if L < 1e-6 else abs(d[0]*(q[1]-a[1])-d[1]*(q[0]-a[0]))/L for q in p[1:-1]]
    i = int(np.argmax(far))+1
    if far[i-1] <= tol: return [p[0], p[-1]]
    return simplify(p[:i+1], tol)[:-1]+simplify(p[i:], tol)


def bays(L, w):
    n = max(int(round(L/w)), 1); return [(L*i/n, L*(i+1)/n) for i in range(n)]


def crosses(r):
    def side(a, b, c): return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    n = len(r)
    for i in range(n):
        for j in range(i+2, n):
            if i == 0 and j == n-1: continue
            a, b, c, d = r[i], r[(i+1) % n], r[j], r[(j+1) % n]
            if side(a, b, c)*side(a, b, d) < 0 and side(c, d, a)*side(c, d, b) < 0: return True
    return False


def inset(ring, d):
    """the ring moved inward by d with mitred corners, or None if it folds over itself"""
    n = len(ring); out = []
    for i in range(n):
        p, q, s = ring[i-1], ring[i], ring[(i+1) % n]
        f, g = F(p, q, ring), F(q, s, ring)
        m = np.array((-f.o[0]-g.o[0], -f.o[1]-g.o[1])); k = 1+f.o[0]*g.o[0]+f.o[1]*g.o[1]
        v = np.array(q)+m*d/max(k, .35)
        if not inside(ring, tuple(v)): return None
        out.append((float(v[0]), float(v[1])))
    if crosses(out): return None
    for i in range(n):      # no edge may turn round
        a, b, c, e = ring[i], ring[(i+1) % n], out[i], out[(i+1) % n]
        if (b[0]-a[0])*(e[0]-c[0])+(b[1]-a[1])*(e[1]-c[1]) <= 0: return None
    return out


def sloped(ring, y, rise, col):
    for d in (4.0, 3.0, 2.0, 1.2):
        top = inset(ring, d)
        if top: break
    if not top: roof([ring], y+.3, FLAT); return
    h = y+rise*d/4.0
    for i in range(len(ring)):
        j = (i+1) % len(ring); o = F(ring[i], ring[j], ring).o
        a, b, c, e = ring[i], ring[j], top[j], top[i]
        quad(P(a[0], y, a[1]), P(b[0], y, b[1]), P(c[0], h, c[1]), P(e[0], h, e[1]), jit(col, .03), (o[0], 1, o[1]))
    roof([top], h, tuple(c*.9 for c in col))


def build(el, info):
    g = el.get('geometry') or max((m['geometry'] for m in el['members'] if m['role'] == 'outer' and 'geometry' in m), key=len)
    ring = [((q['lon']-19.055)*75206, (47.4975-q['lat'])*111320) for q in g]
    if ring[0] == ring[-1]: ring = ring[:-1]
    k = max(range(len(ring)), key=lambda i: math.dist(ring[i], ring[0]))
    ring = simplify(ring[:k+1], .8)[:-1]+simplify(ring[k:]+ring[:1], .8)[:-1]
    ident = el['id']; t = dict(el.get('tags', {})); t.update(info.get(ident, {}))
    modern = ident in MODERN
    wall, trim, rc = OLD[ident % len(OLD)]
    if modern: wall, trim, rc = (.80, .78, .72), (.66, .66, .64), FLAT
    wall = colour(t.get('building:colour'), wall); rc = colour(t.get('roof:colour'), rc)
    levels = int(float(t.get('building:levels', 0) or 0)) or MODERN.get(ident, 3)
    rise = 0 if modern or t.get('roof:shape') == 'flat' else float(t.get('roof:height', 3.5))
    H = float(t['height'])-rise if 'height' in t else levels*(3.4 if modern else 4.5)+1.0
    floor = (H-1.0)/levels
    brick = t.get('building:material') == 'brick'
    edges = [F(ring[i], ring[(i+1) % len(ring)], ring) for i in range(len(ring))]
    main = max(range(len(edges)), key=lambda i: edges[i].L)
    low = tuple(c*.82 for c in wall)
    for n, f in enumerate(edges):
        L = f.L
        if L < .3: continue
        rect(f, 0, L, 0, H, wall)
        slab(f, 0, L, 0, .7, 0, .12, DARK if modern else (.55, .52, .47))
        if modern:
            slab(f, 0, L, H-.1, H+.7, -.3, .15, trim)
            if L < 3: continue
            for k in range(levels):
                y = .9+k*floor
                rect(f, .5, L-.5, y+.5, y+floor*.72, GLASS, .05)
                slab(f, .4, L-.4, y+.35, y+.5, 0, .22, trim)
                for u, _ in bays(L-1, 1.6): slab(f, .5+u, .58+u, y+.5, y+floor*.72, .05, .12, trim)
        else:
            y1 = .7+floor
            slab(f, 0, L, .7, y1, 0, .05, low)      # the lower floor, darker and grooved
            for j in range(1, int(floor/.55)): slab(f, 0, L, .7+j*.55, .76+j*.55, .05, .09, tuple(c*.8 for c in low))
            slab(f, 0, L, y1, y1+.3, 0, .3, trim)
            if levels > 3: slab(f, 0, L, .7+(levels-1)*floor, .9+(levels-1)*floor, 0, .2, trim)
            cornice(f, 0, L, H-.1, .5, L > 8)
        if L < 2.6: continue
        cells = bays(L, 3.2 if modern else 3.3)
        if not modern:
            for k in range(levels):
                y = .7+k*floor; h = floor*(.58 if k else .52)
                for u0, u1 in cells:
                    m = (u0+u1)/2; w = min(1.35, (u1-u0)*.6)
                    if n == main and k == 0 and abs(m-L/2) < 2.4: continue
                    window(f, m, y+floor*.22, w, h, (2 if k == 1 else 1) if k and k < levels-1 else 0, .02)
                    if brick and k: slab(f, m-w/2-.3, m+w/2+.3, y+floor*.22+h+.2, y+floor*.22+h+.5, 0, .1, trim)
            for u in (0, L-.7):     # quoins at the corners
                if L > 7:
                    for j in range(int((H-.7)/.9)): slab(f, u, u+.7, .7+j*.9, 1.3+j*.9, 0, .16, trim)
        if n == main and L > 7:
            c = L/2
            rect(f, c-1.2, c+1.2, 0, 3.0, DOOR, .12 if not modern else .08)
            slab(f, c-.04, c+.04, 0, 3.0, .12, .18, DARK)
            if modern:
                rect(f, c-2.6, c+2.6, 0, 3.0, GLASS, .1)
                slab(f, c-3.4, c+3.4, 3.3, 3.65, 0, 2.6, trim)
                for s in (-3.1, 3.1): slab(f, c+s-.1, c+s+.1, 0, 3.3, 2.2, 2.4, STEEL)
            else:
                for s in (-1.75, 1.4): slab(f, c+s, c+s+.35, 0, 3.4, 0, .45, trim)
                slab(f, c-2.1, c+2.1, 3.4, 3.8, 0, .7, trim)
                for j in range(3): slab(f, c-2.4+j*.2, c+2.4-j*.2, j*.14, (j+1)*.14, 0, 1.4-j*.3, (.6, .58, .54))
                if L > 20 and rise:
                    w = min(6.0, L*.14)
                    for s in (-w, w-.55): slab(f, c+s, c+s+.55, .7+floor+.3, H-.3, 0, .35, trim)
                    pediment(f, c-w-.3, c+w+.3, H+.35, H+2.6, .4, -.4, wall, trim, rc)
    if modern or not rise:
        roof([ring], H+.05, FLAT)
        cx, cz = np.mean(ring, axis=0)
        for dx, dz in ((-5, 0), (4, 3)):
            if inside(ring, (cx+dx, cz+dz)): box((cx+dx, cz+dz), (1, 0), H+.05, H+1.7, 3.2, 2.4, STEEL, STEEL)
    else:
        sloped(ring, H+.4, rise, rc)
        for i, f in enumerate(edges):
            if f.L > 9:
                for u0, u1 in bays(f.L, 7.0): box(f.p((u0+u1)/2, -2.6), (f.a[0]*0+1, 0), H+.6, H+rise+1.1, .8, .6, (.55, .28, .2), DARK)
    return ring


if __name__ == '__main__':
    pass
    E = {e['id']: e for e in json.load(open(MAP))['elements'] if e['id'] in IDS}
    info = facts()
    for ident in IDS:
        stone.V.clear(); stone.C.clear()
        ring = build(E[ident], info)
        cx, cz = np.mean(ring, axis=0); cx, cz = float(cx), float(cz)
        r = max(math.dist(p, (cx, cz)) for p in ring)
        views = [((cx+r*1.6, cz+r*1.6), (cx, cz, 6)), ((cx-r*1.7, cz-r*.9), (cx, cz, 6))]
        views = [((e[0], e[1], r*.9+8), t) for e, t in views]
        print('AT', ident, round(cx), round(cz))
        save(f'hosp_{ident}', views, (cx, cz))
