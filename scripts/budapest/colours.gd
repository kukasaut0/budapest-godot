## Measures colours and light in the city. Needs a window:
##   godot --path . -s scripts/budapest/colours.gd -- <label> <part of view names, with commas> [views=<file>] [lights=noon,low,...]
## For each view: <view>_base.png, the base colours alone (no light, no exposure, no haze), and <view>_<light>.jpg as seen in the game. In the lit pictures five cards
## lie before the camera (black 0.04, grey 0.18, light grey 0.4, white 0.8, skin). What they
## show goes to cards.json: "seen" from the picture, "light" in linear units without exposure and tone curve. tools/budapest/colours.py makes tables and sheets of it.
extends SceneTree

const LIGHTS := {"noon": [12.6, "fair", 172.0, 0.0], "day": [15.5, "fair", 244.0, 0.0], "low": [18.2, "fair", 244.0, 0.0], "dusk": [19.6, "fair", 244.0, 0.0], "cloud": [13.0, "overcast", 296.0, 0.0],
	"rain": [13.0, "rain", 296.0, 0.0], "mist": [8.0, "mist", 296.0, 0.0], "lamps": [22.0, "fair", 244.0, 0.0], "snow": [12.0, "fair", 25.0, 1.0]}
const CARDS := [["black", Color(0.04, 0.04, 0.04)], ["grey", Color(0.18, 0.18, 0.18)], ["light", Color(0.40, 0.40, 0.40)], ["white", Color(0.80, 0.80, 0.80)], ["skin", Color(0.45, 0.28, 0.19)]]      # linear
var view: Node3D
var began := Time.get_ticks_msec()


func _init() -> void: _go.call_deferred()


func _process(dt: float) -> bool:
	if view: view.attrs.auto_exposure_speed = 0.25 / maxf(dt, 0.001)
	if Time.get_ticks_msec() - began > 600000: printerr("SCRIPT ERROR: colours.gd took over 10 minutes, stopped"); quit(1); return true
	return false


func _frame(n := 1) -> void:
	for i in n:
		await process_frame
		if not DisplayServer.window_can_draw(): RenderingServer.force_draw(false, root.get_process_delta_time())


## The board: a row of cards that lie flat before the camera, a little to the left, so they see nearly the whole sky. For the shade the sun is switched off while they are read.
func _board(cam: Camera3D) -> Array:
	var b := Node3D.new(); root.add_child(b); var out := []
	for row in 1:
		for i in CARDS.size():
			var m := MeshInstance3D.new(); var q := PlaneMesh.new(); q.size = Vector2(0.13, 0.13); m.mesh = q; var s := StandardMaterial3D.new(); s.albedo_color = (CARDS[i][1] as Color).linear_to_srgb(); s.roughness = 1.0; s.metallic_specular = 0.0; m.material_override = s
			m.position = Vector3(-1.15 + 0.15 * i, -0.62, -2.2); m.rotation.x = 0.0; b.add_child(m); out.append([CARDS[i][0], "sun", m])
	b.global_transform = Transform3D(Basis.from_euler(Vector3(0, cam.rotation.y, 0)), cam.global_position)
	return [b, out]


func _read(im: Image, cam: Camera3D, m: MeshInstance3D) -> Array:
	var p := cam.unproject_position(m.global_position) * (Vector2(im.get_size()) / Vector2(root.size)); var c := Vector3.ZERO; var n := 0
	for y in range(-3, 4):
		for x in range(-3, 4):
			var v := Vector2i(p) + Vector2i(x, y)
			if v.x >= 0 and v.y >= 0 and v.x < im.get_width() and v.y < im.get_height(): var k := im.get_pixelv(v); c += Vector3(k.r, k.g, k.b); n += 1
	c /= maxf(n, 1.0); return [snappedf(c.x, 0.0001), snappedf(c.y, 0.0001), snappedf(c.z, 0.0001)]


## Everything that is not the colour itself off: tone curve, exposure, glow, haze, grading.
func _plain(main: Node3D, on: bool, keep: Dictionary) -> void:
	var e: Environment = main.env
	if on:
		for k: String in ["tonemap_mode", "tonemap_exposure", "glow_enabled", "fog_enabled", "volumetric_fog_enabled", "adjustment_enabled", "ssr_enabled"]: keep[k] = e.get(k)
		e.tonemap_mode = Environment.TONE_MAPPER_LINEAR; e.glow_enabled = false; e.fog_enabled = false; e.volumetric_fog_enabled = false; e.adjustment_enabled = false; e.ssr_enabled = false; main.cam.attributes = null
	else:
		for k: String in keep: e.set(k, keep[k])
		main.cam.attributes = main.attrs


