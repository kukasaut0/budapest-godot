"""Lanes of a street from its map tags, used by build_data.py (roads.json), streets.py (arrows) and traffic.py (where cars drive); road.gdshader draws the lines.
In roads.json: lf, lb  lanes along the way and against it;  mk  0 no lines, 1 lines, 2 lines with edge lines (motorways);  tf, tb  turn lanes, from left to right as the driver sees them;
jd  for every point the metres to the next real junction, where three or more arms meet; for a main road only arms of main roads count, and motorways have none
(streets on the map are also cut where only a tag changes);
cy  cycle lanes: how far from the right and the left kerb their inner edge lies, in units of CY, then a code: +1 dashed line (open lane) +2 only symbols, the same x4 for the left side, +64 the left one leads along the way;
bus  +1 the lane by the right kerb is for buses, +2 the one by the left kerb
Known: lanes=*, lanes:forward/backward=*, turn:lanes=*, lane_markings=*. Guessed from the width where the map says nothing; streets smaller than tertiary get lines only if the map says so."""
from collections import Counter
import numpy as np, shapely
MARKED = ('motorway', 'trunk', 'primary', 'secondary', 'tertiary'); FAR = 60.; EDGE = .25; LANE = 3.1; TAPER = 20.; CY = .15; STRIP = 1.5; PARK = 1.95


def num(v):
    try: return max(int(float(str(v).split(';')[0])), 0)
    except ValueError: return 0
def turns(t, k): v = t.get('turn:lanes'+k, ''); return v if any(q and q != 'none' for q in v.split('|')) else ''
def fast(t, base): return base == 'motorway' or base == 'trunk' and num(t.get('maxspeed')) >= 80
def quick(t, base):
    """big roads through the city with 60 km/h or more and no cars at the kerb: these have edge lines in photos; which ones exactly is a guess"""
    return base in ('trunk', 'primary', 'secondary') and num(t.get('maxspeed')) >= 60 and not any(parks(t, k) for k in ('left', 'right'))
def cycle(t, side, one):
    """how cyclists ride on that side of a carriageway: 0 behind a line, 1 behind a dashed line, 2 only symbols are painted; None nothing"""
    v = t.get('cycleway:'+side) or t.get('cycleway:both') or (t.get('cycleway') if not one or side == 'right' else None); kind = t.get(f'cycleway:{side}:lane') or t.get('cycleway:both:lane') or t.get('cycleway:lane')
    return {'lane': 1 if kind == 'advisory' else 0, 'shared_lane': 2}.get(v)
def parks(t, side): return (t.get('parking:'+side) or t.get('parking:both')) == 'lane'
def extra(t, one):
    """metres that cycle lanes add to a carriageway"""
    return sum(STRIP+PARK*parks(t, s) for s in ('right', 'left') if cycle(t, s, one) in (0, 1))
def strips(t, w, n, one):
    """cy of roads.json"""
    st = [cycle(t, s, one) for s in ('right', 'left')]; pk = [parks(t, s) for s in ('right', 'left')]
    for park, wide in ((1, STRIP), (0, STRIP), (0, 1.2)):      # as much as the width leaves for it
        e = [0 if k is None else .95+PARK*pk[i]*(w > 5) if k == 2 else wide+PARK*pk[i]*park for i, k in enumerate(st)]
        if w-sum(e[i] for i in (0, 1) if st[i] in (0, 1)) >= 2.5*max(n, 1): break
    else: st = [None if k in (0, 1) else k for k in st]
    if st == [None, None]: return {}
    return dict(cy=[0 if st[i] is None else min(round(e[i]/CY), 31) for i in (0, 1)]+[(st[0] or 0)+4*(st[1] or 0)+64*(one and t.get('oneway:bicycle') != 'no')])
def busy(t, f, b, one):
    v = (t.get('psv:lanes') or t.get('bus:lanes') or t.get('psv:lanes:forward') or t.get('bus:lanes:forward') or '').split('|'); right = f > 1 and (v[-1] == 'designated' if len(v) == f else any(t.get(k) == '1' for k in ('lanes:psv:forward', 'lanes:bus:forward')+(('lanes:psv', 'lanes:bus') if one else ())) or 'share_busway' in (t.get('cycleway:right'), t.get('cycleway:both')) or t.get('busway:right') == 'lane')
    v = (t.get('psv:lanes:backward') or t.get('bus:lanes:backward') or '').split('|'); left = b > 1 and (v[-1] == 'designated' if len(v) == b else any(t.get(k) == '1' for k in ('lanes:psv:backward', 'lanes:bus:backward')) or 'share_busway' in (t.get('cycleway:left'), t.get('cycleway:both')))
    return int(right)+2*int(left)
