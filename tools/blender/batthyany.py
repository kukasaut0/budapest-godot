"""Batthyány Lajos Általános Iskola, Batthyány utca, Budapest: a neo-Romanesque red brick school of three storeys on a brick
plinth. Round-headed windows with red brick rings, green-grey frames with a white-green cross, light stone sills, zinc downpipes,
a dark green-black eaves board on slim brackets. Edge 1 is the long north front (71.5 m): end pavilions, plain parts, a redder
middle part with the portal. Edges 0 and 2 are the west and east fronts (23.8 and 24.0 m), guessed bays.
The fronts stand 0.25 m before the mapped walls. Measures from the photo in $S/agents/batthyany (see FAULTS2.md)."""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import quad, save
from classical import wall, arch, GLASS

H = 16.92                                      # wall height from the map
F = .25                                        # the fronts stand this far out from the mapped walls
EAVES_BOARD = (16.55, 16.9)                    # eaves board, .35 m high, overhangs 1.1 m
BRACKET = (16.05, 16.55)                       # slim brackets under the board
BRACKET_STEP, BRACKET_OVERHANG = 1.1, 1.1
PLINTH_TOP = 1.9
BANDS = ((6.4, 6.8), (11.2, 11.5))             # projecting red bands
STEPPED_BAND = ((14.6, 14.85, .2), (14.85, 15.1, .1))   # stepped red band under the top storey, (h0, h1, out)
PAIR = 1.05                                    # a pair's windows sit this far either side of the axis
GRILLE_H = (.9, 1.4)                           # barred basement window under each window axis
JOINTS = ((9.3, .3), (27.9, .4), (43.6, .4), (62.2, .3))   # zinc downpipes: (u, out)
# the storeys: sill, height of the opening, width, thickness of the red brick ring over it
GROUND = dict(sill=2.6, h=2.8, wd=1.35, ring=.2)           # ring thickness guessed
FIRST = dict(sill=7.6, h=2.6, wd=1.35, ring=.45)
TOP = dict(sill=12.2, h=2.0, wd=1.15, ring=.3)
PORTAL = dict(u=35.75, spring=4.2, door_w=2.2, door_h=3.6, rings=((1.45, .3), (1.75, .25)), steps=((1.6, .3, .4), (1.9, .15, .8)))
MIDDLE_CENTRE = 35.75
MIDDLE_PAIRS = (30.4, 41.1)                    # axes of the pairs in the middle part
MIDDLE_TOP_GROUP = (-2.625, -.875, .875, 2.625)   # four narrow windows round 35.75, spacing 1.75

BRICK, RED = (.46, .33, .27), (.54, .31, .24)     # pavilions and plain parts; middle part, arches, bands
PLINTH, ROOF = (.45, .33, .27), (.16, .21, .19)   # plinth; eaves board and brackets
FRAME, CROSS, SILL = (.38, .45, .40), (.72, .80, .72), (.85, .82, .74)
DOOR, DOOR_PANEL, GRILLE, ZINC = (.22, .13, .08), (.16, .09, .06), (.12, .11, .10), (.50, .54, .56)
STEP = (.62, .58, .52)

EDGE1_PARTS = [  # (u0, u1, out, kind, colour): u from the left end as seen from the street
    (0., 9.3, .25, 'pavilion', BRICK), (9.3, 27.9, 0., 'plain', BRICK), (27.9, 43.6, .35, 'middle', RED),
    (43.6, 62.2, 0., 'plain', BRICK), (62.2, 71.5, .25, 'pavilion', BRICK)]
L1 = 71.5


def unit(v): v = np.array(v, float); return v/np.linalg.norm(v)


def corner(p, na, nb):
    """where the two walls through p, moved F out, cross"""
    return np.linalg.solve(np.array((na, nb), float), (np.dot(na, p)+F, np.dot(nb, p)+F))


def piece(w, u0, u1, h0, h1, col, e):
    """flat piece at e out of the wall, or a box from the wall out to e"""
    if e == 0: w.rect(u0, u1, h0, h1, col, 0.)
    else: w.slab(u0, u1, h0, h1, col, e)


