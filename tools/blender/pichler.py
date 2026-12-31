"""Pichler house (St Stephen's square): see measures/pichler.json. Extras: the window groups' shafts, pointed hoods and parapets, the attic arcading, the balcony"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('pichler', 3226361); h.build(); T = (.74, .70, .62); SHADE = (.62, .58, .50)
for e, f in h.front.items():
    o = f.out(1.); k = f.L/29.2
    groups = [(1.9, 4.9), (7.2, 11.3), (12.2, 17.6), (18.4, 22.7), (24.7, 27.8)]
    for a, b in groups:
        a, b = a*k, b*k
        for u in (a, b): f.bar(u-.18, u+.18, 9.5, 20.3, T, o+.2, o)
        for y in (9.5, 14.0): f.bar(a, b, y, y+.55, T, o+.14, o); [f.bar(x-.05, x+.05, y+.08, y+.46, SHADE, o+.17, o+.14) for x in np.arange(a+.35, b-.2, .4)]
    for r in f.m['rows']:
        if r.get('head') == 'pointed':
            for u in r['u']:
                for i in range(5):
                    x = .62*(1-i/5); y = r['top']+.12+i*.16; f.bar(u-x, u-x+.14, y, y+.17, T, o+.16, o); f.bar(u+x-.14, u+x, y, y+.17, T, o+.16, o)
                f.bar(u-.08, u+.08, r['top']+.9, r['top']+1.3, T, o+.18, o)
    n = int(f.L/1.1)
    for i in range(n): u = (i+.5)*f.L/n; f.bar(u-.09, u+.09, 18.2, 19.7, T, o+.14, o); f.bar(u-.4, u+.4, 19.7, 19.95, T, o+.2, o)
f = h.front['1']; o = f.out(14.)
f.bar(11.5, 17.7, 9.2, 9.5, T, o+1.0, o); f.rail(11.5, 17.7, 9.5, 1.0, .85, T)
for u in (11.9, 13.7, 15.5, 17.3): f.bar(u-.15, u+.15, 8.5, 9.2, SHADE, o+.7, o); f.bar(u-.13, u+.13, 7.9, 8.5, SHADE, o+.35, o)
h.save()