def edges(r):
    """what the lanes for cars leave free at the right and at the left kerb"""
    c = r.get('cy') or (0, 0, 0); return [max(c[i]*CY, EDGE) if c[i] and not c[2] >> 2*i & 2 else EDGE for i in (0, 1)]
def slips(t, f, one):
    """lanes that leave or join at the right (sr) and at the left (sl) of a fast road: a block line beside them"""
    v = (t.get('turn:lanes' if one else 'turn:lanes:forward') or '').split('|')
    if len(v) != f or f < 2: return {}
    def count(v, k): return next((i for i, x in enumerate(v) if x not in k), len(v))
    r = count(v[::-1], ('slight_right', 'merge_to_left')); l = count(v, ('slight_left', 'merge_to_right')) if one else 0
    return {k: min(n, m) for k, n, m in (('sr', r, 2), ('sl', l, 1)) if n and r+l < f}
def layout(t, base, w, one):
    n = num(t.get('lanes')); f, b = num(t.get('lanes:forward')), num(t.get('lanes:backward')); tf, tb = turns(t, '') if one else turns(t, ':forward'), '' if one else turns(t, ':backward')
    if one: f, b = n or len(tf.split('|')) if tf else n or max(int((w+.3)/LANE), 1), 0
    else:
        f, b = f or (len(tf.split('|')) if tf else 0), b or (len(tb.split('|')) if tb else 0); n = n or f+b or (2*max(int((w+.3)/LANE/2), 1) if w >= 5.4 else 1)
        if f and not b: b = max(n-f, 1)
        elif b and not f: f = max(n-b, 1)
        elif not f: f, b = (n+1)//2, n//2
    f, b = min(f, 7), min(b, 7); says = t.get('lane_markings'); mk = int(f+b > 1 and (base in MARKED and w >= 5.4 and says != 'no' or says == 'yes'))
    if fast(t, base) and says != 'no': mk = 2
    cy = strips(t, w, f+b, one) if mk < 2 else {}; e = sum(edges(cy)) if cy else 0
    if (w-e)/(f+b) < 2.2 or not one and not (f and b): mk = 0      # one lane for both directions
    if mk == 1 and not cy and quick(t, base): mk = 3      # lines at the edges too
    bus = busy(t, f, b, one) if mk else 0
    return dict(lf=f, lb=b, mk=mk, **(slips(t, f, one) if mk > 1 else {}), **({'v': num(t.get('maxspeed'))} if mk == 3 else {}), **cy, **({'bus': bus} if bus else {}), **({'tf': tf} if tf and len(tf.split('|')) == f else {}), **({'tb': tb} if tb and len(tb.split('|')) == b else {}))
def centres(r, back=False):
    """metres to the right of the way's middle, as seen by the driver, for each lane from left to right"""
    n = r['lf']+r['lb']; R, L = edges(r); lw = (r['w']-R-L)/n; own, other = (r['lb'], r['lf']) if back else (r['lf'], r['lb']); return [-r['w']/2+(R if back else L)+lw*(other+k+.5) for k in range(own)]


def key(p): return (round(p[0], 1), round(p[1], 1))


def tapers(roads):
    """where one street goes on in one other of another width, the narrower one widens over the last TAPER metres: 'tp' = [half width at its start, at its end],
    also read by streets.py (kerb and pavement) and bake_city.gd (the lines spread with the road). The length is a rule, not measured."""
    ends = {}; inner = set()      # only where roadplan.py has not been: beside bridges and places made by hand
    for r in roads:
        if r['k'] not in ('main', 'minor'): continue
        p = np.reshape(r['p'], (-1, 2))
        for end in (0, -1): ends.setdefault(key(p[end]), []).append((r, end))
        inner.update(key(q) for q in p[1:-1])
    n = 0
    for k, e in ends.items():
        if len(e) != 2 or k in inner or e[0][0] is e[1][0]: continue
        (a, i), (b, j) = sorted(e, key=lambda q: q[0]['w'])
        if a['br'] or b['br'] or 'h' in a or 'h' in b or not .4 < b['w']-a['w'] < 7: continue
        a.setdefault('tp', [a['w']/2, a['w']/2])[i] = b['w']/2; n += 1
    return n


