## Frame times of real play: walks and rides along streets with the keys pressed, traffic, sound and all, then flies over the Basilica. Needs a window and a quiet Mac.
##   godot --path . -s scripts/budapest/ride_test.gd -- [part of a street's name] [normal] [ultra: Ultra also on foot] [long: three times as far] [size=1600x900]
## The streets are in tools/budapest/rides.json: points x, z.
extends SceneTree
const RUNS := [["Andrássy út", "walk"], ["Andrássy út", "50"], ["Kazinczy utca", "walk"], ["Kazinczy utca", "50"], ["Rákóczi út", "50"], ["Jane Haining rakpart", "50"], ["Istenhegyi út", "walk"], ["Istenhegyi út", "80"], ["Költő utca", "50"], ["Szilágyi Erzsébet fasor", "80"]]
var main: Node3D
var rid: RID
func _init() -> void: _go.call_deferred()
func _key(k: Key, on: bool) -> void: var e := InputEventKey.new(); e.physical_keycode = k; e.pressed = on; Input.parse_input_event(e)
func _go() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0; var a := OS.get_cmdline_user_args()
	for s in a: if s.begins_with("size="): DisplayServer.window_set_size(Vector2i(int(s.get_slice("=", 1).get_slice("x", 0)), int(s.get_slice("x", 1))))
	main = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(main); await process_frame
	while not main.started: await process_frame
	rid = root.get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(rid, true); main.set_hour(13.0)
	if a.has("normal"): main.set_quality(false)
	if a.has("ultra") and "street_on_foot" in main: main.street_on_foot = false
	var far := 3.0 if a.has("long") else 1.0; var part := a[0] if a.size() and a[0] not in ["normal", "ultra", "long"] and not a[0].begins_with("size=") else ""
	var ways: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://tools/budapest/rides.json")); print("window %s, drawn %s" % [DisplayServer.window_get_size(), root.get_texture().get_size()])
	for r: Array in RUNS:
		if part and not (r[0] as String).contains(part): continue
		await _run(ways[r[0]], r[0], r[1], (3.0 if r[1] == "walk" else 5.0) * far)
	if not part or part == "air": await _fly(4.0 * far)
	quit()
func _run(w: Array, n: String, how: String, secs: float) -> void:
	var pts := PackedVector2Array(); for i in range(0, w.size(), 2): pts.push_back(Vector2(w[i], w[i + 1]))
	var len := 0.0; for i in pts.size() - 1: len += pts[i].distance_to(pts[i + 1])
	var u := minf(len * 0.25, 300.0); var p := _along(pts, u); var d := _along(pts, u + 8.0) - p
	if main.walker.on: main.set_walking(false)
	main.cam.position = Vector3(p.x, main.ground(p.x, p.y) + 4.0, p.y); main.yaw = atan2(-d.x, -d.y); main.pitch = -0.1
	await main.set_walking(true); main.avatar.ride(how != "walk"); main.avatar.facing = main.yaw + PI
	_key(KEY_W, true); _key(KEY_SHIFT, how == "80")
	var t0 := Time.get_ticks_usec(); while Time.get_ticks_usec() - t0 < 2.5e6: await process_frame; u = _steer(pts, u, how)
	var start: Vector3 = main.walker.global_position
	var at := [u]; var made := await _time(secs, func() -> void: at[0] = _steer(pts, at[0], how)); _key(KEY_W, false); _key(KEY_SHIFT, false)
	print("%-24s %-5s %s  %4.0f m, at the end %.1f m/s" % [n, how, made, start.distance_to(main.walker.global_position), main.avatar.speed])
func _along(pts: PackedVector2Array, u: float) -> Vector2:
	for i in pts.size() - 1:
		var l := pts[i].distance_to(pts[i + 1]); if u <= l and l > 0.0: return pts[i].lerp(pts[i + 1], u / l)
		u -= l
	return pts[-1]
func _steer(pts: PackedVector2Array, u: float, how: String) -> float:
	var q: Vector3 = main.walker.global_position; var p := Vector2(q.x, q.z)
	while _along(pts, u).distance_to(p) < 9.0 and _along(pts, u) != pts[-1]: u += 1.0
	if _along(pts, u) == pts[-1]: pts.reverse(); u = 5.0
	var d := _along(pts, u) - p; var t := atan2(-d.x, -d.y)
	if how == "walk": main.yaw = t
	else: main.avatar.facing = t + PI
	return u
func _fly(secs: float) -> void:
	if main.walker.on: main.set_walking(false)
	var a := Vector3(-700, 90, -900); var b := Vector3(700, 90, -300); main.cam.position = a; main.yaw = atan2(a.x - b.x, a.z - b.z); main.pitch = -0.35; main.city.update(a, true); var c := [0.0]
	for i in 90: await process_frame
	print("%-24s %-5s %s" % ["over the Basilica", "fly", await _time(secs, func() -> void: c[0] += root.get_process_delta_time() * 40.0 / a.distance_to(b); main.cam.position = a.lerp(b, minf(c[0], 1.0)))])
func _time(secs: float, each: Callable) -> String:
	var ms := PackedFloat32Array(); var g := 0.0; var c := 0.0; var s := 0.0; var m := 0.0; var last := Time.get_ticks_usec(); var end := last + int(secs * 1e6)
	while last < end:
		await process_frame; each.call(); var now := Time.get_ticks_usec(); ms.push_back((now - last) / 1000.0); last = now
		g += RenderingServer.viewport_get_measured_render_time_gpu(rid); c += RenderingServer.viewport_get_measured_render_time_cpu(rid) + RenderingServer.get_frame_setup_time_cpu(); s += Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0; m += Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6
	var n := ms.size(); var over := 0; for x in ms: over += int(x > 33.4)
	ms.sort(); return "median %5.1f  95%% %5.1f  99%% %5.1f  worst %5.1f ms, %2d over 33 | card %4.1f, drawing %4.1f, scripts %4.1f ms, %4.1f M triangles, step %d" % [ms[n / 2], ms[int(n * 0.95)], ms[int(n * 0.99)], ms[-1], over, g / n, c / n, s / n, m / n, main.coarse]
