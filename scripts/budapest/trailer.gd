## Records the frames of a short film: a list of shots, each a fixed view with a slow camera move.
##   godot --path . --fixed-fps 30 -s scripts/budapest/trailer.gd -- <folder> <shots.json> [preview]
## A shot with "follow": [vehicle kinds] goes along with the one nearest to "near": [lat, lon]; "off" (and "off1", where the camera ends) and "look" are metres
## to the side of it, above it and ahead of it.
## preview: only the first and the last picture of every shot. tools/budapest/trailer.sh puts film and sound together.
extends SceneTree

const FPS := 30
var main: Node3D
var title: Label
var sub: Label
var shade: ColorRect
var n := 0
var mark := {}      # the followed vehicle: where it is and which way it goes
var shot := {}; var progress := 0.0


func _init() -> void: _go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args(); var dir: String = args[0]; var preview := args.has("preview")
	var shots: Array = JSON.parse_string(FileAccess.get_file_as_string(args[1]))
	DirAccess.make_dir_recursive_absolute(dir)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); DisplayServer.window_set_size(Vector2i(1600, 900))
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT; root.content_scale_size = Vector2i(1920, 1080); root.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_KEEP      # 1080p whatever the window
	main = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(main); await process_frame
	for c in main.find_children("*", "CanvasLayer", true, false): c.visible = false      # nothing of the game's own on the picture
	main.set_quality(true); main.keep_quality = true
	_overlay(); RenderingServer.frame_pre_draw.connect(_chase)
	var from_frame := Time.get_ticks_msec()
	for k in shots.size():
		var s: Dictionary = shots[k]
		shot = {}; await _prepare(s)
		shot = s
		var count := int(s.secs * FPS)
		for i in ([0, count - 1] if preview else range(count)):
			var t := float(i) / maxf(count - 1, 1)
			if s.has("follow"):
				progress = t
				if preview and i > 0: for j in int(s.secs * FPS) / 3: await process_frame      # let it get somewhere
			else: _camera(s, t)
			title.text = s.get("title", ""); sub.text = s.get("sub", ""); sub.add_theme_font_size_override("font_size", int(s.get("small", 30)))
			title.offset_top = -330 if s.has("small") else -250; title.offset_bottom = title.offset_top + 110; sub.offset_top = -210 if s.has("small") else -130
			var inside := minf(i, count - 1 - i) / float(FPS)
			shade.color.a = 0.0 if preview else 1.0 - clampf(inside / 0.35, 0.0, 1.0)      # through black from shot to shot
			title.modulate.a = 1.0 if preview else clampf((inside - 0.25) / 0.6, 0.0, 1.0); sub.modulate.a = title.modulate.a
			if preview: for j in 3: await process_frame
			await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg(dir.path_join(("p%02d_%d.jpg" % [k, int(t)]) if preview else ("f%05d.jpg" % n)), 0.95); n += 1
		print("shot %d/%d %s, %d s" % [k + 1, shots.size(), s.name, (Time.get_ticks_msec() - from_frame) / 1000])
	print("trailer frames ", n); quit()


func _overlay() -> void:
	var layer := CanvasLayer.new(); layer.layer = 100; root.add_child(layer)
	shade = ColorRect.new(); shade.color = Color(0, 0, 0, 0); shade.set_anchors_preset(Control.PRESET_FULL_RECT); layer.add_child(shade)
	title = _label(layer, 84, -250, -140); sub = _label(layer, 30, -130, -40)


func _label(layer: CanvasLayer, size: int, top: float, bottom: float) -> Label:
	var l := Label.new(); layer.add_child(l)
	l.set_anchors_preset(Control.PRESET_BOTTOM_WIDE); l.anchor_left = 0.0; l.anchor_right = 1.0; l.offset_left = 40; l.offset_right = -40; l.offset_top = top; l.offset_bottom = bottom
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", Color(1, 0.98, 0.95))
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.55)); l.add_theme_constant_override("outline_size", size / 6)
	return l


func _prepare(s: Dictionary) -> void:
	shade.color.a = 1.0
	mark = {}
	var p := _at(_over(s) if s.has("follow") else s.from); main.cloud_at = Vector2(p.x, p.z)
	main.hour = s.hour; main.weather.be(s.get("weather", "fair"), true); main.set_date(s.get("day", 244.0), s.get("snow", 0.0))
	main.cam.fov = s.get("fov", 58.0)
	if s.has("follow"): main.cam.position = p; main.pitch = -0.6
	else: _camera(s, 0.0)
	var a: Vector3 = main.cam.position
	main.traffic.set_enabled(true); await process_frame
	Stream.follow(a); main.lamps.follow(a); main.city.update(a, true); main.detail.update(a, true); main.nature.update(a, true); main.parked.update(a, 0.0, true); main.birds.update(a, main.hour * 3600.0)
	for i in 60: main.traffic.update(a, 0.1, true)
	if s.has("follow"):
		_choose(s, p)
		for k in 40:      # none about just now (the little railways): wait for the next one
			if not mark.is_empty(): break
			main.traffic.tod += 90.0; main.traffic.jumped = true
			for j in 3: main.traffic.update(a, 0.1, true)
			_choose(s, p)
		if not mark.is_empty():
			shot = s; progress = 0.0; _chase(); a = main.cam.position      # followed from here on, while the picture settles
			Stream.follow(a); main.lamps.follow(a); main.city.update(a, true); main.detail.update(a, true); main.nature.update(a, true); main.parked.update(a, 0.0, true)
	for i in 30:
		main.attrs.auto_exposure_speed = 8.0; await process_frame
	while main.painter.busy(): await process_frame
	for i in 10: await process_frame
	main.attrs.auto_exposure_speed = 0.5


