"""One network of cars and trams for the whole city -> city/traffic.json: the core and all built blocks, joined where their streets were cut.
  python citytraffic.py      after the core has been baked (which writes the core's own network) and after blocks.py"""
import json, sys, time
import levelcross, waiting
import numpy as np, shapely
from shapely.strtree import STRtree
import blocks, boats, cyclepaths, lines, linesigns, traffic, trafficlights
JOIN = .6      # metres; the core rounds street points a little differently from the blocks


def city():
    """all streets and tracks of the core and the blocks, joined at the borders; the house outlines"""
    D = blocks.DATA; dirs = [D]+sorted(p.parent for p in (D/'blocks').glob('*/roads.json')); roads, walls, ends = [], [], []
    for d in dirs:
        r = json.loads((d/'roads.json').read_text())+json.loads((d/'rails.json').read_text()); box = np.array(json.loads((d/'meta.json').read_text()).get('world') or [blocks.CX0, blocks.CZ0, blocks.CX1, blocks.CZ1])
        for q in r:
            for k in (0, len(q['p'])-2):
                x, z = q['p'][k], q['p'][k+1]
                if min(abs(x-box[0]), abs(x-box[2]), abs(z-box[1]), abs(z-box[3])) < 1: ends.append((q, k, x, z))
        roads += r; walls += [shapely.Polygon(np.reshape(b['r'][0], (-1, 2))) for b in json.loads((d/'buildings.json').read_text()) if len(b['r'][0]) >= 8]
    pt = shapely.points([e[2:] for e in ends]); tree = STRtree(pt); a, b = tree.query(pt, predicate='dwithin', distance=JOIN); first = np.arange(len(ends)); np.minimum.at(first, a, b); joined = 0
    for i, (q, k, x, z) in enumerate(ends):
        j = first[first[i]]; joined += j != i; q['p'][k], q['p'][k+1] = ends[j][2], ends[j][3]
    return dirs, roads, walls, joined
def main():
    t0 = time.time(); D = blocks.DATA; dirs, roads, walls, joined = city()
    old = json.loads((D/'traffic.json').read_text()); sig, stops = traffic.points(json.loads((blocks.MAP/'f.json').read_text())['elements'], blocks.proj)
    for t in old['trams']:      # halts that szechenyi.py found for the hill railways
        if t.get('k'): l = shapely.LineString(np.reshape(t['p'], (-1, 3))[:, [0, 2]]); stops += [l.interpolate(v) for v in t['s'] if not any(l.interpolate(v).dwithin(q, 20) for q in stops)]
    roads, at = trafficlights.split(roads, sig); S = lines.Streets(roads, blocks.proj); net, _, find = traffic.network(roads, STRtree(walls), sig, stops, S.pieces())
    # the trains that run on hill railways: 1 Children's Railway, 2 cogwheel
    rail = [(e['tags'], shapely.LineString([blocks.proj(p['lat'], p['lon']) for p in e['geometry']])) for e in json.loads((blocks.MAP/'r.json').read_text())['elements'] if e['tags'].get('railway') in ('narrow_gauge', 'light_rail')]
    small, rack = shapely.union_all([g for t, g in rail if t['railway'] == 'narrow_gauge']).buffer(4), shapely.union_all([g for t, g in rail if t.get('ref') == '260']).buffer(4)
    for t in net['trams']: l = shapely.LineString(np.reshape(t['p'], (-1, 3))[:, [0, 2]]); on = lambda a: l.intersection(a).length/l.length; t['k'] = 1 if on(small) > .6 else 2 if on(rack) > .2 else 0
    rails = lines.tracks(roads, blocks.MAP, blocks.proj, [t for t in net.pop('trams') if t['k'] == 1]); bus = S.lay(net['edges'], find); names = linesigns.draw([v['n'] for v in rails+bus], blocks.ROOT/'city'/'signs.png')
    for v in rails+bus: v['n'] = names[v['n']]
    print('bus lines', len(bus), 'trips', sum(len(v['t']) for v in bus), 'signs', len(names)); f = blocks.ROOT/'city'/'traffic.json'; ground = cyclepaths.Ground(dirs); trafficlights.tune(net, at); f.write_text(json.dumps(dict(net, cycles=cyclepaths.paths(ground, roads, blocks.MAP, blocks.proj), lights=trafficlights.place(dirs, roads, walls, net, blocks.MAP, blocks.proj, ground), stops=waiting.places(dirs, roads, walls, rails, bus, net['edges']), gates=levelcross.gates(net['edges'], rails, blocks.MAP, blocks.proj), lines=rails, buses=bus, boats=boats.lanes()), separators=(',', ':'))); print(f'{len(dirs)-1} blocks and the core, {joined} street ends joined, {f.stat().st_size/1e6:.1f} MB, {time.time()-t0:.0f} s')


if __name__ == '__main__': main()
