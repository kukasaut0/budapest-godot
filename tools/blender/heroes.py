"""The Millennium Monument on Heroes' Square, after photographs: the column on its pedestal, the seven chieftains on
horseback, the two curved colonnades with their fourteen statues and reliefs, the chariots and groups on top.
Sizes measured on a photograph whose camera was solved from the fourteen mapped kings: 41 m to the wings of the angel (the map says 40.8), cornice of the
colonnades 12.5 m, chariots 18 m. The bronzes are sculpted by hand after photographs, not likenesses.
  Blender -b --factory-startup -P tools/blender/heroes.py [-- preview_folder]
writes tools/budapest/models/heroes.npz round the column's foot (x east, z south, h above the square); landmarks.py
places it and sets the Archangel (a scan) on the column."""
import math, random, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector, Matrix
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
import stone

stone.STONE, stone.TRIM, stone.SHADE = (.66, .58, .44), (.71, .64, .50), (.52, .45, .34)
STONE, TRIM, SHADE = stone.STONE, stone.TRIM, stone.SHADE
BRONZE, BRONZE_D = (.27, .39, .34), (.17, .26, .23)
random.seed(8)


# ---------------------------------------------------------------- bronzes: sculpted once, set down many times
def ball(bm, c, r, rot=None, sub=2):
    m = Matrix.Translation(c) @ (rot.to_matrix().to_4x4() if rot else Matrix()) @ Matrix.Diagonal((*r, 1))
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1, matrix=m)


def limb(bm, a, b, r0, r1):
    a, b = Vector(a), Vector(b); n = max(int((b-a).length/min(r0, r1)*1.6)+2, 3)
    for i in range(n):
        f = i/(n-1); r = r0+(r1-r0)*f; ball(bm, a.lerp(b, f), (r, r, r), sub=1 if r < .09 else 2)


_b0, _l0 = stone.box, stone.lathe
def under(c, d, h0, h1, w, t_, col, top=True):
    """box with an underside, for ledges seen from below"""
    _b0(c, d, h0, h1, w, t_, col, top)
    if h0 > 2.2:
        c = np.array(c, float); d = np.array(d, float); d = d/np.linalg.norm(d); o = np.array((-d[1], d[0]))
        quad(*[P(q[0], h0, q[1]) for q in (c+d*a*w/2+o*b*t_/2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)))], tuple(k*.9 for k in col), (0, -1, 0))
def capped(c, profile, *a, **k):
    if profile[0][1] > 2.2 and profile[0][0] > .1: profile = [(.02, profile[0][1])]+list(profile)
    _l0(c, profile, *a, **k)
stone.box = box = under; stone.lathe = lathe = capped


def cloth(bm, a, b, w0, w1, t):
    """a flat fall of cloth from a down to b"""
    a, b = Vector(a), Vector(b)
    for i in range(9):
        f = i/8; ball(bm, a.lerp(b, f), (t, w0+(w1-w0)*f, (a-b).length/10+t), sub=2)


def bake(bm, tris, voxel):
    me = bpy.data.meshes.new('s'); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('s', me); bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
    bpy.ops.object.modifier_apply(modifier='r')
    m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris/(len(ob.data.polygons)*2))
    bpy.ops.object.modifier_apply(modifier='d')
    me = ob.data; me.calc_loop_triangles()
    co = [v.co.copy() for v in me.vertices]; out = [(co[t.vertices[0]], co[t.vertices[1]], co[t.vertices[2]], t.normal.z) for t in me.loop_triangles]
    bpy.data.objects.remove(ob)
    return out


def man(bm, base, arm='cross', crown=True, cloak=True):
    """a robed standing figure about 3.1 high, facing +x"""
    o = Vector(base); V3 = lambda x, y, z: o+Vector((x, y, z))
    limb(bm, V3(0, 0, .1), V3(0, 0, 1.55), .50, .30)                      # gown
    for y in (-.3, -.1, .14, .32): limb(bm, V3(.30, y*1.25, .08), V3(.20, y*.7, 1.4), .10, .07)      # its folds
    ball(bm, V3(0, 0, 1.95), (.30, .44, .55)); ball(bm, V3(.02, 0, 2.28), (.26, .50, .22))
    ball(bm, V3(.05, 0, 2.72), (.20, .19, .24)); ball(bm, V3(.17, 0, 2.58), (.12, .13, .20))      # head, beard
    if crown: limb(bm, V3(.03, 0, 2.92), V3(.03, 0, 3.05), .17, .19); ball(bm, V3(.03, 0, 3.14), (.05, .05, .09))
    else: ball(bm, V3(.02, 0, 2.90), (.22, .21, .18)); limb(bm, V3(0, 0, 3.0), V3(-.02, 0, 3.3), .09, .05)
    if cloak:
        cloth(bm, V3(-.28, 0, 2.3), V3(-.55, 0, .25), .48, .72, .11)
        for s in (-1, 1): limb(bm, V3(-.1, s*.45, 2.25), V3(-.4, s*.62, .7), .14, .10)
    limb(bm, V3(0, .46, 2.25), V3(.20, .62, 1.75), .14, .11); limb(bm, V3(.20, .62, 1.75), V3(.52, .46, 1.65), .11, .08)      # one arm bent
    if arm == 'down': limb(bm, V3(0, -.46, 2.25), V3(.08, -.62, 1.65), .14, .11); limb(bm, V3(.08, -.62, 1.65), V3(.30, -.58, 1.25), .11, .08); hand = V3(.34, -.58, 1.2)
    else: limb(bm, V3(0, -.46, 2.25), V3(.25, -.80, 2.35), .14, .11); limb(bm, V3(.25, -.80, 2.35), V3(.42, -.88, 2.85), .11, .08); hand = V3(.44, -.89, 2.92)
    return hand


