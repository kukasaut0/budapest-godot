"""Dandár baths: see measures/dandar.json. Extras: stepped brick piers, stone diamonds, entrance steps, roof urns"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('dandar', 251047740); h.build(); f = h.front['0']; o = f.out(20.)
B = (.28, .13, .11); C = (.40, .21, .17); S = (.66, .60, .52); D = (.07, .06, .06)
for u in (8.9, 13.0, 17.3, 21.3, 25.4, 30.2, 35.2):
    f.bar(u-.75, u+.75, 3.2, 16.6, C, o+.22, o); f.bar(u-.4, u+.4, 3.2, 16.6, B, o+.42, o+.22)
    for i in range(24): y = 3.3+i*.55; f.bar(u-.55, u+.55, y, y+.2, B, o+.36, o+.22)
for u in (10.7, 15.2, 19.4, 23.2, 27.6, 32.8):
    for k, (w, y) in enumerate(((.12, 8.65), (.3, 8.85), (.12, 9.05))): f.bar(u-w, u+w, y, y+.2, S, o+.07, o)
for k in range(5): f.bar(40.4+k*.12, 44.0-k*.12, k*.24, (k+1)*.24, S, o+1.3-k*.25, o)
for u in (17.7, 22.0, 26.4):
    for w, a, b in ((.7, 17.2, 17.6), (.45, 17.6, 18.3), (.2, 18.3, 19.0)): f.bar(u-w, u+w, a, b, D, o+.2, o-.3)
h.save()
