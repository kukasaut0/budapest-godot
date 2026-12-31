## Tree and shrub models: 16 types x 3 shapes. Limbs grow from the trunk, foliage sits in uneven clumps at their ends.
## Mesh: UV = card, UV2 = (1 leaf / 0 bark, sway), COLOR.r = baked crown shading, g = number of the leaf card by lot (seasons), for wood 1 where it is thin. detail 0 = near, 1 = middle distance.
class_name TreeKit
extends RefCounted

const SHAPES := 3
# the order is that of CODES in tools/budapest/treekinds.py and of the tables in tree_common.gdshaderinc
const LIME := 0; const PLANE := 1; const LOCUST := 2; const POPLAR := 3; const SPRUCE := 4; const SHRUB := 5
const MAPLE := 6; const ASH := 7; const CHESTNUT := 8; const CHERRY := 9; const PINE := 10; const BIRCH := 11; const WILLOW := 12; const OAK := 13; const GLOBE := 14; const CYPRESS := 15
# height, crown start, crown radius, clumps, clump radius, trunk radius
const SPECIES := [[9.4, 2.3, 3.0, 24, 1.15, 0.21], [10.8, 2.6, 4.2, 30, 1.35, 0.30], [8.8, 3.0, 3.1, 19, 1.0, 0.17], [14.0, 1.0, 1.55, 40, 0.72, 0.20], [12.5, 1.0, 2.5, 0, 0.0, 0.20], [1.7, 0.1, 1.05, 9, 0.55, 0.03],
	[8.8, 2.3, 3.3, 27, 1.15, 0.19], [10.4, 3.1, 3.5, 23, 1.10, 0.21], [10.2, 2.3, 3.8, 33, 1.25, 0.28], [5.0, 1.5, 2.4, 17, 0.90, 0.12], [12.0, 6.2, 3.0, 13, 1.25, 0.20], [10.5, 2.4, 2.1, 30, 0.72, 0.12], [9.5, 2.0, 4.2, 28, 1.15, 0.30], [13.0, 3.8, 4.2, 30, 1.45, 0.29], [4.6, 2.1, 1.35, 18, 0.60, 0.08], [5.6, 0.0, 0.95, 46, 0.46, 0.09]]
var s: SurfaceTool
var near := true


static func count() -> int: return SPECIES.size() * SHAPES
## Half size of the square that contains the model; the impostor quad and its capture both use it.
static func extent(v: int) -> float: var p: Array = SPECIES[v / SHAPES]; return maxf(p[0] * 0.56, p[2] * 1.32)


func make(variant: int, detail: int) -> Mesh:
	s = SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); near = detail == 0
	var g := RandomNumberGenerator.new(); g.seed = 100 + variant; var c := RandomNumberGenerator.new(); c.seed = 900 + variant + detail * 50
	var sp := variant / SHAPES
	if sp == SPRUCE: _spruce(g, c)
	else: _broad(SPECIES[sp], sp, g, c)
	s.index(); s.optimize_indices_for_cache(); return s.commit()


## `flare`: roots, a widening at `a` that differs round the trunk
func _wood(a: Vector3, b: Vector3, r0: float, r1: float, n: int, flare := 0.0, ph := 0.0) -> void:
	var d := (b - a).normalized(); var x := d.cross(Vector3(0.3, 0.1, 1)).normalized(); var y := d.cross(x); var L := a.distance_to(b)
	for i in n:
		var p := x * cos(TAU * i / n) + y * sin(TAU * i / n); var q := x * cos(TAU * (i + 1) / n) + y * sin(TAU * (i + 1) / n)
		var fp := 1.0 + flare * maxf(0.0, cos(TAU * i / n * 3.0 + ph)); var fq := 1.0 + flare * maxf(0.0, cos(TAU * (i + 1) / n * 3.0 + ph))
		for v: Array in [[a + p * r0 * fp, p, 0.0, i], [b + q * r1, q, L, i + 1], [a + q * r0 * fq, q, 0.0, i + 1], [a + p * r0 * fp, p, 0.0, i], [b + p * r1, p, L, i], [b + q * r1, q, L, i + 1]]:
			s.set_normal(v[1]); s.set_uv(Vector2(float(v[3]) / n, v[2] * 0.5)); s.set_uv2(Vector2.ZERO); s.set_color(Color(0.8, 1.0 - smoothstep(0.03, 0.09, r1 if v[2] > 0.0 else r0), 0)); s.add_vertex(v[0])