func _go() -> void:
	var args := OS.get_cmdline_user_args(); var label := args[0]; var part := args[1].split(","); var from := "tools/budapest/views.json"; var lights := PackedStringArray(LIGHTS.keys())
	for a in args:
		if a.begins_with("views="): from = a.substr(6)
		if a.begins_with("lights="): lights = a.substr(7).split(",")
	var dir := ProjectSettings.globalize_path("res://shots/" + label); DirAccess.make_dir_recursive_absolute(dir); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var main: Node3D = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(main); await _frame(); view = main; main.info.get_parent().visible = false; main.set_quality(true); main.keep_quality = true
	var views: Array = (JSON.parse_string(FileAccess.get_file_as_string("res://" + from)) as Array).filter(func(v: Dictionary) -> bool: return Array(part).any(func(p: String) -> bool: return (v.name as String).contains(p)))
	var cards := {}; var file := dir.path_join("cards.json")
	if FileAccess.file_exists(file): cards = JSON.parse_string(FileAccess.get_file_as_string(file))
	for l: String in lights:
		var q: Array = LIGHTS[l]; main.hour = q[0]; main.weather.be(q[1], true); main.set_date(q[2], q[3])
		for v: Dictionary in views:
			var a := _at(main, v.from); main.cam.position = a; var d := _at(main, v.to) - a; main.yaw = atan2(-d.x, -d.z); main.pitch = atan2(d.y, Vector2(d.x, d.z).length()); main._apply(); main.traffic.set_enabled(false)
			await _frame(); Stream.follow(a); main.lamps.follow(a); main.city.update(a, true); main.detail.update(a, true); main.nature.update(a, true); main.parked.update(a, 0.0, true); await _frame(14)
			while main.painter.busy(): await _frame()
			if l == lights[0]:
				var keep := {}; _plain(main, true, keep); root.debug_draw = Viewport.DEBUG_DRAW_UNSHADED; await _frame(4); root.get_texture().get_image().save_png(dir.path_join(v.name + "_base.png")); root.debug_draw = Viewport.DEBUG_DRAW_DISABLED; _plain(main, false, keep); await _frame(6)
			var b := _board(main.cam); await _frame(16); var im := root.get_texture().get_image(); im.save_jpg(dir.path_join("%s_%s.jpg" % [v.name, l]), 0.92); var r := {}
			for c: Array in b[1]: r["%s %s" % [c[0], c[1]]] = {"seen": _read(im, main.cam, c[2])}
			var keep2 := {}; _plain(main, true, keep2); main.env.tonemap_exposure = 0.25 if l not in ["lamps", "dusk"] else 4.0; await _frame(4); im = root.get_texture().get_image()
			for w: String in ["sun", "shade"]:
				if w == "shade": main.sun.visible = false; await _frame(4); im = root.get_texture().get_image()
				for c: Array in b[1]:
					var s := _read(im, main.cam, c[2]); var k := Color(s[0], s[1], s[2]).srgb_to_linear(); r["%s %s" % [c[0], w]] = (r.get("%s %s" % [c[0], w], {}) as Dictionary).merged({"light": [k.r / main.env.tonemap_exposure, k.g / main.env.tonemap_exposure, k.b / main.env.tonemap_exposure]})
			main.sun.visible = true
			_plain(main, false, keep2); (b[0] as Node).queue_free(); await _frame(2); cards["%s_%s" % [v.name, l]] = r; print(v.name, " ", l)
		FileAccess.open(file, FileAccess.WRITE).store_string(JSON.stringify(cards, "\t"))
	print("colours ok in %d s" % ((Time.get_ticks_msec() - began) / 1000)); quit()


func _at(main: Node3D, p: Array) -> Vector3:
	var x := deg_to_rad(p[1] - 19.055) * 6378137.0 * cos(deg_to_rad(47.4975)); var z := -deg_to_rad(p[0] - 47.4975) * 6378137.0
	return Vector3(x, maxf(main.ground(x, z), 0.0) + p[2], z)
