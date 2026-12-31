"""Keeps the carriageways free of what the map puts into them: a fence, wall or rail drawn a little inside the kerb moves to the kerb, one that runs across a street is left out there.
The map's fences are right to a metre or two, the width of most streets is guessed and roadplan.py moves streets aside. Used by grounds.py, streets.py, lamps.py, skyline.py; roadclear.py checks it.
  python clearway.py      tests itself"""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Point
import lanes
SIDE, DEEP = .35, 2.6      # metres: this far beside the edge a moved thing stands; what lies deeper in the street is left out

# half sizes along and across the front of what is more than a post (prop_kit.gd); its whole outline has to stay off the roadway
SIZE = dict(shelter=(1.9, .7), pavilion=(1.6, 1.6), trolleys=(2.4, 1.1), fuelpump=(.9, .4), stall1=(1.4, 1.1), stall2=(1.4, 1.1), bench=(.8, .25), recycle=(1.9, .6), billboard=(2.5, .2), citylight=(.7, .15), cabinet=(.55, .2), info=(.6, .1), column=(.7, .7), locker=(1.4, .3), phone=(.45, .45), liftout=(1.1, 1.1), metrolift=(1.1, 1.1), bikeshare=(2.6, .8), planter=(.5, .5), block=(.5, .5), xm_hut=(1.4, 1.1), statue=(.6, .6), fountain=(.8, .8))


def outline(k, x, z, yaw):
    a, b = SIZE[k]; c = np.array([x, z], float); u, v = np.array([math.cos(yaw), -math.sin(yaw)])*a, np.array([math.sin(yaw), math.cos(yaw)])*b; return shapely.Polygon([c+u+v, c+u-v, c-u-v, c-u+v])


class Clear:
    def __init__(s, pieces): s.t = shapely.STRtree(pieces)
    def near(s, g, by): return shapely.union_all([s.t.geometries[i] for i in s.t.query(g, predicate='dwithin', distance=by)])
    def cut(s, l, by=.12):
        """what is left of a line outside the carriageways"""
        z = s.near(l, by); return [l] if z.is_empty else parts(l.difference(z.buffer(by, quad_segs=3)))
    def aside(s, l):
        """the line with its pieces inside a carriageway moved to the edge, in as many parts as that leaves"""
        z = s.near(l, SIDE)
        if z.is_empty: return [l]
        z = z.buffer(SIDE, quad_segs=3); hit = l.intersection(z)
        if hit.length < .1: return [l]
        edge = z.boundary; at = np.unique(np.r_[shapely.line_locate_point(l, shapely.points(shapely.get_coordinates(l))), np.arange(0, l.length, 1.), l.length]); p = shapely.line_interpolate_point(l, at); q = shapely.get_coordinates(p); ins = shapely.contains(z, p); deep = np.zeros(len(at)); runs, run = [], []
        if ins.any(): deep[ins] = shapely.distance(p[ins], edge); q[ins] = shapely.get_coordinates(shapely.line_interpolate_point(edge, shapely.line_locate_point(edge, p[ins])))
        for k in range(len(at)):
            if deep[k] > DEEP+SIDE: runs.append(run); run = []; continue
            if run and math.dist(q[k], q[run[-1]]) > 2.5*(at[k]-at[run[-1]])+.6: runs.append(run); run = []      # it changes to the other side of the street
            run.append(k)
        out = []; inner = z.buffer(-.1)
        for r in runs+[run]:
            c = q[r]; c = c[np.r_[True, np.hypot(*np.diff(c, axis=0).T) > .02]] if len(c) > 1 else c
            if len(c) > 1: out += parts(LineString(c).simplify(.04).difference(inner))      # a corner of the street may still be cut off
        return out
    def post(s, x, z, by=.5, most=9.):
        """where a post due at x, z stands: there, or beside the kerb; None if that is too far"""
        p = Point(x, z); a = s.near(p, .12)
        if a.is_empty: return x, z
        for r in (3., 9., 16.):      # all of the street around, so that it does not move to where the next piece begins
            a = s.near(p, r).buffer(by, quad_segs=3); q = a.boundary.interpolate(a.boundary.project(p))
            if q.distance(p) < r-by: return (q.x, q.y) if q.distance(p) < most else None
        return None

    def fit(s, k, x, z, yaw, free=lambda o: True, most=3.):
        """where a thing with an outline stands so that none of it reaches over the kerb: there, or pushed straight back; None if there is no room"""
        o = outline(k, x, z, yaw); r = s.near(o, 4.)
        if r.is_empty or r.intersection(o).area < .02: return x, z
        p = Point(x, z); e = r.boundary.interpolate(r.boundary.project(p)); d = np.array([x-e.x, z-e.y])*(-1 if r.contains(p) else 1); L = np.hypot(*d)
        if L < .02: return None
        for m in np.arange(.2, most+.01, .2):
            q = np.array([x, z])+d/L*m; o = outline(k, *q, yaw)
            if not s.near(o, .1).intersects(o.buffer(.1)): return tuple(map(float, q)) if free(o) else None
        return None


