"""mabeosz: see measures/mabeosz.json"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('mabeosz', 186633029); h.build()
f = h.front['0']; n = 38      # the fence of thin posts in front of the ground floor
for i in range(n): u = .2+i*.45; f.bar(u, u+.14, 0., 3.0, (.82, .82, .80), .45, .3)
f.bar(.2, 17.3, 3.0, 3.18, (.82, .82, .80), .5, .25)
h.save()