def statue(arm, crown=True, cloak=True):
    bm = bmesh.new(); hand = man(bm, (0, 0, 0), arm, crown, cloak); tris = bake(bm, 2200, .04)
    rods = []      # staffs, crosses and swords stay crisp: boxes of their own, (from, to, thickness)
    if arm == 'cross':
        rods += [((hand.x, hand.y, 1.3), (hand.x, hand.y, 4.1), .07)]
        for h, w in ((3.7, .42), (3.92, .28)): rods += [((hand.x, hand.y-w, h), (hand.x, hand.y+w, h), .06)]
    elif arm == 'sword': rods += [((hand.x, hand.y, hand.z-.2), (hand.x+.35, hand.y-.1, hand.z+1.25), .09), ((hand.x-.02, hand.y-.22, hand.z+.05), (hand.x+.1, hand.y+.2, hand.z+.05), .07)]
    elif arm == 'staff': rods += [((hand.x, hand.y, .1), (hand.x, hand.y, 3.5), .08)]
    else: rods += [((hand.x, hand.y, .15), (hand.x+.12, hand.y, 1.35), .10), ((hand.x+.11, hand.y-.22, 1.3), (hand.x+.11, hand.y+.22, 1.3), .07)]
    return tris, rods


def loft(bm, pts, step=.10):
    """a smooth body through ellipses: (x, y, z, half length, half width, half height)"""
    P_ = [np.array(p, float) for p in pts]
    for i in range(len(P_)-1):
        a, b, c, d = P_[max(i-1, 0)], P_[i], P_[i+1], P_[min(i+2, len(P_)-1)]; n = max(int(np.linalg.norm(c[:3]-b[:3])/step), 2)
        for k in range(n+(i == len(P_)-2)):
            f = k/n; q = .5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3); ball(bm, q[:3], np.maximum(q[3:], .02), sub=2)


def horse(bm, pose, rear=False, seed=0):
    """facing +x, hooves on 0, about 3.2 to the poll; pose: how high the head is carried and which fore leg is lifted"""
    head, lift = pose; rnd = random.Random(seed); b = bmesh.new(); up_ = head*.18
    loft(b, [(-1.28, 0, 1.72, .22, .34, .40), (-.95, 0, 1.82, .3, .52, .56), (-.55, 0, 1.86, .3, .53, .55), (-.05, 0, 1.78, .3, .50, .52), (.4, 0, 1.76, .3, .53, .60), (.8, 0, 1.82, .3, .49, .62), (1.12, 0, 1.80, .2, .34, .44)])
    top = Vector((1.62, 0, 3.08+up_)); loft(b, [(.72, 0, 2.05, .42, .34, .46), (1.05, 0, 2.42, .36, .25, .40), (1.34, 0, 2.80+up_*.6, .30, .19, .30), (1.52, 0, 3.04+up_, .22, .16, .20), tuple(top)+(.18, .15, .17)])
    nose = top+Vector((.42+.12*head, 0, -.74+.12*head)); mid = top.lerp(nose, .42)
    loft(b, [tuple(top)+(.18, .15, .17), tuple(mid+Vector((-.03, 0, .02)))+(.16, .145, .19), tuple(top.lerp(nose, .75))+(.12, .10, .12), tuple(nose)+(.125, .105, .115)], .06)
    for s in (-1, 1):
        limb(b, top+Vector((-.03, s*.09, .12)), top+Vector((.0, s*.12, .38)), .065, .025); ball(b, mid+Vector((.02, s*.12, .10)), (.05, .04, .05))      # ears, eyes
        fx = .10*s*(1 if lift >= 0 else -1); hx = -.12*s
        if s == lift or rear:
            k = .12*s if rear else 0; loft(b, [(.80, s*.30, 1.62, .27, .20, .34), (1.12, s*.31, 1.38, .19, .15, .19), (1.50+k, s*.30, 1.30+k, .12, .11, .12)]); loft(b, [(1.50+k, s*.30, 1.30+k, .12, .11, .12), (1.42+k, s*.30, .95+k, .075, .07, .1), (1.30+k, s*.30, .72+k, .09, .085, .09), (1.22+k, s*.30, .58+k, .12, .11, .09)], .06)
        else: loft(b, [(.78, s*.30, 1.55, .28, .20, .34), (.80+fx*.4, s*.31, 1.15, .18, .15, .2), (.86+fx, s*.30, .74, .12, .115, .13), (.84+fx, s*.30, .42, .075, .07, .12), (.86+fx, s*.30, .20, .10, .09, .09), (.92+fx, s*.30, .08, .15, .12, .09)], .07)
        loft(b, [(-.88, s*.30, 1.62, .36, .25, .42), (-.72+hx*.5, s*.34, 1.18, .25, .18, .25), (-1.06+hx, s*.33, .78, .13, .11, .15), (-1.02+hx, s*.33, .45, .085, .075, .12), (-1.0+hx, s*.33, .20, .10, .09, .09), (-.93+hx, s*.33, .08, .15, .12, .09)], .07)
    for i in range(16):      # the mane falls to one side in locks
        f = i/15; c = Vector((.72, 0, 2.45)).lerp(top+Vector((-.12, 0, .16)), f)+Vector((-.10*math.sin(f*3.1), 0, .06*math.sin(f*3.1))); side = 1 if seed % 2 else -1
        limb(b, c, c+Vector((-.10-.08*rnd.random()-(.3 if rear else 0), side*(.20+.06*rnd.random()), -.42-.14*rnd.random()+(.35 if rear else 0))), .10, .045)
    limb(b, top+Vector((.02, 0, .14)), top+Vector((.2, 0, -.14)), .07, .04)
    for y, x in ((0, 0), (.10, -.06), (-.10, -.04)): loft(b, [(-1.42, y*.4, 2.0, .10, .10, .10), (-1.72+x, y, 1.72, .13, .11, .16), (-1.80+x, y*1.4, 1.15, .12, .11, .2), (-1.66+x, y*1.2, .55, .06, .06, .16)])      # tail
    me = bpy.data.meshes.new('b'); b.to_mesh(me); b.free()
    if rear: me.transform(Matrix.Translation((-1.0, 0, 0)) @ Matrix.Rotation(-math.radians(27), 4, 'Y') @ Matrix.Translation((1.0, 0, 0)))
    bm.from_mesh(me)


