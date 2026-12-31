"""Kissvábhegy (Kis-Sváb-hegy, formerly Martinovics-hegy), called by monuments.py. The 12.5 m ground grid is too coarse for quarry
walls and footpaths, so a window of it (RECT) is replaced by a 1.25 m mesh with its own 25 cm ground picture.
Lines and places are from the map (osm/kv.q -> kv.json); wall heights, rock shapes, equipment and flowers are stylised.
Writes data/hill.json, hill_h.bin (heights), hill_rock_*.bin (rock faces), hill.png (ground picture)."""
import json, math
import numpy as np, shapely
from shapely.geometry import Point, LineString, Polygon
from shapely.strtree import STRtree
from PIL import Image, ImageDraw, ImageFilter
SUB, PX = 10, .25                              # mesh points per grid cell, metres per picture pixel
WANT = (-3610., -930., -3115., -430.)          # x0, z0, x1, z1, widened to whole grid cells
# cliffs: way id -> (height of the wall m, raised part of it, reach uphill m, reach downhill m)
CLIFFS = {464994861: (12., 2.5, 20., 46.), 464997508: (8., 2., 16., 34.), 757938324: (4., 1., 12., 18.)}
CONCRETE, WOOD, DARKWOOD, IRON = (.56, .56, .55), (.44, .31, .19), (.30, .21, .13), (.12, .14, .13)
ROCK = np.array([.74, .69, .58])


