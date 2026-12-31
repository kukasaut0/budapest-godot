"""Blocks of flats made of concrete panels in the core. Outside it build_data.py knows housing estates from the land use; the core's own map has none.
Taken are plain flat-roofed blocks of five storeys or more, dated 1956-95 or guessed later than 1944 (ages.py), touching no old house, on open ground
(under a quarter built over within 90 m) or ten storeys high. Checked against Szigony utca, Vizafogo, Obuda centre and Angyalfold."""
import json
import numpy as np, shapely
from shapely.strtree import STRtree
import ages


def mark(rec, hand):
    """sets pn = 1; hand: an area that stays as it was made"""
    A = json.loads(ages.FILE.read_text()); P = np.array([p if p.is_valid else p.buffer(0) for p in (shapely.Polygon(np.reshape(b['r'][0], (-1, 2)), [np.reshape(h, (-1, 2)) for h in b['r'][1:]]) for b in rec)], object); T = STRtree(P); n = 0
    for b, p in zip(rec, P):
        if 'pn' in b or b['s'] or b['part'] or b['shape'] != 'flat' or (b['f'] or 0) < 4.5 or b['a'] <= 150 or b['t'] not in ('yes', 'residential', 'apartments', 'dormitory'): continue
        if not (1955 < b['yr'] < 1996 if b['yr'] else A.get(str(b['id']), 2) == 2) or b['buda'] and b['f'] < 8.5 or hand.intersects(p): continue
        if any(rec[j]['s'] == 1 or rec[j]['part'] or rec[j]['shape'] != 'flat' and (rec[j]['f'] or 0) >= 3 for j in T.query(p, predicate='dwithin', distance=1.) if rec[j] is not b): continue
        c = p.centroid.buffer(90)
        if b['f'] < 9.5 and shapely.area(shapely.intersection(P[T.query(c)], c)).sum() > .24*c.area: continue
        b['pn'] = 1; n += 1
    print('blocks made of panels in the core', n)