def ring(w, u, spring, r, th, e, col, seg=14):
    """half ring of brick (or stone) over a point u at height spring, from radius r out to r+th"""
    q = lambda rr, t: w(u+rr*math.cos(t), spring+rr*math.sin(t), e)
    for i in range(seg):
        a, b = math.pi*i/seg, math.pi*(i+1)/seg
        quad(q(r, a), q(r+th, a), q(r+th, b), q(r, b), col, (w.o[0], 0, w.o[1]))


def window(w, u, st, e, k=0):
    sill, h, wd, th = st['sill'], st['h'], st['wd'], st['ring']
    r = wd/2; spring = sill+h-r
    arch(w, u, sill, spring, r, GLASS, e+.03)                                   # glass
    ring(w, u, spring, r-.06, .06, e+.06, FRAME)                                 # frame over the head
    w.rect(u-r, u-r+.06, sill, spring, FRAME, e+.06); w.rect(u+r-.06, u+r, sill, spring, FRAME, e+.06)
    w.rect(u-.03, u+.03, sill, spring, CROSS, e+.09)                             # white-green cross
    mid = (sill+spring)/2
    w.rect(u-r+.06, u+r-.06, mid-.03, mid+.03, CROSS, e+.09)
    ring(w, u, spring, r, th, e+.12+.02*k, RED)                                  # red brick ring over it
    w.slab(u-r-.06, u+r+.06, sill-.06, sill, SILL, e+.2)                         # light stone sill, 6 cm


def grille(w, u, e):
    h0, h1 = GRILLE_H
    w.rect(u-.45, u+.45, h0, h1, GRILLE, e+.03)
    for k in (-.3, 0, .3): w.rect(u+k-.02, u+k+.02, h0, h1, FRAME, e+.05)     # bars


def portal(w, e, K=1.):
    p = PORTAL; u = p['u']*K; s = p['spring']
    for (r, th), ee in zip(p['rings'], (.12, .14)): ring(w, u, s, r, th, e+ee, RED)   # stepped round arch
    for k in (-1, 1):
        lo, hi = sorted((u+k*1.45, u+k*2.0)); w.slab(lo, hi, 0, s, RED, e+.16)  # the red jambs
    hw = p['door_w']/2
    w.rect(u-hw, u+hw, 0, p['door_h'], DOOR, e+.09)                               # double door
    w.rect(u-.02, u+.02, 0, p['door_h'], GRILLE, e+.12)                           # the two leaves
    for k in (-1, 1):
        for h0, h1 in ((.3, 1.6), (1.9, 3.3)):
            w.rect(u+k*.6-.35, u+k*.6+.35, h0, h1, DOOR_PANEL, e+.13)             # leaf panels
    ring(w, u, 3.6, .6, .5, e+.1, SILL)                                            # carved tympanum over the door
    for hw_, hh, out in p['steps']: w.slab(u-hw_, u+hw_, 0, hh, STEP, e+out)     # two steps


def layout(kind, u0, u1, K=1.):
    """window axes of a part: (ground, first, top), each a list of centres"""
    if kind == 'pavilion':
        c = (u0+u1)/2; p = [c-PAIR, c+PAIR]; return p, p, p
    if kind == 'plain':
        s = [u0+1.55+3.1*k for k in range(6)]; return s, s, s
    a, b, m = MIDDLE_PAIRS[0]*K, MIDDLE_PAIRS[1]*K, MIDDLE_CENTRE*K
    g = [a-PAIR, a+PAIR, b-PAIR, b+PAIR]
    f = g[:2]+[m-PAIR, m+PAIR]+g[2:]
    t = g[:2]+[m+x for x in MIDDLE_TOP_GROUP]+g[2:]
    return g, f, t