## t runs from 0 to 1: the camera goes `push` of the way to what it looks at, turns `orbit` degrees round it and climbs `rise` metres; `slide` goes sideways in metres.
func _camera(s: Dictionary, t: float) -> void:
	var a := _at(s.from); var b := _at(s.to)
	var e := lerpf(t, t * t * (3.0 - 2.0 * t), 0.5) - 0.5
	var off: Vector3 = (a - b).rotated(Vector3.UP, deg_to_rad(s.get("orbit", 0.0)) * e) * (1.0 - s.get("push", 0.0) * (e + 0.5))
	var side: Vector3 = off.cross(Vector3.UP).normalized() * float(s.get("slide", 0.0)) * e
	var eye: Vector3 = b + off + side + Vector3.UP * float(s.get("rise", 0.0)) * (e + 0.5)
	main.cam.position = eye
	var d: Vector3 = b + side - eye; main.yaw = atan2(-d.x, -d.z); main.pitch = atan2(d.y, Vector2(d.x, d.z).length())


func _over(s: Dictionary) -> Array: return [s.near[0], s.near[1], 40.0]


## Where each vehicle of these kinds is drawn now, and how it moved in the last step.
func _seen(kinds: Array) -> Array:
	var traffic: Node3D = main.traffic; var out := []; var b := clampf(traffic.acc / traffic.STEP, 0.0, 1.0)
	for name: String in kinds:
		var k: int = traffic.KINDS.find(name); assert(k >= 0, name)
		var meshes: Array = [k] + traffic.fine.get(k, []) + ([traffic.taxi_near, traffic.taxi_far] if name == "taxi" else [])
		for m: int in meshes:
			var mm: MultiMesh = traffic.mms[m]; var f := mm.buffer
			for i in mm.visible_instance_count:
				var j := i * 16; var d := Vector3(f[j + 13], 0, f[j + 14])
				out.append([Vector3(f[j + 3], f[j + 7], f[j + 11]) - d * (1.0 - b), d, atan2(f[j + 2], f[j + 10])])
	return out


func _choose(s: Dictionary, p: Vector3) -> void:
	var best := INF
	for v: Array in _seen(s.follow):
		var far: float = Vector2(v[0].x - p.x, v[0].z - p.z).length() + (0.0 if v[1].length() > 0.2 else 800.0)      # rather one that is moving
		if far < best: best = far; mark = {"p": v[0], "yaw": v[2]}
	if not mark.is_empty(): print("follow %s: %.0f m from the point" % [s.name, best])


func _chase() -> void:
	if not shot.has("follow") or mark.is_empty(): return
	var found := {}; var best := 8.0
	for v: Array in _seen(shot.follow):
		var far: float = v[0].distance_to(mark.p)
		if far < best: best = far; found = {"p": v[0], "d": v[1], "yaw": v[2]}
	if not found.is_empty():
		var moving: bool = found.d.length() > 0.05
		mark.p = found.p; mark.yaw = lerp_angle(mark.yaw, atan2(found.d.x, found.d.z) if moving else found.yaw, 0.08)
	var t := progress; var e := lerpf(t, t * t * (3.0 - 2.0 * t), 0.5)
	var fwd := Vector3(sin(mark.yaw), 0, cos(mark.yaw)); var right := Vector3(fwd.z, 0, -fwd.x)
	var frame := func(o: Array) -> Vector3: return right * o[0] + Vector3.UP * o[1] + fwd * o[2]
	var eye: Vector3 = mark.p + (frame.call(shot.off) as Vector3).lerp(frame.call(shot.get("off1", shot.off)), e)
	eye.y = maxf(eye.y, maxf(main.ground(eye.x, eye.z), 0.0) + 1.2)
	var d: Vector3 = mark.p + frame.call(shot.get("look", [0, 1.8, 0])) - eye
	main.cam.position = eye; main.yaw = atan2(-d.x, -d.z); main.pitch = atan2(d.y, Vector2(d.x, d.z).length()); main._apply(); main.cam.force_update_transform()


func _at(p: Array) -> Vector3:      # latitude, longitude, metres above the ground (or above the water)
	var x := deg_to_rad(p[1] - 19.055) * 6378137.0 * cos(deg_to_rad(47.4975)); var z := -deg_to_rad(p[0] - 47.4975) * 6378137.0
	return Vector3(x, maxf(main.ground(x, z), 0.0) + p[2], z)
