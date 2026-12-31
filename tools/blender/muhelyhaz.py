"""muhelyhaz: see measures/muhelyhaz.json"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('muhelyhaz', 1753567); h.build()
for e, f in h.front.items():      # the round-headed gables over the two ends
    for u, w, top in ((12.65, 2.7, 26.9), (45.9 if f.L < 55 else f.L-5., 2.5, 26.8)):
        r = w/2+.6; X = [-1+i/6 for i in range(13)]
        for a, b in zip(X, X[1:]):
            x0, x1 = u+r*a, u+r*b; t = 22.06+(top+.7-22.06)*(1-max(a*a, b*b)*.45); f.bar(x0, x1, 22.06, t, h.style['wall'], .02, -.4, caps=abs(a) > .9 or abs(b) > .9); f.bar(x0, x1, t, t+.22, h.style['trim'], .2, -.42)
        f.bar(u-w/2, u+w/2, 22.9, top-.9, (.10, .13, .17), .08, .02); f.bar(u-w*.34, u+w*.34, top-.9, top-.2, (.10, .13, .17), .08, .02); f.bar(u-.04, u+.04, 22.9, top-.2, h.style['frame'], .11, .08)
h.save()
