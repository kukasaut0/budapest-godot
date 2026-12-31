"""Esterházy palace, Pollack Mihály square: see measures/esterhazy.json. Extras: corner quoins, the portico with its balcony"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('esterhazy', 106080686); h.build(); T = (.78, .68, .55)
for e, f in h.front.items():
    o = f.out(1.)
    for i in range(int((13.4-2.1)/.55)):
        y = 2.1+i*.55; w = 1.3 if i % 2 else .85
        for a, b in ((0, w), (f.L-w, f.L)): f.bar(a, b, y, y+.48, T, o+.14, o)
f = h.front['11']; o = f.out(30.)
for u in (28.3, 32.4): f.bar(u-.55, u+.55, 0, 1.9, T, o+1.5, o); f.bar(u-.33, u+.33, 1.9, 6.1, T, o+1.35, o+.7); f.bar(u-.48, u+.48, 6.1, 6.5, T, o+1.45, o)
f.bar(27.6, 33.2, 6.5, 7.2, T, o+1.6, o); f.rail(27.6, 33.2, 7.2, 1.0, 1.45, T)
h.save()
