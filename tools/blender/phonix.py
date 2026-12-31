"""Phoenix and Turul blocks: see measures/phonix.json. Extras: the two-storey stone portal across the joint of the first two walls (no lettering)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('phonix', 1786360); h.build(); T = (.66, .61, .52); LIGHT = (.76, .73, .66); IRON = (.08, .08, .09)
for e, a, b, up, mid in (('4', 0., 5.7, (2.4, 5.3), (1.2, 3.6)), ('5', 19.4, 25.1, (19.8, 22.7), (21.5, 23.9))):
    f = h.front[e]; o = f.out((a+b)/2)
    for u in (*up, a+.05 if e == '4' else b-.05): f.bar(u-.3, u+.3, 0, 8.0, LIGHT, o+.25, o); f.bar(u-.4, u+.4, 7.4, 8.0, T, o+.34, o)
    for u in (*up, a+.05 if e == '4' else b-.05): f.bar(u-.25, u+.25, 8.9, 11.2, LIGHT, o+.2, o)
    f.bar(a, b, 3.35, 3.65, T, o+.55, o); f.bar(a, b, 8.0, 8.5, T, o+.35, o); f.bar(a, b, 8.5, 8.85, T, o+.7, o); f.bar(a, b, 11.2, 11.65, T, o+.55, o)
    for i in range(10):      # half the pediment
        u0, u1 = a+(b-a)*i/10, a+(b-a)*(i+1)/10; y = 11.65+1.45*((i+1)/10 if e == '5' else 1-i/10)
        f.bar(u0, u1, 11.65, y-.2, LIGHT, o+.2, o); f.bar(u0, u1, y-.2, y, T, o+.5, o)
    for u in mid:
        for k in range(9): f.bar(u-.9+k*.225-.02, u-.9+k*.225+.02, 3.65, 4.7, IRON, o+.5, o+.46)
        f.bar(u-.95, u+.95, 4.68, 4.76, IRON, o+.52, o+.44)
h.save()
