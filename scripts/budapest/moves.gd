## Photographs moving vehicles: runs the traffic round a place for a while, takes the nearest vehicle of a kind and stops everything.
##   godot --path . -s scripts/budapest/moves.gd -- <label> [part of a name]     list: tools/budapest/moves.json, pictures: shots/<label>/
## Each entry: name, kind (a mesh of Traffic.KINDS, or "" = just look), at [x, z], hour, seconds, from [right, up, ahead] of the vehicle in metres; also weather, day of the year and snow as in shots.gd.
extends SceneTree
var began := Time.get_ticks_msec(); var view: Node3D


func _init() -> void: _go.call_deferred()
func _process(dt: float) -> bool:
	if view: view.attrs.auto_exposure_speed = 0.25 / maxf(dt, 0.001)
	if Time.get_ticks_msec() - began > 120000: printerr("SCRIPT ERROR: moves.gd: over 120 s for one picture, stopped"); quit(1); return true
	return false


func _frame() -> void:
	await process_frame
	if not DisplayServer.window_can_draw(): RenderingServer.force_draw(false, root.get_process_delta_time())


## Waits for the step in work. The buffers are filled up with zeros for the graphics card, so only the first ones count: number of vehicles of kind k.
func _done(T: Traffic) -> void:
	if T.task >= 0: WorkerThreadPool.wait_for_task_completion(T.task); T.task = -1; T._apply()


func _count(T: Traffic, k: int) -> int: return T.mms[k].visible_instance_count if T.bufs[k].size() else 0
func _rows(T: Traffic, k: int) -> PackedFloat32Array:      # all vehicles of a kind, the detailed ones close by too
	var out := PackedFloat32Array()
	for i: int in [k] + (T.fine.get(k, []) as Array): out.append_array(T.bufs[i].slice(0, _count(T, i) * 16))
	return out


func _go() -> void:
	var args := OS.get_cmdline_user_args(); var dir := ProjectSettings.globalize_path("res://shots/" + args[0]); DirAccess.make_dir_recursive_absolute(dir); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0
	var t0 := Time.get_ticks_msec(); var main: Node3D = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(main); await _frame(); print("load ", Time.get_ticks_msec() - t0, " ms"); view = main; main.info.get_parent().visible = false; main.set_quality(true); main.keep_quality = true; var T: Traffic = main.traffic
	for v: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://tools/budapest/moves.json")):
		if args.size() > 1 and not (v.name as String).contains(args[1]): continue
		began = Time.get_ticks_msec(); main.hour = v.hour; main.weather.be(v.get("weather", "fair"), true); main.set_date(v.get("day", 244.0), v.get("snow", 0.0)); var x: float = v.at[0]; var z: float = v.at[1]; var a := Vector3(x, maxf(main.ground(x, z), 0.0) + 30.0, z); main.cam.position = a; T.set_enabled(true); var us := 0; var worst := 0
		Stream.follow(a); main.city.update(a, true); await _frame()      # the tiles here bring the seats and the ways people walk
		for i in int(v.seconds * 10.0): var s := Time.get_ticks_usec(); T.update(a, 0.1, true); s = Time.get_ticks_usec() - s; us += s; worst = maxi(worst, s)
		for wait in 45:      # nothing of this kind here yet: two minutes later
			_done(T); var w := maxi(T.KINDS.find(v.kind), 0); var b := _rows(T, w); var near: bool = v.kind == ""
			for i in range(0, b.size(), 16): near = near or Vector2(b[i + 3] - x, b[i + 11] - z).length() < 400.0
			if near: break
			T.tod += 120.0
			for i in 20: T.update(a, 0.1, true)
		T.update(a, 0.1, true); T.enabled = false      # stop here
		_done(T)
		for m: ShaderMaterial in T.walkers + [T.mat]: m.set_shader_parameter("blend", 1.0)
		var kinds := {}; var best := Vector3.INF; var f := Vector3.FORWARD
		for k in T.KINDS.size():
			var b := _rows(T, k); var n := b.size() / 16
			if n: kinds[T.KINDS[k]] = n
			if T.KINDS[k] != v.kind: continue
			for i in range(0, n * 16, 16):
				var p := Vector3(b[i + 3], b[i + 7], b[i + 11])
				if Vector2(p.x - x, p.z - z).length() < Vector2(best.x - x, best.z - z).length(): best = p; f = Vector3(b[i + 2], 0, b[i + 10]).normalized()
		print(v.name, " ", kinds, " step ", us / int(v.seconds * 10.0), " us, worst ", worst)
		if v.kind == "": best = Vector3(x, a.y - 30.0, z); f = Vector3(sin(deg_to_rad(v.get("yaw", 0.0))), 0, cos(deg_to_rad(v.get("yaw", 0.0))))
		if best == Vector3.INF: print("  no ", v.kind, " there"); continue
		var r := f.cross(Vector3.UP); var c := best + r * float(v.from[0]) + Vector3.UP * float(v.from[1]) + f * float(v.from[2]); c.y = maxf(c.y, main.ground(c.x, c.z) + 1.5); var d := best + Vector3.UP * 1.6 - c
		T.enabled = true; T.update(c, 0.1, true); T.update(c, 0.1, true); T.enabled = false; _done(T); main.cam.position = c; main.yaw = atan2(-d.x, -d.z); main.pitch = atan2(d.y, Vector2(d.x, d.z).length()); Stream.follow(c); main.city.update(c, true); main.detail.update(c, true); main.nature.update(c, true)
		for i in 36: await _frame()
		root.get_texture().get_image().save_jpg(dir.path_join(v.name + ".jpg"), 0.9)
	print("moves ok"); quit()