def rider(pose, arm, seed, cape=1.0):
    random.seed(seed); bm = bmesh.new(); horse(bm, pose, seed=seed); L = lambda *q: loft(bm, q, .08)
    ball(bm, (.0, 0, 2.25), (.62, .52, .16)); ball(bm, (0, 0, 1.75), (.5, .60, .5))      # saddle cloth
    for i in range(9): a = -.55+i*.14; [ball(bm, (a, s*.60, 1.35), (.06, .04, .12)) for s in (-1, 1)]      # its fringe
    for s in (-1, 1):
        L((-.05, s*.26, 2.42, .24, .20, .22), (.35, s*.52, 2.22, .19, .16, .18), (.62, s*.60, 1.98, .15, .13, .15)); L((.62, s*.60, 1.98, .15, .13, .15), (.52, s*.64, 1.55, .13, .11, .15), (.46, s*.66, 1.22, .10, .09, .12)); L((.44, s*.66, 1.16, .11, .09, .09), (.72, s*.66, 1.10, .13, .085, .07))
    L((-.06, 0, 2.42, .30, .36, .24), (-.02, 0, 2.78, .25, .33, .28), (.02, 0, 3.12, .27, .42, .26), (.02, 0, 3.32, .20, .36, .14)); ball(bm, (.06, 0, 3.46), (.13, .12, .16))
    ball(bm, (.09, 0, 3.70), (.165, .145, .20)); ball(bm, (.25, 0, 3.69), (.05, .035, .06)); L((.19, 0, 3.58, .09, .11, .10), (.24, 0, 3.40, .08, .10, .12), (.24, 0, 3.22, .04, .05, .09))      # head, nose, beard
    L((.05, 0, 3.82, .20, .185, .12), (.03, 0, 3.95, .15, .14, .10), (.01, 0, 4.08, .07, .07, .10), (0, 0, 4.42, .022, .022, .12)); limb(bm, (.20, .0, 3.80), (.20, .0, 3.80), .06, .06)
    if seed in (4, 6):      # feathers standing out from the helmet
        for s in (-1, 1): L((-.02, s*.15, 3.92, .06, .04, .07), (-.10, s*.32, 4.02, .10, .06, .09), (-.20, s*.46, 4.20, .09, .035, .11), (-.30, s*.50, 4.40, .03, .02, .06))
    elif seed == 5: L((-.12, 0, 4.0, .08, .05, .09), (-.30, 0, 4.18, .10, .05, .12), (-.52, 0, 4.12, .08, .045, .12), (-.66, 0, 3.90, .04, .03, .08))
    for i in range(12):      # the skirt of the coat, in folds over saddle and thighs
        a = TAU*i/12; L((.26*math.cos(a), .30*math.sin(a), 2.62, .10, .10, .12), (.44*math.cos(a), .50*math.sin(a), 2.40, .10, .10, .12), (.52*math.cos(a), .62*math.sin(a), 2.12+.10*(i % 2), .07, .07, .12))
    for s in (-1, 1): L((.06, s*.40, 3.30, .16, .16, .11), (.24, s*.16, 3.12, .10, .13, .10))      # the collar of the cape
    for i in range(11):      # the cape: folds from the shoulders over the rump
        y = (i-5)/5; L((-.16, y*.38, 3.30-.08*abs(y), .09, .07, .10), (-.42, y*.52, 2.85, .09, .07+.03*(i % 2), .2), (-.72-.10*(i % 2), y*.70, 2.38-.18*abs(y), .13, .09, .16), (-1.12*cape+.05*(i % 2), y*.80, 1.95-.42*abs(y), .11, .09, .2), (-1.24*cape, y*.86, 1.50-.45*abs(y), .07, .07, .14))
    L((.02, .42, 3.24, .13, .12, .13), (.22, .56, 2.90, .11, .10, .13), (.42, .52, 2.72, .09, .09, .09)); L((.42, .52, 2.72, .09, .09, .09), (.66, .34, 2.72, .08, .08, .08), (.86, .14, 2.78, .08, .08, .08))
    if arm == 'up': L((.02, -.42, 3.24, .13, .12, .13), (.18, -.70, 3.18, .11, .10, .11), (.40, -.80, 3.02, .09, .09, .09)); L((.40, -.80, 3.02, .09, .09, .09), (.52, -.80, 3.30, .08, .08, .1), (.56, -.80, 3.52, .08, .08, .08)); rod = [((.56, -.80, 1.7), (.56, -.80, 5.3), .06), ((.56, -.80, 5.25), (.56, -.80, 5.6), .1)]
    else: L((.02, -.42, 3.24, .13, .12, .13), (-.02, -.66, 2.92, .11, .10, .13), (.05, -.72, 2.62, .09, .09, .09)); L((.05, -.72, 2.62, .09, .09, .09), (.28, -.70, 2.56, .08, .08, .08), (.44, -.68, 2.60, .08, .08, .08)); rod = [((.50, -.69, 2.66), (-.55, -.76, 1.95), .07)]
    rod += [((2.0, s*.10, 2.55+pose[0]*.2), (.88, s*.12, 2.76), .03) for s in (-1, 1)]
    return bake(bm, 15000, .032), rod


