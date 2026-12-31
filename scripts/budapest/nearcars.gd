## Parked cars close to the eye: full models (6,000 triangles) up to 42 m, light ones (1,480) up to 110 m. In the tiles they stand with 330 triangles, and vehicle.gdshader hides those that are shown here.
extends Node3D

var R := 42.0
var LIGHT := 110.0
func set_reach(r: float, l: float) -> void: R = r; LIGHT = l; old = Vector3(INF, 0, INF); old_light = old
const CELL := Walker.NEAR_BY
var city: Node; var old := Vector3(INF, 0, INF); var old_light := Vector3(INF, 0, INF); var wait := 0.0; var tiles := 0; var mms := {}; var full: ShaderMaterial; var light: ShaderMaterial; var far: ShaderMaterial; var kit := VehicleKit.new()


func setup(c: Node) -> void:
	city = c; far = load("res://assets/budapest/vehicle.tres"); full = far.duplicate(); full.set_shader_parameter("full", true); full.set_shader_parameter("near", true); light = far.duplicate(); light.set_shader_parameter("near", true)
	if city.night: city.night.use(full); city.night.use(light)
	for k: String in ["taxi", "taxi_near"]: _mesh(k)      # built from single triangles, 43 ms: not in the middle of a flight


var made := {}
func _mesh(k: String) -> Mesh:
	if not made.has(k): made[k] = kit.vehicle(k)
	return made[k]


func update(p: Vector3, dt: float, now := false) -> void:
	wait -= dt
	if not now and (wait > 0.0 or (p.distance_squared_to(old) < 4.0 and tiles == city.kits.size())): return
	var all: bool = now or tiles != city.kits.size() or p.distance_squared_to(old_light) > 64.0; wait = 0.2; old = p; tiles = city.kits.size()
	_ring(p, R, "", full); light.set_shader_parameter("near_eye", Vector4(p.x, p.y, p.z, R))
	if all: old_light = p; _ring(p, LIGHT, "_lo", light); far.set_shader_parameter("near_eye", Vector4(p.x, p.y, p.z, LIGHT))


## All parked cars within r metres, as the model with this ending
func _ring(p: Vector3, r: float, end: String, mat: ShaderMaterial) -> void:
	var bufs := {}; var n := ceili(r / CELL); var box := Rect2i(floori(p.x / CELL) - n, floori(p.z / CELL) - n, 2 * n + 1, 2 * n + 1)
	for t: String in city.kits:
		var l: Dictionary = city.kits[t]
		if l.is_empty(): continue
		var q: Rect2i = box.intersection(city.spans[t])
		for x in range(q.position.x, q.end.x):
			for y in range(q.position.y, q.end.y):
				var a: PackedInt32Array = l.at.get(Vector2i(x, y), PackedInt32Array())
				for j in range(0, a.size(), 2):
					var e: Array = l.of[a[j]]; if not VehicleKit.is_car(e[0]): continue
					var w: PackedFloat32Array = e[2]; var i := a[j + 1]
					if Vector3(w[i + 3], w[i + 7], w[i + 11]).distance_to(p) >= r: continue
					var k: String = ("taxi" if end else "taxi_near") if (e[0] as String).begins_with("taxi") else ((e[0] as String).trim_suffix("_mid").trim_suffix("_lo") + end if (e[0] as String).begins_with("c_") else e[0] as String)
					if not bufs.has(k): bufs[k] = PackedFloat32Array()
					bufs[k].append_array(w.slice(i, i + 16))
	for k: String in bufs:
		if mms.has(k + end): continue
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = _mesh(k); Stream.fixed(mm); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = mat; Stream.holder(mi); add_child(mi); mms[k + end] = [mm, mi, end, k]
	for k: String in mms: if mms[k][2] == end: Stream.give(mms[k][0], bufs.get(mms[k][3], PackedFloat32Array())); mms[k][1].visible = bufs.has(mms[k][3])
