import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
from stone import lathe
from classical import urn

h = House('stern', 3508332)
h.build()
f = h.front['3']                      # the porch belongs to Andrássy út only; edges 1 and 2 are "like" 3 but do not get it
TRIM, FRAME, DARK = (0.85, 0.82, 0.75), (0.40, 0.41, 0.39), (0.10, 0.11, 0.11)
U0, U1, O = 11.0, 20.7, 1.0           # the bowed balcony over the portal: its span and how far it stands out


def bow(u):
    """how far the bowed balcony stands out at axis u"""
    m, hw = (U0+U1)/2, (U1-U0)/2
    return O*math.sqrt(max(0., 1-((u-m)/hw)**2))


# 1. four carved columns on high pedestals, each pair with a pedestal and a capital, under an entablature
for u in (11.3, 13.4, 18.2, 20.1):
    f.bar(u-.45, u+.45, 0., 2.0, TRIM, .7, 0.)
    f.bar(u-.55, u+.55, 1.9, 2.0, TRIM, .75, 0.)
    f.column({'u': u, 'from': 2.0, 'to': 5.1, 'r': .36, 'half': False})
f.bar(10.9, 20.5, 5.1, 5.6, TRIM, .45, 0.)

# 2. the round-bellied balcony with stone balusters above the portal: a bowed floor, a belly under it, balusters and rail
N = 8
U = [U0+(U1-U0)*i/N for i in range(N+1)]
for a, b in zip(U, U[1:]):
    e = bow((a+b)/2)
    f.bar(a, b, 6.4, 6.5, TRIM, e, 0.)
    for hc in (5.85, 6.1, 6.3):
        f.bar(a, b, hc-.05, hc+.05, TRIM, max(.05, e*.9*math.sqrt(max(0., 1-((hc-6.1)/.3)**2))), 0.)
    f.bar(a, b, 7.3, 7.42, TRIM, e*.95, 0.)
for i in range(int((U1-U0-.4)/.5)+1):
    u = U0+.2+.5*i
    p = f(u, 6.5, bow(u)*.9)
    lathe((p[0], p[2]), [(.05, 6.5), (.095, 6.8), (.04, 7.05), (.07, 7.3)], 5, TRIM, cap=False)

# 2b. carved plaques over the arch, where the photo has the figures in the spandrels
for u in (13.9, 17.6):
    f.bar(u-.2, u+.2, 4.7, 5.05, TRIM, .3, 0.)

# 3. the two niches: a vase on a plinth in each, with a small grille above
for u in (12.4, 19.2):
    f.bar(u-.3, u+.3, 1.3, 1.45, TRIM, .02, -.25)
    p = f(u, 0., -.1)
    urn((p[0], p[2]), 1.45, .9)
    f.bar(u-.3, u+.3, 4.45, 4.85, FRAME, .08, 0.)
    f.bar(u-.24, u+.24, 4.5, 4.8, DARK, .09, .08)
    for k in (-.12, 0., .12):
        f.bar(u+k-.015, u+k+.015, 4.5, 4.8, FRAME, .1, .08)

h.save()
