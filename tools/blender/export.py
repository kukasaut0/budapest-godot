"""What the Blender scripts share: materials, meshes and the file the game reads, assets/budapest/blender.bin.
In Blender z is up and the front of a vehicle looks along -y; in the game y is up and the front looks along +z.
File: length of the table (uint32), the table as json {name: [first corner, corners]}, then 14 floats a corner:
place 3, normal 3, colour 4, roughness and metal 2, glow and limb 2. Three corners make a triangle."""
import json, math, struct
from pathlib import Path
import bpy, bmesh
import numpy as np
OUT = Path(__file__).resolve().parents[2]/'assets/budapest/blender.bin'
# colour as in prop_kit.gd and vehicle_kit.gd, roughness, metal, glow (1 headlamp, 3 window lit at night)
MATS = dict(honey=((.74, .40, .010), .35, 0, 0), stripe=((.14, .17, .26), .35, 0, 0), stone=((.40, .41, .41), .6, 0, 0), ink=((.010, .011, .013), .3, 0, 0), glass=((.018, .024, .028), .05, 0, 3),
    screen=((.018, .024, .028), .05, 0, 3), black=((.02, .02, .022), .75, 0, 0), rubber=((.012, .012, .013), .9, 0, 0), plate=((.36, .37, .38), .5, .5, 0), iron=((.035, .04, .038), .48, 0, 0),
    lamp=((.8, .82, .84), .1, 0, 1), rear=((.34, .012, .01), .15, 0, 0), amber=((.75, .22, .01), .15, 0, 0), steel=((.42, .43, .44), .3, .9, 0),
    lining=((.46, .47, .47), .55, 0, -1), floor=((.075, .072, .07), .8, 0, -1), seat=((.02, .05, .17), .85, 0, -1), shell=((.33, .34, .35), .4, 0, -1), pole=((.80, .48, .01), .3, 0, -1),
    ceil=((.85, .85, .80), .5, 0, -2), white=((.72, .72, .70), .4, 0, 0), green=((.02, .30, .07), .3, 0, 0), red=((.45, .01, .008), .3, 0, 0), brown=((.16, .05, .03), .5, 0, 0),
    azure=((.022, .215, .62), .35, 0, 0), crimson=((.37, .009, .016), .35, 0, 0), tail=((.34, .012, .01), .15, 0, 2), tyre=((.015, .015, .016), .95, 0, 0), zinc=((.55, .56, .57), .35, .8, 0),
    tango=((.70,.235,.014),.35,0,0), ivory=((.66,.62,.52),.4,0,0), wine=((.16,.018,.014),.4,0,0), fern=((.012,.19,.115),.35,0,0), fernroof=((.008,.124,.075),.6,0,0), chalky=((.62,.61,.55),.4,0,0),
    snow=((.66,.67,.66),.35,0,0), navy=((.016,.085,.34),.35,0,0), slate=((.045,.047,.05),.45,0,0), silver=((.60,.62,.63),.35,.5,0), tw=((.72,.318,.012),.4,0,0),
    teak=((.20,.11,.05),.75,0,0), antifoul=((.20,.045,.03),.6,0,0), tar=((.06,.065,.07),.6,0,0), sage=((.16,.20,.17),.55,.3,0), rust=((.22,.13,.08),.7,.2,0),
    gold=((.78,.46,.012),.35,0,0), graphite=((.085,.115,.14),.4,0,0), midnight=((.011,.033,.135),.4,0,0), deep=((.045,.16,.33),.35,0,0), engrey=((.24,.25,.26),.5,0,0), dull=((.16,.17,.17),.6,0,0),
    yolk=((.80,.43,.035),.35,0,0), scarlet=((.52,.028,.024),.35,0,0), cobalt=((.02,.17,.46),.35,0,0), pale=((.55,.55,.53),.55,0,0), pearl=((.60,.62,.63),.35,0,0))
NAMES = list(MATS)


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mesh(name, verts, faces, mats):
    """an object from corners (x, z up, game front), faces and the material name of each face"""
    me = bpy.data.meshes.new(name); me.from_pydata([(x, -f, h) for x, f, h in verts], [], faces)
    for n in NAMES: me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
    for p, m in zip(me.polygons, mats): p.material_index = NAMES.index(m)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def box(name, at, size, mat, round_=0.0):
    (x, f, h), (w, l, t) = at, size
    v = [(x+i*w/2, f+j*l/2, h+k*t/2) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    o = mesh(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], [mat]*6)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if round_: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=round_, segments=2 if round_ > .04 else 1, affect='EDGES', profile=.5, material=NAMES.index(mat))
    bm.to_mesh(o.data); bm.free(); return o


def rod(name, a, b, r, mat, n=4):
    a, b = np.array(a, float), np.array(b, float); d = b-a; d /= np.linalg.norm(d); u = np.cross(d, (1, 0, 0) if abs(d[0]) < .9 else (0, 1, 0)); u /= np.linalg.norm(u); w = np.cross(d, u)
    ring = [u*r*math.cos(2*math.pi*i/n)+w*r*math.sin(2*math.pi*i/n) for i in range(n)]
    v = [tuple(a+q) for q in ring]+[tuple(b+q) for q in ring]
    o = mesh(name, v, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[tuple(range(n))[::-1], tuple(range(n, 2*n))], [mat]*(n+2))
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o


