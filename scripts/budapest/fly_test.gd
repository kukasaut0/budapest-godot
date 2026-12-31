## Flies over the city and measures hitches while tiles come and go. Needs a window, takes about a minute:
##   godot --path . -s scripts/budapest/fly_test.gd
extends SceneTree
const LEGS := [   # name, from, to (metres in the game, y above the ground), metres per second
	["street 15 m/s", Vector3(200, 3, -300), Vector3(340, 3, -440), 15.0], ["low 90 m/s", Vector3(-800, 60, -900), Vector3(900, 60, -300), 90.0],
	["fast 700 m/s", Vector3(-9000, 250, -500), Vector3(1500, 250, 500), 700.0], ["leap", Vector3(-9000, 300, 1500), Vector3(1800, 60, -1900), 30000.0]]
func _init() -> void: _go.call_deferred()
func _go() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0
	var main: Node3D = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(main); main.set_quality(true); await process_frame
	for l: Array in LEGS:
		var a: Vector3 = l[1]; var b: Vector3 = l[2]; var u := 0.0; var d := b - a; main.yaw = atan2(-d.x, -d.z); main.pitch = -0.1; main.cam.position = a + Vector3(0, main.ground(a.x, a.z), 0); main.city.update(main.cam.position, true)
		for i in 20: await process_frame
		var ms := PackedFloat32Array(); var last := Time.get_ticks_usec(); var late := 0; var settled := -1.0; var t0 := last
		while u < 1.0 or settled < 0.0:
			await process_frame
			var now := Time.get_ticks_usec(); var dt := (now - last) / 1e6; last = now; ms.push_back(dt * 1000.0); u = minf(u + dt * l[3] / d.length(), 1.0); var p := a.lerp(b, u); main.cam.position = p + Vector3(0, main.ground(p.x, p.z), 0)
			if _missing(main, 600.0) > 0: late += 1
			if u >= 1.0 and _missing(main, 1e9) == 0: settled = (now - t0) / 1e6
			if now - t0 > 25e6: break
		ms.sort(); print("%-14s %4d frames  median %.0f ms  99%% %.0f  worst %.0f   frames with a tile missing within 600 m: %d   all there after %.1f s   video %d MB" % [l[0], ms.size(), ms[ms.size() / 2], ms[int(ms.size() * 0.99)], ms[-1], late, settled, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0])
	quit()
func _missing(main: Node3D, within: float) -> int:
	var n := 0; var c: Vector3 = main.cam.position; var up: float = c.y - main.ground(c.x, c.z)
	for t: Array in main.city.tiles:
		var r: Rect2 = t[2]; var p := Vector2(c.x, c.z); var d := Vector2(p.distance_to(p.clamp(r.position, r.end)), up).length()
		if t[4] == null and d < minf(main.city.mid_r if t[3] == 0 else CityTiles.NEAR, within): n += 1
	return n
