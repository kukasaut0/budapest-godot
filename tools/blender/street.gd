## Pictures of trams in the running city: godot --path . -s tools/blender/street.gd -- <label> <lat> <lon> [hour]
extends SceneTree
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := OS.get_cmdline_user_args(); var main: Node3D = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(main); await process_frame
	main.info.get_parent().visible = false; main.set_quality(true); main.keep_quality = true; main.hour = float(a[3]) if a.size() > 3 else 12.0; main.set_date(150.0, 0.0)
	var x := deg_to_rad(float(a[2]) - 19.055) * 6378137.0 * cos(deg_to_rad(47.4975)); var z := -deg_to_rad(float(a[1]) - 47.4975) * 6378137.0
	var at := Vector3(x, main.ground(x, z) + 3.0, z); var T = main.traffic
	var ends := Array(OS.get_environment("KINDS").split(",") if OS.get_environment("KINDS") != "" else PackedStringArray(["tram_end", "caf_end"])).map(func(k: String) -> int: return T.KINDS.find(k))
	var all: Array = ends.duplicate(); for k: int in ends: all.append_array(T.fine.get(k, []))
	var go := func(p: Vector3, to: Vector3, n: int) -> void:
		main.cam.position = p; var d := to - p; main.yaw = atan2(-d.x, -d.z); main.pitch = atan2(d.y, Vector2(d.x, d.z).length())
		T.set_enabled(true); Stream.follow(p); main.lamps.follow(p); main.city.update(p, true); main.detail.update(p, true); main.nature.update(p, true); main.parked.update(p, 0.0, true)
		for i in n: T.update(p, 0.1, true)
	go.call(at, at + Vector3(0, 0, -10), 20)
	WorkerThreadPool.wait_for_task_completion(T.task); T.task = -1      # the step is worked out on another thread
	var best := 1e12; var q := Vector3.ZERO; var f := Vector3.ZERO
	for k: int in all:
		var b: PackedFloat32Array = T.bufs[k]
		for i in range(0, b.size(), 16):
			var p := Vector3(b[i + 3], b[i + 7], b[i + 11])
			if p.distance_to(at) < best: best = p.distance_to(at); q = p; f = Vector3(b[i + 2], 0, b[i + 10]).normalized()
	print("nearest tram ", best)
	var dir := ProjectSettings.globalize_path("res://shots/" + a[0]); DirAccess.make_dir_recursive_absolute(dir)
	var side := Vector3(f.z, 0, -f.x); var views := [q + f * 13.0 + side * 6.0 + Vector3(0, 2.2, 0), q + side * 9.0 - f * 2.0 + Vector3(0, 2.0, 0), q + f * 12.0 - side * 6.0 + Vector3(0, 3.0, 0)]
	for n in 3:
		go.call(views[n], q + Vector3(0, 1.8, 0) - f * 2.0, 1)
		for i in 20: await process_frame
		while main.painter.busy(): await process_frame
		for i in 6: await process_frame; RenderingServer.force_draw(false, 0.03)
		root.get_texture().get_image().save_jpg(dir.path_join("%d.jpg" % n), 0.9)
	quit()
