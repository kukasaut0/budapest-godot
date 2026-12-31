"""Azerbaijani embassy, Eötvös street: see measures/azeri.json. Extra: the glazed oriel over the gate"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('azeri', 1783323); h.build(); T = (.80, .63, .55); GLASS = (.16, .18, .21); F = (.22, .17, .14)
f = h.front['1']; o = f.out(3.4)
f.bar(2.3, 4.5, 5.7, 6.2, T, o+.35, o); f.bar(1.9, 4.9, 6.2, 6.7, T, o+.65, o)      # corbel
f.bar(1.7, 5.1, 6.7, 7.5, T, o+.95, o)                                              # parapet of the oriel
f.bar(1.9, 4.9, 7.5, 10.2, GLASS, o+.75, o)
for u in (1.9, 2.7, 3.4, 4.1, 4.9): f.bar(u-.11, u+.11, 7.5, 10.2, T, o+.86, o)
f.bar(1.9, 4.9, 9.5, 9.62, F, o+.79, o)
f.bar(1.7, 5.1, 10.2, 10.7, T, o+.98, o)
f.bar(2.4, 4.4, 10.7, 11.7, GLASS, o+.45, o)
h.save()
