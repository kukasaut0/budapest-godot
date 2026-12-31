"""The old Zeneakademia (Regi Zeneakademia) at the corner of Andrassy ut and Vorosmarty utca, after the photographs.
Edge 10 is the Andrassy front (8 + 9 openings, one stone balcony, yellow brick with grey stone); edge 9 the Vorosmarty
front (5 axes: 4 windows and an arched entrance on the ground, two storeys of 5 arched windows, arcade in pairs at the top).
Extras: stone roundels in the spandrels of edge 10, stone lintels over the blind panels of the arcade, and a stone hood
over the entrance of edge 9."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *

STONE = (0.52, 0.51, 0.49)

def roundels(f):
    """stone medallions in the spandrels between the storey-2 windows"""
    for u in (4.2, 8.0, 19.2, 23.0, 26.9):
        f.bar(u-.36, u+.36, 14.84, 15.56, STONE, .14)

def lintels(f):
    """stone lintels over the three blind panels of the arcade"""
    for u0, u1 in ((7.6, 9.6), (14.8, 16.0), (22.0, 24.1)):
        f.bar(u0-.1, u1+.1, 19.5, 19.75, STONE, .2)

def hood(f):
    """stone hood projecting over the arched entrance"""
    f.bar(12.3, 14.9, 6.3, 6.5, STONE, .6)

h = House('zeneak', 25291204)
h.build()
#roundels(h.front['10'])
#lintels(h.front['10'])
hood(h.front['9'])
h.save()
