## Paints the clouds into a picture for sky.gdshader, a few strips per frame, whenever the time of day changes.
class_name CloudPainter
extends Node

signal done
const SIZE := Vector2i(6144, 1024)
const STRIPS := 256
var vp: SubViewport
var rect: ColorRect
var mat: ShaderMaterial
var want := {}
var strip := STRIPS
var dirty := false
var first := true
var ground_vp: SubViewport; var ground_mat: ShaderMaterial; const LAND := 40000.0      # the shadows of the clouds on the ground, a map 40 km wide
var photo := false      # the clouds of a real photograph, lit anew in a single pass, instead of 43 strips of computed ones
var gentle := false      # a sixth of the work in a frame, for the clock that merely runs on: a pass takes some seconds


func _init() -> void:
	vp = SubViewport.new(); vp.size = SIZE; vp.use_hdr_2d = true; vp.transparent_bg = true; vp.disable_3d = true; vp.render_target_clear_mode = SubViewport.CLEAR_MODE_ONCE; vp.render_target_update_mode = SubViewport.UPDATE_DISABLED; add_child(vp)
	rect = ColorRect.new(); mat = ShaderMaterial.new(); mat.shader = load("res://assets/budapest/cloud_paint.gdshader"); vp.add_child(rect); rect.material = mat
	ground_vp = SubViewport.new(); ground_vp.size = Vector2i(1024, 1024); ground_vp.disable_3d = true; ground_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED; add_child(ground_vp)
	var g := ColorRect.new(); g.size = Vector2(1024, 1024); ground_mat = ShaderMaterial.new(); ground_mat.shader = load("res://assets/budapest/cloud_shadow.gdshader"); g.material = ground_mat; ground_vp.add_child(g)


## Both ways fill the same picture, so everything that reads it stays as it is.
func use_photo(on: bool) -> void:
	photo = on and ResourceLoader.exists("res://assets/budapest/sky_high.res"); var n := ["cloud_paint", "cloud_shadow"] if not photo else ["cloud_photo", "cloud_photo_shadow"]
	mat.shader = load("res://assets/budapest/%s.gdshader" % n[0]); ground_mat.shader = load("res://assets/budapest/%s.gdshader" % n[1])
	if photo: for m: ShaderMaterial in [mat, ground_mat]: m.set_shader_parameter("photo", load("res://assets/budapest/sky_high.res"))
	if not want.is_empty(): dirty = true; strip = STRIPS


func texture() -> Texture2D: return vp.get_texture()


## A new pass starts when the running one is complete, so the light never changes half way across the sky.
## Nothing is painted when the light is as good as the same: a pass costs 17 ms in each of 43 frames.
func paint(params: Dictionary, softly := false) -> void:
	if not want.is_empty() and params.keys().all(func(k: String) -> bool: return _same(want.get(k), params[k])): return
	want = params; dirty = true; gentle = softly and not first
func _same(a: Variant, b: Variant) -> bool:
	if a is Vector3: return (a as Vector3).distance_to(b) < 0.008
	if a is Vector2: return (a as Vector2).distance_to(b) < 1.0
	return a != null and absf(float(a) - float(b)) < 0.002
func busy() -> bool: return dirty or strip < STRIPS


func _process(_dt: float) -> void:
	if strip >= STRIPS:
		if not dirty: vp.render_target_update_mode = SubViewport.UPDATE_DISABLED; return
		dirty = false; strip = 0
		for k: String in want: mat.set_shader_parameter(k, want[k])
	var n := STRIPS if photo else 32 if first else (1 if gentle else 6); var w := float(SIZE.x) / STRIPS
	rect.set_begin(Vector2(strip * w, 0)); rect.set_end(Vector2(minf((strip + n) * w, SIZE.x), SIZE.y)); vp.render_target_update_mode = SubViewport.UPDATE_ONCE; strip += n
	if strip >= STRIPS:
		first = false; var c: Vector2 = want.get("drift", Vector2.ZERO) - Vector2.ONE * LAND / 2.0; var l := Vector4(c.x, c.y, LAND, 110.0)
		ground_mat.set_shader_parameter("sun_dir", mat.get_shader_parameter("sun_dir")); ground_mat.set_shader_parameter("coverage", mat.get_shader_parameter("coverage")); ground_mat.set_shader_parameter("land", l); ground_mat.set_shader_parameter("toward", mat.get_shader_parameter("toward")); ground_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		done.emit.call_deferred(); RenderingServer.global_shader_parameter_set("cloud_rect", Vector4(c.x, c.y, 1.0 / LAND, l.w))
