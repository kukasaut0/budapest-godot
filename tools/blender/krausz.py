"""Krausz palota, Andrássy út 12 (Quittner, 1884), after a straightened photograph; the side streets take over its rhythm.
Everything the kit knows is in measures/krausz.json; here: the porch with paired columns, its round windows, the statues of the attic corners."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
from classical import statue

h = House('krausz', 3508343); h.build(); f = h.front['1']; T = h.style['trim']
f.bar(14.8, 27.2, 5.35, 6.39, T, 1.15); f.bar(14.7, 27.3, 6.05, 6.25, T, 1.32, 1.15)                   # the beam on the columns
for u in (15.25, 16.0, 18.6, 19.35, 22.55, 23.3, 25.95, 26.75):
    f.bar(u-.37, u+.37, -1.5, 1.0, mix(T, .9), 1.25, .3); p = f(u, 0, .82); lathe((p[0], p[2]), [(.34, 1.0), (.34, 1.15), (.29, 1.3), (.28, 1.4), (.25, 4.85), (.28, 4.9), (.35, 5.2)], 12, T); box((p[0], p[2]), f.d, 5.2, 5.35, .74, .74, T)
for u in (17.2, 24.4):                                                                                 # the round windows over the side doors
    for r, z, c in ((.72, .16, T), (.5, .19, GLASS)):
        for j in range(16): a, b = (math.pi*2*(j+k)/16 for k in (0, 1)); q = lambda t: f(u+r*math.cos(t), 4.1+r*math.sin(t), z); quad(f(u, 4.1, z), q(a), q(b), q(b), c, f.O)
for u in (1.1, 7.6, 33.5, 40.0): p = f(u, 0, .5); f.bar(u-.45, u+.45, 16.25, 16.6, T, .75, .22); statue((p[0], p[2]), 16.6, 1.15, T)      # figures before the attic
h.save()
