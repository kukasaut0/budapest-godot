"""Deutsch-Lewy-palota, corner of Andrássy út (edge 3) and Hajós utca (0), after straightened photographs; the rest is in measures/deutsch.json.
Here: the columned porch of two storeys at the corner bay, the statues of the attic, the stone balls on the roof balustrade."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
from classical import statue
h = House('deutsch', 3508311); h.build(); f = h.front['3']; T = h.style['trim']
for h0, h1 in ((-1.5, 5.6), (6.0, 10.45)):
    for u in (.7, 1.25, 2.7, 3.25):
        p = f(u, 0, 1.1); b = max(h0, 0)+(1.1 if h0 < 0 else .5); f.bar(u-.27, u+.27, h0, b, T, 1.38, .82); lathe((p[0], p[2]), [(.26, b), (.26, b+.12), (.21, b+.25), (.17, h1-.4), (.27, h1-.1)], 10, T); box((p[0], p[2]), f.d, h1-.1, h1+.02, .56, .56, T)
for u in (12.7, 15.7, 18.8, 21.95): p = f(u, 0, .36); f.bar(u-.3, u+.3, 16.0, 16.45, T, .62, .1); statue((p[0], p[2]), 16.45, .95, T)
for k in ('0', '3'):
    f = h.front[k]; n = max(1, round(f.L/3.2)); l, r = f.ends(-.1)
    for i in range(1, n): p = f(l+(r-l)*i/n, 0, -.12); lathe((p[0], p[2]), [(.12, 22.45), (.12, 22.6), (.27, 22.78), (.3, 22.95), (.2, 23.18), (0, 23.26)], 8, T)
h.save()
