"""Buildings under construction (building=construction in the map, about 370). Mapped: their outline, for one in ten the storeys. Guessed: everything else, by a dice for each house:
how far the work has come, frames of concrete for larger houses (slabs, columns, a shaft, lower floors walled up), walls of orange hollow blocks for small ones, some with bare rafters,
a tower crane beside sites of 450 m2 and four storeys or more, one within 55 m."""
import math, re, numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.strtree import STRtree
from kit import Kit
SITES = {}; NOW = '2026-12'; FH = 3.1
CONCRETE, DARK, BLOCK, GREYBLOCK, WOOD, PROP = (.60, .59, .56), (.50, .49, .46), (.66, .43, .31), (.62, .62, .60), (.62, .46, .27), (.74, .56, .16)


def prepare(final, hand):
    """the house itself is only its base; what stands on it comes from build()"""
    SITES.clear()
    for it in final:
        t = it['t']
        if t.get('building') != 'construction' or it['part'] or it['id'] in hand or it['g'].area < 40: continue
        d = t.get('opening_date') or t.get('start_date') or ''
        if re.match(r'20\d\d', d) and d[:7] <= NOW: it['t'] = {**t, 'building': t.get('construction') if t.get('construction') not in (None, 'yes', 'minor') else 'yes'}; continue      # finished meanwhile
        m = re.match(r'\d+', str(t.get('building:levels') or '')); SITES[it['id']] = int(m[0]) if m else round(t['est']) if t.get('est') else 0
        it['t'] = {'building': 'construction', 'height': '0.5', 'building:levels': '1', 'roof:shape': 'flat', 'building:colour': '#8f8c86', 'roof:colour': '#8f8c86'}


def openings(L, dice, step=3.3, w=1.5):
    m = int(L/step); return [(L*(j+.5)/m-w/2, L*(j+.5)/m+w/2) for j in range(m) if dice.random() < .92]
def walled(k, P, y, h, col, dice, e=0.):
    """one storey of masonry with holes for windows"""
    for f in k.sides(P, y, .6, .2):
        u = 0.
        for a, b in openings(f.L, dice): k.box(f, u, a, 0, h, e-.3, e, col, True); k.box(f, a, b, 0, .92, e-.3, e, col, True); k.box(f, a-.2, b+.2, h-.42, h, e-.29, e+.01, CONCRETE, True); u = b
        k.box(f, u, f.L, 0, h, e-.3, e, col, True)
def box_of(P): q = np.array(P.minimum_rotated_rectangle.exterior.coords)[:4]; a, b = q[1]-q[0], q[2]-q[1]; q0 = q[0]; a, b, q0 = (a, b, q[0]) if np.hypot(*a) >= np.hypot(*b) else (b, -a, q[1]); return q0, a/np.hypot(*a), b/np.hypot(*b), float(np.hypot(*a)), float(np.hypot(*b))


def cottage(k, P, y, n, dice):
    for j in range(n):
        walled(k, P, y+j*2.9, 2.7, BLOCK, dice); k.slab(P, y+j*2.9+2.68, y+j*2.9+2.9, CONCRETE); k.flat(P.buffer(-.3), y+j*2.9+2.66, DARK)
    q, a, b, L, W = box_of(P); y += n*2.9
    if dice.random() < .5 and P.area > .86*L*W and 5 < W < 13:      # rafters
        rise = W*.38; k.beam((*(p := q+b*W/2)[:1], y+rise, p[1]), (*(r := q+b*W/2+a*L)[:1], y+rise, r[1]), .14, .18, WOOD)
        for s in np.linspace(.1, L-.1, max(int(L/.95), 2)):
            m = q+a*s+b*W/2; [k.beam((*(p := q+a*s+b*v)[:1], y, p[1]), (m[0], y+rise, m[1]), .08, .16, WOOD) for v in (-.45, W+.45)]
    elif dice.random() < .6: [k.beam((*p, )[:1]+(y, p[1]), (*p, )[:1]+(y+.9, p[1]), .3, .3, CONCRETE) for p in np.array(P.buffer(-.2).simplify(.3).exterior.coords)[:-1]] if P.buffer(-.2).geom_type == 'Polygon' else None


