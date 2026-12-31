"""Statistics Office (Keleti Karoly street): see measures/ksh.json. Extras: the corner pavilion's attic, its two pinnacles, the loggia balustrade"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('ksh', 6888243); h.build(); T = (.90, .89, .85); W = (.84, .80, .66); DARK = (.07, .09, .11)
f = h.front['3']; o = .3; H = 26.16
f.bar(4.6, 18.4, H, 29.6, W, o, -.25)
for u in (8.4, 11.0, 12.9, 15.6):
    f.bar(u-.66, u+.66, 26.5, 29.0, T, o+.1, o); f.bar(u-.5, u+.5, 26.65, 28.8, DARK, o+.13, o+.1); f.bar(u-.04, u+.04, 26.65, 28.8, T, o+.16, o+.13)
for u in (5.2, 6.7, 17.0): f.bar(u-.3, u+.3, 26.4, 29.3, T, o+.22, o)
f.bar(4.2, 18.8, 29.6, 30.1, T, o+.5, -.25); f.rail(4.6, 18.4, 30.1, 1.0, .05, T)
for u in (5.1, 17.9): f.bar(u-.45, u+.45, 30.1, 31.6, T, o+.15, o-.45); f.bar(u-.25, u+.25, 31.6, 33.2, T, o, o-.3); f.bar(u-.1, u+.1, 33.2, 34.0, T, o-.08, o-.22)
f.rail(5.2, 19.0, 11.0, 1.2, .5, T); f.rail(21.0, f.L-.3, 9.9, 1.1, .3, T)
h.save()
