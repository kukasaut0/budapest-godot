"""Darányi-palota, on the square at Krúdy Gyula utca (edge 6), with its cut corner (7) and Mária utca (8), after a straightened photograph.
The two painted panels between the top windows are plain red here; the rest is in measures/daranyi.json."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('daranyi', 254210285); h.build(); f = h.front['6']
for u in (7.15, 16.62): f.bar(u-.33, u+.33, 13.1, 14.55, (.50, .22, .17), -.03, -.055)
h.save()