func _card(p: Vector3, x: Vector3, up: Vector3, z: float, n: Vector3, ao: float, sway: float, lot := 0.5) -> void:
	var q := [p - x * z - up * z, p + x * z - up * z, p + x * z + up * z, p - x * z + up * z]; var uv := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
	for k: int in [0, 1, 2, 0, 2, 3]: s.set_normal(n); s.set_uv(uv[k]); s.set_uv2(Vector2(1, sway)); s.set_color(Color(ao, lot, 0)); s.add_vertex(q[k])


func _broad(P: Array, sp: int, g: RandomNumberGenerator, c: RandomNumberGenerator) -> void:
	var H: float = P[0]; var lo: float = P[1]; var R: float = P[2]; var N: int = P[3]; var br: float = P[4]
	var lean := Vector3(g.randf_range(-1, 1), 0, g.randf_range(-1, 1)) * R * 0.14; var top := Vector3(0, lerpf(lo, H, 0.62), 0) + lean
	var fork := Vector3(0, lo * 0.95 + 0.1, 0) + lean * 0.25
	if sp != SHRUB:
		if near:      # the trunk widens into its roots
			var knee := Vector3(0, 0.42, 0); _wood(Vector3(0, -0.25, 0), knee, P[5] * 1.75, P[5] * 1.12, 12, 0.55, lean.x * 9.0); _wood(knee, fork, P[5] * 1.12, P[5] * 0.8, 12)
		else: _wood(Vector3(0, -0.5, 0), fork, P[5] * 1.25, P[5] * 0.8, 5)
		if not near: _wood(fork, top, P[5] * 0.8, P[5] * 0.2, 4)
	var ends: Array[Vector4] = []; var phase := g.randf() * TAU; var lop := g.randf() * TAU
	for i in N:
		var t := clampf((i + 0.5) / N + g.randf_range(-0.05, 0.05), 0.0, 1.0); var a := phase + i * 2.39996 + g.randf_range(-0.35, 0.35)
		var prof: float = pow(sin(PI * clampf(0.16 + t * 0.80, 0, 1)), 0.7)      # widest a little below the middle
		if sp == POPLAR: prof = minf(pow(t * 2.6 + 0.30, 0.6), 1.0) * minf(pow((1.0 - t) * 1.9 + 0.02, 0.75), 1.0)      # slender, fullest low down, pointed
		if sp in [LOCUST, ASH, BIRCH]: prof = sin(PI * clampf((0.10 if sp != BIRCH else 0.20) + t * 0.70, 0, 1))
		if sp == CHESTNUT or sp == WILLOW: prof = pow(sin(PI * clampf(0.30 + t * (0.60 if sp == CHESTNUT else 0.68), 0, 1)), 0.55)      # domes
		if sp == GLOBE: prof = sin(PI * clampf(0.12 + t * 0.76, 0, 1))
		if sp == PINE: prof = pow(sin(PI * clampf(0.34 + t * 0.56, 0, 1)), 0.6)      # an umbrella on a bare trunk
		if sp == CYPRESS: prof = pow(1.0 - t, 0.75) + 0.12
		var r := (R - br * 0.55) * prof * (1.0 + (0.08 if sp in [POPLAR, CYPRESS, GLOBE, WILLOW] else 0.24) * cos(a - lop)) * (g.randf_range(0.72 if sp != GLOBE else 0.92, 1.06) if i % 4 else g.randf_range(0.15, 0.45))
		var b := br * g.randf_range(0.72, 1.28); var p := Vector3(cos(a) * r, lerpf(lo + br * 0.5, H - br * 0.75, t), sin(a) * r) + lean * t
		ends.push_back(Vector4(p.x, p.y, p.z, b))
		var cards := int((24 if sp not in [SHRUB, GLOBE, CYPRESS, POPLAR] else 12 if sp != POPLAR else 16) * b / br * (1.0 if near else 0.22)) + 1; var size: float = (0.36 if near else 0.74) * ({PLANE: 1.15, CHESTNUT: 1.2, SHRUB: 0.62, GLOBE: 0.72, CYPRESS: 0.78, PINE: 1.25, WILLOW: 1.5}.get(sp, 1.0) as float)
		for k in cards:
			var y := 1.0 - 2.0 * (k + 0.5) / cards; var f := k * 2.39996 + i; var rr := sqrt(1.0 - y * y); var o := Vector3(cos(f) * rr, y * 0.78, sin(f) * rr)
			if sp == PINE: o.y *= 0.45      # flat pads
			if sp == POPLAR or sp == CYPRESS: o = Vector3(o.x * 0.85, o.y * 2.1, o.z * 0.85) * (0.55 + 0.45 * minf((1.0 - t) * 3.0, 1.0))      # upright sprays that overlap
			var q := p + o * b * c.randf_range(0.55, 1.0); var up := (Vector3.UP * 0.6 + Vector3(c.randf_range(-1, 1), c.randf_range(-1, 1), c.randf_range(-1, 1))).normalized()
			var face := (o + Vector3(c.randf_range(-0.7, 0.7), c.randf_range(-0.2, 0.7), c.randf_range(-0.7, 0.7))).normalized(); var x := up.cross(face).normalized(); up = face.cross(x).normalized()
			if sp in [LIME, PLANE, LOCUST, MAPLE, ASH, CHESTNUT, BIRCH, OAK] and q.y < lo + 0.35: q.y = lo + 0.35 - (lo + 0.35 - q.y) * 0.15      # pruned, so that one walks under it
			var crown := (Vector3(q.x, 0, q.z) / R + Vector3(0, (q.y - lerpf(lo, H, 0.4)) / (H - lo) * 1.6, 0)); var out := clampf(Vector2(q.x, q.z).length() / (R * maxf(prof, 0.4)), 0, 1)
			var ao := lerpf(0.30, 1.0, clampf(0.40 * out + 0.38 * (q.y - lo) / (H - lo) + 0.34 * (o.y * 0.5 + 0.5), 0, 1))
			if sp == WILLOW: x = Vector3(cos(f * 1.7), 0, sin(f * 1.7)) * 0.7; up = Vector3.UP * c.randf_range(0.7, 1.7); q.y = maxf(q.y - size * up.y * 0.8, size * up.y + 0.25)      # strands hang down
			_card(q, x, up, size * c.randf_range(0.8, 1.2), (crown.normalized() * 0.8 + o * 0.7).normalized(), ao, clampf((q.y - lo * 0.6) / H, 0, 1), c.randf())
	if near and sp != SHRUB: _limbs(ends, fork, top, P[5] * 0.8, 0.75 if sp == POPLAR or sp == CYPRESS else 0.3)


