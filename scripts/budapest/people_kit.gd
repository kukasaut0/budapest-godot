## The people of people.bin (made by tools/budapest/peoplemodels.py): each one in full and in a light version, with a material that knows where the joints are.
extends RefCounted
const FILE := "res://assets/budapest/people.bin"
## How common each is; children and the man with the hat are rarer. A guess.
const SHARE := {"boy": 0.5, "pupil": 0.5, "hat": 0.5, "suit": 0.6, "lady": 0.7}
const RIDES := ["jacket", "jumper", "tee", "girl", "parka", "pullover", "shirt", "stroll"]      # who goes by bicycle
const BARE := ["tee", "girl", "boy", "skirt", "lady"]; const WARM := ["jacket", "parka", "hat", "jumper", "pullover"]
const COATS := [0x23262B, 0x2E3A4F, 0x6B6F73, 0x8C2F2B, 0xD9D6CC, 0x4A5A3C, 0x1C1D20, 0x7A93AD, 0xB59B7A, 0x5A3140, 0xC9C9C9, 0x34506E, 0x9A7B2E, 0x3B3B3F, 0x8E9A8A, 0xB06A6A]
const LEGS := [0x26334A, 0x1B1C20, 0x34445E, 0x3A3B3F, 0x54657E, 0x1F2430, 0x8D8472, 0x2A2C31, 0x3E5170, 0x5B5348, 0x18191C, 0x46556B, 0x6C6C6C, 0x2B3A54, 0x3C4238, 0x202B40]


## [[name, share, full mesh, light mesh, material], ...]
static func all() -> Array:
	var b := FileAccess.get_file_as_bytes(FILE); var out := []
	if b.is_empty(): return out
	var l := b.decode_u32(0); var book: Dictionary = JSON.parse_string(b.slice(4, 4 + l).get_string_from_utf8()); b = b.slice(4 + l); var shader: Shader = load("res://assets/budapest/people.gdshader")
	for n: String in book:
		var e: Dictionary = book[n]; var J: Dictionary = e.joints; var m := ShaderMaterial.new(); m.shader = shader; m.set_shader_parameter("high", Vector4(J.hip[1], J.knee[1], J.shoulder[1], J.elbow[1])); m.set_shader_parameter("deep", Vector4(J.hip[2], J.knee[2], J.shoulder[2], J.elbow[2])); m.set_shader_parameter("old", 1.0 if e.age == "old" else 0.0)
		m.set_shader_parameter("cap", 0.0 if n == "hat" else 1.0); m.set_shader_parameter("coats", _list(COATS)); m.set_shader_parameter("legs", _list(LEGS)); out.push_back([n, float(SHARE.get(n, 1.0)), _mesh(b, e.lod[0], e.height), _mesh(b, e.lod[1], e.height), m, float(e.height)])
	return out


## A material for things without joints: bicycles
static func plain() -> ShaderMaterial: var m := ShaderMaterial.new(); m.shader = load("res://assets/budapest/people.gdshader"); m.set_shader_parameter("coats", _list(COATS)); m.set_shader_parameter("legs", _list(LEGS)); return m