def smooth(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def noise(x, y, seed=0):
    """value noise, 0..1, features about 1 unit wide"""
    x, y = np.asarray(x, float), np.asarray(y, float); i, j = np.floor(x), np.floor(y); u, v = smooth(x-i), smooth(y-j)
    h = lambda a, b: np.modf(np.abs(np.sin(a*127.1+b*311.7+seed*74.7)*43758.5453))[0]
    return (h(i, j)*(1-u)+h(i+1, j)*u)*(1-v)+(h(i, j+1)*(1-u)+h(i+1, j+1)*u)*v


def build(g):
    SRC, OUT, proj, m, hgt, roads, G = (g[k] for k in ('SRC', 'OUT', 'proj', 'meta', 'hgt', 'roads', 'G'))
    beam, lathe, ball, quad, tri, cross, figure, solid, Wall, FINE = (g[k] for k in ('beam', 'lathe', 'ball', 'quad', 'tri', 'cross', 'figure', 'solid', 'Wall', 'FINE'))
    dice = np.random.default_rng(12); C, NX = m['cell'], int(m['nx'])
    ways, dots = [], []
    for e in json.load(open(SRC/'kv.json'))['elements']:
        t = e.get('tags') or {}
        if e.get('geometry'): ways.append((e['id'], t, np.array([proj(a['lat'], a['lon']) for a in e['geometry'] if a])))
        elif 'lat' in e: dots.append((e['id'], t, np.array(proj(e['lat'], e['lon']))))
    # ------------------------------------------------------------ the fine height field
    i0, j0 = int((WANT[0]-m['x0'])//C), int((WANT[1]-m['z0'])//C); i1, j1 = int((WANT[2]-m['x0'])//C)+1, int((WANT[3]-m['z0'])//C)+1; h_ = np.asarray(hgt, float).reshape(-1, NX)
    X0, Z0, X1, Z1, c = m['x0']+i0*C, m['z0']+j0*C, m['x0']+i1*C, m['z0']+j1*C, C/SUB; nx, nz = (i1-i0)*SUB+1, (j1-j0)*SUB+1; gx, gz = np.meshgrid(X0+np.arange(nx)*c, Z0+np.arange(nz)*c)
    def lookup(H, ox, oz, cell, x, z):
        u = np.clip((np.asarray(x, float)-ox)/cell, 0, H.shape[1]-1.001); v = np.clip((np.asarray(z, float)-oz)/cell, 0, H.shape[0]-1.001); i, j = u.astype(int), v.astype(int); u, v = u-i, v-j
        a, b, p, q = H[j, i], H[j, i+1], H[j+1, i], H[j+1, i+1]; return np.where(u+v <= 1, a+(b-a)*u+(p-a)*v, q+(p-q)*(1-u)+(b-q)*(1-v))
    base = lambda x, z: lookup(h_, m['x0'], m['z0'], C, x, z)
    window = shapely.box(X0, Z0, X1, Z1); P = shapely.points(gx, gz)
    hard = [G[i] for i in g['build_t'].query(window) if i < len(G)]+[LineString(np.reshape(r['p'], (-1, 2))).buffer(r['w']/2+1) for r in roads if r['k'] != 'tram' and LineString(np.reshape(r['p'], (-1, 2))).intersects(window)]
    hard = shapely.union_all(hard); shapely.prepare(hard); rim = np.minimum.reduce([gx-X0, X1-gx, gz-Z0, Z1-gz])
    loose = smooth((shapely.distance(hard, P)-2.5)/9)*smooth(rim/14)      # 0 at houses, streets and the edge of the window: there the ground stays as it is
    paths = []; PAVED = ('asphalt', 'paving_stones', 'concrete')
    for i, t, q in ways:
        if t.get('highway') in ('path', 'footway') and t.get('footway') not in ('sidewalk', 'crossing') and len(q) > 1 and LineString(q).intersects(window): paths.append((LineString(q), float(t.get('width', 0)) or {'gravel': 1.8, 'fine_gravel': 2.0, 'compacted': 1.7, 'asphalt': 2.4, 'paving_stones': 2.2}.get(t.get('surface'), 1.15), t.get('surface', 'ground'), t))
    D = np.zeros_like(gx); faces = []
    for i, t, q in ways:
        if i not in CLIFFS: continue
        H, up, ru, rd = CLIFFS[i]; l = LineString(q); L = l.length; s = np.arange(0, L, 1.); p = np.array([l.interpolate(a).coords[0] for a in s])
        for _ in range(3): p[1:-1] = (p[:-2]+2*p[1:-1]+p[2:])/4
        n = np.gradient(p, axis=0); n = np.column_stack([-n[:, 1], n[:, 0]]); n /= np.maximum(np.hypot(*n.T), 1e-6)[:, None]      # OSM draws cliffs with the low side on the right
        p = p+n*((noise(s*.16, s*0+i % 7)-.5)*2.2)[:, None]; tall = H*smooth(np.minimum(s, L-s)/22+.12)*(.80+.35*noise(s*.05, s*0, 3))
        close = shapely.dwithin(LineString(p), P, max(ru, rd)); jj, ii = np.nonzero(close); k = STRtree(shapely.points(p)).query_nearest(P[close], all_matches=False)[1]
        d = ((np.column_stack([gx[jj, ii], gz[jj, ii]])-p[k])*n[k]).sum(1); away = np.hypot(gx[jj, ii]-p[k, 0], gz[jj, ii]-p[k, 1]); high = d < -3      # the step itself lies 3 m inside, behind the rock face
        D[jj, ii] += np.where(high, up/H*tall[k]*smooth(1-(away-3)/ru), -(1-up/H)*tall[k]*smooth(1-away/rd)); faces.append((i, s, p, n, tall))
    way = shapely.union_all([l.buffer(w/2+.5) for l, w, _, _ in paths]); off = smooth(shapely.distance(way, P)/1.5)
    D += off*((noise(gx/5.5, gz/5.5)-.5)*.55+(noise(gx/1.9, gz/1.9, 5)-.5)*.20)-.08*(1-off); F = base(gx, gz)+D*loose; D = F-base(gx, gz)
    for i, t, q in dots:      # level places under tables, fires, shelters and bunkers
        if (t.get('leisure') in ('firepit', 'picnic_table') or t.get('amenity') == 'shelter' or t.get('building') == 'bunker' or t.get('playground')) and window.buffer(-12).contains(Point(q)):
            r = np.hypot(gx-q[0], gz-q[1]); r0 = 3.2 if t.get('building') or t.get('amenity') else 2.2; k = smooth(1-(r-r0)/3)*np.minimum(loose*3, 1); F += k*(float(lookup(F, X0, Z0, c, *q))-F)
    D = F-base(gx, gz)
    fine = lambda x, z: lookup(F, X0, Z0, c, x, z); inside = lambda x, z: (np.asarray(x) > X0+.1) & (np.asarray(x) < X1-.1) & (np.asarray(z) > Z0+.1) & (np.asarray(z) < Z1-.1)
    level = lambda x, z: float(fine(x, z)) if inside(x, z) else g['level'](x, z)
    F.astype(np.float32).tofile(OUT/'hill_h.bin'); (OUT/'hill.json').write_text(json.dumps(dict(x0=X0, z0=Z0, x1=X1, z1=Z1, nx=nx, nz=nz, cell=c)))
    # ------------------------------------------------------------ rock faces with ledges, cracks and the three caves
    RV, RC = [], []; caves = {7078449859: (3.4, 3.3, 2.1, 2), 7078449869: (2.6, 3.8, 2.4, 1), 13799544306: (2.2, 2.0, 2.4, 1)}      # width, height, depth, openings
    holes = [(q, *caves[i]) for i, t, q in dots if i in caves]; found = 0; edge = []
    for i, s, p, n, tall in faces:
        s2 = np.arange(0, s[-1], .55); q = np.column_stack([np.interp(s2, s, p[:, k]) for k in (0, 1)]); o = np.column_stack([np.interp(s2, s, n[:, k]) for k in (0, 1)]); o /= np.hypot(*o.T)[:, None]
        top = fine(*(q-o*5.2).T); foot = np.minimum(fine(*(q+o*1.6).T), fine(*(q+o*3.2).T)); hh = top-foot; nv = 22; rows = []; edge.append(LineString(p))
        cav = [(s2[int(np.argmin(np.hypot(*(q-a).T)))], w, h, dp, k) for a, w, h, dp, k in holes if np.hypot(*(q-a).T).min() < 9]; found += len(cav)
        for v in range(nv+1):
            f = v/nv; y = foot-.5+(hh+.5)*f; seam = np.floor(y/.95+noise(s2*.08, s2*0, 8)*1.6)
            out = .7+1.3*(1-f)**1.6+(noise(s2/3.1, y/2.2, i % 11)-.5)*1.5+(noise(s2/.9, y/.7, 4)-.5)*.5+(noise(s2/6, seam*3.7, 6)-.5)*.9; dark = .82+.34*noise(s2/2.5, seam*2.3, 9)-.16*(noise(s2/.8, y/5, 2) > .78)
            for a, w, h, dp, k in cav:
                for b in ((a,) if k == 1 else (a-w*.62, a+w*.62)):
                    r = ((s2-b)/(w/2 if k == 1 else w*.42))**2+((y-foot-.1)/h)**2; deep = smooth((1.12-r)/.35); out = out*(1-deep)+(1.0-dp)*deep; dark = dark*(1-.72*deep)
            fade = smooth((hh-.6)/1.6); out = out*fade-1.0*(1-fade); xz = q+o*out[:, None]; rows.append((xz, np.where(hh > .6, y, fine(*xz.T)-.4), dark))
        for k, (back, dy) in enumerate(((1.6, .05), (4.4, .04), (5.6, -.12))): xz = q-o*back; rows.append((xz, np.where(hh > .6, np.maximum(top, fine(*xz.T))+dy, fine(*xz.T)-.4), np.full(len(q), .95)))
        for r, (a, b) in enumerate(zip(rows, rows[1:])):
            for k in range(len(q)-1):
                if max(hh[k], hh[k+1]) < .7: continue
                A, B, Cc, Dd = ((w[0][e][0], w[1][e], w[0][e][1]) for w, e in ((a, k), (a, k+1), (b, k+1), (b, k))); sh = (a[2][k]+b[2][k+1])/2; cap = r >= nv+1
                for T3 in ((A, B, Cc), (A, Cc, Dd)): RV.extend(T3); RC.extend([(*(ROCK*sh), 0. if cap else 1.)]*3)
        for _ in range(int(s[-1]/2.6)):      # fallen blocks at the foot, a few on the rim
            k = dice.integers(len(q)); far = dice.exponential(3.2)+2.4; b = q[k]+o[k]*far+dice.normal(0, 1, 2); r = dice.uniform(.18, .95)*(1 if far < 7 else .6)
            if hh[k] > 2 and hard.distance(Point(b)) > 2 and way.distance(Point(b)) > r: boulder(RV, RC, b, float(fine(*b)), r, dice)
    rock = shapely.union_all([Polygon(q) for _, t, q in ways if t.get('natural') == 'bare_rock' and len(q) > 3 and Polygon(q).buffer(0).intersects(window)]).buffer(0); cliffs = shapely.union_all(edge)
    # ------------------------------------------------------------ the ground picture
    IW, IH = round((X1-X0)/PX), round((Z1-Z0)/PX); im = Image.open(OUT/'ground.png').convert('RGBA'); sx, sz = im.width/(m['x1']-m['x0']), im.height/(m['z1']-m['z0'])
    im = im.transform((IW, IH), Image.AFFINE, (PX*sx, 0, (X0-m['x0'])*sx, 0, PX*sz, (Z0-m['z0'])*sz), Image.BILINEAR)
    px, pz = np.meshgrid(X0+(np.arange(IW)+.5)*PX, Z0+(np.arange(IH)+.5)*PX); n1, n2, n3 = noise(px/7, pz/7, 1), noise(px/1.7, pz/1.7, 2), noise(px/.5, pz/.5, 3); A = np.asarray(im).astype(float).copy()
    def mask(geoms, blur=1.2, rough=0.):
        k = Image.new('L', (IW, IH), 0); d = ImageDraw.Draw(k)
        for q in geoms:
            for r in getattr(q, 'geoms', [q]):
                if r.geom_type == 'Polygon' and not r.is_empty: d.polygon([((x-X0)/PX, (z-Z0)/PX) for x, z in r.exterior.coords], fill=255); [d.polygon([((x-X0)/PX, (z-Z0)/PX) for x, z in h.coords], fill=0) for h in r.interiors]
        k = np.asarray(k.filter(ImageFilter.GaussianBlur(blur/PX))).astype(float)/255; return smooth((k+rough*(.55*n2+.45*n1-.5)-.32)/.36)
    def paint(k, col, alpha=None):
        for q in range(3): A[..., q] = A[..., q]*(1-k)+(col[q] if np.isscalar(col[q]) else col[q])*k
        if alpha is not None: A[..., 3] = A[..., 3]*(1-k)+alpha*k
    pol = lambda key, *v: [Polygon(q).buffer(0) for _, t, q in ways if t.get(key) in v and len(q) > 3 and Polygon(q).intersects(window)]
    meadow = pol('landuse', 'meadow', 'grass')+pol('natural', 'grassland'); woods = pol('landuse', 'forest'); mead = shapely.union_all(meadow)
    dry = .55*n1+.45*n2; paint(mask(woods, 2, .5), (74, 100, 52)); paint(mask(meadow, 1.6, .7), (112+34*dry, 136+12*dry, 70+14*dry))
    paint(mask([rock.buffer(1.5)], 1.0, 1.1), (134+26*n2, 127+24*n2, 104+20*n2), 90)
    paint(mask([shapely.union_all([LineString(p[tall > 3]+n[tall > 3]*4) for _, s, p, n, tall in faces if (tall > 3).sum() > 1]).buffer(3.2)], 1.4, 1.2), (138+30*n3, 130+28*n3, 108+24*n3), 90)      # scree
    for i, t, q in ways:
        if t.get('amenity') == 'parking' and len(q) > 3 and Polygon(q).intersects(window): paint(mask([Polygon(q)], .3), (112+14*n3, 110+14*n3, 106+13*n3), 160)
    look = {'gravel': (150, 141, 122), 'fine_gravel': (160, 150, 129), 'pebblestone': (150, 141, 122), 'compacted': (138, 122, 98), 'asphalt': (104, 103, 100), 'paving_stones': (150, 146, 138)}
    for l, w, sf, t in paths:
        col = look.get(sf, (106, 93, 74)); paint(mask([l.buffer(w/2+(.05 if sf in PAVED else .25))], .25 if sf in PAVED else .45, 0. if sf in PAVED else .55), [v*(.86+.28*n3) for v in col], 160)
    play = next((Polygon(q) for i, t, q in ways if i == 316839005), None)
    spots = [q for i, t, q in dots if t.get('leisure') in ('firepit', 'picnic_table') or t.get('playground') or t.get('amenity') == 'bench']
    paint(mask([Point(q).buffer(1.5) for q in spots if window.contains(Point(q))], .5, .6), [v*(.86+.28*n3) for v in (122, 103, 78)], 160)
    Image.fromarray(np.clip(__import__('bare').mark(A, OUT, X0, Z0, X1, Z1), 0, 255).astype(np.uint8), 'RGBA').save(OUT/'hill.png')
    # ------------------------------------------------------------ trees and shrubs: off the paths, clearings and rock faces
    steps = [(i, t, q) for i, t, q in ways if t.get('highway') == 'steps' and len(q) > 1 and -3745 < q[0][0] < -3010 and -1060 < q[0][1] < -160]; stair = shapely.union_all([LineString(q).buffer(1.9) for _, _, q in steps])
    pines = [Polygon(q).buffer(4) for _, t, q in ways if t.get('leaf_type') == 'needleleaved' and len(q) > 3]; pine = shapely.union_all(pines); moved = {}
    put = shapely.union_all([Point(q).buffer(2.2) for i, t, q in dots if t.get('building') == 'bunker' or t.get('leisure') in ('firepit', 'picnic_table') or t.get('information') == 'board' or t.get('historic') or t.get('amenity') in ('shelter', 'bench') or t.get('playground')])
    ring = shapely.union_all([LineString(q).buffer(2.5) for i, t, q in ways if i in (250717612, 757938329, 1530688114, 757938332)])
    for name, keepout, share in (('trees', [way.buffer(.7), cliffs.buffer(4.2), stair, put, ring], .04), ('shrubs', [way.buffer(.5), cliffs.buffer(1.5), stair, put, ring], .30)):
        v = np.fromfile(OUT/f'{name}.bin', np.float32).reshape(-1, 4); x, z = v[:, 0].astype(float), v[:, 2].astype(float); bad = np.zeros(len(v), bool); zone = np.flatnonzero((x > -3760) & (x < -3000) & (z > -1070) & (z < -150)); q = shapely.points(x[zone], z[zone])
        for k in keepout: shapely.prepare(k); bad[zone] |= shapely.contains(k, q)
        bad[zone] |= shapely.contains(mead, q) & (dice.random(len(zone)) > share); v = v[~bad]; x, z = x[~bad], z[~bad]; w = inside(x, z); v[w, 1] = fine(x[w], z[w])-(.05 if name == 'shrubs' else .1); moved[name] = int(bad.sum())
        if name == 'trees':      # fill the wood: younger trees between the others
            old = STRtree(shapely.points(x[w], z[w])); p = np.column_stack([dice.uniform(X0+3, X1-3, 5200), dice.uniform(Z0+3, Z1-3, 5200)]); col = np.asarray(im)[((p[:, 1]-Z0)/PX).astype(int), ((p[:, 0]-X0)/PX).astype(int)].astype(int); q = shapely.points(p)
            ok = (np.abs(col[:, :3]-(78, 104, 54)).sum(1) < 14) & ~shapely.contains(mead.buffer(1), q) & ~shapely.dwithin(hard, q, 4); ok[old.query(q, predicate='dwithin', distance=4.2)[0]] = False
            for k in keepout: ok &= ~shapely.contains(k, q)
            new = []; near_new = {}
            for a, b in p[ok]:
                cell = (int(a//4), int(b//4))
                if any((cell[0]+i, cell[1]+j) in near_new for i in (0, 1, -1) for j in (0, 1, -1)): continue
                near_new[cell] = 1; new.append((a, float(fine(a, b))-.1, b, dice.uniform(.55, .95)))
            moved['new trees'] = len(new); v = np.concatenate([v, np.asarray(new, np.float32).reshape(-1, 4)]); x, z = v[:, 0].astype(float), v[:, 2].astype(float); w = inside(x, z)
        if name == 'trees':      # black pines: the mapped stand, and scattered through the wood.  negative size = conifer (bake_city.gd)
            k = np.flatnonzero(w); con = shapely.contains(pine, shapely.points(x[k], z[k])) | ((noise(x[k]/38, z[k]/38, 21) > .70) & (dice.random(len(k)) < .6)); v[k[con], 3] *= -1; moved['pines'] = int(con.sum())
        v.tofile(OUT/f'{name}.bin')
    I = g['inst']; w = inside(I[:, 1], I[:, 3]); roofk = np.isin(I[:, 0], list(g['ROOFK'].values())); w &= ~roofk; I[w, 2] += (fine(I[w, 1], I[w, 3])-base(I[w, 1], I[w, 3])).astype(np.float32)
    # ------------------------------------------------------------ steps with handrails
    def rail(p, col=DARKWOOD, h=1., gap=2.2, mid=True, sz=.10):
        l = LineString(p); n = max(int(l.length/gap), 1); q = [l.interpolate(k/n, normalized=True).coords[0] for k in range(n+1)]; y = [level(*a) for a in q]
        for a, b in zip(q, y): beam((a[0], b-.3, a[1]), (a[0], b+h, a[1]), sz, sz, col, (1, 0, 0))
        for (a, ya), (b, yb) in zip(zip(q, y), list(zip(q, y))[1:]): [beam((a[0], ya+v, a[1]), (b[0], yb+v, b[1]), sz*.8, sz*.6, col) for v in ((h, h*.55) if mid else (h,))]
    flights = 0
    kerb = shapely.union_all([LineString(np.reshape(r['p'], (-1, 2))).buffer(r['w']/2+(1.6 if r['w'] > 5 else .3)) for r in roads if r['k'] != 'tram' and LineString(np.reshape(r['p'], (-1, 2))).distance(stair) < 12])
    for i, t, q in steps:
        l = LineString(q).difference(kerb); l = max(getattr(l, 'geoms', [l]), key=lambda a: a.length)      # the map runs steps on to the middle of the street
        if l.length < 1.2: continue
        q = list(l.coords); y0, y1 = level(*q[0]), level(*q[-1]); L = l.length; wood = t.get('surface') in ('wood', 'gravel'); wd = 1.5 if wood else 2.0; n = max(int(t.get('step_count', 0) or 0), min(int(L/.45), int(abs(y1-y0)/.16)+3), 3); col = WOOD if wood else CONCRETE; flights += 1; FINE[0] = True
        for k in range(n):
            a, b = l.interpolate(k/n, normalized=True), l.interpolate((k+1)/n, normalized=True); mx, mz = (a.x+b.x)/2, (a.y+b.y)/2; y = level(mx, mz); shade = 1-.07*(k % 2); beam((a.x, y+.02, a.y), (b.x, y+.02, b.y), wd, .30, tuple(v*shade for v in col))
        FINE[0] = False
        if t.get('handrail') == 'yes' or t.get('handrail:right') == 'yes': rail(list(l.offset_curve(wd/2+.05).coords), IRON, .95, 2.6, False, .06)
    for i, t, q in ways:
        if t.get('barrier') == 'handrail': rail(q)      # brown wooden rail above the drops
    # ------------------------------------------------------------ the summit and the wartime remains
    for i, t, q in ways:
        if i in (250717612, 757938329): [beam((a[0], level(*((a+b)/2))+.13, a[1]), (b[0], level(*((a+b)/2))+.13, b[1]), .32, .85, CONCRETE) for a, b in zip(q, q[1:])]      # half a metre of concrete round the look-out
    def face(x, z, w, yaw): o = np.array([math.sin(yaw), math.cos(yaw)]); d = np.array([o[1], -o[0]]); return Wall(np.array([x, z])-d*w/2, d, o, w, level(x, z))
    def slab(x, z, w, h, dp, yaw, col, text=None, lift=0.): f = face(x, z, w, yaw); f.box(0, w, lift-.15, lift+h, -dp/2, dp/2, col, True); quad(f.at(0, lift+h, -dp/2), f.at(w, lift+h, -dp/2), f.at(w, lift+h, dp/2), f.at(0, lift+h, dp/2), col); text and f.text(text, w/2, lift+h*.62, w*.94, w*.94*48/256, dp/2+.015, 1); return f
    bear = lambda a: math.pi-math.radians(a)      # compass bearing -> yaw
    def toward(x, z):      # face the nearest path
        l = min(paths, key=lambda a: a[0].distance(Point(x, z)))[0]; a = l.interpolate(l.project(Point(x, z))); return math.atan2(a.x-x, a.y-z)
    def bunker(x, z, yaw):
        f = face(x, z, 5.2, yaw); f.box(0, 5.2, -1.2, 2.2, -4.2, 0, CONCRETE, True); quad(f.at(-.3, 2.5, -4.5), f.at(5.5, 2.5, -4.5), f.at(5.5, 2.5, .35), f.at(-.3, 2.5, .35), (.50, .51, .47)); f.box(-.3, 5.5, 2.1, 2.5, -4.5, .35, (.52, .53, .50), True)
        f.box(.7, 1.6, -.2, 1.75, 0, .03, (.045, .05, .05)); f.box(2.7, 4.5, 1.15, 1.5, 0, .04, (.045, .05, .05)); f.box(2.55, 4.65, 1.5, 1.62, 0, .16, CONCRETE); solid([f.at(u, 0, v)[::2] for u, v in ((-.3, -4.5), (5.5, -4.5), (5.5, .3), (-.3, .3))])
    def ruin(x, z):      # a smashed observation post: leaning slabs and rods
        for k in range(7):
            a = k*.9; b = np.array([x+math.cos(a)*1.7, z+math.sin(a)*1.4]); e = b+np.array([math.cos(a*2.3), math.sin(a*2.3)])*dice.uniform(.8, 1.7); y = level(*b); beam((b[0], y-.2, b[1]), (e[0], y+dice.uniform(.25, 1.5), e[1]), dice.uniform(.7, 1.5), .38, CONCRETE)
        for k in range(6): a = dice.uniform(0, 6.3); y = level(x, z); beam((x+math.cos(a), y+.2, z+math.sin(a)), (x+math.cos(a)*1.5, y+dice.uniform(.7, 1.5), z+math.sin(a)*1.5), .04, .04, (.33, .19, .12))
        solid([(x+math.cos(a)*1.9, z+math.sin(a)*1.9) for a in np.arange(8)*math.pi/4])
    street = shapely.union_all([LineString(np.reshape(r['p'], (-1, 2))).buffer(r['w']/2) for r in roads if r['k'] not in ('tram', 'ped') and -3800 < r['p'][0] < -2950 and -1100 < r['p'][1] < -100]); boards = 0; made = {}
    for i, t, q in dots:
        x, z = map(float, q)
        if not (-3745 < x < -3010 and -1060 < z < -160): continue
        gap = 2.6 if t.get('barrier') == 'swing_gate' else .9
        if street.distance(Point(x, z)) < gap:      # mapped on the edge of the street: on to the verge
            e = street.buffer(gap).boundary; a = e.interpolate(e.project(Point(x, z))); x, z = a.x, a.y; q = np.array([x, z])
        if t.get('building') == 'bunker' and cliffs.distance(Point(x, z)) < 7:      # mapped on the very edge of the quarry: up on to the rim, beside the path
            c_ = [(x+math.cos(a)*r, z+math.sin(a)*r) for r in (6, 7.5, 9, 11) for a in np.arange(24)*math.pi/12]; c_ = [a for a in c_ if cliffs.distance(Point(a)) > 5.5 and way.distance(Point(a)) > 2 and fine(*a) > fine(x, z)+2]
            if c_: x, z = min(c_, key=lambda a: math.dist(a, q)); q = np.array([x, z]); print('observation post at %.1f %.1f' % (x, z))
        y = level(x, z); k = t.get('information') or t.get('historic') or t.get('leisure') or t.get('playground') or t.get('building') or t.get('amenity') or t.get('man_made') or t.get('barrier') or t.get('emergency'); n0 = len(g['VV'])+len(g['FV'])
        if k == 'board' and t.get('board_type') != 'public_transport':
            boards += 1; f = face(x, z, 1.3, toward(x, z)); f.box(.05, .15, -.3, 2.05, -.05, .05, DARKWOOD, True); f.box(1.15, 1.25, -.3, 2.05, -.05, .05, DARKWOOD, True); f.box(.1, 1.2, .85, 1.75, -.02, .03, (.80, .84, .74), True)
            f.box(.16, .62, .92, 1.42, .03, .04, (.36, .52, .30)); f.box(.68, 1.12, .92, 1.42, .03, .04, (.62, .72, .78)); f.box(-.12, 1.42, 2.02, 2.1, -.28, .28, DARKWOOD, True); f.text((t.get('name') or 'Kis-Sváb-hegy')[:44], .65, 1.60, 1.05, 1.05*48/256, .04, 1)
        elif k == 'bunker': ruin(x, z) if 'romja' in t.get('name', '') else bunker(x, z, toward(x, z))
        elif k == 'memorial' and t.get('memorial') == 'plaque': slab(x, z, 1.0, .95, .5, bear(float(t.get('direction', 160)))+math.pi, (.80, .79, .74), 'József Attila' if 'Itt vagy' in t.get('inscription', '') else 'Martinovics-hegyi természetvédelmi terület')
        elif k == 'boundary_stone': beam((x, y-.2, z), (x, y+.5, z), .3, .3, (.72, .69, .60), (1, 0, 0)); quad((x-.15, y+.5, z-.15), (x+.15, y+.5, z-.15), (x+.15, y+.5, z+.15), (x-.15, y+.5, z+.15), (.72, .69, .60))
        elif k == 'survey_point': slab(x, z, .3, .3, .3, 0, (.76, .74, .68))
        elif k == 'ruins': [slab(x+a, z+b, w, .22, dp, .5, CONCRETE) for a, b, w, dp in ((-1.0, 0, .3, 4.2), (1.0, .4, .3, 4.2))]; f = face(x, z, 1.7, .5); quad(f.at(0, .06, -2), f.at(1.7, .06, -2), f.at(1.7, .06, 2), f.at(0, .06, 2), (.10, .10, .09))
        elif k == 'tomb': slab(x, z, 1.2, .35, 2.2, toward(x, z), (.62, .60, .55)); f = slab(x, z, .7, 1.5, .25, toward(x, z), (.70, .68, .62), 'Kovács J. honvéd', .3); cross(x, z, y+1.8, .28, tuple(f.d))
        elif k == 'wayside_cross':      # the Gerlitzy altar: Christ on the cross between two figures
            yaw = math.atan2(-3503-x, -222-z); f = slab(x, z, 4.2, .5, 2.4, yaw, (.66, .63, .55)); slab(x, z, 2.2, 1.6, 1.0, yaw, (.76, .72, .62), 'Gerlitzy-oltár', .5); W = (.80, .78, .71); beam((x, y+2, z), (x, y+6.0, z), .26, .24, W, tuple([f.d[0], 0, f.d[1]])); beam((x-f.d[0]*1.05, y+5.1, z-f.d[1]*1.05), (x+f.d[0]*1.05, y+5.1, z+f.d[1]*1.05), .24, .26, W); a = f.o*.24; figure(x+a[0], z+a[1], y+3.4, 1.85, W)
            for s in (-1, 1): figure(x+f.d[0]*1.5*s, z+f.d[1]*1.5*s, y+.5, 1.9, W)
            solid([f.at(u, 0, v)[::2] for u, v in ((-.2, -1.4), (4.4, -1.4), (4.4, 1.4), (-.2, 1.4))])
        elif k == 'firepit':
            for a in np.arange(11)*2*math.pi/11: ball(x+math.cos(a)*.62, z+math.sin(a)*.62, y-.03, .17, .2, (.58, .55, .48), 6, 2)
            quad((x-.45, y+.05, z-.45), (x+.45, y+.05, z-.45), (x+.45, y+.05, z+.45), (x-.45, y+.05, z+.45), (.09, .085, .08)); [beam((x+math.cos(a)*.4, y+.08, z+math.sin(a)*.4), (x-math.cos(a)*.1, y+.24, z-math.sin(a)*.1), .1, .1, DARKWOOD) for a in (.3, 2.2, 4.4)]
            for s in (0, 2.2, 4.1) if not any(u.get('leisure') == 'picnic_table' and np.hypot(*(o_-q)) < 5 for _, u, o_ in dots) else (): a = np.array([math.cos(s), math.sin(s)])*1.7; b = np.array([-math.sin(s), math.cos(s)])*.85; beam((x+a[0]-b[0], level(x+a[0], z+a[1])+.2, z+a[1]-b[1]), (x+a[0]+b[0], level(x+a[0], z+a[1])+.2, z+a[1]+b[1]), .36, .36, WOOD)
        elif k == 'picnic_table':
            f = face(x, z, 1.8, dice.uniform(0, 3.1)); f.box(0, 1.8, .70, .76, -.38, .38, WOOD, True); quad(f.at(0, .765, -.38), f.at(1.8, .765, -.38), f.at(1.8, .765, .38), f.at(0, .765, .38), WOOD)
            for s in (-1, 1): a, b = f.at(0, .44, s*.72), f.at(1.8, .44, s*.72); beam(a, b, .28, .06, WOOD); [beam(f.at(u, -.1, s*.78), f.at(u, .72, s*.2), .08, .08, DARKWOOD) for u in (.25, 1.55)]; beam(f.at(.25 if s < 0 else 1.55, .40, -.8), f.at(.25 if s < 0 else 1.55, .40, .8), .07, .07, DARKWOOD)
        elif k == 'shelter':
            f = face(x, z, 3.6, toward(x, z)); [f.box(u, u+.14, -.3, 2.3 if v else 2.7, v-1.9, v-1.76, DARKWOOD, True) for u in (0, 3.46) for v in (0, 1.8)]; f.box(0, 3.6, .2, 2.2, -1.95, -1.88, WOOD, True); f.box(.1, 3.5, .40, .47, -1.8, -1.35, WOOD, True)
            e = [f.at(-.4, 2.25, -2.3), f.at(4.0, 2.25, -2.3), f.at(4.0, 2.9, .5), f.at(-.4, 2.9, .5)]; quad(*e, (.34, .22, .16)); quad(*[(a, b-.1, d) for a, b, d in e], DARKWOOD); solid([f.at(u, 0, v)[::2] for u, v in ((-.2, -2.1), (3.8, -2.1), (3.8, .1), (-.2, .1))])
        elif k == 'swing':
            f = face(x, z, 3.2, .3); cols = (.72, .20, .14)
            for u in (0, 3.2): [beam(f.at(u, -.1, v), f.at(u, 2.3, 0), .09, .09, cols) for v in (-.9, .9)]
            beam(f.at(0, 2.3, 0), f.at(3.2, 2.3, 0), .1, .1, cols)
            for u, a in ((1., .25), (2.2, -.12)): [beam(f.at(u+s, 2.3, 0), f.at(u+s, .5, a), .025, .025, IRON) for s in (-.2, .2)]; beam(f.at(u-.24, .48, a), f.at(u+.24, .48, a), .2, .05, IRON)
        elif k == 'roundabout': lathe(x, z, y, [(1.1, .16), (1.1, .24), (0, .25)], (.20, .42, .62), 14); [beam((x+math.cos(a)*.95, y+.2, z+math.sin(a)*.95), (x+math.cos(a)*.35, y+.95, z+math.sin(a)*.35), .05, .05, (.80, .64, .16)) for a in np.arange(5)*1.2566]
        elif k == 'drinking_water': lathe(x, z, y, [(.16, 0), (.16, .8), (.22, .82), (.22, .92), (0, .93)], (.16, .28, .24), 10); beam((x, y+.85, z), (x+.2, y+1.05, z), .04, .04, IRON)
        elif k == 'fire_hydrant' and t.get('fire_hydrant:type') == 'pillar': lathe(x, z, y, [(.13, 0), (.09, .1), (.09, .62), (.13, .66), (.12, .78), (0, .88)], (.68, .10, .08), 10); beam((x-.19, y+.56, z), (x+.19, y+.56, z), .1, .1, (.68, .10, .08))
        elif k == 'flagpole': lathe(x, z, y, [(.07, 0), (.04, 8.5), (0, 8.5)], (.80, .80, .80), 8); [quad((x+.05, y+8.3-.35*j, z), (x+1.6, y+8.2-.35*j, z+.25), (x+1.6, y+7.85-.35*j, z+.25), (x+.05, y+7.95-.35*j, z), cc) for j, cc in enumerate(((.70, .12, .13), (.92, .92, .90), (.16, .42, .24)))]
        elif k == 'siren': lathe(x, z, y, [(.09, 0), (.07, 8), (.07, 8.1)], (.42, .44, .44), 8); lathe(x, z, y+8.1, [(.1, 0), (.42, .15), (.42, .35), (.12, .5), (.12, .62), (.42, .75), (.38, .92), (0, 1.)], (.62, .64, .62), 12)
        elif k == 'water_well': lathe(x, z, y, [(.75, -.2), (.75, .55), (.62, .60), (0, .72)], CONCRETE, 12)
        elif k == 'street_cabinet': slab(x, z, .8, 1.15, .4, 1.2, (.45, .50, .44))
        elif k == 'swing_gate':
            l = min((LineString(np.reshape(r['p'], (-1, 2))) for r in roads if r['k'] != 'tram'), key=lambda a: a.distance(Point(q))); j = min([l]+[a[0] for a in paths], key=lambda a: a.distance(Point(q))); s = j.project(Point(q)); a, b = j.interpolate(max(s-1, 0)), j.interpolate(min(s+1, j.length)); e = np.array([-(b.y-a.y), b.x-a.x]); e = e/max(np.hypot(*e), 1e-6)*1.9
            y0, y1 = level(*(q-e)), level(*(q+e)); beam((q[0]-e[0], y0-.2, q[1]-e[1]), (q[0]-e[0], y0+1.1, q[1]-e[1]), .16, .16, IRON, (1, 0, 0)); beam((q[0]+e[0], y1-.2, q[1]+e[1]), (q[0]+e[0], y1+1., q[1]+e[1]), .12, .12, IRON, (1, 0, 0))
            for j in range(6): beam((q[0]-e[0]+e[0]*j/3, y0+(y1-y0)*j/6+.95, q[1]-e[1]+e[1]*j/3), (q[0]-e[0]+e[0]*(j+1)/3, y0+(y1-y0)*(j+1)/6+.95, q[1]-e[1]+e[1]*(j+1)/3), .09, .09, (.80, .12, .10) if j % 2 else (.90, .90, .88))
        elif k == 'bench' and inside(x, z) and np.hypot(I[:, 1]-x, I[:, 3]-z)[I[:, 0] == g['names'].index('bench')].min() > 2.2:
            f = face(x, z, 1.7, toward(x, z)); [f.box(u, u+.12, -.2, .42, -.2, .2, CONCRETE, True) for u in (.15, 1.43)]; f.box(0, 1.7, .42, .48, -.22, .22, WOOD, True); quad(f.at(0, .485, -.22), f.at(1.7, .485, -.22), f.at(1.7, .485, .22), f.at(0, .485, .22), WOOD)
            if t.get('backrest') != 'no': [f.box(0, 1.7, v, v+.12, -.27, -.23, WOOD, True) for v in (.62, .80)]; [f.box(u, u+.07, .4, .92, -.26, -.2, DARKWOOD, True) for u in (.2, 1.43)]
        if len(g['VV'])+len(g['FV']) > n0: made[k] = made.get(k, 0)+1
    for i, t, q in ways:
        if t.get('leisure') == 'swimming_pool' and len(q) > 3 and -3745 < q[0][0] < -3010 and -1060 < q[0][1] < -160:
            y = max(level(*a) for a in q)+.12; r = Polygon(q); o = np.array(r.exterior.coords); [quad((a[0], y-.6, a[1]), (b[0], y-.6, b[1]), (b[0], y, b[1]), (a[0], y, a[1]), (.80, .79, .75)) for a, b in zip(o, o[1:])]
            for a in shapely.constrained_delaunay_triangles(r).geoms: tri(*[(u, y, v) for u, v in list(a.exterior.coords)[:3]], (.18, .52, .62))
    # ------------------------------------------------------------ wild flowers in the clearings (drawn only nearby)
    FINE[0] = True; flowers = 0; clear = mead.intersection(window).difference(way.buffer(.4)).difference(hard.buffer(1)).difference(cliffs.buffer(5)); shapely.prepare(clear); a, b, cc, d = clear.bounds; p = np.column_stack([dice.uniform(a, cc, 260000), dice.uniform(b, d, 260000)])
    p = p[shapely.contains_xy(clear, *p.T) & (noise(p[:, 0]/6, p[:, 1]/6, 31) > .60)][:13000]; kind = (noise(p[:, 0]/14, p[:, 1]/14, 33)*4).astype(int)
    for (x, z), y, k in zip(p, fine(*p.T), kind):
        col = [(.86, .74, .12), (.50, .28, .62), (.84, .83, .74), (.84, .62, .14)][k]; r = dice.uniform(.03, .058); y = float(y)+dice.uniform(.14, .32); e = dice.uniform(0, 1.5); flowers += 1
        for a in (e, e+2.09, e+4.19): tri((x, y, z), (x+math.cos(a-.5)*r, y+.012, z+math.sin(a-.5)*r), (x+math.cos(a+.5)*r, y+.012, z+math.sin(a+.5)*r), col)
        tri((x-.004, y-.3, z), (x+.004, y-.3, z), (x, y, z), (.24, .36, .12))
    FINE[0] = False
    # ------------------------------------------------------------ walkers on the paths
    tr = json.load(open(OUT/'traffic.json')); solid_t = shapely.union_all([Polygon(q).buffer(.6) for q in g['BLOCK'] if window.contains(Point(q[0]))]); walks = 0
    for l, w, sf, t in paths:
        if t.get('incline') == '80%' or l.length < 14 or not window.contains(l) or l.distance(solid_t) < .3: continue
        q = [l.interpolate(s).coords[0] for s in np.linspace(0, l.length, max(int(l.length/3), 2)+1)]; y = [float(fine(*a))+.02 for a in q]
        if max(abs(b-a) for a, b in zip(y, y[1:])) > 1.7: continue      # not down the quarry walls
        tr['walks'].append(dict(p=[round(float(v), 2) for a, b in zip(q, y) for v in (a[0], b, a[1])], k=0)); walks += 1
    json.dump(tr, open(OUT/'traffic.json', 'w'), separators=(',', ':'))
    np.asarray(RV, np.float32).tofile(OUT/'hill_rock_v.bin'); np.asarray(RC, np.float32).tofile(OUT/'hill_rock_c.bin')
    print('kissvabhegy: window %.0f x %.0f m, %d points, ground changed %.1f to +%.1f m, rock tris %d, caves %d, flights %d, boards %d, flowers %d, walks %d,' % (X1-X0, Z1-Z0, nx*nz, D.min(), D.max(), len(RV)//3, found, flights, boards, flowers, walks), 'cleared', moved, made)


def boulder(V, Cc, b, y, r, dice):
    """an uneven block: a squashed icosahedron with moved corners"""
    f = (1+5**.5)/2; p = np.array([(-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1)], float)/1.9*r*dice.uniform(.75, 1.2, (12, 3))*(1, dice.uniform(.55, .9), 1)
    sh = dice.uniform(.85, 1.1)
    for a, c, d in ((0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)):
        V.extend((b[0]+p[k][0], y+p[k][1]+r*.25, b[1]+p[k][2]) for k in (a, c, d)); Cc.extend([(*(ROCK*sh), 1.)]*3)
