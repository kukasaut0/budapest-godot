## Birds in the air (further off drawn up to 4 times as large, or the upscaler swallows them): gulls over the Danube, pigeons that circle over the roofs, swifts from May to August, crows in winter. Where a flock flies and how many there are is invented; their
## speed, size and beat are those of the kinds. A flock belongs to a square of 150 m and lasts ten minutes; where each bird is follows from the clock alone.
class_name Birds
extends MultiMeshInstance3D
const CELL := 150.0
const MOST := 200
enum { GULL, PIGEON, SWIFT, CROW }
const KIND := [[1.10, 9.0, 2.6, 0.75, 52.0], [0.66, 14.0, 6.0, 0.95, 46.0], [0.42, 17.0, 7.5, 0.7, 75.0], [0.95, 9.5, 3.0, 0.85, 60.0]]      # wing span, metres a second, beats a second, size of the beat, radius of the circle
var main: Node
var buf := PackedFloat32Array()
var flocks := []      # [kind, centre, birds, seed, direction]
var key := Vector4i(0, 0, -1, -1)


func setup(m: Node) -> void:
	main = m; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = _bird(); mm.instance_count = MOST; mm.visible_instance_count = 0; multimesh = mm; buf.resize(MOST * 16)
	var x := ShaderMaterial.new(); x.shader = load("res://assets/budapest/birds.gdshader"); material_override = x; cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; custom_aabb = AABB(Vector3(-20000, 0, -20000), Vector3(50000, 1000, 50000)); ignore_occlusion_culling = true
	if main.lamps: main.lamps.use(x)


## One wing span wide, flying towards -z.
static func _bird() -> ArrayMesh:
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var tri := func(a: Vector3, b: Vector3, c: Vector3) -> void:
		var n := (b - a).cross(c - a).normalized(); if n.y < 0.0: n = -n
		for p: Vector3 in [a, b, c]: s.set_normal(n); s.set_color(Color(minf(absf(p.x) * 2.0, 1.0), 0, 0)); s.add_vertex(p)
	var ring := func(z: float, r: float) -> Array: return [Vector3(0, r, z), Vector3(r, 0, z), Vector3(0, -r, z), Vector3(-r, 0, z)]
	var body := [ring.call(-0.23, 0.004), ring.call(-0.18, 0.028), ring.call(-0.06, 0.050), ring.call(0.08, 0.038), ring.call(0.17, 0.012)]
	for k in body.size() - 1:
		for i in 4: var j := (i + 1) % 4; tri.call(body[k][i], body[k][j], body[k + 1][j]); tri.call(body[k][i], body[k + 1][j], body[k + 1][i])
	tri.call(Vector3(0, 0, 0.12), Vector3(0.055, 0, 0.27), Vector3(-0.055, 0, 0.27))
	for q: float in [-1.0, 1.0]:      # shoulder, wrist, tip
		var a := Vector3(q * 0.03, 0.02, -0.09); var b := Vector3(q * 0.03, 0.02, 0.06); var c := Vector3(q * 0.24, 0.03, -0.12); var d := Vector3(q * 0.25, 0.02, 0.03); var e := Vector3(q * 0.50, 0.02, 0.05)
		tri.call(a, c, b); tri.call(c, d, b); tri.call(c, e, d)
	return s.commit()


