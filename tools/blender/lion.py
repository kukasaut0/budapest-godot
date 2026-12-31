"""A Chain Bridge lion (Marschalkó János, 1852) lying on its pedestal, after photographs.
  Blender -b --factory-startup -P tools/blender/lion.py [-- preview_folder]
writes tools/budapest/models/chainlion.npz: local x forward, z to the side, h above the deck; landmarks.py turns and places it."""
import math, random, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
import stone

stone.STONE, stone.TRIM, stone.SHADE = (.50, .47, .41), (.56, .53, .46), (.38, .36, .31)
STONE, TRIM, SHADE = stone.STONE, stone.TRIM, stone.SHADE
HIDE, DARK, PLATE = (.55, .51, .43), (.14, .12, .10), (.16, .20, .17)
TOP = 3.4      # top of the pedestal above the deck
random.seed(3)
bm = bmesh.new()


def ball(c, r, rot=None, sub=3):
    """an ellipsoid; c=(forward, side, up) from the pedestal top, r its half sizes, rot a Euler turn"""
    m = Matrix.Translation(c) @ (rot.to_matrix().to_4x4() if rot else Matrix()) @ Matrix.Diagonal((*r, 1))
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1, matrix=m)


def limb(a, b, r0, r1):
    a, b = Vector(a), Vector(b); n = max(int((b-a).length/min(r0, r1)*2)+2, 3)
    for i in range(n):
        f = i/(n-1); r = r0+(r1-r0)*f; ball(a.lerp(b, f), (r, r, r), sub=2)


def lock(root, way, L, r):
    """one curl of the mane: a pointed tongue of stone hanging along way"""
    w = Vector(way).normalized(); q = w.to_track_quat('X', 'Z').to_euler()
    ball(Vector(root)+w*L*.35, (L*.55, r, r*.8), q, 1); ball(Vector(root)+w*L*.75, (L*.35, r*.6, r*.5), q, 1)


# body lying on its belly, haunches and tail
limb((-1.5, 0, .62), (.3, 0, .80), .62, .68); ball((-.3, 0, .70), (1.35, .66, .66)); ball((.45, 0, 1.0), (.75, .68, .85))
for s in (-1, 1):
    ball((-1.30, s*.44, .62), (.80, .30, .55))                      # thigh
    limb((-1.05, s*.70, .42), (-1.75, s*.76, .17), .25, .17); limb((-1.75, s*.76, .15), (-.85, s*.80, .13), .17, .14)
    ball((-.75, s*.80, .13), (.30, .19, .13))
    limb((.55, s*.48, .75), (.75, s*.55, .25), .30, .20); limb((.75, s*.55, .20), (1.95, s*.50, .17), .19, .16)      # fore legs stretched ahead
    ball((2.05, s*.50, .16), (.34, .25, .16))
    for t in (-.14, 0, .14): ball((2.32, s*.50+t, .10), (.15, .075, .09), sub=1)
limb((-1.9, .1, .35), (-2.15, .55, .10), .10, .08); limb((-2.15, .55, .10), (-1.4, .98, .08), .08, .07); ball((-1.25, .98, .10), (.24, .11, .10))
# neck, head, muzzle
limb((.55, 0, 1.15), (.95, 0, 1.95), .62, .48)
ball((1.08, 0, 2.02), (.50, .46, .48))
ball((1.45, 0, 1.86), (.36, .30, .23))                              # muzzle
ball((1.74, 0, 1.93), (.12, .15, .11), sub=2)                       # nose
for s in (-1, 1):
    ball((1.56, s*.16, 1.82), (.22, .18, .16), sub=2); ball((1.42, s*.22, 2.19), (.17, .14, .09), Vector((s*.25, .2, 0)).to_track_quat('X', 'Z').to_euler() if False else None, 2)
    ball((.98, s*.40, 2.47), (.09, .15, .17), sub=2)                # ear
