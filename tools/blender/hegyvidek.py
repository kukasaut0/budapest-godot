"""hegyvidek: see measures/hegyvidek.json"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('hegyvidek', 250522903); h.build()
f = h.front['1']; W = h.style['wall']      # the set-back top block stands higher than the wings
f.bar(7.1, 23.0, 14.6, 16.8, W, 0., -.6); f.bar(7.0, 23.1, 16.8, 17.15, h.style['trim'], .5, -.6)
for u in (10.5, 13.2, 16.0, 18.7): f.bar(u-.55, u+.55, 14.8, 15.9, (.86, .86, .83), .06); f.bar(u-.47, u+.47, 14.88, 15.82, (.09, .12, .16), .08, .06)
h.save()