def corners(objects):
    out = []
    for o in objects:
        me = o.data; me.set_sharp_from_angle(angle=math.radians(30))
        for p in me.polygons: p.use_smooth = True
        if o.name.startswith(('body', 'pod', 'unit')):      # the large panels stay flat, only the narrow strips between them turn
            w = o.modifiers.new('flat', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 100
            me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        me.calc_loop_triangles()
        co = np.array([v.co for v in me.vertices], np.float32); nor = np.array([c.vector for c in me.corner_normals], np.float32)
        for t in me.loop_triangles:
            col, rough, metal, glow = MATS[NAMES[t.material_index]]
            for i, l in zip((t.vertices[0], t.vertices[2], t.vertices[1]), (t.loops[0], t.loops[2], t.loops[1])):      # Godot counts the other way round
                x, y, z = co[i]; a, b, c = nor[l]
                out.append((x, z, -y, a, c, -b, *col, 1, rough, metal, glow, 0))
    return np.array(out, np.float32)


def save(models):
    """{name: corners} goes into the file, over what it held under these names"""
    old = {}
    if OUT.exists():
        raw = OUT.read_bytes(); n = struct.unpack_from('<I', raw)[0]; data = np.frombuffer(raw[4+n:], np.float32).reshape(-1, 14)
        old = {k: data[a:a+c] for k, (a, c) in json.loads(raw[4:4+n]).items()}
    old.update(models); table = {}; at = 0
    for k in sorted(old): table[k] = [at, len(old[k])]; at += len(old[k])
    head = json.dumps(table).encode(); head += b' '*(-len(head) % 4)
    OUT.write_bytes(struct.pack('<I', len(head))+head+b''.join(old[k].tobytes() for k in sorted(old)))
    for k in sorted(models): print(k, len(models[k])//3, 'triangles')


def lerp(table, y):
    for (a, p), (b, q) in zip(table, table[1:]):
        if y <= b: return p+(q-p)*min(max((y-a)/(b-a), 0), 1)
    return table[-1][1]


def spans(words, z1, z0):
    W = words.split(); fixed = sum(float(w[1:]) for w in W if w[1:] != '*'); share = (z1-z0-fixed)/max(sum(w[1:] == '*' for w in W), 1); z = z1; out = []
    for w in W:
        g = share if w[1:] == '*' else float(w[1:]); out.append((w[0], z-g, z)); z -= g
    return out


def hollow(bm):
    """the panes become an object of their own, set back in the openings; behind the rest of the shell goes a lining, with reveals round the openings"""
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.5), verts=list(bm.verts), edges=list(bm.edges), delimit={'MATERIAL'}); bm.normal_update()
    panes = [f for f in bm.faces if NAMES[f.material_index] in ('glass', 'screen')]; holes = set(panes)
    V, F, M = [], [], []
    def add(pts, mat): F.append(tuple(range(len(V), len(V)+len(pts)))); V.extend((p.x, -p.y, p.z) for p in pts); M.append(mat)
    for f in panes: add([v.co-v.normal*.022 for v in f.verts], NAMES[f.material_index])
    glass = mesh('glass', V, F, M); V, F, M = [], [], []
    for f in bm.faces:
        if f in holes: continue
        if f.calc_center_median().z > .5: add([v.co-v.normal*.06 for v in f.verts][::-1], 'lining')
        for e in f.edges:      # reveal and gasket
            if any(g in holes for g in e.link_faces):
                a, b = e.verts
                add([a.co, b.co, b.co-b.normal*.06, a.co-a.normal*.06], 'rubber')
                add([a.co+a.normal*.006, b.co+b.normal*.006, b.co-b.normal*.022, a.co-a.normal*.022], 'rubber')
    bmesh.ops.delete(bm, geom=panes, context='FACES')
    lining = mesh('lining', V, F, M)
    return [glass, lining]


def seat(x, f, back):
    """one seat on its foot; back = +1 the back rest is behind a rider looking forward"""
    return [box('foot', (x, f, .70), (.10, .10, .40), 'plate'), box('cushion', (x, f, .94), (.43, .42, .09), 'seat', .035), box('rest', (x, f-back*.22, 1.27), (.43, .08, .62), 'seat', .035),
            box('back', (x, f-back*.272, 1.27), (.40, .022, .58), 'shell', .008), rod('grip', (x-.14, f-back*.25, 1.62), (x+.14, f-back*.25, 1.62), .018, 'pole', 8),
            rod('stay', (x-.14, f-back*.25, 1.55), (x-.14, f-back*.25, 1.62), .014, 'pole', 6), rod('stay', (x+.14, f-back*.25, 1.55), (x+.14, f-back*.25, 1.62), .014, 'pole', 6)]


def text(word, at, size, mat, turn):
    """letters as flat faces; turn 0 = on the front, +1 / -1 = on a side"""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = word; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 3
    o = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    V = []
    for v in me.vertices:
        u, w = v.co.x, v.co.y; x, f, h = at
        V.append((x+u, f, h+w) if not turn else (x, f-turn*u, h+w))
    return mesh('word', V, [tuple(p.vertices) for p in me.polygons], [mat]*len(me.polygons))