def team(rear=True):
    """the chariot of War (rearing horses) or of Peace (walking): two horses, a car on wheels and the figure in it"""
    bm = bmesh.new()
    for s, pose in ((-1, (.7, 1)), (1, (.2, -1))):
        h = bmesh.new(); horse(h, pose, rear, 3 if s > 0 else 4); me = bpy.data.meshes.new('h'); h.to_mesh(me); h.free(); me.transform(Matrix.Translation((.7+.15*s, s*.62, 0))); bm.from_mesh(me)
    for i in range(9): a = -1.5+i*.375; ball(bm, (-1.95+.35*math.cos(a), .75*math.sin(a), 1.35), (.24, .20, .55))      # the front of the car
    ball(bm, (-2.15, 0, .9), (.75, .7, .16)); hand = man(bm, (-2.25, 0, .85), 'up', False, True)
    tris = bake(bm, 22000, .04); rods = [((hand.x, hand.y, hand.z-.5), (hand.x+.5, hand.y, 5.0), .10), ((-1.3, 0, 1.0), (1.3, 0, 1.45), .09)]
    for s in (-1, 1):
        c = Vector((-2.2, s*.98, .75))
        for i in range(16):
            t0, t1 = TAU*i/16, TAU*(i+1)/16; p = c+Vector((math.cos(t0), 0, math.sin(t0)))*.74; q = c+Vector((math.cos(t1), 0, math.sin(t1)))*.74; rods.append((tuple(p), tuple(q), .12))
            if i % 2 == 0: rods.append((tuple(c), tuple(p), .06))
        rods.append((tuple(c-Vector((0, s*.12, 0))), tuple(c+Vector((0, s*.14, 0))), .24))
    return tris, rods


def group():
    """two allegorical figures on an outer end"""
    bm = bmesh.new(); h1 = man(bm, (0, .55, 0), 'up', False, True); man(bm, (.1, -.6, 0), 'down', False, True); ball(bm, (-.2, 0, .5), (.7, 1.2, .55))
    return bake(bm, 4200, .05), [((h1.x, h1.y, h1.z-.6), (h1.x+.1, h1.y, h1.z+.9), .09)]


def place(piece, x, z, h, face, s=1.0, col=BRONZE):
    """a sculpted piece with its +x turned to face (a direction in x, z)"""
    tris, rods = piece; f = np.array(face, float)/np.linalg.norm(face); r = np.array((-f[1], f[0]))
    def G(p): q = np.array((x, z))+(f*p[0]-r*p[1])*s; return P(q[0], h+p[2]*s, q[1])
    for a, b, c, nz in tris:
        k = 1+.20*nz-.12*(nz < -.3)
        stone.tri(G(a), G(c), G(b), jit(tuple(v*k for v in col), .05))
    for a, b, t in rods:
        a, b = Vector(a), Vector(b); d = (b-a).normalized(); u = d.orthogonal().normalized()*t/2; w = d.cross(u)
        K = [u+w, w-u, -u-w, u-w]
        for i in range(4):
            p, q = K[i], K[(i+1) % 4]; m = (p+q)/2; g = G(a+m); o = np.subtract(g, G(a))
            quad(G(a+p), G(a+q), G(b+q), G(b+p), col, tuple(o))
        quad(*[G(b+k) for k in K], col, tuple(np.subtract(G(b), G(a))))