## Limbs as they grow: the clumps are reached from the inside outwards, each from the nearest wood that is there already, trunk or limb, in a bent line that rises first. `rise`: how steeply they like to climb.
## A limb is as thick as all it carries together (its cross-section is the sum of theirs).
func _limbs(ends: Array[Vector4], fork: Vector3, top: Vector3, r0: float, rise: float) -> void:
	var g := RandomNumberGenerator.new(); g.seed = 7 + ends.size() * 31 + int(ends[0].x * 1000.0); var at: Array[Vector3] = [fork]; var up: Array[int] = [-1]; var way: Array[float] = [0.0]; var load: Array[int] = [0]
	const T := 6
	for i in range(1, T + 1): at.push_back(fork.lerp(top, float(i) / T) + Vector3(g.randf_range(-1, 1), 0, g.randf_range(-1, 1)) * r0 * (0.55 if i < T else 0.0)); up.push_back(i - 1); way.push_back(0.0); load.push_back(0)
	var axis := (top - fork).normalized(); ends.sort_custom(func(a: Vector4, b: Vector4) -> bool: return (Vector3(a.x, a.y, a.z) - fork).cross(axis).length() < (Vector3(b.x, b.y, b.z) - fork).cross(axis).length())
	for q in ends:
		var e := Vector3(q.x, q.y, q.z); var best := 0; var least := INF
		for i in at.size():
			var v := e - at[i]; var d := v.length(); var cost := d + way[i] * 0.22 + maxf(0.0, rise * d - v.y) * 1.3
			if cost < least and d > 0.05: least = cost; best = i
		var a := at[best]; var L := a.distance_to(e); var bow := a.lerp(e, 0.5) + Vector3(g.randf_range(-0.10, 0.10), g.randf_range(0.05, 0.15), g.randf_range(-0.10, 0.10)) * L; var last := best
		for t: float in [0.36, 0.70, 1.0]: at.push_back(a.lerp(bow, t).lerp(bow.lerp(e, t), t)); up.push_back(last); way.push_back(way[best] + L * t); load.push_back(0); last = at.size() - 1
		for k in 2: var o := Vector3(g.randf_range(-1, 1), g.randf_range(-0.1, 1.1), g.randf_range(-1, 1)).normalized() + (e - a).normalized() * 0.8; at.push_back(at[last - k] + o.normalized() * q.w * 0.8); up.push_back(last - k); way.push_back(99.0); load.push_back(-1)
		var i := last
		while i >= 0: load[i] += 1; i = up[i]
	var one := r0 / sqrt(float(ends.size()))
	for i in range(1, at.size()):
		var u := up[i]; var thick := 0.012 if load[i] < 0 else maxf(one * sqrt(float(load[i])), 0.014); var end := thick if load[i] > 1 else thick * 0.72 if load[i] == 1 else 0.004
		_wood(at[u], at[i], thick, end, 7 if thick > 0.09 else 5 if thick > 0.045 else 3)


