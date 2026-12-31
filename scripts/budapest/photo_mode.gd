## Photo mode (key P): the writing goes away, the wheel zooms, Z and C tilt the camera, R and F bring the sharp plane nearer or farther, K blurs what
## lies off it, L shows thirds, arrows change time and date, Enter takes the picture (twice as fine, into Pictures/Budapest), P or Esc goes back.
class_name PhotoMode
extends Control

var main: Node
var on := false
var thirds := true
var sharp := 60.0      # metres
var blur := false
var tilt := 0.0
var bar: Label
var was_fov := 58.0


func setup(m: Node) -> void:
	main = m; set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); mouse_filter = Control.MOUSE_FILTER_IGNORE; visible = false
	bar = Label.new(); bar.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 14); bar.grow_horizontal = Control.GROW_DIRECTION_BOTH; bar.add_theme_font_size_override("font_size", 14); bar.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.7)); bar.add_theme_constant_override("outline_size", 5); add_child(bar)


func set_on(v: bool) -> void:
	if v == on: return
	on = v; visible = v; main.show_writing(not v)
	if v: was_fov = main.cam.fov
	else: main.cam.fov = was_fov; tilt = 0.0; blur = false
	_lens()


func _lens() -> void:
	var a: CameraAttributesPractical = main.attrs; a.dof_blur_far_enabled = on and blur; a.dof_blur_near_enabled = on and blur
	if a.dof_blur_far_enabled: a.dof_blur_amount = 0.07; a.dof_blur_far_distance = sharp * 1.25; a.dof_blur_far_transition = sharp * 1.5; a.dof_blur_near_distance = sharp * 0.65; a.dof_blur_near_transition = sharp * 0.45
	queue_redraw()


func _process(_dt: float) -> void:
	if not on: return
	main.cam.rotate_object_local(Vector3(0, 0, 1), tilt)
	bar.text = "%d mm lens · Z C tilt · %s · L thirds · arrows time and date · V walk or fly · Enter takes the picture · P back" % [int(12.0 / tan(deg_to_rad(main.cam.fov * 0.5))), "K sharp from %d m · R F nearer, farther" % sharp if blur else "K blur"]


func _draw() -> void:
	if not (on and thirds): return
	for i: int in [1, 2]: draw_line(Vector2(size.x * i / 3, 0), Vector2(size.x * i / 3, size.y), Color(1, 1, 1, 0.18)); draw_line(Vector2(0, size.y * i / 3), Vector2(size.x, size.y * i / 3), Color(1, 1, 1, 0.18))


func _shoot() -> void: visible = false; await main.photo(); visible = on


## Takes a key or the wheel while the mode is on; true when it was used.
func take(ev: InputEvent) -> bool:
	if ev is InputEventMouseButton and ev.pressed and ev.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]: main.cam.fov = clampf(main.cam.fov * (0.94 if ev.button_index == MOUSE_BUTTON_WHEEL_UP else 1.06), 6.0, 95.0); return true
	if not (ev is InputEventKey and ev.pressed): return false
	match ev.keycode:
		KEY_P, KEY_ESCAPE: if not ev.echo: set_on(false)
		KEY_ENTER, KEY_KP_ENTER, KEY_SPACE:
			if main.walker.on and ev.keycode == KEY_SPACE: return false
			if not ev.echo: _shoot()
		KEY_Z: tilt = clampf(tilt + 0.01, -0.6, 0.6)
		KEY_C: tilt = clampf(tilt - 0.01, -0.6, 0.6)
		KEY_K: blur = not blur; _lens()
		KEY_R: sharp = maxf(sharp / 1.08, 1.0); _lens()
		KEY_F: sharp = minf(sharp * 1.08, 3000.0); _lens()
		KEY_L: thirds = not thirds; queue_redraw()
		_: return false
	return true