func _choose(c: Vector2i, slot: int, day: float) -> void:
	flocks.clear(); var warm := day > 122.0 and day < 225.0; var cold := day > 285.0 or day < 85.0
	for i in 9:
		var g := c + Vector2i(i % 3 - 1, i / 3 - 1); var r := RandomNumberGenerator.new(); r.seed = hash([g, slot]); var p := Vector2((g.x + r.randf_range(0.2, 0.8)) * CELL, (g.y + r.randf_range(0.2, 0.8)) * CELL); var y: float = main.ground(p.x, p.y); var q := r.randf(); var wet: bool = main.sound._wet(p)
		if wet:
			if q < (0.85 if cold else 0.45): flocks.push_back([GULL, Vector3(p.x, y + r.randf_range(9.0, 22.0), p.y), r.randi_range(5, 14), r.randi() % 997, signf(r.randf() - 0.5)])
		elif warm and q < 0.30: flocks.push_back([SWIFT, Vector3(p.x, y + r.randf_range(30.0, 60.0), p.y), r.randi_range(5, 13), r.randi() % 997, signf(r.randf() - 0.5)])
		elif q > 0.94: flocks.push_back([PIGEON, Vector3(p.x, y + r.randf_range(24.0, 36.0), p.y), r.randi_range(9, 24), r.randi() % 997, signf(r.randf() - 0.5)])
		elif cold and q > 0.84: flocks.push_back([CROW, Vector3(p.x, y + r.randf_range(28.0, 50.0), p.y), r.randi_range(3, 9), r.randi() % 997, signf(r.randf() - 0.5)])


func _at(f: Array, k: int, t: float) -> Vector3:
	var K: Array = KIND[f[0]]; var R: float = K[4]; var w: float = K[1] / R; var s: float = f[3]; var h := fposmod(k * 0.618034, 1.0); var h2 := fposmod(k * 0.754878 + 0.3, 1.0)
	var close: bool = f[0] == PIGEON; var a: float = f[4] * w * t + s + (h * 0.35 if close else h * TAU); var r := R * (1.0 + 0.22 * sin(0.31 * w * t + s)) * ((0.94 + 0.12 * h2) if close else (0.55 + 0.6 * h2 + 0.14 * sin(0.7 * w * t + k)))
	var o := Vector3(cos(a) * r, 2.6 * sin(0.9 * w * t + s) + (h2 - 0.5) * (5.0 if close else 16.0) + 1.2 * sin(0.8 * t * w + k * 2.0), sin(a) * r * 0.82); return (f[1] as Vector3) + o


func update(cam: Vector3, secs: float) -> void:
	var sun: float = SkyClock.sun(main.date, main.hour).y; var now: Dictionary = main.weather.now; var n := 0
	if sun > 0.02 and now.rain < 0.3 and now.mist < 0.002:
		var c := Vector2i(floori(cam.x / CELL), floori(cam.z / CELL)); var slot := int(secs / 600.0); var is_ := Vector4i(c.x, c.y, slot, int(main.date))
		if is_ != key: key = is_; _choose(c, slot, main.date)
		for f: Array in flocks:
			if (f[1] as Vector3).distance_to(cam) > 420.0: continue
			var K: Array = KIND[f[0]]; var lean: float = f[4] * atan(K[1] * K[1] / (K[4] * 9.81))
			for k: int in f[2]:
				if n >= MOST: break
				var p := _at(f, k, secs); var d := (_at(f, k, secs + 0.12) - p).normalized(); var x := d.cross(Vector3.UP).normalized().rotated(d, lean); var u := x.cross(d); var z: float = K[0] * (0.92 + 0.16 * fposmod(k * 0.37, 1.0)) * (1.0 + clampf((p.distance_to(cam) - 30.0) / 60.0, 0.0, 3.0)); var o := n * 16
				buf[o] = x.x * z; buf[o + 1] = u.x * z; buf[o + 2] = -d.x * z; buf[o + 3] = p.x; buf[o + 4] = x.y * z; buf[o + 5] = u.y * z; buf[o + 6] = -d.y * z; buf[o + 7] = p.y; buf[o + 8] = x.z * z; buf[o + 9] = u.z * z; buf[o + 10] = -d.z * z; buf[o + 11] = p.z
				buf[o + 12] = float(f[0]); buf[o + 13] = fposmod(k * 0.618 + f[3], 1.0); buf[o + 14] = K[2]; buf[o + 15] = K[3]; n += 1
		multimesh.buffer = buf
	multimesh.visible_instance_count = n
