"""For the two checks: masts, signals and the like beside a raised track stand on its embankment, so their height over the ground must fit the height of that track."""
import json
import numpy as np, shapely
from shapely.strtree import STRtree
import flyovers
ON_BANK = ('tpole', 'catmast', 'railsig', 'raildwarf', 'buffer', 'kmstone')


def on_bank(k, p, up):
    """k kinds, p points, up height over the ground -> True where a thing stands as high as a raised track within 4 m"""
    fly = [(shapely.LineString(f['p']), f) for f in json.load(open(flyovers.FILE)) if f['f'] == 'l']; t = STRtree([l for l, _ in fly]); r = np.zeros(len(k), bool)
    for i in np.flatnonzero(np.isin(k, ON_BANK) & (np.asarray(up) > 1)):
        for j in t.query(p[i], predicate='dwithin', distance=4):
            l, f = fly[j]; s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(f['p']), axis=0).T))]); r[i] |= abs(np.interp(l.project(p[i]), s, f['o'])-up[i]) < .6
    return r


def isles():
    """tree of the raised traffic islands: a lamp on one does not stand in the carriageway"""
    import json, shapely
    from blocks import MAP, proj
    E = json.loads((MAP/'g.json').read_text())['elements']
    return shapely.STRtree([shapely.Polygon([proj(p['lat'], p['lon']) for p in e['geometry']]).buffer(.3) for e in E if e['type'] == 'way' and e['tags'].get('area:highway') == 'traffic_island' and len(e['geometry']) > 3])