# ---------------------------------------------------------------- the column and the chieftains
FRONT = np.array((-.707, .707))      # towards Andrássy út
ACROSS = np.array((.707, .707))


def carved(c, d, o, w, h0, h1, col, n, seed):
    """a carved frieze or relief: shallow lumps on a field"""
    rnd = random.Random(seed); c = np.array(c, float); d = np.array(d, float); o = np.array(o, float)
    quad(*[P(*(lambda p, h: (p[0], h, p[1]))(c+d*a+o*.02, h)) for a, h in ((-w/2, h0), (w/2, h0), (w/2, h1), (-w/2, h1))], col, (o[0], 0, o[1]))
    def tile(a, h, ra, rh, e, cl):      # one lump of the carving: a low diamond-shaped boss
        rim = [(a+ra*math.cos(TAU*k/6), h+rh*math.sin(TAU*k/6)) for k in range(6)]
        at = lambda a, h, e: (lambda p: P(p[0], h, p[1]))(c+d*a+o*e)
        for k in range(6):
            (a0, h0_), (a1, h1_) = rim[k], rim[(k+1) % 6]; t = TAU*(k+.5)/6
            quad(at(a0, h0_, .03), at(a1, h1_, .03), at(a, h, e), at(a, h, e), jit(cl, .05), (o[0]+d[0]*math.cos(t)*.5, math.sin(t)*.5, o[1]+d[1]*math.cos(t)*.5))
    H = h1-h0
    for i in range(n*3):      # twining shapes rather than a row of bars
        a = -w/2+w*(i+.5)/(n*3); mid = h0+H*(.5+.22*math.sin(i*1.3)+rnd.uniform(-.06, .06))
        tile(a, mid, w/n*.34, H*rnd.uniform(.2, .3), rnd.uniform(.08, .12), col)
        tile(a+rnd.uniform(-.1, .1)*w/n, h0+H*.5-(mid-h0-H*.5)*1.1, w/n*.2, H*.16, .07, col)


def square(h0, h1, w, col):
    box((0, 0), FRONT, h0, h1, w, w, col)


# column, pedestal and platform: built round 0, 0 and set back to the mapped foot of the column
OFF = -FRONT*3.35; from_ = len(stone.V) if hasattr(stone, 'V') else None
_P, _box, _lathe, _quad, _carved, _place = stone.P, stone.box, stone.lathe, stone.quad, carved, place
def box(c, *a, **k): _box(np.array(c, float)+OFF, *a, **k)
def lathe(c, *a, **k): _lathe(tuple(np.array(c, float)+OFF), *a, **k)
def carved(c, *a, **k): _carved(np.array(c, float)+OFF, *a, **k)
S2 = lambda a, e, h: P(*(lambda q: (q[0], h, q[1]))(ACROSS*a+FRONT*e+OFF))


# the platform of the horsemen: a block towards the avenue, slanting sides, a carved frieze all round
RING = [(-2.3, 7.4), (2.3, 7.4), (2.3, 6.3), (4.6, 6.3), (7.65, 3.6), (7.65, -4.2), (4.4, -7.2), (-4.4, -7.2), (-7.65, -4.2), (-7.65, 3.6), (-4.6, 6.3), (-2.3, 6.3)]
def grown(g):
    n = len(RING); out = []
    for i in range(n):
        p, a, b = (np.array(RING[j % n], float) for j in (i, i-1, i+1)); d0, d1 = (p-a)/np.linalg.norm(p-a), (b-p)/np.linalg.norm(b-p); n0, n1 = np.array((-d0[1], d0[0])), np.array((-d1[1], d1[0]))
        n0, n1 = (v if v@v > 0 else v for v in (n0, n1)); m = (n0+n1)/(1+n0@n1); out.append(p+m*g)
    return out
def tier(h0, h1, g0, g1, col, top=True):
    K0, K1 = grown(g0), grown(g1); n = len(K0)
    for i in range(n):
        j = (i+1) % n; e = np.array(K0[j])-K0[i]; o = np.array((-e[1], e[0])); w = ACROSS*o[0]+FRONT*o[1]
        quad(S2(*K0[i], h0), S2(*K0[j], h0), S2(*K1[j], h1), S2(*K1[i], h1), jit(col, .025), (w[0], 0, w[1]))
    if top: stone.floor_poly([(q[0], q[2]) for q in (S2(*k, 0) for k in K1)], h1, col)
