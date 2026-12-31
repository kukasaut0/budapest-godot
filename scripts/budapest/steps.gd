## Do things change colour where a simpler model takes over? Photographs one place from ever further away, zoomed so that it keeps its size, without haze, and prints the mean colour of the picture's middle.
##   Godot --path . --audio-driver Dummy -s scripts/budapest/steps.gd -- <label> <name>:<lat>,<lon>[,<width in metres>[,<height of the view over the horizon in degrees>]] ...
## Pictures: shots/<label>/<name>_<distance>.jpg. A step between two neighbours of more than about 6 % is one that the eye sees.
extends SceneTree
const FAR := [60.0, 100.0, 150.0, 220.0, 320.0, 450.0, 650.0, 900.0, 1300.0, 2400.0]


func _initialize() -> void: _run()
func _frame(n := 1) -> void:
	for i in n: await process_frame


func _run() -> void:
	var args := OS.get_cmdline_user_args(); var dir := ProjectSettings.globalize_path("res://shots/" + args[0]); DirAccess.make_dir_recursive_absolute(dir); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var main: Node3D = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(main); await _frame(); main.info.get_parent().visible = false; main.set_quality(true); main.keep_quality = true
	main.hour = 11.0; main.weather.be("clear", true); main.set_date(main.date, 0.0); main.traffic.set_enabled(false); main.env.fog_enabled = false; main.env.volumetric_fog_enabled = false; main.attrs.auto_exposure_enabled = false
	for a: String in args.slice(1):
		var q := a.get_slice(":", 1).split_floats(","); var x := deg_to_rad(q[1] - 19.055) * 6378137.0 * cos(deg_to_rad(47.4975)); var z := -deg_to_rad(q[0] - 47.4975) * 6378137.0; var wide := q[2] if q.size() > 2 else 45.0; var up := deg_to_rad(q[3] if q.size() > 3 else 22.0)
		var at := Vector3(x, main.ground(x, z) + 3.0, z); var line := "%s:" % a.get_slice(":", 0); var before := Color()
		for d: float in FAR:
			var p := at + Vector3(sin(0.35) * cos(up), sin(up), cos(0.35) * cos(up)) * d; main.cam.position = p; main.yaw = 0.35; main.pitch = -up; main._apply(); main.cam.fov = rad_to_deg(2.0 * atan(wide * 0.5 / d * 9.0 / 16.0)); main.cam.near = maxf(d * 0.05, 0.1)
			await _frame(); Stream.follow(p); main.city.update(p, true); main.detail.update(p, true); main.nature.update(p, true); main.parked.update(p, 0.0, true); await _frame(12)
			while main.painter.busy(): await _frame()
			main.env.fog_enabled = false; main.env.volumetric_fog_enabled = false; main.cam.attributes.auto_exposure_enabled = false; await _frame(8)
			var im := root.get_texture().get_image(); im.save_jpg(dir.path_join("%s_%04d.jpg" % [a.get_slice(":", 0), d]), 0.9); im.resize(im.get_width() / 8, im.get_height() / 8, Image.INTERPOLATE_TRILINEAR); var s := Color(0, 0, 0); var n := 0
			for i in range(im.get_width() / 6, im.get_width() * 5 / 6): for j in range(im.get_height() / 6, im.get_height() * 5 / 6): s += im.get_pixel(i, j).srgb_to_linear(); n += 1
			s /= n; line += "\n   %4d m  %.3f %.3f %.3f  %s" % [d, s.r, s.g, s.b, "" if before == Color() else "%+d %% brightness, red %+d %%, blue %+d %% against green" % [roundi((s.get_luminance() / before.get_luminance() - 1.0) * 100.0), roundi((s.r / s.g / (before.r / before.g) - 1.0) * 100.0), roundi((s.b / s.g / (before.b / before.g) - 1.0) * 100.0)]]; before = s
		print(line)
	quit()
