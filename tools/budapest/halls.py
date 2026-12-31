"""Gable walls of old brick halls (landuse.OLD and other halls of brick): the wall rises above the roof under a coping of red sheet metal, its middle once more, with a
round window, after a photograph of the machine works in Csepel. Mapped: outline. Guessed: that a hall of brick with a pointed roof has such gables. Called by build_data.py."""
import math, numpy as np
from shapely.geometry import Point
import wekerle
from kit import Kit, Front
COPING, GLASS, IRON = (.52, .20, .17), (.20, .25, .28), (.24, .23, .22)


def wall(k, f, S, y0, up, e0, e1, col, cap):      # a wall over the profile S = [(u, height)], up metres higher, from depth e0 to e1, with a coping
    for (u0, h0), (u1, h1) in zip(S, S[1:]):
        if u1-u0 < .02: continue
        a, b = h0+up, h1+up
        for e in (e0, e1): k.quad(f(u0, y0, e), f(u1, y0, e), f(u1, b, e), f(u0, a, e), col)
        for q0, q1 in ((0., .10),): k.quad(f(u0, a+q1, e0-.06), f(u1, b+q1, e0-.06), f(u1, b+q1, e1+.08), f(u0, a+q1, e1+.08), cap); [k.quad(f(u0, a-.04, e), f(u1, b-.04, e), f(u1, b+q1, e), f(u0, a+q1, e), cap) for e in (e0-.06, e1+.08)]
    for u, h in (S[0], S[-1]): k.quad(f(u, y0, e0), f(u, y0, e1), f(u, h+up, e1), f(u, h+up, e0), col)
def build(g):
    k = Kit(g); roof = g['roof_v']; n = t0 = 0; t0 = len(k.sink.v)
    for it, r in zip(g['kept'], g['rec']):
        if r['s'] != 6 or r.get('bm') != 'brick' or r['part'] or r['m'] or not r.get('gn') or r['a'] < 90 or not r.get('c'): continue
        P = it['g']; m = sum(r['c'])/3; col = tuple(float(min(max((v*.80+m*.20)*1.06, 0), 1)) for v in r['c'])
        for f, S in wekerle.ends(k, r, roof):
            if P.contains(Point(f(f.L/2, 0, .3)[::2])): f, S = Front(f(f.L, 0, 0)[::2], -f.d, f.L, f.y), [(f.L-u, h) for u, h in S][::-1]
            top = max(h for _, h in S)
            if f.L < 6 or top < .8: continue
            wall(k, f, S, -.05, .42, -.30, .05, col, COPING); u = next(u for u, h in S if h == top); w = min(max(f.L*.11, .9), 1.7); lo = float(np.interp(u-w, *zip(*S))); hi = top+1.05
            C = [(u-w, hi-.45), (u, hi+.25), (u+w, hi-.45)]; wall(k, f, C, max(lo-1.6, -1.2), 0., -.36, .17, col, COPING); R = min(.55, w*.42); y = (max(lo-1.6, -1.2)+hi)/2+.2; ring = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2*math.pi, 15)]
            for (a, b), (c, d) in zip(ring, ring[1:]):
                k.tri(f(u, y, .19), f(u+R*a, y+R*b, .19), f(u+R*c, y+R*d, .19), GLASS); k.quad(f(u+R*a, y+R*b, .20), f(u+R*c, y+R*d, .20), f(u+(R+.16)*c, y+(R+.16)*d, .20), f(u+(R+.16)*a, y+(R+.16)*b, .20), tuple(v*.82 for v in col))
            for a, b, c, d in ((-R, -.02, R, .02), (-.02, -R, .02, R)): k.panel(f, u+a, u+c, y+b, y+d, .205, IRON)
            n += 1
    if n: print('gables of brick halls', n, 'tris', (len(k.sink.v)-t0)//3)