G0 = 1. if (lambda K: abs(K[5][0]) > 7.65)(grown(.5)) else -1.
for h0, h1, g, col in ((-1, .16, 1.9, SHADE), (.16, .32, 1.5, STONE), (.32, .48, 1.1, STONE), (.48, .64, .7, STONE), (.64, .95, .35, TRIM)): tier(h0, h1, g*G0, g*G0, col)
tier(.95, 1.15, .3*G0, .02*G0, TRIM, False); tier(1.15, 2.2, 0, 0, STONE, False); tier(2.2, 2.35, .05*G0, .22*G0, TRIM, False); tier(2.35, 2.65, .32*G0, .32*G0, TRIM)
for i in range(len(RING)):
    a, b = np.array(RING[i], float), np.array(RING[(i+1) % len(RING)], float); L = np.linalg.norm(b-a); d = (b-a)/L; o = np.array((-d[1], d[0]))*G0; W3 = lambda v: ACROSS*v[0]+FRONT*v[1]
    if L > 1.5: carved(W3((a+b)/2+o*.01), W3(d), W3(o), L-.3, 1.35, 2.1, (.60, .52, .38), int(L*3), i)
_box(FRONT*(7.4-.9)+OFF, ACROSS, 2.65, 2.95, 2.5, 2.7, TRIM)

# the pedestal of the column: courses of large blocks, a carved band under the cornice
square(2.65, 3.1, 6.0, TRIM); square(3.1, 3.5, 5.2, STONE); square(3.5, 3.75, 4.8, TRIM)
for i in range(9):
    h = 3.75+i*.62; square(h, h+.6, 4.42, jit(STONE, .02)); square(h+.59, h+.63, 4.38, SHADE)
    for u in (FRONT, ACROSS, -FRONT, -ACROSS):
        d = np.array((-u[1], u[0]))
        for x in ((-1.1, .5) if i % 2 else (-.4, 1.2)): box(u*2.2+d*x, d, h+.02, h+.58, .03, .05, SHADE, False)
square(9.33, 9.5, 4.6, TRIM); square(9.5, 10.35, 4.42, STONE); square(10.35, 10.5, 4.7, TRIM); square(10.5, 10.68, 5.0, TRIM); square(10.68, 11.0, 5.4, TRIM); square(11.0, 11.12, 5.1, SHADE); square(11.12, 12.0, 3.7, STONE)
for u in (FRONT, ACROSS, -FRONT, -ACROSS):
    d = np.array((-u[1], u[0])); carved(u*2.21, d, u, 4.2, 9.55, 10.3, (.60, .52, .38), 14, 40)
    for x in np.arange(-2.2, 2.3, .3): box(u*2.4+d*x, d, 10.35, 10.5, .14, .16, TRIM, False)
box(FRONT*2.22, ACROSS, 6.3, 8.4, 3.0, .05, TRIM)
for i in range(4): box(FRONT*2.25, ACROSS, 6.6+i*.42, 6.78+i*.42, 2.4-(i % 2)*.5, .03, SHADE, False)      # the inscription, only marks

# the fluted shaft and its capital
lathe((0, 0), [(1.75, 12.0), (1.78, 12.2), (1.6, 12.35), (1.42, 12.45), (1.55, 12.62), (1.32, 12.8)], 36, TRIM)


def shaft(h0, h1, r0, r1, n=24):
    for i in range(n*3):
        t0, t1 = TAU*i/(n*3), TAU*(i+1)/(n*3); k = lambda j: .90 if j % 3 else 1.0
        q = [P(math.cos(t)*r*k(j)+OFF[0], h, math.sin(t)*r*k(j)+OFF[1]) for t, r, h, j in ((t0, r0, h0, i), (t1, r0, h0, i+1), (t1, r1, h1, i+1), (t0, r1, h1, i))]
        tm = (t0+t1)/2; quad(*q, jit(STONE, .012), (math.cos(tm), 0, math.sin(tm)))


for i in range(8): a, b = i/8, (i+1)/8; sw = lambda f: 1.24-.33*f**1.6; shaft(12.8+18.4*a, 12.8+18.4*b, sw(a), sw(b))      # the capital belongs to the scan of the Archangel

# the seven chieftains, Árpád before the rest
RIDERS = [rider((.25, 0), 'down', 2, 1.05), rider((-.6, 1), 'down', 3), rider((.5, -1), 'up', 4), rider((.2, 0), 'up', 5), rider((-.2, 1), 'down', 6)]
for a, e, turn, which, s in ((0, 6.6, 0, 0, 1.18), (-3.5, 4.3, -.28, 3, 1.12), (-5.6, 1.7, -.75, 4, 1.12), (-5.9, -1.9, -1.35, 1, 1.12), (3.5, 4.3, .28, 1, 1.12), (5.6, 1.7, .75, 2, 1.12), (5.9, -1.9, 1.35, 4, 1.12)):
    u = FRONT*math.cos(turn)+ACROSS*math.sin(turn); p = ACROSS*a+FRONT*e+OFF; place(RIDERS[which], p[0], p[1], 2.95 if which == 0 else 2.65, u, s)
box, lathe, carved = _box, _lathe, _carved

# the tomb of the unknown soldier before the monument (its railing is the city's)
c = FRONT*14.5; box(c, ACROSS, -.2, .35, 4.6, 2.6, STONE); box(c, ACROSS, .35, .75, 3.9, 1.9, (.80, .77, .71)); box(c, ACROSS, .75, .82, 3.5, 1.5, TRIM)
for i in range(3): box(c+FRONT*(.3-i*.3), ACROSS, .82, .835, 2.4-i*.5, .12, SHADE)