func _spruce(g: RandomNumberGenerator, c: RandomNumberGenerator) -> void:
	var H: float = SPECIES[SPRUCE][0] * g.randf_range(0.9, 1.04); var R: float = SPECIES[SPRUCE][2]
	_wood(Vector3(0, -0.5, 0), Vector3(0, H * 0.96, 0), 0.20, 0.012, 6 if near else 3)
	var tiers := 19 if near else 10
	for i in tiers:
		var t := (i + 0.3) / tiers; var n := (9 if near else 5) - int(t * (4 if near else 2)); var r := R * pow(1.0 - t, 0.85) + 0.22
		for j in n:
			var a := TAU * j / n + i * 1.3 + g.randf_range(-0.2, 0.2); var rr := r * g.randf_range(0.78, 1.12); var d := Vector3(cos(a), 0, sin(a)); var y := lerpf(1.0, H - 0.1, t)
			var out := (d + Vector3(0, -0.42, 0)).normalized(); var x := d.cross(Vector3.UP); var z := rr * 0.62
			for k in (2 if near else 1):      # two crossed fans per branch
				var side := x if k == 0 else (x * 0.35 + Vector3.UP * 0.9).normalized()
				_card(d * rr * 0.52 + Vector3(0, y - rr * 0.16, 0), side, out, z * (1.0 if k == 0 else 0.8), (d + Vector3(0, 0.75, 0)).normalized(), lerpf(0.5, 1.0, c.randf_range(0.2, 0.6) + t * 0.4), t, c.randf())
