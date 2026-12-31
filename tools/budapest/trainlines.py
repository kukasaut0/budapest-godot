"""Mapped train lines (relations route=train with ways in order and stops) from the city's map file -> ../budapest_source/gtfs/trains.pkl; run once per map snapshot, read by lines.py.
One way for each line and direction: the one with the most stops inside the file. Special ways of single trains (night trains, foreign trains) are left out."""
import math, pickle, re, sys
from collections import defaultdict
import osmium
import blocks, timetable
PBF = timetable.SRC.parent/'city'/'budapest-2026-12-19.osm.pbf'


class Relations(osmium.SimpleHandler):
    def __init__(s): super().__init__(); s.R = []
    def relation(s, r):
        t = dict(r.tags)
        if t.get('type') == 'route' and t.get('route') == 'train' and re.fullmatch(r'(S|G|Z|IR|IC)\d+[A-Z]?', t.get('ref', '')): s.R.append((t['ref'], t.get('from', ''), t.get('to', ''), [(m.type, m.ref, m.role) for m in r.members]))
class Shapes(osmium.SimpleHandler):
    def __init__(s, ways, nodes): super().__init__(); s.need, s.stops, s.W, s.N = ways, nodes, {}, {}
    def node(s, n):
        if n.id in s.stops: s.N[n.id] = (n.tags.get('name', ''), n.location.lat, n.location.lon)
    def way(s, w):
        if w.id in s.need: s.W[w.id] = [(n.lat, n.lon) for n in w.nodes if n.location.valid()]


def chain(ways):      # ways in the order of the relation, turned so that they meet
    out = []
    for i, w in enumerate(ways):
        w = [blocks.proj(*p) for p in w]
        if len(w) < 2: continue
        if not out:
            n = next(([blocks.proj(*p) for p in v] for v in ways[i+1:] if len(v) > 1), None)
            if n and min(math.dist(w[0], n[0]), math.dist(w[0], n[-1])) < min(math.dist(w[-1], n[0]), math.dist(w[-1], n[-1])): w.reverse()
            out = [w]; continue
        e = out[-1][-1]
        if math.dist(e, w[-1]) < math.dist(e, w[0]): w.reverse()
        if math.dist(e, w[0]) < 60: out[-1] += w[1:] if math.dist(e, w[0]) < .1 else w
        else: out.append(w)
    return max(out, key=lambda c: sum(math.dist(a, b) for a, b in zip(c, c[1:]))) if out else []


def main():
    r = Relations(); r.apply_file(str(PBF)); s = Shapes({m[1] for q in r.R for m in q[3] if m[0] == 'w'}, {m[1] for q in r.R for m in q[3] if m[0] == 'n'}); s.apply_file(str(PBF), locations=True); best = {}
    for ref, a, b, mem in r.R:
        c = chain([s.W[m[1]] for m in mem if m[0] == 'w' and 'platform' not in m[2] and m[1] in s.W]); st = [s.N[m[1]] for m in mem if m[0] == 'n' and 'stop' in m[2] and m[1] in s.N]
        if len(c) < 5: continue
        near = [(n, *blocks.proj(la, lo)) for n, la, lo in st]; L = sum(math.dist(p, q) for p, q in zip(c, c[1:])); d = 'out' if 'Budapest' in a or 'Kispest' in a and 'Budapest' not in b else 'in'; k = (ref, d, 'Kelenföld' in a+b and ref[0] == 'G')
        if k not in best or (len(near), L) > best[k][0]: best[k] = ((len(near), L), dict(line=ref, dir=d, a=a, b=b, way=c, stops=near))
    out = [v for _, v in sorted(best.values(), key=lambda v: (v[1]['line'], v[1]['dir']))]; pickle.dump(out, open(timetable.SRC/'trains.pkl', 'wb'))
    for v in out: print(v['line'], v['dir'], v['a'], '>', v['b'], 'stops', len(v['stops']), 'km', round(sum(math.dist(p, q) for p, q in zip(v['way'], v['way'][1:]))/1000, 1))


if __name__ == '__main__': main()
