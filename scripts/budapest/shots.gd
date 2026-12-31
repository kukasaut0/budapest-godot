## Photographs the fixed views in tools/budapest/views.json and measures speed and memory. Needs a window:
##   godot --path . -s scripts/budapest/shots.gd -- <label> [part of a view name, or several with commas] [normal] [quick] [views=<file>] [mid=<metres>] [swap=<region>:<tile>,...]
## quick: pictures only, no times. alive: with traffic and people, which no two runs have the same. mid: how far out the middle tiles go (0 = only stand-ins); swap: shows a test block from city/<region>/ in place of these tiles of the core.
## Pictures and stats.json go to shots/<label>/; compare two runs with tools/budapest/compare_shots.py.
extends SceneTree

const SETTLE := 14      # frames for facade details, trees, smoothing and exposure
const TIMED := 12
var limit := 900.0      # seconds, then give up instead of hanging; grows with the number of views
var began := Time.get_ticks_msec()
var view: Node3D
var hidden := 0


func _init() -> void: _go.call_deferred()


func _process(dt: float) -> bool:
	if view: view.attrs.auto_exposure_speed = 0.25 / maxf(dt, 0.001)      # a quarter of the way each frame, however long the frame takes
	if Time.get_ticks_msec() - began > limit * 1000.0: printerr("SCRIPT ERROR: shots.gd took over %d s, stopped" % limit); quit(1); return true
	return false


## One drawn frame. macOS does not draw a window that is covered or on a dark screen, so then it is asked for.
func _frame() -> void:
	await process_frame
	if not DisplayServer.window_can_draw(): hidden += 1; RenderingServer.force_draw(false, root.get_process_delta_time())      # without the time exposure would stand still


func _go() -> void:
	var args := OS.get_cmdline_user_args(); var label := args[0] if args.size() else "latest"; var ultra := not args.has("normal")
	var quick := args.has("quick"); var alive := args.has("alive"); var part := args[1] if args.size() > 1 and args[1] not in ["normal", "quick", "alive"] else ""
	var dir := ProjectSettings.globalize_path("res://shots/" + label); DirAccess.make_dir_recursive_absolute(dir)
	if not FileAccess.file_exists("res://shots/.gdignore"): FileAccess.open("res://shots/.gdignore", FileAccess.WRITE)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0
	var mid := -1.0; var from := "tools/budapest/views.json"; var swap := PackedStringArray()
	for a in args:
		if a.begins_with("views="): from = a.substr(6)
		if a.begins_with("mid="): mid = float(a.substr(4)) + 0.1
		if a.begins_with("swap="): swap = a.substr(5).split(":"); CityTiles.extra = [swap[0]]
	if part.contains("="): part = ""
	var t0 := Time.get_ticks_msec(); var main: Node3D = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(main); await _frame()
	var load_ms := Time.get_ticks_msec() - t0
	view = main; main.info.get_parent().visible = false; main.set_quality(ultra); main.keep_quality = true
	if swap.size():
		for t: Array in main.city.tiles.filter(func(e: Array) -> bool: return e[0].name == "core" and e[1] in swap[1].split(",")):
			if t[4]: main.city._hide(t)
			main.city._stand("core/" + t[1], false); main.city.tiles.erase(t)
	if mid >= 0.0: main.city.mid_r = mid
	if args.has("hidden"): DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_MINIMIZED)      # test of drawing without a window
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	var views: Array = JSON.parse_string(FileAccess.get_file_as_string("res://" + from)); var stats := {}; var file := dir.path_join("stats.json")
	limit = maxf(limit, 120.0 + 2.5 * views.size())
	if part != "" and FileAccess.file_exists(file): stats = JSON.parse_string(FileAccess.get_file_as_string(file))      # a part of the views is added to the earlier ones
	if part != "": views = views.filter(func(v: Dictionary) -> bool: return Array(part.split(",")).any(func(p: String) -> bool: return (v.name as String).contains(p)))
	var key := func(v: Dictionary) -> Array: return [v.get("weather", "fair"), float(v.hour), float(v.get("day", 0.0))]
	views.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return key.call(a) < key.call(b))      # the sky is painted again only when the light changes
	for v: Dictionary in views:
		var place := _at(main, v.from); main.cloud_at = Vector2(place.x, place.z)      # the sky as it is seen from here
		main.hour = v.hour; main.weather.be(v.get("weather", "fair"), true); main.set_date(v.get("day", 244.0), v.get("snow", 0.0))
		main.cam.fov = v.get("fov", 58.0)
		var a := _at(main, v.from); main.cam.position = a; var d := _at(main, v.to) - a
		main.yaw = atan2(-d.x, -d.z); main.pitch = atan2(d.y, Vector2(d.x, d.z).length())
		main.traffic.set_enabled(true); await _frame(); Stream.follow(a); main.lamps.follow(a); main.city.update(a, true); main.detail.update(a, true); main.nature.update(a, true); main.parked.update(a, 0.0, true)      # do not photograph half-built detail
		if alive: main.birds.update(a, main.hour * 3600.0)
		if alive: for i in 40: main.traffic.update(a, 0.1, true)      # four seconds: the streets fill
		for i in SETTLE: await _frame()
		while main.painter.busy(): await _frame()      # the sky is painted anew after a change of light
		RenderingServer.render_loop_enabled = false      # timed without handing the pictures to the screen: waiting for it adds one refresh (16.7 ms) now and then
		for i in 3: await process_frame; RenderingServer.force_draw(false, 0.03)
		var cpu := 0.0; var worst := 0.0; var start := Time.get_ticks_usec(); var last := start
		for i in (1 if quick else TIMED):
			await process_frame; RenderingServer.force_draw(false, 0.03)
			var now := Time.get_ticks_usec(); worst = maxf(worst, (now - last) / 1000.0); last = now
			cpu += RenderingServer.viewport_get_measured_render_time_cpu(root.get_viewport_rid())
		if not quick: stats[v.name] = {"ms": snappedf((last - start) / 1000.0 / TIMED, 0.1), "worst_ms": snappedf(worst, 0.1), "cpu_ms": snappedf(cpu / TIMED, 0.1),
			"draws": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), "tris": Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)}
		RenderingServer.render_loop_enabled = true
		main.traffic.set_enabled(alive)      # cars and people differ from run to run
		for i in 8: await _frame()
		root.get_texture().get_image().save_jpg(dir.path_join(v.name + ".jpg"), 0.9); print(v.name, "" if quick else " %s ms" % stats[v.name].ms)
		if stats.size() % 50 == 0: FileAccess.open(file, FileAccess.WRITE).store_string(JSON.stringify(stats, "\t"))
	var out := []; OS.execute("ps", ["-o", "rss=", "-p", str(OS.get_process_id())], out)
	stats["_"] = {"load_ms": load_ms, "ultra": ultra, "hidden_frames": hidden, "rss_mb": roundi(float(out[0]) / 1024.0), "video_mb": roundi(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0), "window": [root.size.x, root.size.y]}
	FileAccess.open(file, FileAccess.WRITE).store_string(JSON.stringify(stats, "\t")); print("shots ok in %d s " % ((Time.get_ticks_msec() - began) / 1000), stats["_"]); quit()


func _at(main: Node3D, p: Array) -> Vector3:      # latitude, longitude, metres above the ground (or above the water)
	var x := deg_to_rad(p[1] - 19.055) * 6378137.0 * cos(deg_to_rad(47.4975)); var z := -deg_to_rad(p[0] - 47.4975) * 6378137.0
	return Vector3(x, maxf(main.ground(x, z), 0.0) + p[2], z)