def along(p): return np.r_[0., np.cumsum(np.hypot(*np.diff(np.reshape(p, (-1, 2)), axis=0).T))]


# From roadplan.py a street has for every point 'h', half the width as drawn there, and 'a', 'b': where its left and right edge lie in the layout of the full width (metres from the
# middle of that). 'p' is the middle of what is drawn. A lane that opens leaves the other lines straight. 'nd': the junction an end belongs to, if that lies elsewhere.
def half_widths(r, s):
    """half width of a street at distances s along it"""
    s = np.asarray(s, float)
    if 'h' in r: return np.interp(s, along(r['p']), r['h'])
    hw = r['w']/2
    if 'tp' not in r: return np.full(len(s), hw)
    total = float(along(r['p'])[-1]); reach = max(min(TAPER, total*(.5 if min(r['tp']) > hw else 1.)), 1.)
    return hw+np.maximum((r['tp'][0]-hw)*np.clip(1-s/reach, 0, 1), (r['tp'][1]-hw)*np.clip(1-(total-s)/reach, 0, 1))
def place(r, s, x):
    """where the point x of the layout lies: metres to the right of the drawn middle, at distance s along the street"""
    if 'h' not in r: return np.asarray(x, float)*(half_widths(r, [s])[0]/(r['w']/2))
    t = along(r['p']); h, a, b = (float(np.interp(s, t, r[k])) for k in 'hab'); return -h+(np.asarray(x, float)-a)/max(b-a, .1)*2*h
def grid(r):
    """edges of the lanes in the layout, from left to right"""
    n = r['lf']+r['lb']; R, L = edges(r); return -r['w']/2+L+(r['w']-R-L)/n*np.arange(n+1)
def lines_at(r, s): return place(r, s, grid(r)[1:-1])
def lanes_at(r, s, back=False):
    """[(metres to the right of the drawn middle as seen by the driver, is the lane open here?)] for each lane from left to right"""
    h = float(half_widths(r, [s])[0]); sg = -1 if back else 1; return [(q, abs(q) < h-1.) for q in (sg*float(place(r, s, sg*c)) for c in centres(r, back))]
