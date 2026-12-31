"""Hadik palace: see measures/hadik.json. Extras: panels under the arched windows, the bay with its tin roof, the glass canopy over the door"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('hadik', 252962011); h.build(); f = h.front['5']
T = (.82, .80, .74); TIN = (.45, .46, .46); IRON = (.24, .24, .25); PANE = (.07, .09, .11)
for u in (2.5, 6.45, 9.6, 16.2, 19.6, 22.9): f.bar(u-.85, u+.85, 6.95, 8.62, T, .06)
# the bay: floor, two piers and a middle one in front of the wall, its own wall around the windows, the roof in steps
for i, (a, b) in enumerate(((3.9, 4.2), (4.2, 4.5), (4.5, 4.9))): f.bar(10.5-.2*i, 14.4+.2*i, a, b, T, .25+.25*i)
for u0, u1 in ((10.1, 10.45), (11.95, 12.75), (14.25, 14.8)): f.bar(u0, u1, 4.9, 7.55, T, .75)
f.bar(10.1, 14.8, 4.9, 5.02, T, .8); f.bar(10.1, 14.8, 7.2, 7.55, T, .75)
for u in (11.2, 13.5):
    f.bar(u-.6, u+.6, 5.05, 7.1, PANE, .55, .5)
    for d in (-.6, 0., .56): f.bar(u+d, u+d+.05, 5.05, 7.2, (.88, .88, .85), .6, .55)
    f.bar(u-.6, u+.6, 6.4, 6.46, (.88, .88, .85), .6, .55)
for i in range(5): f.bar(9.95+.28*i, 14.95-.28*i, 7.55+.17*i, 7.72+.17*i, TIN, .95-.17*i)
# canopy: a sloping roof in strips, three brackets
for i in range(8): f.bar(11.0, 21.3, 3.65-.09*i, 3.76-.09*i, (.34, .36, .38), .2*(i+1), .2*i)
f.bar(11.0, 21.3, 2.86, 3.02, IRON, 1.6, 1.5)
for u in (11.2, 17.8, 21.1): f.bar(u-.05, u+.05, 2.9, 3.05, IRON, 1.5); f.bar(u-.05, u+.05, 3.05, 3.9, IRON, .12)
h.save()