def frame(k, P, y, n, built, dice):
    q, a, b, L, W = box_of(P); big = P.area > 8000; fh = 5.2 if big else FH; step = 10. if big else 6.4 if P.area > 2500 else 5.6; In = P.buffer(-.45); shapely.prepare(In); t = .30
    nu, nv = max(round((L-1.2)/step), 1), max(round((W-1.2)/step), 1); C = [p for i in range(nu+1) for j in range(nv+1) if In.contains(Point(p := q+a*(.6+(L-1.2)*i/nu)+b*(.6+(W-1.2)*j/nv)))]
    grey = GREYBLOCK if dice.random() < .4 else BLOCK; shut = built-int(dice.integers(2, 6)) if dice.random() < .75 else 0
    for j in range(built):
        y0 = y+j*fh; y1 = y0+fh; full = j < built-1 or dice.random() < .45
        for m, p in enumerate(C):
            if full or m < len(C)*.55: k.beam((p[0], y0, p[1]), (p[0], y1-t, p[1]), .42, .42, CONCRETE, (a[0], 0, a[1]))
            else: k.beam((p[0], y0, p[1]), (p[0], y0+1.1, p[1]), .16, .16, (.36, .22, .15), (a[0], 0, a[1]))      # bars that stick out
        if full: k.slab(P, y1-t, y1, CONCRETE); k.flat(P, y1-t-.01, DARK)
        if j < shut: walled(k, P.buffer(-.12, join_style='mitre'), y0, fh-t, grey, dice)
        elif j >= built-3 and full:      # rails at the open edge
            for f in k.sides(P, y1, 1.5, .4): [k.beam(f(0, h, -.12), f(f.L, h, -.12), .05, .05, PROP) for h in (.5, 1.05)]; [k.beam(f(u, 0, -.12), f(u, 1.1, -.12), .05, .05, PROP) for u in np.arange(.2, f.L, 2.6)]
    top = y+built*fh
    if not big and P.area > 260:      # the shaft for stairs and lifts is a floor ahead
        c = P.representative_point() if not P.contains(P.centroid) else P.centroid; m = np.array(c.coords[0]); w, d = min(5.4, L*.3)/2, min(6.6, W*.45)/2; R = Polygon([m+a*w*i+b*d*j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        if P.contains(R): k.slab(R, y, top+min(2.6, fh*.85), DARK)
    if built < n and P.area > 200:      # shuttering for the next floor: posts and boards over a part of it
        for s in np.arange(1.2, L*.5, 1.9):
            for v in np.arange(1.2, W-1, 1.9):
                if In.contains(Point(p := q+a*s+b*v)): k.beam((p[0], top, p[1]), (p[0], top+fh-.5, p[1]), .07, .07, PROP)
        R = P.intersection(Polygon([q-b, q+a*L*.5-b, q+a*L*.5+b*(W+1), q+b*(W+1)])).buffer(-.2)
        if not R.is_empty and C: k.slab(R, top+fh-.5, top+fh-.34, WOOD); [k.flat(r, top+fh-.51, WOOD) for r in k.polys(R)]
    return top


def build(g):
    k = Kit(g); T = STRtree(g['G']); roads = [(LineString(np.reshape(r['p'], (-1, 2))), r['w']/2) for r in g['roads']]; R = STRtree([l for l, _ in roads]); cranes = []; n = [0, 0]; inside = g['WORLD']; yard = []
    for i, lv in SITES.items():
        for P, r in k.at.get(i, []):
            if r['t'] != 'construction' or P.area < 40: continue
            dice = np.random.default_rng(i % 2**32); y = r['y']+r['h']; n0 = lv or (2 if P.area > 8000 else 6 if P.area > 1500 else 5 if P.area > 600 else 3 if P.area > 320 else 2); k.blank(r)
            if P.area < 320 and n0 < 3: cottage(k, P, y, max(int(math.ceil(n0*dice.uniform(.4, 1.))), 1), dice); n[0] += 1; continue
            built = max(int(math.ceil(n0*dice.uniform(.3, 1.05))), 1); built = min(built, n0); top = frame(k, P, y, n0, built, dice); n[1] += 1
            if P.area >= 450 and n0 >= 4 or P.area > 8000: yard.append((P, y, y+n0*FH, i))
    from rozsadomb import crane
    for P, y, top, i in sorted(yard, key=lambda q: -q[0].area):
        if any(P.distance(Point(c)) < 55 for c in cranes): continue
        dice = np.random.default_rng(i % 2**32+1); best = None
        for f in sorted(k.sides(P, y, 6., .4), key=lambda f: -f.L):
            for u in (.5, .3, .7):
                p = Point(f(f.L*u, 0, 3.2)[::2])
                if inside.contains(p) and not len(T.query(p, predicate='dwithin', distance=1.6)) and not any(roads[j][0].distance(p) < roads[j][1]+2.2 for j in R.query(p, predicate='dwithin', distance=16)): best = p; break
            if best: break
        best = best or P.representative_point()
        if not inside.contains(best): continue
        cranes.append((best.x, best.y)); H = max(top-y, 9.)+dice.uniform(13, 20); col, arm = [((.78, .60, .12), (.78, .60, .12)), ((.74, .73, .70), (.62, .20, .18)), ((.70, .30, .12), (.72, .71, .68))][int(dice.integers(3))]; y0 = k.ground(best.x, best.y)
        crane(k, best.x, best.y, y0, H, dice.uniform(0, 6.28), min(max(math.sqrt(P.area)*1.1, 30), 52), col, arm); g['LIGHTS'].append((best.x, y0+H+8.2, best.y, .8, 2, .16))
    print('under construction: houses of blocks', n[0], 'frames', n[1], 'cranes', len(cranes))
