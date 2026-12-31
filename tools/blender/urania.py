"""Uránia Nemzeti Filmszínház, Rákóczi út 21, Budapest (id 261802921): a stuccoed Venetian-Moorish front of four storeys.
Triple arcades with thin columns between the lights, a hood over each triple, relief panels in the spandrels of the second floor,
a pierced balustrade across the first floor, balconies at the top floor, a row of pinnacles on the roof balustrade.
Edge 9 is the street front (27.0 m). Measures in measures/urania.json, from the photo checked in $S/agents/urania."""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
from stone import lathe, quad, pinnacle, finial

h = House('urania', 261802921); h.build()
f = h.front['9']
TRIM = tuple(h.style['trim'])
WALL = tuple(h.style['wall'])


def relief(f, u, h0, h1, e):
    """a panel with a boss in the spandrel: frame, lighter field, a round medallion standing out"""
    s = h.style; wall_ = tuple(min(1., x*1.03) for x in WALL)
    f.bar(u-.45, u+.45, h0, h1, TRIM, e+.12, e)
    f.bar(u-.33, u+.33, h0+.1, h1-.1, wall_, e+.16, e+.12)


def corbel(f, u, h0, h1, e):
    f.bar(u-.13, u+.13, h0, h1, TRIM, e+.38, e)


# 2. relief panels in the second-floor spandrels (positions guessed to half a metre from the photo)
for u in (.9, 4.0, 10.1, 16.7, 22.7, 25.8):
    relief(f, u, 11.0, 12.3, 0.)

# 3. corbels under the first-floor balustrade (four, guessed)
for u in (4.0, 10.8, 16.0, 23.0):
    corbel(f, u, 4.55, 5.4, 0.)

# 4. the row of pinnacles on the roof balustrade, about 17 across the front
n = 17
for i in range(n):
    u = .8+(26.2-.8)*i/(n-1)
    p = f(u, 24.5, -.1)
    pinnacle(p[0], p[2], 24.5, .3, .7)

h.save()