## A city bicycle, front towards +z, wheels of 28 inches. Parts of people.gdshader: 14 frame (dyed), 13 metal, 15 rubber and saddle.
static func bicycle() -> ArrayMesh:
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); s.set_custom_format(0, SurfaceTool.CUSTOM_RGBA8_UNORM); s.set_custom(0, Color(0, 0, 0, 0))
	var tube := func(a: Vector3, b: Vector3, r: float, part: float, n := 5) -> void:
		var d := (b - a).normalized(); var u := d.cross(Vector3.RIGHT if absf(d.x) < 0.8 else Vector3.UP).normalized(); var v := d.cross(u)
		for k in n:
			var p := u * cos(TAU * k / n) + v * sin(TAU * k / n); var q := u * cos(TAU * (k + 1) / n) + v * sin(TAU * (k + 1) / n)
			for e: Array in [[a, p], [b, q], [a, q], [a, p], [b, p], [b, q]]: s.set_normal(e[1]); s.set_color(Color(0.5, 0.5, 0.5)); s.set_uv(Vector2(part, 0)); s.add_vertex(e[0] + e[1] * r)
	var hub := Vector3(0, 0.34, -0.53); var axle := Vector3(0, 0.34, 0.55); var crank := Vector3(0, 0.29, -0.04); var seat := Vector3(0, 0.80, -0.20); var head := Vector3(0, 0.86, 0.34); var fork := Vector3(0, 0.62, 0.42)
	for c: Vector3 in [hub, axle]:
		for k in 18: var a := TAU * k / 18.0; var b := TAU * (k + 1) / 18.0; tube.call(c + Vector3(0, cos(a), sin(a)) * 0.322, c + Vector3(0, cos(b), sin(b)) * 0.322, 0.018, 15.0, 4)
		for k in 6: var a := TAU * k / 6.0; tube.call(c, c + Vector3(0, cos(a), sin(a)) * 0.31, 0.0022, 13.0, 3)
		tube.call(c - Vector3(0.05, 0, 0), c + Vector3(0.05, 0, 0), 0.02, 13.0)
	for e: Array in [[crank, seat], [crank, fork], [seat - Vector3(0, 0.05, 0.01), head]]: tube.call(e[0], e[1], 0.017, 14.0)
	for x: float in [-0.045, 0.045]: var o := Vector3(x, 0, 0); tube.call(hub + o, crank + o * 0.6, 0.010, 14.0, 4); tube.call(hub + o, seat + o * 0.3 - Vector3(0, 0.06, 0), 0.008, 14.0, 4); tube.call(axle + o, fork + o, 0.011, 14.0, 4)
	tube.call(fork, head + Vector3(0, 0.02, -0.01), 0.02, 14.0); tube.call(head, head + Vector3(0, 0.17, -0.02), 0.013, 13.0); tube.call(seat, seat + Vector3(0, 0.12, -0.02), 0.013, 13.0); var bar := head + Vector3(0, 0.17, -0.02)
	tube.call(bar - Vector3(0.12, 0, 0), bar + Vector3(0.12, 0, 0), 0.012, 13.0)
	for x: float in [-1.0, 1.0]: tube.call(bar + Vector3(x * 0.12, 0, 0), bar + Vector3(x * 0.25, 0.03, -0.08), 0.012, 13.0); tube.call(bar + Vector3(x * 0.25, 0.03, -0.08), bar + Vector3(x * 0.29, 0.02, -0.17), 0.016, 15.0)
	tube.call(seat + Vector3(0, 0.14, -0.14), seat + Vector3(0, 0.15, 0.10), 0.045, 15.0, 6); tube.call(seat + Vector3(-0.05, 0.14, -0.12), seat + Vector3(0.05, 0.14, -0.12), 0.05, 15.0, 6); tube.call(crank - Vector3(0.07, 0, 0), crank + Vector3(0.07, 0, 0), 0.022, 13.0)
	for k in 10: var a := TAU * k / 10.0; var b := TAU * (k + 1) / 10.0; tube.call(crank + Vector3(-0.055, cos(a) * 0.09, sin(a) * 0.09), crank + Vector3(-0.055, cos(b) * 0.09, sin(b) * 0.09), 0.006, 13.0, 3)
	return s.commit()


