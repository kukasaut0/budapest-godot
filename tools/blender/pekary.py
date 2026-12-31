"""pekary: see measures/pekary.json"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('pekary', 3476081); h.build(); 
for e, f in h.front.items():      # the battlements along the top
    n = max(2, int(f.L/1.3)); st = f.L/n
    for i in range(n): f.bar(i*st+.15, i*st+.8, 20.14, 21.0, (.74, .68, .55), .12, -.2)
h.save()