limb((1.52, 0, 2.20), (1.70, 0, 1.98), .09, .09)                    # bridge of the nose
ball((1.38, 0, 1.50), (.30, .22, .11))                              # lower jaw, open mouth
ball((1.50, 0, 1.40), (.17, .17, .13), sub=2)                       # tuft of the chin
# the mane: curls in rows from the brow down over the shoulders and chest
for row in range(11):
    f = row/10
    c = Vector((1.05, 0, 2.30)).lerp(Vector((.40, 0, .95)), f); rad = .45+.38*math.sin(min(f*1.35, 1)*math.pi/2)
    axis = Vector((.45, 0, .9)).normalized(); side = Vector((0, 1, 0)); front = side.cross(axis).normalized()
    if front.x < 0: front = -front
    n = 17
    for i in range(n):
        a = 2*math.pi*(i+.5*(row % 2))/n+random.uniform(-.12, .12)
        out = front*math.cos(a)+side*math.sin(a)
        if math.cos(a) > .55 and row < 5: continue                   # the face stays bare
        root = c+out*rad*random.uniform(.86, 1.0)
        way = out*.35+Vector((-.45, 0, -1.0 if row > 1 else -.2))+Vector((random.uniform(-.2, .2), random.uniform(-.25, .25), 0))
        lock(root, way, random.uniform(.40, .66), random.uniform(.11, .15))
for i in range(9):      # the ruff framing the face
    a = math.pi*(i/8)*1.5-math.pi*.25
    root = Vector((1.18, math.cos(a)*.47, 2.02+math.sin(a)*.47)); lock(root, (-.5, math.cos(a)*.8, math.sin(a)*.8), .42, .10)

me = bpy.data.meshes.new('lion'); bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new('lion', me); bpy.context.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .035
bpy.ops.object.modifier_apply(modifier='r')
n = len(ob.data.polygons)
m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, 7000/(n*2))
bpy.ops.object.modifier_apply(modifier='d')
me = ob.data; me.calc_loop_triangles()
co = [v.co.copy() for v in me.vertices]; tris = [(tuple(t.vertices), t.normal.copy()) for t in me.loop_triangles]


def G(p): return P(p.x, p.z+TOP, -p.y)


for (i, j, k), nrm in tris:
    mid = (co[i]+co[j]+co[k])/3
    shade = 1+.06*nrm.z-.10*(nrm.z < -.3)
    col = tuple(min(v*shade, 1) for v in HIDE)
    if 1.3 < mid.x and abs(mid.y) < .23 and 1.57 < mid.z < 1.70: col = DARK      # inside the mouth
    stone.tri(G(co[i]), G(co[k]), G(co[j]), jit(col, .025))
for s in (-1, 1): box((1.55, -s*.19), (0, 1), TOP+2.06, TOP+2.13, .13, .08, DARK)      # eyes
box((1.86, 0), (0, 1), TOP+1.93, TOP+2.0, .17, .04, DARK)                              # nostrils

# the pedestal: two courses of blocks, the upper with a cornice, a coat of arms on its front
A = (1, 0)
box((0, 0), A, -2.5, .9, 5.9, 2.9, STONE); box((0, 0), A, .9, 1.1, 6.1, 3.1, TRIM)
box((0, 0), A, 1.1, TOP-.45, 5.3, 2.35, STONE)
for h0, h1, e in ((TOP-.45, TOP-.3, .15), (TOP-.3, TOP-.12, .42), (TOP-.12, TOP, .34)): box((0, 0), A, h0, h1, 5.3+e, 2.35+e, TRIM)
for x in (-.9, .9):
    for s in (-1, 1): box((x, s*1.18), A, 1.1, TOP-.45, .03, .02, SHADE, False); box((x, s*1.46), A, -2.5, .9, .03, .02, SHADE, False)
for i in range(17): box((-2.1+i*.26, 1.185), A, 2.2, 2.42, .14, .015, SHADE, False); box((-2.1+i*.26, -1.185), A, 2.2, 2.42, .14, .015, SHADE, False)      # the lettering
box((2.66, 0), (0, 1), 1.45, 2.75, 1.0, .08, SHADE); box((2.71, 0), (0, 1), 1.55, 2.6, .76, .06, PLATE)
box((2.75, 0), (0, 1), 1.75, 2.3, .34, .05, (.24, .29, .24)); box((2.75, 0), (0, 1), 2.34, 2.52, .42, .05, (.24, .29, .24))

views = [((5.5, 6.5, 6.5), (0, 0, 3.4)), ((0, 10, 4.5), (0, 0, 3.0)), ((8, .5, 5.0), (0, 0, 3.4)), ((-6, -5, 7.5), (0, 0, 3.8))]
save('chainlion', views, (0, 0))