## An umbrella for somebody 1.75 m tall, held in the right hand (x < 0): eight panels, a stick, a crook. Drawn by people.gdshader as part 12 (dyed) and 13 (metal).
static func umbrella() -> ArrayMesh:
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); s.set_custom_format(0, SurfaceTool.CUSTOM_RGBA8_UNORM); s.set_custom(0, Color(0, 0, 0, 0)); var c := Vector3(-0.20, 0, 0.24)
	var tri := func(p: Array, part: float, shade: float) -> void:
		var n: Vector3 = ((p[2] - p[0]) as Vector3).cross(p[1] - p[0]).normalized()
		for q: Array in [[p[0], p[1], p[2], n], [p[0], p[2], p[1], -n]]:      # seen from above and from below
			for i in 3: s.set_normal(q[3]); s.set_color(Color(shade, shade, shade)); s.set_uv(Vector2(part, 0)); s.add_vertex(q[i])
	var ring := func(k: int, r: float, y: float) -> Vector3: var a := TAU * k / 8.0; return c + Vector3(cos(a) * r, y, sin(a) * r)
	for k in 8:
		tri.call([ring.call(k, 0.03, 2.16), ring.call(k + 1, 0.03, 2.16), ring.call(k + 1, 0.34, 2.07)], 12.0, 0.52); tri.call([ring.call(k, 0.03, 2.16), ring.call(k + 1, 0.34, 2.07), ring.call(k, 0.34, 2.07)], 12.0, 0.52)
		tri.call([ring.call(k, 0.34, 2.07), ring.call(k + 1, 0.34, 2.07), ring.call(k + 1, 0.54, 1.90)], 12.0, 0.48); tri.call([ring.call(k, 0.34, 2.07), ring.call(k + 1, 0.54, 1.90), ring.call(k, 0.54, 1.90)], 12.0, 0.48)
	for k in 4:
		var a := TAU * k / 4.0; var b := a + TAU / 4.0; var u := c + Vector3(cos(a), 0, sin(a)) * 0.009; var v := c + Vector3(cos(b), 0, sin(b)) * 0.009
		tri.call([u + Vector3(0, 1.12, 0), v + Vector3(0, 1.12, 0), v + Vector3(0, 2.24, 0)], 13.0, 0.4); tri.call([u + Vector3(0, 1.12, 0), v + Vector3(0, 2.24, 0), u + Vector3(0, 2.24, 0)], 13.0, 0.4)
	return s.commit()


static func _list(a: Array) -> PackedColorArray: return PackedColorArray(a.map(func(h: int) -> Color: return Color.hex((h << 8) | 255)))
static func _mesh(b: PackedByteArray, at: Array, tall: float) -> ArrayMesh:
	var o := int(at[0]); var n := int(at[1]); var m := int(at[2]); var v := PackedVector3Array(); var nr := PackedVector3Array(); var c := PackedColorArray(); var uv := PackedVector2Array(); var w := PackedByteArray(); var ix := PackedInt32Array(); v.resize(n); nr.resize(n); c.resize(n); uv.resize(n); w.resize(n * 4); ix.resize(m)
	var p1 := o + n * 6; var p2 := p1 + n * 3; var p3 := p2 + n * 9
	for i in n:
		v[i] = Vector3(b.decode_s16(o + i * 6), b.decode_s16(o + i * 6 + 2), b.decode_s16(o + i * 6 + 4)) * 1e-4; nr[i] = Vector3(b.decode_s8(p1 + i * 3), b.decode_s8(p1 + i * 3 + 1), b.decode_s8(p1 + i * 3 + 2)).normalized()
		var q := p2 + i * 9; c[i] = Color8(b[q], b[q + 1], b[q + 2], b[q + 3]); uv[i] = Vector2(b[q + 4], 0)
		for k in 4: w[i * 4 + k] = b[q + 5 + k]
	for i in range(0, m, 3): ix[i] = b.decode_u16(p3 + i * 2); ix[i + 1] = b.decode_u16(p3 + i * 2 + 4); ix[i + 2] = b.decode_u16(p3 + i * 2 + 2)      # Godot's fronts run clockwise
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = nr; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_CUSTOM0] = w; a[Mesh.ARRAY_INDEX] = ix
	var out := ArrayMesh.new(); out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); out.custom_aabb = AABB(Vector3(-0.9, -0.1, -0.9), Vector3(1.8, tall + 0.3, 1.8)); return out
