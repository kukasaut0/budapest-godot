"""How bumpy are the roads: the drawn ground every 2 m along each road of the core (not bridges), compared with a smooth line through it.
  python bumps.py [part of a street name]      worst streets; with a name, that street's profile every 10 m
A bump is a place where the surface is over 0.2 m off the parabola fitted through the 30 m to each side."""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np, shapely
NAME = sys.argv[1] if len(sys.argv) > 1 else None
if __name__ == '__main__':      # check.py imports this with its own folders
    ROOT = Path(__file__).resolve().parents[2]; sys.argv = [sys.argv[0], str(ROOT.parent/"budapest_source/osm"), str(ROOT/"data")]
import drape, citymap
OUT = Path(__file__).resolve().parents[2]/'data'; STEP, REACH, OFF = 2., 15, .2


def measure():
    g = drape.Ground(citymap.hgt, citymap.x0, citymap.z0, citymap.CELL); out = []
    for l, r in zip(citymap.lines, citymap.roads):
        if r['br'] or l.length < 2*REACH*STEP or r['k'] == 'tram': continue
        s = np.arange(0, l.length, STEP); c = shapely.get_coordinates(shapely.line_interpolate_point(l, s)); h = g.at(c)
        t = np.arange(-REACH, REACH+1)*STEP; fit = np.linalg.pinv(np.stack([np.ones_like(t), t, t*t], 1))[0]
        w = np.lib.stride_tricks.sliding_window_view(h, len(t)); e = np.zeros_like(h); e[REACH:-REACH] = h[REACH:-REACH]-w@fit
        out.append((r, c, s, h, e))
    return out


if __name__ == '__main__':
    M = measure(); tot = sum(len(s) for _, _, s, _, _ in M); bad = sum(int((np.abs(e) > OFF).sum()) for *_, e in M)
    print(f'{tot*STEP/1000:.0f} km of road measured, bumpy {bad*STEP/1000:.1f} km ({100*bad/tot:.1f} %), over 0.5 m {sum(int((np.abs(e) > .5).sum()) for *_, e in M)*STEP/1000:.2f} km')
    by = defaultdict(lambda: [0, 0, 0.])
    for r, c, s, h, e in M: a = by[r['n']]; a[0] += int((np.abs(e) > OFF).sum())*STEP; a[1] += len(s)*STEP; a[2] = max(a[2], float(np.abs(e).max()))
    for n, (b, t, m) in sorted(by.items(), key=lambda q: -q[1][0])[:12]: print(f'{b:6.0f} of {t:6.0f} m, most {m:.1f} m  {n}')
    if NAME:
        r, c, s, h, e = max((q for q in M if NAME in q[0]['n']), key=lambda q: len(q[2])); print(r['n'], ' '.join(f'{v:.1f}' for v in h[::5]))