def middle(r):
    """for every point how far to the right of the drawn middle that of the layout lies: there run the cars"""
    if 'h' not in r: return np.zeros(len(r['p'])//2)
    h, a, b = (np.array(r[k], float) for k in 'hab'); return -h-a/np.maximum(b-a, .1)*2*h
def ends(r):
    """the points of a street with its ends at the junctions they belong to; where a road only parts in its halves (roadplan.py) the ends stay where they are drawn if parted is False"""
    return joined(np.reshape(r['p'], (-1, 2)), r.get('nd'))
def joined(p, nd, parted=True):
    p = np.array(p, float)
    for e, q in zip((0, -1), nd or ()):
        if q and (parted or len(q) < 3): p[e] = q[:2]
    return p
def divider_at(r, s): return float(place(r, s, grid(r)[r['lb']]))
def band(r, side, more):
    """the carriageway's half on one side (1 right, -1 left) and a strip beyond it"""
    p = np.reshape(r['p'], (-1, 2)); l = shapely.LineString(p); t = np.unique(np.r_[along(p), np.arange(0, l.length, 2.5)]); c = shapely.get_coordinates(shapely.line_interpolate_point(l, t)); d = np.gradient(c, axis=0); o = np.stack([-d[:, 1], d[:, 0]], 1)/np.maximum(np.hypot(*d.T), 1e-6)[:, None]*side*(half_widths(r, t)+more)[:, None]; q = c+o
    return shapely.union_all([shapely.Polygon([a, b, v, u]).buffer(0) for a, b, u, v in zip(c, c[1:], q, q[1:])]+[shapely.Point(a).buffer(np.hypot(*u), quad_segs=4).intersection(shapely.Polygon([a, a+u*1.5+e, a+u*1.5-e])) for a, u, e in ((a, u, np.array([-u[1], u[0]])*.6) for a, u in zip(c[1:-1], o[1:-1]))])
def area(r):
    """the carriageway as drawn"""
    p = np.reshape(r['p'], (-1, 2)); l = shapely.LineString(p)
    if 'h' not in r and 'tp' not in r: return l.buffer(r['w']/2, quad_segs=4)
    t = np.unique(np.r_[along(p), np.arange(0, l.length, 2.5)]); c = shapely.get_coordinates(shapely.line_interpolate_point(l, t)); d = np.gradient(c, axis=0); h = half_widths(r, t); n = np.stack([-d[:, 1], d[:, 0]], 1)/np.maximum(np.hypot(*d.T), 1e-6)[:, None]
    for e, m in zip((0, -1), r.get('mt') or (None, None)):
        if m: n[e] = np.array(m)/max(float(np.dot(m, n[e])), .5)
    q = [shapely.Polygon([a-u*g, b-v*k, b+v*k, a+u*g]).buffer(0) for a, b, u, v, g, k in zip(c, c[1:], n, n[1:], h, h[1:])]; core = [shapely.Point(a).buffer(g, quad_segs=4) for a, g in zip(c[1:-1], h[1:-1])]; caps = [shapely.Point(c[e]).buffer(h[e], quad_segs=4) for e, m in zip((0, -1), r.get('mt') or (None, None)) if not m]
    return shapely.union_all(q+[k for k, u, v in zip(core, d[:-1], d[1:]) if abs(u[0]*v[1]-u[1]*v[0]) > .02*np.hypot(*u)*np.hypot(*v)]+caps)


class Junctions:
    """places where three or more arms meet; ways: lists of points"""
    def __init__(s, ways):
        arms = Counter(); key = lambda q: (round(q[0], 1), round(q[1], 1))
        for p in ways:
            for i, q in enumerate(p): arms[key(q)] += 1 if i in (0, len(p)-1) else 2
        s.p = shapely.points([k for k, n in arms.items() if n > 2] or [(1e9, 1e9)]); s.t = shapely.STRtree(s.p)
    def distances(s, p):
        """metres from every point of a street to the next junction on it"""
        l = shapely.LineString(p); c = shapely.line_locate_point(l, shapely.points(p)); j = shapely.line_locate_point(l, s.p[s.t.query(l, predicate='dwithin', distance=.4)])
        return [round(float(min(np.abs(j-v).min(), FAR)), 1) for v in c] if len(j) else [FAR]*len(p)


if __name__ == '__main__':
    assert layout({'lanes': '4'}, 'primary', 13, False) == dict(lf=2, lb=2, mk=1); assert layout({'lanes': '3', 'turn:lanes:forward': 'left|through'}, 'secondary', 10, False) == dict(lf=2, lb=1, mk=1, tf='left|through')
    assert layout({'lanes': '4', 'maxspeed': '70'}, 'primary', 13, False)['mk'] == 3 and layout({'lanes': '4', 'maxspeed': '50'}, 'primary', 13, False)['mk'] == 1
    assert layout({}, 'residential', 6.5, False)['mk'] == 0 and layout({'lanes': '2'}, 'motorway', 7, True) == dict(lf=2, lb=0, mk=2); assert layout({'lanes': '1'}, 'motorway', 4, False)['mk'] == 0; r = dict(w=12.9, lf=2, lb=2); assert np.allclose(centres(r), [1.55, 4.65]) and np.allclose(centres(r, True), [1.55, 4.65])
    assert np.allclose(centres(dict(w=9.8, lf=2, lb=1)), [0, 3.1]) and np.allclose(centres(dict(w=9.8, lf=2, lb=1), True), [3.1]); j = Junctions([[(0, 0), (50, 0), (100, 0)], [(50, 0), (50, 40)]]); assert j.distances([(0, 0), (30, 0), (100, 0)]) == [50, 20, 50]; R = [dict(k='main', br=False, w=6., p=[0, 0, 50, 0]), dict(k='main', br=False, w=9., p=[50, 0, 90, 0])]; assert tapers(R) == 1 and R[0]['tp'] == [3., 4.5] and np.allclose(half_widths(R[0], [0, 30, 40, 50]), [3, 3, 3.75, 4.5]); print('lanes ok')