# ---------------------------------------------------------------- the two colonnades
CX, CZ = 1741.0, -1962.5
MAPPED = np.array([(1732.0, -2008.6), (1736.1, -2009.9), (1739.8, -2010.0), (1744.6, -2009.7), (1749.1, -2008.6), (1752.3, -2006.7), (1755.4, -2004.3)])      # the seven kings of one side
s_ = np.linalg.lstsq(np.c_[2*MAPPED, np.ones(7)], (MAPPED**2).sum(1), rcond=None)[0]; ce = s_[:2]; Ra = math.sqrt(s_[2]+ce@ce); th = np.unwrap([math.atan2(p[1]-ce[1], p[0]-ce[0]) for p in MAPPED])
STEP, th0 = np.polyfit(range(7), th, 1); a0, a1 = th0-STEP, th0+7*STEP      # the end piers stand one bay further
print('colonnade: radius %.1f, bay %.2f m' % (Ra, abs(STEP)*Ra))

KINGS = [statue('cross'), statue('sword'), statue('staff', False), statue('down'), statue('sword', False), statue('staff')]
WAR, PEACE, GROUP = team(True), team(False), group()
for mir in (0, 1):
    def at(t, r):
        v = ce+np.array([math.cos(t), math.sin(t)])*r
        if mir: return np.array([-(v[1]-CZ), -(v[0]-CX)])
        return v-(CX, CZ)
    N = 24; da = a1-a0
    def band(r0, r1, h0, h1, col, t0=a0, t1=a1, n=N):
        """a curved course from radius r0 to r1"""
        for k in range(n):
            u, w = t0+(t1-t0)*k/n, t0+(t1-t0)*(k+1)/n; q = [at(u, r0), at(w, r0), at(w, r1), at(u, r1)]
            cl = jit(col, .03); mid = sum(q)/4
            for a, b in ((q[0], q[1]), (q[2], q[3])):
                o = (a+b)/2-mid; quad(P(a[0], h0, a[1]), P(b[0], h0, b[1]), P(b[0], h1, b[1]), P(a[0], h1, a[1]), cl, (o[0], 0, o[1]))
            for h, up in ((h0, -1), (h1, 1)): quad(*[P(e[0], h, e[1]) for e in q], cl, (0, up, 0))
        for t, s in ((t0, -1), (t1, 1)):
            a, b = at(t, r0), at(t, r1); o = at(t+s*.01, r0)-a
            quad(P(a[0], h0, a[1]), P(b[0], h0, b[1]), P(b[0], h1, b[1]), P(a[0], h1, a[1]), col, (o[0], 0, o[1]))
    sg = 1 if a1 > a0 else -1; K = lambda m: sg*m/Ra; O_, I_ = a0-K(2.35), a1+K(2.35)      # the outer end, the end at the column
    def ring(g, h0, h1, col, w=2.1):
        """a course under or over everything: g beyond the wall face"""
        band(Ra-w-g, Ra+w+g, h0, h1, col, O_-K(g), I_+K(g))
        c = at(I_, Ra); lathe(tuple(c), [(w+g, h0), (w+g, h1), (.02, h1)], 28, col, jitter=.012)      # the rounded end towards the column
    for g, h0, h1, col in ((1.5, -1, .2, SHADE), (1.15, .2, .4, STONE), (.8, .4, .6, STONE), (.45, .6, .95, TRIM), (.2, .95, 2.65, STONE), (.42, 2.65, 2.8, TRIM), (.55, 2.8, 3.0, TRIM)): ring(g, h0, h1, col)
    # entablature: architrave in two steps, frieze, dentils, cornice, attic
    for g, h0, h1, col in ((-.35, 9.9, 10.15, TRIM), (-.27, 10.15, 10.4, TRIM), (-.18, 10.4, 10.5, SHADE), (-.35, 10.5, 11.05, STONE), (-.1, 11.05, 11.3, SHADE), (.4, 11.3, 11.42, TRIM), (.55, 11.42, 11.65, TRIM), (.62, 11.65, 11.72, SHADE), (-.15, 11.72, 12.3, STONE), (-.05, 12.3, 12.42, SHADE)): ring(g, h0, h1, col, 1.9)
    n = int(abs(I_-O_)*Ra/.36)
    for k in range(n):
        t = O_+(I_-O_)*(k+.5)/n
        for r in (Ra-1.98, Ra+1.98): p = at(t, r); box(p, at(t+.01, r)-p, 11.05, 11.28, .19, .24, TRIM, False)
    def column(p, d):
        box(p, d, 3.0, 3.2, 1.35, 1.35, TRIM); x, z = p
        lathe((x, z), [(.66, 3.2), (.69, 3.32), (.56, 3.45), (.60, 3.55), (.53, 3.65), (.53, 5.6), (.49, 7.6), (.44, 8.95)], 20, TRIM, jitter=.012)
        lathe((x, z), [(.44, 8.95), (.50, 9.0), (.45, 9.05), (.48, 9.35), (.62, 9.66)], 16, STONE)
        for row, (h, r) in enumerate(((9.05, .47), (9.3, .50))):
            for i in range(8):
                a = TAU*(i+.5*row)/8; u = np.array((math.cos(a), math.sin(a)))
                for j in range(3): box(p+u*(r+j*j*.04), (-u[1], u[0]), h+j*.1, h+.1+j*.1, .27-j*.05, .07+j*.03, jit(STONE, .05))
        box(p, d, 9.66, 9.9, 1.3, 1.3, TRIM)
    for k in range(1, 7):
        t = a0+da*(k+.5)/8
        for r in (Ra-1.2, Ra+1.2): p = at(t, r); column(p, at(t+.01, r)-p)
    for t in (a1+K(3.0),):      # the pair before the end pier
        for r in (Ra-1.1, Ra+1.1): p = at(t, r); column(p, at(t+.01, r)-p)
    for k in range(7):
        t = a0+da*(k+1)/8; p = at(t, Ra); inward = at(t, Ra-3)-p; d = at(t+.01, Ra)-p
        box(p, d, 3.0, 3.12, 1.7, 1.5, TRIM); box(p, d, 3.12, 3.3, 1.45, 1.25, BRONZE_D)
        place(KINGS[(k+mir*3) % 6] if (mir, k) != (0, 6) else KINGS[0], p[0], p[1], 3.3, inward, 1.0)
        q = at(t, Ra-2.3); u = inward/np.linalg.norm(inward); dd = np.array((-u[1], u[0]))      # the relief below
        box(q+u*.03, dd, 1.15, 2.5, 2.7, .08, TRIM); carved(q+u*.08, dd, u, 2.45, 1.25, 2.4, BRONZE, 9, 100+k+mir*7)
    for t, inner in ((a0, False), (a1, True)):
        p = at(t, Ra); d = at(t+.01, Ra)-p; d /= np.linalg.norm(d); inward = at(t, Ra-3)-p; u = inward/np.linalg.norm(inward)
        w, up_ = (4.2, 0) if inner else (4.4, .6)
        box(p, d, 3.0, 3.35, w+.4, 4.3, TRIM)
        for i in range(8): box(p, d, 3.35+i*.66, 4.01+i*.66, w, 3.9, jit(STONE, .025))
        box(p, d, 8.63, 8.78, w+.12, 4.02, TRIM); box(p, d, 8.78, 9.75, w, 3.9, STONE); box(p, d, 9.75, 9.9, w+.2, 4.1, TRIM)
        for o, a, L in ((u, d, w), (-u, d, w), (d, u, 3.9), (-d, u, 3.9)): carved(p+o*((3.9 if L == w else w)/2+.01), a, o, L-.3, 8.85, 9.68, (.60, .52, .38), 14, 60)
        if not inner:      # the outer ends stand forward and a little higher
            for h0, h1, g, col in ((9.9, 10.4, .1, TRIM), (10.4, 11.4, 0, STONE), (11.4, 11.65, .35, SHADE), (11.65, 11.9, 1.0, TRIM), (11.9, 12.25, 1.3, TRIM), (12.25, 12.95, .1, STONE), (12.95, 13.1, .3, TRIM), (13.1, 13.6, -.5, STONE), (13.6, 14.2, -1.1, STONE), (14.2, 14.9, -1.5, STONE), (14.9, 15.1, -1.2, TRIM)): box(p, d, h0, h1, w+g, 4.1+g, col)
            place(GROUP, p[0], p[1], 15.1, inward, 1.0)
        else:      # the carved block with a round front that carries the chariot
            c = p+d*sg*1.1
            for h0, h1, r, col in ((12.42, 12.7, 1.95, TRIM), (12.7, 13.95, 1.75, STONE), (13.95, 14.1, 1.95, TRIM), (14.1, 14.5, 1.85, (.20, .17, .13))):
                lathe(tuple(c), [(r, h0), (r, h1), (.02, h1)], 28, col, jitter=.012); box(c-d*sg*1.5, d, h0, h1, 3.0, r*2, col)
            for s in (-1, 1): carved(c-d*sg*1.45+u*s*1.76, d, u*s, 2.8, 12.78, 13.88, (.60, .52, .38), 7, 70)
            for i in range(5): a = math.atan2(d[1]*sg, d[0]*sg)+(i-2)*.6; v = np.array((math.cos(a), math.sin(a))); carved(c+v*1.76, (-v[1], v[0]), v, .95, 12.78, 13.88, (.60, .52, .38), 3, 80+i)
            q = c-d*sg*.7; place(PEACE if mir else WAR, q[0], q[1], 14.5, d*sg, .86)

eye = lambda a, b, h: (*(FRONT*a+ACROSS*b), h)
views = [(eye(110, -4, 2), eye(0, -1, 15)), (eye(15, -5, 3), eye(-1, 0, 6)), (eye(-90, -40, 45), eye(-10, 0, 6)), (eye(-12, -4, 9), eye(-37, -14, 14))]
save('heroes', views, (0, 0))
