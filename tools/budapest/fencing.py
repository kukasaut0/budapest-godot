"""What fences and walls are made of. Called by streets.py. Mapped: where they run, their height for 1,400 and their kind for 1,900 of 59,000. Guessed for the others, from
what they enclose: wire mesh between gardens, concrete panels and wire round industry and railways, welded mesh round schools and sports grounds, iron and low walls along
streets; a whole straight stretch is of one kind. Kinds of fence.gdshader: 0 iron bars 1 wall 2 hedge 3 wooden slats 4 guard rail 5 wire mesh 6 welded mesh panels
7 concrete panels 8 noise barrier 9 iron bars with a sheet behind them 10 steel louvres 11 row of vines (fields.py) 12 pillars, set up by streets.py; the fraction (0-0.9) chooses colour or stone."""
import json, math, numpy as np, shapely
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree
TYPE = dict(chain_link=5, wire=5, net=5, electric=5, barbed_wire=5, metal=0, bars=0, railing=0, steel=0, iron=0, panel=6, metal_panel=6, wire_mesh=6, concrete=7, wood=3, pole=3, split_rail=3, wooden=3, hedge=2, brick=1, stone=1)
THICK = {1: .16, 2: .4, 7: .05, 8: .07, 11: .24}      # half of it, in metres; the others are thin
AREA = dict(industrial='work', railway='work', garages='work', military='work', port='work', depot='work', construction='work', landfill='work', allotments='plots', cemetery='grave', education='school', religious='grave')
LEISURE = dict(pitch='school', sports_centre='school', playground='school', track='school', park='park', garden='park', dog_park='school', stadium='school')


def dice(*q): return (hash(tuple(int(v) for v in q))*2654435761 % 2**32 >> 7) % 1000/1000.

# front fences of family houses, after photographs of streets in the outer districts: (kind between the pillars, whole height, height of the low wall, pillars?)
FRONTS = ((0, 1.5, .5, 1), (0, 1.6, .65, 1), (0, 1.45, .45, 1), (0, 1.7, .85, 1), (9, 1.6, .7, 1), (9, 1.7, .5, 1), (3, 1.55, .45, 1), (3, 1.6, .5, 1), (10, 1.6, .4, 1), (6, 1.5, .4, 0), (0, 1.4, 0, 0), (2, 1.5, 0, 0), (3, 1.4, 0, 0), (5, 1.4, 0, 0), (6, 1.5, 0, 0), (1, 1.8, 0, 1))
def front(n):
    """(kind, height, height of the low wall, stone of wall and pillars or None) for a number that belongs to the house"""
    k, high, low, pil = FRONTS[n % len(FRONTS)]; m = n//17 % 20; return k, high, low, (.03 if m < 5 else .06 if m < 9 else .15 if m < 13 else .35 if m < 16 else .55) if pil or low else None, pil      # render in two tints, brick, stone, concrete


class Kinds:
    def __init__(s, g, source, roads, lines):
        E = [e for e in json.load(open(source/'u.json'))['elements'] if e['type'] != 'node'] if (source/'u.json').exists() else []; P, s.k = [], []
        for e in E:
            t = e['tags']; k = AREA.get(t.get('landuse')) or LEISURE.get(t.get('leisure')) or ('school' if t.get('amenity') in ('school', 'kindergarten', 'college') else None)
            if not k: continue
            p = g['rel_poly'](e) if e['type'] == 'relation' else g['way_poly'](e)
            if p is not None and not p.is_empty: P.append(p); s.k.append(k)
        s.P, s.t = np.array(P, object), STRtree(P); s.lines = [(l, r['w']/2) for l, r in zip(lines, roads) if r['k'] != 'tram' and not r['br']]; s.lt = STRtree([l for l, _ in s.lines])
        s.low = STRtree([p for p, b in zip(g['G'], g['rec']) if b.get('hs') or (b['f'] or 1) < 3 and 45 < b['a'] < 420]); s.km = np.zeros(13)
    def area(s, p):
        i = s.t.query(p, predicate='dwithin', distance=4.) if len(s.P) else (); return s.k[min(i, key=lambda j: s.P[j].area)] if len(i) else None
    def street(s, p): return any(s.lines[i][0].distance(p) < s.lines[i][1]+6.5 for i in s.lt.query(p, predicate='dwithin', distance=16.))
    def guess(s, p, i, n):
        r, v = dice(i, n), dice(n, i, 7); a = s.area(p); house = len(s.low.query(p, predicate='dwithin', distance=16.)) > 0; q = dice(i, 3)      # q: the same for the whole fence
        if a == 'work': return (7, 2.1) if q < .42 else (5, 2.) if q < .8 else (6, 1.9)
        if a == 'plots': return (5, 1.5) if r < .8 else (3, 1.4)
        if a == 'school': return (6, 1.9) if q < .55 else (5, 2.) if q < .85 else (0, 1.6)
        if a == 'grave': return (0, 1.6) if q < .6 else (5, 1.7)
        if not house: return (0, 1.05) if q < .7 else (6, 1.2)      # round the greens of housing estates
        if s.street(p): return -1, int(q*99991)
        return (5, 1.5) if r < .62 else (6, 1.5) if r < .76 else (3, 1.6) if r < .86 else (7, 1.8) if r < .93 else (0, 1.4)
    def pieces(s, l, t, i, high):
        """[(line, kind with its fraction, height)] of one mapped fence"""
        b, f = t.get('barrier'), (t.get('fence_type') or t.get('wall') or t.get('material') or '').split(';')[0]; q = dice(i, 5)
        if b == 'hedge': return [(l, 2.05, high or 1.5)]
        if b == 'fence' and f in TYPE: k = TYPE[f]; return [(l, k+.05+.1*int(q*8.99), high or {7: 2., 5: 1.7, 6: 1.7}.get(k, 1.5))]
        if f == 'noise_barrier': return [(l, 8.05+.1*int(q*8.99), min(high or 3.2, 6))]
        if b != 'fence':
            v = dict(brick=.15, stone=.35, dry_stone=.35, castle_wall=.35, gabion=.35, concrete=.55, reinforced_concrete=.55).get(f)
            if v is None: v = (.35 if q < .5 else .55) if b == 'retaining_wall' else .35 if b == 'city_wall' or q > .78 else .15 if q > .66 else .55 if q > .56 else 0.
            return [(l, 1+v, min(high or 1.9, 6))]
        c = np.array(l.coords)[:, :2]; d = np.diff(c, axis=0); a = np.arctan2(*d.T); turn = np.abs((np.diff(a)+math.pi) % (2*math.pi)-math.pi); cut = [0, *(np.flatnonzero(turn > .6)+1), len(c)-1]; out = []
        for n, (u, w) in enumerate(zip(cut, cut[1:])):
            m = LineString(c[u:w+1]); k, h = s.guess(m.interpolate(.5, True), i, n)
            if k < 0:      # in front of a house
                k, h, low, stuff, pil = front(h); h = high or h
                if low: out.append((m, 1+stuff, low))
                if pil: out.append((m, 12+stuff, h+.12))
                if k == 1: out.append((m, 1+stuff, h)); s.km[1] += m.length/1000; continue
            out.append((m, k+.05+.1*int(dice(i, n, 9)*8.99), high or h)); s.km[k] += m.length/1000
        return out
