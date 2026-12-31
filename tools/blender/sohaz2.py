"""sohaz2: see measures/sohaz2.json"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('sohaz2', 25372268); h.build()
for e, f in h.front.items():      # blue panels between the windows, slits in the gable
    U = [2.93, 12.65] if e == '1' else [2+4.05*i for i in range(11) if i != 5]
    for u in U: f.bar(u-.55, u+.55, 4.65, 5.95, (.22, .38, .58), .06); f.bar(u-.3, u+.3, 4.9, 5.7, (.80, .80, .74), .1, .06)
    g = 7.95 if e == '1' else 22.25
    for u in (g-.75, g, g+.75): f.bar(u-.17, u+.17, 11.0, 12.5 if u == g else 12.2, (.07, .09, .11), .12, .05)
h.save()
