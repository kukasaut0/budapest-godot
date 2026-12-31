"""Pallavicini palace (Andrassy avenue): see measures/pallavicini.json. Extras: loggia doors, balustrades between the arches, the crest"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('pallavicini', 258049106); h.build(); T = (.87, .82, .72); DARK = (.07, .08, .10); FR = (.20, .13, .10)
for e, f in h.front.items():
    o = f.out(1.)
    for r in f.m['rows']:
        if r['name'] == 'piano arch':
            for u in r['u']:
                f.bar(u-.58, u+.58, 5.9, 7.15, FR, o-.17, o-.21); f.bar(u-.48, u+.48, 5.9, 7.05, DARK, o-.15, o-.17)
                f.rail(u-r['w']/2, u+r['w']/2, 4.95, 1.0, .1, T)
f = h.front['12']; c = f.L/2
f.bar(c-2.0, c+2.0, 11.6, 12.1, T, .15, -.25); f.bar(c-1.0, c+1.0, 12.1, 12.8, T, .1, -.2); f.bar(c-.45, c+.45, 12.8, 13.5, T, .08, -.18)
h.save()
