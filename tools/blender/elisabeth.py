"""One pylon of Elisabeth Bridge: x along the bridge, h above the deck, z across, in metres. Legs 22.8 m apart, portal
39 m above the road; the foot at h -10 is stretched down to the pier by tools/budapest/elisabeth.py. After photographs
on Wikimedia Commons: two slender ribbed legs, one deep ribbed beam at the top, notched leg heads, ribbed shoes."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import jit, quad, P, box, save

WHITE, GROOVE, JOINT = (.86, .87, .86), (.72, .74, .74), (.62, .64, .65)
CZ, TOP = 11.4, 39.0
along = lambda h: 3.3-.5*max(h, 0)/TOP      # size of a leg along the bridge and across it
across = lambda h: 2.9-.4*max(h, 0)/TOP


def strut(x0, z0, a0, b0, h0, x1, z1, a1, b1, h1, col, top=True):
    """a four-sided leg from the cut (middle x0 z0, size a0 b0) at h0 to the cut at h1"""
    ring = lambda x, z, a, b, h: [P(x+i*a/2, h, z+k*b/2) for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    A, B = ring(x0, z0, a0, b0, h0), ring(x1, z1, a1, b1, h1)
    for i in range(4):
        j = (i+1) % 4; m = np.add(A[i], A[j])/2
        quad(A[i], A[j], B[j], B[i], jit(col, .008), (m[0]-x0, 0, m[2]-z0))
    if top: quad(*B, col, (0, 1, 0))


for s in (-1, 1):
    z = s*CZ
    for h0, h1 in ((-8.4, 0.0), (0.0, TOP)):
        a0, a1, b0, b1 = along(h0), along(h1), across(h0), across(h1)
        strut(0, z, a0-.3, b0-.3, h0, 0, z, a1-.3, b1-.3, h1, GROOVE)      # the core, seen at the bottom of the grooves
        for u in (-.5, -.17, .17, .5):      # ribs on all four faces
            w = .2 if abs(u) < .4 else .28
            for side in (-1, 1):
                strut(u*(a0-w), z+side*(b0/2-.12), w, .24, h0, u*(a1-w), z+side*(b1/2-.12), w, .24, h1, WHITE)
                if abs(u) < .4: strut(side*(a0/2-.12), z+u*(b0-w), .24, w, h0, side*(a1/2-.12), z+u*(b1-w), .24, w, h1, WHITE)
    for u in (-.36, 0, .36): box((u*along(TOP), z), (1, 0), TOP, TOP+.75, .42, across(TOP), WHITE)      # the notched head
    for h in (9.6, 19.2, 28.8): box((0, z), (1, 0), h, h+.07, along(h)+.02, across(h)+.02, JOINT)      # joints between the lengths
    # the ribbed shoe on the pier
    box((0, z), (1, 0), -8.6, -8.2, 4.0, 3.6, WHITE)
    for u in (-1.5, -.9, -.3, .3, .9, 1.5):
        for side in (-1, 1): strut(u*1.12, z+side*1.75, .26, .5, -10.0, u, z+side*1.45, .26, .5, -8.6, JOINT)
    box((0, z), (1, 0), -10.0, -8.6, 3.0, 2.6, JOINT)
    # the sockets where the cable goes into the leg
    for side in (-1, 1): box((side*(along(36.3)/2+.15), z), (1, 0), 35.8, 36.8, .5, 1.1, JOINT)

# the beam at the top of the portal and its upright ribs, and the girder under the road
t = CZ-across(36)/2
box((0, 0), (1, 0), 33.6, 38.4, 1.9, 2*t, WHITE)
quad(P(-.95, 33.6, -t), P(.95, 33.6, -t), P(.95, 33.6, t), P(-.95, 33.6, t), JOINT, (0, -1, 0))
for h in (33.6, 38.05): box((0, 0), (1, 0), h, h+.4, 2.4, 2*t, WHITE)
for i in range(-6, 7): box((0, i*t/6.8), (1, 0), 34.0, 38.05, 2.25, .3, WHITE, False)
box((0, 0), (1, 0), -3.6, -1.9, 2.4, 2*(CZ-1.4), JOINT)

save('elisabeth', views=[((65, -35, 14), (0, 0, 15)), ((75, 0, 20), (0, 0, 17)), ((22, -20, 30), (0, -11, 35))], centre=(0, 0))