def steps(l, road, walk, ground):
    """a stairway's line goes on to the middle of the street: the pieces of it that are stairs. They end behind the pavement, or at the kerb where they climb up to it"""
    a, b = ([p for p in c.cut(l, .1) if p.length >= 1.] for c in (road, walk)); rise = lambda L: sum(abs(ground(*p.coords[0][:2])-ground(*p.coords[-1][:2])) for p in L); return b if b and rise(b) >= .7*rise(a) else a
def parts(g): return [l for l in shapely.get_parts(g) if l.geom_type == 'LineString' and l.length > .3]
def pavements(roads):
    """the streets with their pavements"""
    return Clear([q for r in roads if r['k'] in ('main', 'minor') and not r['br'] and not r.get('dip') and len(r['p']) > 3 for q in (lanes.area(r), *(lanes.band(r, sg, w) for sg, w in zip((1, -1), (r['sw'][1], r['sw'][0]) if 'sw' in r else (1.8, 1.8)) if w and r.get('mk') != 2))])
def streets(roads):
    """from the list of streets, for what is built before streets.py knows the outline of the roadway"""
    return Clear([lanes.area(r) for r in roads if r['k'] in ('main', 'minor') and not r['br'] and not r.get('dip') and len(r['p']) > 3])


if __name__ == '__main__':
    C = streets([dict(k='minor', br=False, w=6., p=[0, 0, 100, 0])]); y = lambda L: [np.round(shapely.get_coordinates(l), 1).tolist() for l in L]
    assert C.aside(LineString([(0, 9), (90, 9)])) == [LineString([(0, 9), (90, 9)])]
    a = C.aside(LineString([(10, 2), (90, 2)])); assert len(a) == 1 and abs(a[0].centroid.y-3.35) < .02 and a[0].length > 79, y(a)      # along the street, a metre inside
    a = C.aside(LineString([(50, -20), (50, 20)])); assert len(a) == 2 and all(abs(l.length-16.65) < .1 for l in a), y(a)      # across it
    a = C.aside(LineString([(10, 6), (40, 2), (60, 2), (90, 6)])); assert len(a) == 1 and min(p[1] for p in shapely.get_coordinates(a[0])) > 3.2, y(a)
    assert not C.aside(LineString([(10, 0), (90, 0.2)])); assert len(C.cut(LineString([(50, 0), (50, 20)]))) == 1 and abs(C.cut(LineString([(50, 0), (50, 20)]))[0].length-16.88) < .02
    assert C.post(50, 8) == (50, 8) and abs(C.post(50, 2)[1]-3.5) < .01
    assert C.fit('shelter', 50, 9, 0.) == (50, 9) and abs(C.fit('shelter', 50, 3.2, 0.)[1]-3.8) < .25 and C.fit('shelter', 50, 3.2, 0., lambda o: False) is None
    g = lambda x, z: max(z-5, 0)*.5; W = pavements([dict(k='minor', br=False, w=6., p=[0, 0, 100, 0], sw=(1.5, 1.5))]); a = steps(LineString([(50, 0), (50, 15)]), C, W, g); assert len(a) == 1 and abs(a[0].length-10.4) < .1, a
    print('clearway ok')
