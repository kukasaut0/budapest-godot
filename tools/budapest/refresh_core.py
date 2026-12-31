"""Makes ../budapest_source/osm/b2.json (the houses at the edges of the inner city's own map) from the map of the whole city, city/osm/b.json:
   refresh_core.py
The first b2.json was half a year older than the rest: storeys, heights and some 240 houses were missing. It is kept as b2_2026-06.json."""
import json, shutil
from pathlib import Path
import blocks
SRC = Path(__file__).resolve().parents[3]/'budapest_source'/'osm'; X0, X1, Z0, Z1 = -9777-300, 2482+300, -4174-300, 2838+300
read = lambda p: json.loads(p.read_text())['elements']; key = lambda e: (e['type'], e['id'])
def points(e): return [p for g in ([e['geometry']] if e.get('geometry') else [m['geometry'] for m in e.get('members', []) if m.get('geometry')]) for p in g if p]
def main():
    old, city = SRC/'b2.json', json.loads((blocks.MAP/'b.json').read_text()); keep = SRC/'b2_2026-06.json'
    if not keep.exists(): shutil.copy2(old, keep)
    have = {key(e) for f in ('b', 'br') for e in read(SRC/f'{f}.json')}; was = {key(e): e for e in read(keep)}; out = []
    for e in city['elements']:
        if key(e) in have: continue
        q = [blocks.proj(p['lat'], p['lon']) for p in points(e)]
        if q and any(X0 < x < X1 and Z0 < z < Z1 for x, z in q): out.append(e)
    now = {key(e) for e in out}; old.write_text(json.dumps({'source': city.get('source'), 'elements': out}))
    print(f"b2.json from {city.get('source')}: {len(out)} (before {len(was)}); new {len(now-was.keys())}, gone {len(was.keys()-now)}, other tags {sum(e['tags'] != was[key(e)]['tags'] for e in out if key(e) in was)}")
if __name__ == '__main__': main()
