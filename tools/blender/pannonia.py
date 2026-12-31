"""Pannonia school: see measures/pannonia.json. Extras: the piers and hoods of the window groups, slits in the gables, the parapet of the entrance wing"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('pannonia', 135339783); h.build(); T = (.91, .91, .87); DARK = (.07, .09, .11)
for e, f in h.front.items():
    for c, n, a, b in f.m.get('groups', []):
        o = f.out(c); half = .775*n
        for i in range(n+1): u = c-half+1.55*i; f.bar(u-.16, u+.16, a, b+.2, T, o+.09, o); f.bar(u-.2, u+.2, b-.2, b+.2, T, o+.17, o)
        f.bar(c-half-.3, c+half+.3, b+.2, b+.38, T, o+.32, o); f.bar(c-half-.25, c+half+.25, a-.15, a, T, o+.22, o)
    for g in f.m.get('gables', []):
        if g['from'] < 20: continue
        c = (g['u0']+g['u1'])/2
        for i in range(-2, 3): f.bar(c+.55*i-.09, c+.55*i+.09, 21.3, 22.7-.25*abs(i), DARK, .12, .06)
f = h.front['0']; f.bar(5.6, 17.4, 7.15, 8.8, (.86, .87, .82), .3, 0.); f.bar(5.5, 17.5, 8.8, 8.98, (.35, .38, .40), .38, 0.)
for u in (7.6, 10.2, 13.6, 16.0): f.bar(u-.8, u+.8, 7.55, 8.25, T, .34, .3)
h.save()
