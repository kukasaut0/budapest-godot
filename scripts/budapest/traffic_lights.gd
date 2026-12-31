## The lamps of all traffic lights and the small lights for people on foot, with their posts. The phase of each comes from city/traffic.json
## (tools/budapest/trafficlights.py); the shader works out what is lit from the clock, so nothing is done here from frame to frame.
extends Node3D
const CELL := 1000.0; const FAR := 1500.0; const NEAR := 900.0
var mat: ShaderMaterial


func setup(j: Dictionary) -> void:
	mat = ShaderMaterial.new(); mat.shader = load("res://assets/budapest/lights.gdshader"); var kit := load("res://assets/budapest/kit.tres")
	var head := _lens([[0, 2.97, 0.095], [1, 2.70, 0.095], [2, 2.43, 0.095]], 0.276); var man := _lens([[3, 2.13, 0.10], [4, 1.90, 0.10]], 0.206)
	var set_ := {}      # [cell, model] -> instances
	for x: Array in j.cars: _place(set_, 0, x)
	for x: Array in j.foot: _place(set_, 1, x); _place(set_, 2 + int(x[6]), x)
	for k: Vector3i in set_:
		var b: PackedFloat32Array = set_[k]; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = [head, man, _box(false), _box(true)][k.z]; mm.instance_count = b.size() / 16; mm.buffer = b
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = mat if k.z < 2 else kit; mi.visibility_range_end = FAR if k.z < 2 else NEAR; mi.position = Vector3((k.x + 0.5) * CELL, 0, (k.y + 0.5) * CELL)
		if k.z < 2: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)


func _place(set_: Dictionary, model: int, x: Array) -> void:
	var c := Vector3i(floori(x[0] / CELL), floori(x[2] / CELL), model); var s := sin(x[3]); var k := cos(x[3])
	if c not in set_: set_[c] = PackedFloat32Array()
	set_[c].append_array(PackedFloat32Array([k, 0, s, x[0] - (c.x + 0.5) * CELL, 0, 1, 0, x[1], -s, 0, k, x[2] - (c.y + 0.5) * CELL, x[4] if model < 2 else 0.0, x[5] if model < 2 else 0.0, 0, 0]))


static func _lens(l: Array, z: float) -> Mesh:      # flat squares, one for each lamp; the shader cuts the round out of them
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for a: Array in l:
		for q: Vector2 in [Vector2(-1, 1), Vector2(1, 1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
			s.set_normal(Vector3.BACK); s.set_uv(q); s.set_uv2(Vector2(a[0], a[1])); s.add_vertex(Vector3(q.x * a[2], a[1] + q.y * a[2], z))
	s.index(); return s.commit()


static func _box(post: bool) -> Mesh:
	var p := PropKit.new(); p.s = SurfaceTool.new(); p.s.begin(Mesh.PRIMITIVE_TRIANGLES)
	if post: p.use("zinc"); p.rod(Vector3.ZERO, Vector3(0, 2.4, 0), 0.05, 0.045, 7)
	p.use("black"); p.box(Vector3(0, 2.015, 0.12), Vector3(0.25, 0.50, 0.17)); p.s.index(); return p.s.commit()