def part(w, u0, u1, e, col, axes, middle=False, K=1.):
    piece(w, u0, u1, -1.5, PLINTH_TOP, PLINTH, e)                                # brick plinth
    piece(w, u0, u1, PLINTH_TOP, H, col, e)                                      # brick body
    for h0, h1 in BANDS: piece(w, u0, u1, h0, h1, RED, e+.15)
    for h0, h1, out in STEPPED_BAND: piece(w, u0, u1, h0, h1, RED, e+out)
    piece(w, u0, u1, EAVES_BOARD[0], EAVES_BOARD[1], ROOF, e+BRACKET_OVERHANG)  # eaves board
    for u in np.arange(u0+.55, u1-.3, BRACKET_STEP):                             # slim brackets
        piece(w, u-.08, u+.08, BRACKET[0], BRACKET[1], ROOF, e+BRACKET_OVERHANG)
    g, f, t = axes
    for i, u in enumerate(g): window(w, u, GROUND, e, i % 2); grille(w, u, e)
    for i, u in enumerate(f): window(w, u, FIRST, e, i % 2)
    for i, u in enumerate(t): window(w, u, TOP, e, i % 2)
    if middle: portal(w, e, K)


def side_front(w, L):
    """edges 0 and 2: plain, three window groups per storey, evenly spaced: single, pair, single (guessed)"""
    cs = [L/6, L/2-PAIR, L/2+PAIR, 5*L/6]
    part(w, 0, L, 0., BRICK, (cs, cs, cs))


# the corners, the fronts 0.25 m out from the mapped walls
P_e, P_w = np.array((-1417.8, -1030.1)), np.array((-1489.1, -1025.4))   # ends of edge 1
S0, S2 = np.array((-1483.3, -1002.3)), np.array((-1405.9, -1009.2))    # south ends of edges 0 and 2
n1, n0, n2 = unit((-0.066, -0.998)), unit((-0.97, 0.243)), unit((0.869, -0.495))
Q_e, Q_w = corner(P_e, n1, n2), corner(P_w, n1, n0)
E0, E2 = S0+n0*F, S2+n2*F

# edge 1, the long north front: u from the east corner (left, as seen from the street) to the west corner
w1 = wall(Q_e, Q_w, n1, 0); L = w1.L
K = L/L1                                       # the measures are for 71.5 m; the map's edge is a little longer
for u0, u1, e, kind, col in EDGE1_PARTS:
    part(w1, u0*K, u1*K, e, col, layout(kind, u0*K, u1*K, K), middle=kind == 'middle', K=K)
for ju, out in JOINTS: piece(w1, ju*K-.07, ju*K+.07, 0., EAVES_BOARD[0], ZINC, out)   # zinc downpipes

# edge 0, west front, from the north corner (u=0) southwards
w0 = wall(Q_w, E0, n0, 0); L0 = w0.L
side_front(w0, L0)

# edge 2, east front, from the south end (u=0) northwards
w2 = wall(E2, Q_e, n2, 0); L2 = w2.L
side_front(w2, L2)

# pictures: the long front straight on, the whole of it, 85 m out, eye at 8.5 m; and the photographer's place in best1.jpg:
# 12 m beyond the west corner, 25 m out from the north front, 2.5 m high, looking ESE
mx, mz = (Q_e+Q_w)/2
D = 85.
west = unit(Q_w-Q_e)
cam = Q_w+west*12+n1*25
# looking ESE as the notes say would put the corner off the picture; best1.jpg shows it at the right, so the heading is
# turned 17 degrees towards the south-east from the bearing of the corner, and aimed at the middle of the wall height
bear = math.atan2(*(Q_w-cam)[::-1]) - math.radians(17)
ese = np.array((math.cos(bear), math.sin(bear)))
save('batthyany', [((mx+n1[0]*D, mz+n1[1]*D, 8.5), (mx, mz, 8.5)),
                   ((cam[0], cam[1], 2.5), (cam[0]+ese[0]*60, cam[1]+ese[1]*60, 9.5))], (mx, mz))
print('edge lengths', round(L, 2), round(L0, 2), round(L2, 2))
