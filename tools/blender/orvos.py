"""The Üllői út front (edge 2, 33.4 m, facing south-west) of the central building of Semmelweis University, Üllői út 26
(Általános Orvostudományi Kar), after street photographs and a straightened photo: five bays, a dark rusticated ground
floor, brick storeys with round-arched windows, a stone portal with a balcony in the centre, a heavy cornice, and a light
attic with small arched windows and a balustrade on top. The end parts stand .25 m forward of the middle.
It stands before the mapped house, whose wall here is left blank."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import jit, quad, lathe, save
from classical import wall, O, arch, archivolt, xz, GLASS

random.seed(31)

# ---------- the measures (u: metres from the left end as seen from the street; h: metres above ground)
MID_U = 16.7                                   # the front is symmetrical about this
H_WALL = 19.6
JOINTS_U = (7.3, 26.2)                         # the end parts (0..7.3, 26.2..33.4) stand END_FORWARD in front of the middle
END_FORWARD = .25
GROUND_WIN_U = [4.0, 10.9, 22.7, 29.1]         # ground floor round-arched windows 1.7 m wide, h 1.0 to 3.6
GROUND = dict(sill=1.0, top=3.6, width=1.7)
FIRST_GROUPS = [[4.0], [9.7, 11.8], [15.8, 17.8], [21.7, 23.7], [29.1]]   # first floor windows 1.5 m, h 5.4 to 8.2
FIRST = dict(sill=5.4, top=8.2, width=1.5)
SECOND = dict(sill=10.0, top=12.5, width=1.5)  # second floor windows, the same five groups
PORTAL_U, PORTAL_W, PORTAL_H = 16.8, 5.0, 4.0  # stone surround of the portal
DOOR_W, DOOR_H = 2.0, 2.9
BALCONY = (14.05, 19.55); BALCONY_DEPTH = .9   # over the portal, at first-floor sill level
ATTIC_END_U = [2.4, 4.0, 5.6, 27.8, 29.4, 31.0]
ATTIC_MID_U = list(np.linspace(9.3, 24.2, 8))
ATTIC = dict(sill=15.1, top=17.4, width=.9)    # small round-arched attic windows, 2.3 m high
ATTIC_BACK = -.2                               # the attic stands .2 m back from the front line, still before the mapped wall
ATTIC_TOP_MID = 18.4

# ---------- colours (0..1 RGB, daylight)
BRICK = (.55, .38, .32)
STONE_D = (.42, .42, .41)                      # rusticated ground floor, frieze and cornice
JOINT = (.20, .20, .20)                        # the recessed joints show the dark body behind the blocks
TRIM = (.55, .54, .50)
ATTIC_C = (.70, .67, .57)
FRAME = (.93, .93, .92)                        # white frames
WOOD = (.30, .18, .10)
PANEL = (.36, .24, .14)
IRON = (.07, .07, .07)

# ---------- the front
A, B = np.array((934.8, 1155.4)), np.array((907.6, 1135.9)); n = np.array((-.583, .812))
if (B-A) @ np.array((n[1], -n[0])) < 0: A, B = B, A
w = wall(A, B, n, .25); L = w.L; o = O(w)
print('front length', round(L, 2), 'm')


def base_e(u):
    """the front line at u: the end parts stand forward of the middle"""
    return END_FORWARD if (u < JOINTS_U[0] or u > JOINTS_U[1]) else 0.0


def layer(u0, u1, h0, h1, col, extra=0.0):
    """a band or plate on the front from u0 to u1, cut where the front steps; extra = how far it stands out"""
    cuts = sorted({u0, u1} | {c for c in JOINTS_U if u0 < c < u1})
    for a, b in zip(cuts, cuts[1:]):
        e = base_e((a+b)/2) + extra
        if abs(e) > 1e-6: w.slab(a, b, h0, h1, col, e)
        else: w.rect(a, b, h0, h1, col, 0.0)


def fan(u, spring, r, col, e, seg=8):
    """a half disc above spring: a fanlight"""
    p = lambda t: w(u+r*math.cos(t), spring+r*math.sin(t), e)
    for i in range(seg):
        a, b = math.pi*i/seg, math.pi*(i+1)/seg
        quad(w(u, spring, e), p(a), p(b), p(b), col, O(w))


def window(u, sill, top, wd, extra=0.0, surround=TRIM, stone=.14, seg=7, ring=.16, sill_out=.18):
    """round-headed window: glass with a white mullion and transom at the springing, stone archivolt with keystone, sill"""
    e = base_e(u) + extra
    r = wd/2; spring = top-r
    arch(w, u, sill, spring, r, GLASS, e+.03, seg=6)
    w.rect(u-.035, u+.035, sill, spring, FRAME, e+.05)
    w.rect(u-r, u+r, spring-.05, spring+.05, FRAME, e+.05)
    archivolt(w, u, spring, r, ring, e+stone, col=surround, seg=seg)
    w.slab(u-r-sill_out, u+r+sill_out, sill-.12, sill, surround, e+stone+.05)


def rail(u0, u1, h, extra=0.0, hh=.5, pitch=.5, solid=False):
    """a stone balustrade on the front: a plinth, balusters, a top rail"""
    e = base_e((u0+u1)/2) + extra
    w.slab(u0, u1, h, h+.16, TRIM, e+.14)
    if solid: w.slab(u0, u1, h+.16, h+hh-.1, TRIM, e+.04)   # a solid panel behind the balusters
    for x in np.arange(u0+.25, u1-.15, pitch):
        lathe(xz(w, x, e+.08), [(.06, h+.16), (.11, h+.3), (.05, h+hh-.14), (.08, h+hh-.06)], 5, TRIM)
    w.slab(u0, u1, h+hh-.08, h+hh+.07, TRIM, e+.16)


def blocked(a, b, h0, h1, zones):
    return any(a < x1 and x0 < b and h0 < y1 and y0 < h1 for x0, x1, y0, y1 in zones)


# ---------- the body: dark stone to the band, brick above, the attic set back
layer(0, L, -1.5, 5.0, JOINT, 0.0)
layer(0, L, 5.0, 14.5, BRICK, 0.0)

# ---------- the ground floor: rusticated courses about .55 m, recessed joints, round-arched windows, the portal
ZONES = [(u-1.05, u+1.05, .9, 3.7) for u in GROUND_WIN_U] + [(PORTAL_U-PORTAL_W/2-.05, PORTAL_U+PORTAL_W/2+.05, 0, PORTAL_H)]
for r in range(9):
    h0, h1 = r*.55, min(r*.55+.55, 4.6)
    u = -(r % 2)*1.1-.4
    while u < L:
        width = random.uniform(1.6, 2.4)
        a, b = max(u, 0.0), min(u+width, L)
        parts = [(a, b)]
        for x0, x1, y0, y1 in ZONES:      # stones beside an opening are cut to fit, not left out
            if h0 < y1 and y0 < h1: parts = [q for p0, p1 in parts for q in ((p0, min(p1, x0)), (max(p0, x1), p1)) if q[1]-q[0] > .02]
        for a, b in parts:
            if b-a > .12: layer(a+.03, b-.03, h0+.04, h1-.04, jit(STONE_D, .05), .20)
        u += width
layer(0, L, 4.6, 5.0, TRIM, .2)                 # the band and moulding at h 4.6 to 5.0
for u in GROUND_WIN_U: window(u, GROUND['sill'], GROUND['top'], GROUND['width'], stone=.16, seg=11, ring=.24, sill_out=.3)

# the portal: jambs, a round arch of the surround, the double door, the fanlight
u, e = PORTAL_U, base_e(PORTAL_U)
layer(PORTAL_U-PORTAL_W/2, PORTAL_U-DOOR_W/2, 0, PORTAL_H, TRIM, .3)
layer(PORTAL_U+DOOR_W/2, PORTAL_U+PORTAL_W/2, 0, PORTAL_H, TRIM, .3)
for s in (-1, 1):
    x0, x1 = (u-DOOR_W/2, u) if s < 0 else (u, u+DOOR_W/2)
    w.rect(x0+.04, x1-.04, 0, DOOR_H, WOOD, e+.1)
    w.rect(x0+.2, x1-.2, .3, 1.3, PANEL, e+.13)
    w.rect(x0+.2, x1-.2, 1.5, 2.6, PANEL, e+.13)
fan(u, DOOR_H, 1.0, GLASS, e+.1)
w.rect(u-.03, u+.03, DOOR_H, DOOR_H+1.0, FRAME, e+.12)
archivolt(w, u, DOOR_H, 1.0, .18, e+.3, col=TRIM, seg=9)
for s in (14.6, 19.0):                          # the big curved consoles that carry the balcony
    for k, ee in enumerate((.3, .55, .8, .9)):
        w.slab(s-.22, s+.22, 4.0+k*.325, 4.0+(k+1)*.325, TRIM, e+ee)

# ---------- the first floor: brick, each window or pair in one stone surround with pilasters, a balustrade below,
# a bracketed cornice and a balustrade panel above; the middle pair has a balcony
for us in FIRST_GROUPS:
    g0, g1 = us[0]-FIRST['width']/2-.35, us[-1]+FIRST['width']/2+.35
    for x in us: window(x, FIRST['sill'], FIRST['top'], FIRST['width'])
    layer(g0, g0+.3, FIRST['sill'], 8.8, TRIM, .22)            # pilasters at the sides of the group
    layer(g1-.3, g1, FIRST['sill'], 8.8, TRIM, .22)
    if us != [15.8, 17.8]: rail(g0+.3, g1-.3, 4.9, extra=.12, hh=.45)   # the balustrade under the windows
    layer(g0, g1, 8.8, 9.2, TRIM, .38)                         # straight cornice of the group
    for x in us: layer(x-.12, x+.12, 8.8, 9.2, TRIM, .58)      # its brackets
    rail(g0, g1, 9.2, extra=.38, hh=.55)                       # the balustrade panel above it

layer(BALCONY[0], BALCONY[1], 5.3, 5.45, TRIM, BALCONY_DEPTH)  # the balcony floor
rail(BALCONY[0], BALCONY[1], 5.45, extra=BALCONY_DEPTH, hh=.9)

# ---------- the second floor: brick, round-arched windows with stone surrounds and sills, no pilasters
for us in FIRST_GROUPS:
    for x in us: window(x, SECOND['sill'], SECOND['top'], SECOND['width'])

# ---------- the frieze and the strong cornice on brackets, dark stone, standing .8 m out
layer(0, L, 13.4, 13.9, STONE_D, .55)
layer(0, L, 13.9, 14.5, STONE_D, .8)
for x in np.arange(.8, L, 1.6): layer(x-.15, x+.15, 13.4, 13.9, TRIM, .8)   # brackets in light stone

# ---------- the attic: light stone, set back; the end parts a little lower, the middle with a parapet
layer(0, JOINTS_U[0], 14.5, H_WALL, ATTIC_C, ATTIC_BACK)     # the ends solid to the top
layer(JOINTS_U[0], JOINTS_U[1], 14.5, ATTIC_TOP_MID, ATTIC_C, ATTIC_BACK)
layer(JOINTS_U[1], L, 14.5, H_WALL, ATTIC_C, ATTIC_BACK)
layer(0, JOINTS_U[0], H_WALL-.18, H_WALL, TRIM, ATTIC_BACK+.1)
layer(JOINTS_U[1], L, H_WALL-.18, H_WALL, TRIM, ATTIC_BACK+.1)
for a, b in ((.2, JOINTS_U[0]), (JOINTS_U[0], JOINTS_U[1]), (JOINTS_U[1], L-.2)):
    rail(a, b, 14.55, extra=ATTIC_BACK, hh=.34)                 # the low balustrade under the attic windows
rail(JOINTS_U[0], JOINTS_U[1], ATTIC_TOP_MID, extra=ATTIC_BACK, hh=1.2, solid=True)   # parapet with balustrade up to 19.6
for x in ATTIC_END_U + ATTIC_MID_U:
    window(x, ATTIC['sill'], ATTIC['top'], ATTIC['width'], extra=ATTIC_BACK, surround=ATTIC_C, stone=.12)
for a, b in zip(ATTIC_MID_U, ATTIC_MID_U[1:]):
    layer((a+b)/2-.1, (a+b)/2+.1, ATTIC['sill'], ATTIC['top'], ATTIC_C, ATTIC_BACK+.12)   # thin pilasters between

# ---------- views: straight on, far enough for the whole front (the lens reaches about 40 m for 33.4 m), and the
# photographer's place in best1.jpg: 30 degrees to the left of the front, 45 m out, 1.6 m high
def view_pt(u, h, e):
    p = w(u, h, e); return (p[0], p[2], h)
straight_eye, straight_to = view_pt(MID_U, 9.8, 1.2*L), view_pt(MID_U, 9.8, 0)
R, ang = 45.0, math.radians(30)
photo_eye, photo_to = view_pt(MID_U-R*math.sin(ang), 1.6, R*math.cos(ang)), view_pt(MID_U, 8.0, 0)
centre = view_pt(MID_U, 0, 0)[:2]
for c, sg in zip(JOINTS_U, (1, -1)):      # the attic's side faces where the end parts stand forward
    for x in (c-.02*sg, ): quad(w(x, 14.5, -.35), w(x, 14.5, .06), w(x, 19.6, .06), w(x, 19.6, -.35), ATTIC_C, (sg*w.d[0], 0, sg*w.d[1]))
    w.rect(c-.3, c+.3, 14.5, 19.6, ATTIC_C, ATTIC_BACK-.03)
save('orvos', [(straight_eye, straight_to), (photo_eye, photo_to)], centre)
