## Waits at level crossings for a train: the barriers must come down before it, cars must stand still, and the barriers must rise again. Needs a window:
##   godot --audio-driver Dummy --path . -s scripts/budapest/crossing_test.gd -- <folder for pictures> [how many crossings]   (about half a minute each)
extends SceneTree
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var args := OS.get_cmdline_user_args(); var m: Node3D = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(m); m.info.get_parent().visible = false; await process_frame
	var T: Node = m.traffic; var best := range(T.gates.size()); var bad := 0; var lanes := {}
	for e: int in T.stops_at: for x: Array in T.stops_at[e]: lanes.get_or_add(x[1], []).push_back([e, x[0]])
	best = best.filter(func(i: int) -> bool: return lanes.has(i)); best.sort_custom(func(a: int, b: int) -> bool: return lanes[a].size() * 100 + T.gates[a][1].size() > lanes[b].size() * 100 + T.gates[b][1].size())
	for n in mini(int(args[1]) if args.size() > 1 else 1, best.size()):
		var i: int = best[n]; var g: Array = T.gates[i]; var now := 36000.0
		var coming := func(t: float) -> bool: return g[1].any(func(x: Array) -> bool: return T._coming(T.lines[int(x[0])], float(x[1]), t))
		while now < 80000.0 and coming.call(now): now += 5.0
		while now < 80000.0 and not coming.call(now): now += 2.0
		if now >= 80000.0: print("crossing ", i, ": no train"); continue
		var lane: Array = lanes[i].reduce(func(a: Array, b: Array) -> Array: return a if a[1] > b[1] else b)
		var E: Array = T.edges[lane[0]]; var q: Array = T.at(E[0], T.cum[lane[0]], maxf(lane[1] - 13.0, 0.0), 0.0); var to := Vector3(g[0].x, q[0].y + 1.0, g[0].y); var from: Vector3 = q[0] + Vector3(0, 3.4, 0); var d := to - from; var right := Vector3(-d.z, 0, d.x).normalized(); from += right * 2.5
		m.hour = 11.0; m.cam.position = from; d = to - from; m.yaw = atan2(-d.x, -d.z); m.pitch = atan2(d.y, Vector2(d.x, d.z).length()); await process_frame; T.set_enabled(true)
		Stream.follow(from); m.city.update(from, true); m.detail.update(from, true); m.nature.update(from, true); for k in 20: await process_frame
		T.tod = now - 8.0 - T.clock; T.jumped = true; T.cars.clear(); T.on.clear(); T.held.clear(); T.riding.clear()
		var t0 := Time.get_ticks_msec(); var was := 0.0; var shut_at := -1.0; var open_at := -1.0; var shots := 0; var over := 0; var stood := 0
		while Time.get_ticks_msec() - t0 < 150000 and open_at < 0.0:
			await process_frame; m.cam.position = from; var s := (Time.get_ticks_msec() - t0) / 1000.0; var f: float = g[2]
			if f >= 1.0 and shut_at < 0.0: shut_at = s
			if shut_at > 0.0 and f <= 0.0: open_at = s
			if f >= 1.0:
				var wait := 0
				for x: Array in lanes[i]: for id: int in (T.on.get(x[0], []) as Array).duplicate():
					if T.cars.has(id): var c: Array = T.cars[id]; if absf(c[1] - x[1]) < 25.0 and c[2] < 0.2: wait += 1
				stood = maxi(stood, wait)
			if (shots == 0 and s > 4.0) or (shots == 1 and shut_at > 0.0 and s > shut_at + 3.0) or (shots == 2 and shut_at > 0.0 and s > shut_at + 21.0): root.get_texture().get_image().save_jpg(args[0].path_join("crossing_%d_%d.jpg" % [n, shots]), 0.9); shots += 1
		print("crossing ", i, " at ", g[0], ": shut after %.0f s, open again after %.0f s, cars waiting %d" % [shut_at, open_at, stood])
		if shut_at < 0.0 or open_at < 0.0: bad += 1; print("FAULT: did not ", "close" if shut_at < 0.0 else "open")
	var turns := false      # the barrier's boom must be marked as the part that turns, else it stays up while the cars wait
	for u: Vector2 in (load("res://city/kit/xarm.res") as Mesh).surface_get_arrays(0)[Mesh.ARRAY_TEX_UV2]: turns = turns or u.x < -0.5
	if not turns: bad += 1; print("FAULT: the boom of the barrier is an old model that cannot turn")
	print("crossing test: ", "through" if bad == 0 else "%d faults" % bad); quit()
