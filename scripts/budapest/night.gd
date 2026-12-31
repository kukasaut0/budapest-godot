## Light at night and the time of the year, for all shaders.
## The lamps of the city: draws their pools of light into two maps that all surfaces read (night.gdshaderinc), and themselves as bright points.
## The maps follow the camera and are drawn again only when it has moved on. Data: city/lamps.bin (tools/budapest/citylamps.py).
class_name NightLight
extends Node

const NEAR := 2048.0      # metres that the fine map covers, at 2 m a pixel
const FAR := 16384.0      # the coarse one, at 8 m
const GAIN := 1.7
var maps: Array[SubViewport] = []
var at: Array[Vector2] = [Vector2(INF, 0), Vector2(INF, 0)]
var mats: Array[ShaderMaterial] = []
var every: Array[ShaderMaterial] = []      # for weather.gd, which swaps their shaders
var season := Vector2(244, 0)      # day of the year, snow
var points: MultiMeshInstance3D
var strength := 0.0


func setup() -> void:
	var f := FileAccess.open("res://city/lamps.bin", FileAccess.READ)
	if not f: return
	var n := f.get_32(); var m := f.get_32(); var pools := f.get_buffer(n * 64).to_float32_array(); var bright := f.get_buffer(m * 64).to_float32_array()
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_2D; mm.use_colors = true; mm.use_custom_data = true; var q := QuadMesh.new(); q.size = Vector2(2, 2); mm.mesh = q; mm.instance_count = n; mm.buffer = pools
	var mat := ShaderMaterial.new(); mat.shader = load("res://assets/budapest/pool.gdshader")
	for i in 2:
		var v := SubViewport.new(); v.size = Vector2i(1024, 1024) if i == 0 else Vector2i(2048, 2048); v.disable_3d = true; v.use_hdr_2d = true; v.transparent_bg = true; v.world_2d = World2D.new()
		v.render_target_update_mode = SubViewport.UPDATE_DISABLED; v.render_target_clear_mode = SubViewport.CLEAR_MODE_ALWAYS; add_child(v); maps.push_back(v)
		var s := MultiMeshInstance2D.new(); s.multimesh = mm; s.material = mat; s.texture = null; v.add_child(s)
	var p := MultiMesh.new(); p.transform_format = MultiMesh.TRANSFORM_3D; p.use_custom_data = true; var quad := QuadMesh.new(); quad.size = Vector2(1, 1); p.mesh = quad; p.instance_count = m; p.buffer = bright
	points = MultiMeshInstance3D.new(); points.multimesh = p; points.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; points.custom_aabb = AABB(Vector3(-30000, -200, -30000), Vector3(70000, 1500, 70000)); points.visible = false
	points.material_override = load("res://assets/budapest/lamp.tres"); add_child(points)
	for d in DirAccess.get_files_at("res://assets/budapest"):
		if d.trim_suffix(".remap").ends_with(".tres"): var r := load("res://assets/budapest/" + d.trim_suffix(".remap")); if r is ShaderMaterial: use(r)
	var ga := PackedVector4Array(); var gb := PackedVector4Array(); var gc := PackedVector4Array(); var water := load("res://assets/budapest/water.tres") as ShaderMaterial
	for g: Array in JSON.parse_string(FileAccess.get_file_as_string("res://city/glows.json")): ga.push_back(Vector4(g[0], g[1], g[2], g[3])); gb.push_back(Vector4(g[4], g[5], g[6], 0)); gc.push_back(Vector4(g[7], g[8], g[9], 0))
	water.set_shader_parameter("glows", ga.size()); ga.resize(20); gb.resize(20); gc.resize(20); water.set_shader_parameter("glow_a", ga); water.set_shader_parameter("glow_b", gb); water.set_shader_parameter("glow_c", gc)


## A material that shall take light from the lamps; blocks make theirs later.
func forget(m: ShaderMaterial) -> void: every.erase(m); mats.erase(m)
func use(m: ShaderMaterial) -> void:
	every.push_back(m)
	var has := m.shader.get_shader_uniform_list().map(func(u: Dictionary) -> String: return u.name)
	if "lamp_rect" in has:
		mats.push_back(m)
		if maps.size(): m.set_shader_parameter("lamp_near", maps[0].get_texture()); m.set_shader_parameter("lamp_far", maps[1].get_texture()); _tell(m)


func _tell(m: ShaderMaterial) -> void:
	m.set_shader_parameter("lamp_rect", Vector4(at[0].x - NEAR / 2, at[0].y - NEAR / 2, 1.0 / NEAR, strength)); m.set_shader_parameter("lamp_rect2", Vector4(at[1].x - FAR / 2, at[1].y - FAR / 2, 1.0 / FAR, 0.0))


func set_season(day: float, snow: float) -> void:
	if _party(day) != _party(season.x): at = [Vector2(INF, 0), Vector2(INF, 0)]      # Christmas huts and rinks light up or go dark: draw the maps again
	season = Vector2(day, snow); RenderingServer.global_shader_parameter_set("season", season)


## Which lights of the season burn, as in pool.gdshader: 2 Christmas, 1 rinks only, 0 none.
func _party(day: float) -> int: return 0 if day > 69.0 and day < 319.0 else 1 if day > 7.0 and day < 319.0 else 2


func set_night(night: float) -> void:
	strength = smoothstep(0.12, 0.62, night) * GAIN; points.visible = strength > 0.01
	for m in mats: _tell(m)


func follow(p: Vector3) -> void:
	if strength < 0.01 or maps.is_empty(): return
	var moved := false
	for i in 2:
		var size: float = [NEAR, FAR][i]; var step: float = [256.0, 2048.0][i]; var c := Vector2(p.x, p.z)
		if at[i].distance_to(c) < step * 0.75: continue
		at[i] = (c / step).round() * step; moved = true; var v := maps[i]; var k := v.size.x / size
		v.canvas_transform = Transform2D(0.0, Vector2(k, k), 0.0, -(at[i] - Vector2(size, size) / 2) * k); v.render_target_update_mode = SubViewport.UPDATE_ONCE
	if moved:
		for m in mats: _tell(m)
