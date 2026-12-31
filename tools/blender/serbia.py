"""Serbian embassy, Dózsa György road: see measures/serbia.json. Extras: the raised tower top, the entrance canopy"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('serbia', 90444471); h.build(); f = h.front['20']; o = f.out(6.); W = (.74, .73, .70); T = (.82, .81, .78); I = (.09, .10, .09)
f.bar(4.1, 9.9, 8.4, 9.45, W, o+.45, o-.3); f.bar(4.0, 10.0, 9.45, 9.7, T, o+.6, o-.35); f.bar(5.5, 9.5, 8.4, 9.45, W, o+.65, o+.45)
for k, (a, b) in enumerate(((0.1, 1.7), (0.25, 1.55), (0.45, 1.35))): f.bar(a, b, 2.75+k*.12, 2.87+k*.12, I, o+1.3-k*.25, o)
for u in (.15, 1.65): f.bar(u-.03, u+.03, 0, 2.75, I, o+1.25, o+1.19)
h.save()
