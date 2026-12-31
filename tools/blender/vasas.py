"""Ironworkers' union house, Magdolna street: see measures/vasas.json. Extras: stone balustrade, green spandrels, frieze rosettes"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('vasas', 246666453); h.build(); S = (.66, .64, .59); G = (.45, .52, .38); D = (.30, .24, .18)
f = h.front['0']; o = f.out(1.)
for i in range(7):
    u = 25.1+2.68*i; f.bar(u-.9, u+.9, 13.85, 14.65, G, o+.14, o); f.bar(u-.6, u+.6, 14.05, 14.45, S, o+.2, o+.14)
for e, f in h.front.items():
    o = f.out(1.); f.bar(0, f.L, 6.7, 6.85, S, o+.95, o); f.rail(0, f.L, 6.85, .85, .85, S)
    n = int(f.L/2.7)
    for i in range(n):
        u = f.L/n*(i+.5)
        f.bar(u-.45, u+.45, 19.05, 19.75, D, o+.18, o); f.bar(u-.22, u+.22, 19.2, 19.6, S, o+.26, o+.18)
h.save()
