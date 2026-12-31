## Measures what jumps while one walks or flies. Needs a window:
##   godot --path . -s scripts/budapest/jumps.gd -- <label> [part of a path's name] [normal]
## Every 15 m the surroundings are worked out anew. At each such place the same view is photographed with the old surroundings and again after each part has been renewed
## (time stands still, so leaves and cars do not move). Printed: the share of the picture that changed visibly; the worst places go to shots/<label>/ as old | new | difference.
extends SceneTree
const PATHS := [["walk_inner", [47.50215, 19.0610], [47.50060, 19.0640], 1.7], ["walk_garden", [47.5388, 19.1229], [47.5402, 19.1170], 1.7], ["walk_park", [47.5128, 19.0840], [47.5150, 19.0800], 1.7],
	["fly_villas", [47.5150, 19.0050], [47.5190, 19.0000], 45.0], ["fly_inner", [47.4990, 19.0500], [47.5030, 19.0560], 60.0]]
const STEP := 15.0; const CELL := 16
var began := Time.get_ticks_msec(); var view: Node3D


func _init() -> void: _go.call_deferred()
func _process(_dt: float) -> bool:
	if Time.get_ticks_msec() - began > 400000: printerr("SCRIPT ERROR: jumps.gd took over 400 s, stopped"); quit(1); return true
	return false
func _frame() -> void:
	await process_frame
	if not DisplayServer.window_can_draw(): RenderingServer.force_draw(false, 0.03)
func _shot() -> Image:
	for i in 9: await _frame()
	var im := root.get_texture().get_image(); im.convert(Image.FORMAT_RGB8); return im
## Share of all squares of 16 x 16 points whose mean colour changed by more than 5 %, and how much the worst changed.
static func _differ(a: Image, b: Image) -> Vector2:
	var p := a.duplicate() as Image; var q := b.duplicate() as Image; var w := a.get_width() / CELL; var h := a.get_height() / CELL; p.resize(w, h, Image.INTERPOLATE_TRILINEAR); q.resize(w, h, Image.INTERPOLATE_TRILINEAR); var n := 0; var most := 0.0
	for x in w:
		for y in h: var c := p.get_pixel(x, y); var d := q.get_pixel(x, y); var e := maxf(absf(c.r - d.r), maxf(absf(c.g - d.g), absf(c.b - d.b))); most = maxf(most, e); n += int(e > 0.05)
	return Vector2(float(n) / (w * h), most)


func _go() -> void:
	var args := OS.get_cmdline_user_args(); var label := args[0] if args.size() else "jumps"; var part := args[1] if args.size() > 1 and args[1] != "normal" else ""; var dir := ProjectSettings.globalize_path("res://shots/" + label); DirAccess.make_dir_recursive_absolute(dir)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); var main: Node3D = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(main); await _frame()
	view = main; main.info.get_parent().visible = false; main.set_quality(not args.has("normal")); main.keep_quality = true; main.hour = 11.0; main.weather.be("fair", true); main.set_date(230.0, 0.0); main.traffic.set_enabled(false)
	var flat := func(q: Array) -> Vector2: return Vector2(deg_to_rad(q[1] - 19.055) * 6378137.0 * cos(deg_to_rad(47.4975)), -deg_to_rad(q[0] - 47.4975) * 6378137.0)
	for path: Array in PATHS:
		if part != "" and not (path[0] as String).contains(part): continue
		var a: Vector2 = flat.call(path[1]); var b: Vector2 = flat.call(path[2]); var u := (b - a).normalized(); var sum := {}; var all: Array = []; main.yaw = atan2(-u.x, -u.y); main.pitch = -0.02 if path[3] < 10.0 else -0.30
		var parts := {"city": func(p: Vector3) -> void: main.city.update(p, true), "facades": func(p: Vector3) -> void: main.detail.update(p, true), "nature": func(p: Vector3) -> void: main.nature.update(p, true), "cars": func(p: Vector3) -> void: main.parked.update(p, 0.0, true)}
		main.set_process(true); Engine.time_scale = 1.0
		for i in int(minf(a.distance_to(b), 200.0) / STEP) + 1:
			var f := a + u * i * STEP; var p := Vector3(f.x, main.ground(f.x, f.y) + float(path[3]), f.y); main.cam.position = p
			if i == 0:
				Stream.follow(p); main.lamps.follow(p); for k: String in parts: parts[k].call(p)
				for k in 30: await _frame()
				while main.painter.busy(): await _frame()
				main.set_process(false); Engine.time_scale = 0.0001; continue
			main.cam.rotation = Vector3(main.pitch, main.yaw, 0.0); var was := await _shot(); var first := was; var note := {}
			for k: String in parts:
				parts[k].call(p); var now := await _shot(); var d := _differ(was, now); note[k] = d; sum[k] = (sum.get(k, Vector2.ZERO) as Vector2) + d; was = now
			var half: Image = null
			if main.nature.was_r.x > 0.0:      # the same change of trees as it is seen: they dissolve
				main.nature.turn_to(0.001); var one := await _shot(); var most := 0.0
				for t: float in [0.25, 0.5, 0.75, 1.0]: main.nature.turn_to(t); var two := await _shot(); most = maxf(most, _differ(one, two).x); one = two; half = two if t == 0.5 else half
				sum["nature, largest quarter of the fade"] = (sum.get("nature, largest quarter of the fade", Vector2.ZERO) as Vector2) + Vector2(most, 0)
			all.push_back([_differ(first, was).x, i, first, was, note, half])
		all.sort_custom(func(x: Array, y: Array) -> bool: return x[0] > y[0]); var text := "%s: %d places, changed on average %.2f %% of the picture, at worst %.2f %%;" % [path[0], all.size(), 100.0 * all.reduce(func(s: float, e: Array) -> float: return s + e[0], 0.0) / all.size(), 100.0 * all[0][0]]
		for k: String in sum: text += "  %s %.2f" % [k, 100.0 * sum[k].x / all.size()]
		print(text)
		for e: Array in all.slice(0, 2):
			if e[5]: (e[5] as Image).save_jpg("%s/%s_%d_half.jpg" % [dir, path[0], e[1]], 0.9)
			var o: Image = e[2]; var n: Image = e[3]; var w := o.get_width() / 2; var h := o.get_height() / 2; var both := Image.create_empty(w * 3, h, false, Image.FORMAT_RGB8); o.resize(w, h, Image.INTERPOLATE_BILINEAR); n.resize(w, h, Image.INTERPOLATE_BILINEAR); var diff := Image.create_empty(w, h, false, Image.FORMAT_RGB8)
			for x in w:
				for y in h: var c := o.get_pixel(x, y); var d := n.get_pixel(x, y); diff.set_pixel(x, y, Color(minf(absf(c.r - d.r) * 3.0, 1.0), minf(absf(c.g - d.g) * 3.0, 1.0), minf(absf(c.b - d.b) * 3.0, 1.0)))
			both.blit_rect(o, Rect2i(0, 0, w, h), Vector2i(0, 0)); both.blit_rect(n, Rect2i(0, 0, w, h), Vector2i(w, 0)); both.blit_rect(diff, Rect2i(0, 0, w, h), Vector2i(2 * w, 0)); both.save_jpg("%s/%s_%d.jpg" % [dir, path[0], e[1]], 0.88); print("   place %d: %.2f %%  %s" % [e[1], 100.0 * e[0], e[4]])
	Engine.time_scale = 1.0; quit()
