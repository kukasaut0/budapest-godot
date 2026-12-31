## Weather (key C) and the stars. Every kind is a set of numbers; a change glides over a few seconds. main.set_hour reads `now` for the light.
class_name Weather
extends Node

# veil = closed grey cloud, cover = heaps of cloud, rain and snow = what falls, mist = everywhere (per metre), valley = lies low (per metre, metres high), river = over the Danube, wet = streets
const KINDS := {
	"fair": {"veil": 0.0, "cover": 0.47, "rain": 0.0, "snow": 0.0, "mist": 0.0, "valley": 0.0, "deep": 60.0, "river": 0.0, "wet": 0.0},
	"clear": {"veil": 0.0, "cover": 0.24, "rain": 0.0, "snow": 0.0, "mist": 0.0, "valley": 0.0, "deep": 60.0, "river": 0.0, "wet": 0.0},
	"overcast": {"veil": 0.96, "cover": 0.60, "rain": 0.0, "snow": 0.0, "mist": 0.00006, "valley": 0.0, "deep": 60.0, "river": 0.0, "wet": 0.0},
	"rain": {"veil": 1.0, "cover": 0.72, "rain": 1.0, "snow": 0.0, "mist": 0.00032, "valley": 0.0, "deep": 60.0, "river": 0.0, "wet": 1.0},
	"after rain": {"veil": 0.25, "cover": 0.62, "rain": 0.0, "snow": 0.0, "mist": 0.00003, "valley": 0.0, "deep": 60.0, "river": 0.0, "wet": 0.85},
	"mist": {"veil": 0.85, "cover": 0.40, "rain": 0.0, "snow": 0.0, "mist": 0.0016, "valley": 0.0022, "deep": 60.0, "river": 0.0, "wet": 0.35},
	"mist in the valley": {"veil": 0.0, "cover": 0.20, "rain": 0.0, "snow": 0.0, "mist": 0.00002, "valley": 0.0100, "deep": 30.0, "river": 0.0, "wet": 0.2},
	"river fog": {"veil": 0.0, "cover": 0.30, "rain": 0.0, "snow": 0.0, "mist": 0.00004, "valley": 0.0004, "deep": 30.0, "river": 0.05, "wet": 0.15},
	"snowfall": {"veil": 1.0, "cover": 0.70, "rain": 0.0, "snow": 1.0, "mist": 0.0010, "valley": 0.0, "deep": 60.0, "river": 0.0, "wet": 0.0}}
var kind := "fair"
var now: Dictionary = KINDS.fair.duplicate()
var main: Node
var drops: MultiMeshInstance3D
var stars: MultiMeshInstance3D
var _wait := 0.0
var _roofed := false
var _look := 0.0


func setup(m: Node, clouds: Texture2D) -> void:
	main = m; var rng := RandomNumberGenerator.new(); rng.seed = 5; var q := QuadMesh.new(); q.size = Vector2.ONE
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = q; mm.instance_count = 15000
	for i in mm.instance_count: mm.set_instance_transform(i, Transform3D.IDENTITY); mm.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), rng.randf(), rng.randf()))
	drops = _node(mm, "rain")
	var f := FileAccess.open("res://assets/budapest/stars.bin", FileAccess.READ); if not f: return
	var d := f.get_buffer(f.get_length()).to_float32_array(); var sm := MultiMesh.new(); sm.transform_format = MultiMesh.TRANSFORM_3D; sm.use_colors = true; sm.use_custom_data = true; sm.mesh = q; sm.instance_count = d.size() / 5
	for i in sm.instance_count:
		var t := clampf((d[i * 5 + 4] + 0.2) / 1.8, 0.0, 1.0); sm.set_instance_transform(i, Transform3D.IDENTITY); sm.set_instance_custom_data(i, Color(d[i * 5], d[i * 5 + 1], d[i * 5 + 2], d[i * 5 + 3])); sm.set_instance_color(i, Color(0.72, 0.82, 1.0).lerp(Color(1.0, 0.70, 0.42), t))
	stars = _node(sm, "stars"); (stars.material_override as ShaderMaterial).set_shader_parameter("clouds", clouds)


func _node(mm: MultiMesh, n: String) -> MultiMeshInstance3D:
	var o := MultiMeshInstance3D.new(); o.multimesh = mm; var mat := ShaderMaterial.new(); mat.shader = load("res://assets/budapest/%s.gdshader" % n); o.material_override = mat
	o.custom_aabb = AABB(Vector3(-60000, -60000, -60000), Vector3(120000, 120000, 120000)); o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; o.visible = false; add_child(o); return o


## Shaders with the weather in them: only in use while there is any, because they are slower.
var armed := false
var with := {}      # shader -> the same with WEATHER defined
var without := {}
func arm(yes: bool) -> void:
	if yes == armed: return
	armed = yes
	for m: ShaderMaterial in main.lamps.every + [main.sky]:
		var s := m.shader; if s == null: continue
		if yes and not without.has(s):
			if not with.has(s):
				var c := s.code; var i := c.find(";", c.find("shader_type")) + 1; var n := Shader.new()
				n.code = c.substr(0, i) + "\n#define WEATHER\n" + c.substr(i).replace("#include \"res://", "#include <<").replace("#include \"", "#include \"res://assets/budapest/").replace("#include <<", "#include \"res://"); with[s] = n; without[n] = s
			m.shader = with[s]
		elif not yes and without.has(s): m.shader = without[s]


func be(k: String, at_once := false) -> void:
	kind = k
	if at_once: now = (KINDS[k] as Dictionary).duplicate()
	main.set_hour(main.hour)
func next() -> void: var l := KINDS.keys(); be(l[(l.find(kind) + 1) % l.size()])


func _process(dt: float) -> void:
	var goal: Dictionary = KINDS[kind]; var moving := false
	for k: String in goal:
		if now[k] == goal[k]: continue
		var span := 0.0
		for o: Dictionary in KINDS.values(): span = maxf(span, o[k])
		now[k] = move_toward(now[k], goal[k], span * minf(dt, 0.1) / (12.0 if k == "wet" and goal[k] < now[k] else 4.0)); moving = true
	_wait -= dt
	if moving and _wait <= 0.0: _wait = 0.15; main.set_hour(main.hour)
	var falls: float = maxf(now.rain, now.snow); _look -= dt
	if falls > 0.0 and _look <= 0.0:      # no rain under a roof
		_look = 0.25; _roofed = false; var p: Vector3 = main.cam.position
		if main.walker.on: _roofed = not main.cam.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, 0.3, 0), p + Vector3(0, 45, 0))).is_empty()
	drops.visible = falls > 0.02 and not _roofed
	if drops.visible:
		var m := drops.material_override as ShaderMaterial; m.set_shader_parameter("eye", main.cam.position); m.set_shader_parameter("amount", falls); m.set_shader_parameter("snow", 1.0 if now.snow > now.rain else 0.0)
