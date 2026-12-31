## Walks in streets, on stairs and over bridges and reports where one falls, sticks or gets through a wall. Needs a window, takes about a minute:
##   godot --path . -s scripts/budapest/walk_test.gd [-- a name]
##   ... -- down 60      goes down 60 of the stairs below the street and compares the height at the foot with the plan that subways.py drew
##   ... -- through 60   goes through 60 of the passages through houses (passages.py) from one side to the other
extends SceneTree
const ALWAYS := ["Kazinczy utca|VII", "Andrássy út|VI", "Széchenyi lánchíd|", "Margit híd|XIII", "Szabadság híd|", "Petőfi híd|IX", "Megyeri híd|", "Abos lépcső|", "Fillér lépcső|", "Erdőalja lépcső|", "Szentháromság tér|I", "Hősök tere|XIV", "Batthyány tér|", "Fő tér|III"]
func _init() -> void: _go.call_deferred()
func _go() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0; DisplayServer.window_set_size(Vector2i(480, 270)); root.disable_3d = true; Engine.physics_ticks_per_second = 1000; Engine.max_physics_steps_per_frame = 1
	var main: Node3D = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(main); main.set_quality(false); await process_frame
	main.set_process(false); var w: Walker = main.walker; var all: Array = JSON.parse_string(FileAccess.get_file_as_string("res://city/places.json")); var a := OS.get_cmdline_user_args(); var go := []
	for s: String in ([a[0] + "|"] if a.size() else ALWAYS):
		var hit := all.filter(func(p: Array) -> bool: return p[0] == s.get_slice("|", 0) and (s.ends_with("|") or p[1].ends_with(", " + s.get_slice("|", 1) + ".")))
		if hit.size(): go.push_back(hit[0])
		else: print("not in the list: ", s)
	if not a.size() or a[0] == "halls": go.append_array([["Keleti, through the front door", "hall", 2074.0, -326.5, -90.0], ["Nyugati, through the front door", "hall", 121.5, -1415.4, -49.35]])
	if not a.size():
		var st := all.filter(func(p: Array) -> bool: return p[1].begins_with("street")); var rng := RandomNumberGenerator.new(); rng.seed = 7
		for i in 15: go.push_back(st[rng.randi() % st.size()])
	if a.size() and a[0] == "down": await _down(main, w, int(a[1]) if a.size() > 1 else 60); quit(); return
	if a.size() and a[0] == "through": await _through(main, w, int(a[1]) if a.size() > 1 else 60); quit(); return
	var bad := 0; var slow := 0
	for p: Array in go:
		var note := []; var y: float = main.ground(p[2], p[3]); var made := 0.0; var across := []; var t0 := Time.get_ticks_msec()
		for side in 4:      # along the street both ways, then across it into the houses
			main.cam.position = Vector3(p[2], y + 2.0, p[3]); main.city.update(main.cam.position, true); w.leave(); w.spent = 0; await w.enter(Vector3(p[2], y + (40.0 if p[1].begins_with("bridge") else 4.0), p[3]))
			var from := w.global_position; var turn: float = deg_to_rad(p[4]) + [0.0, PI, PI / 2, -PI / 2][side]; var last := from; var far := 0.0
			for i in 110:
				await process_frame; await physics_frame
				w.walk(Basis(Vector3.UP, turn) * Vector3(0, 0, -3.0), false, 0.066); var q := w.global_position; main.city.update(q)
				var up := Vector3(0, 1.3, 0); var h := w.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(last + up, q + up, 2)) if last.distance_to(q) > 0.01 else {}
				if h: note.push_back("through a wall at %.0f %.0f" % [q.x, q.z])
				if absf(q.y - last.y) > 0.9: note.push_back("jump of %.1f m at %.0f %.0f" % [q.y - last.y, q.x, q.z])
				if not w.standing and i > 5 and i % 20 == 0: note.push_back("in the air at %.0f %.0f" % [q.x, q.z])
				if w.floor_at(q + Vector3(0, 40, 0), 41.0) > q.y + 0.3 and w.floor_at(q + Vector3(0, 1.0, 0), 1.5) > q.y + 0.3: note.push_back("under the floor at %.0f %.0f" % [q.x, q.z])
				last = q; far = maxf(far, Vector2(q.x - from.x, q.z - from.z).length())
			if side < 2: made += far
			else: across.push_back(far)
		if not p[1].begins_with("street") and p[1] != "hall": made = maxf(made, across[0] + across[1])      # the map says only of streets which way they run
		slow = maxi(slow, w.spent)
		if made < (40.0 if p[1] == "hall" else 20.0): note.push_back("only %.0f of 43 m" % made)
		if note.size(): bad += 1
		print("%-34s %-20s %3.0f m, across %2.0f and %2.0f  start %+.1f m over the ground  %d shapes  %s" % [p[0], p[1], made, across[0], across[1], w.global_position.y - main.ground(w.global_position.x, w.global_position.z), w.shapes.size(), ", ".join(note.slice(0, 3))])
	print("walked at %d places, %d with a fault, longest pause for shapes %.1f ms" % [go.size(), bad, slow / 1000.0]); quit()


func _down(main: Node3D, w: Walker, count: int) -> void:
	var all := []
	for d: String in ["res://data/"] + Array(DirAccess.get_directories_at("res://data/blocks")).map(func(n: String) -> String: return "res://data/blocks/%s/" % n):
		if FileAccess.file_exists(d + "stairs.json"): all.append_array(JSON.parse_string(FileAccess.get_file_as_string(d + "stairs.json")).ways)
	var st := all.filter(func(q: Dictionary) -> bool: return q.n > 0 and q.top); var bad := 0; count = mini(count, st.size())
	for i in count:
		var q: Dictionary = st[(i * st.size()) / count]; var pts := []
		for k in range(0, q.walk.size(), 3): pts.push_back(Vector3(q.walk[k], q.walk[k + 2], q.walk[k + 1]))
		if pts[0].y < pts[-1].y: pts.reverse()
		var dir: Vector3 = pts[1] - pts[0]; dir.y = 0.0
		var from: Vector3 = pts[0] - dir.normalized() * 1.5; var note := []
		main.cam.position = from + Vector3(0, 2, 0); main.city.update(main.cam.position, true); w.leave(); await w.enter(from + Vector3(0, 3.0, 0)); var start := w.global_position.y; var last := w.global_position
		if absf(start - pts[0].y) > 0.6: note.push_back("starts %+.1f m from the plan" % (start - pts[0].y))
		var k := 1; var best := INF; var idle := 0
		for step in 700:
			await process_frame; await physics_frame
			var to: Vector3 = pts[k] - w.global_position; to.y = 0.0; idle += 1
			if to.length() < best - 0.05: best = to.length(); idle = 0
			if idle > 25: note.push_back(_block(w, to)); break
			if to.length() < 0.35:
				k += 1; best = INF
				if k >= pts.size(): break
				continue
			w.walk(to.normalized() * 2.0, false, 0.066); main.city.update(w.global_position)
			if absf(w.global_position.y - last.y) > 0.6: note.push_back("jump of %.1f m" % (w.global_position.y - last.y))
			last = w.global_position
		if k < pts.size(): note.push_back("stuck %.1f m before the foot" % Vector2(w.global_position.x - pts[-1].x, w.global_position.z - pts[-1].z).length())
		var off: float = w.global_position.y - pts[mini(k, pts.size() - 1)].y
		if absf(off) > 0.35: note.push_back("%+.1f m from the plan at the foot" % off)
		if note.size(): bad += 1; print("%d  %.0f %.0f  %d steps  %s" % [q.id, pts[0].x, pts[0].z, q.n, ", ".join(note.slice(0, 4))])
	print("went down %d of %d stairs, %d with a fault" % [count, st.size(), bad])


func _through(main: Node3D, w: Walker, count: int) -> void:
	var all := []
	for d: String in ["res://data/"] + Array(DirAccess.get_directories_at("res://data/blocks")).map(func(n: String) -> String: return "res://data/blocks/%s/" % n):
		if FileAccess.file_exists(d + "passages.json"): all.append_array(JSON.parse_string(FileAccess.get_file_as_string(d + "passages.json")))
	var bad := 0; count = mini(count, all.size())
	for i in count:
		var q: Dictionary = all[(i * all.size()) / count]; var pts := []; var note := []
		for k in range(0, q.p.size(), 2): pts.push_back(Vector3(q.p[k], main.ground(q.p[k], q.p[k + 1]), q.p[k + 1]))
		main.cam.position = pts[0] + Vector3(0, 2, 0); main.city.update(main.cam.position, true); w.leave(); await w.enter(pts[0] + Vector3(0, 1.2, 0)); var last := w.global_position; var k := 1; var best := INF; var idle := 0
		if w.global_position.y > pts[0].y + 1.0: note.push_back("starts %.1f m over the ground" % (w.global_position.y - pts[0].y))
		var way := 0.0
		for j in range(1, pts.size()): way += pts[j].distance_to(pts[j - 1])
		for step in 200 + int(way * 8.0):      # 0.2 m a step
			await process_frame; await physics_frame
			var to: Vector3 = pts[k] - w.global_position; to.y = 0.0; idle += 1
			if to.length() < best - 0.05: best = to.length(); idle = 0
			if idle > 25: note.push_back(_block(w, to)); break
			if to.length() < 0.35:
				k += 1; best = INF
				if k >= pts.size(): break
				continue
			w.walk(to.normalized() * 3.0, false, 0.066); main.city.update(w.global_position)
			if absf(w.global_position.y - last.y) > 0.6: note.push_back("jump of %.1f m" % (w.global_position.y - last.y))
			last = w.global_position
		if k < pts.size(): note.push_back("stuck %.1f m before the end of %.0f m" % [Vector2(w.global_position.x - pts[-1].x, w.global_position.z - pts[-1].z).length(), Vector2(pts[0].x - pts[-1].x, pts[0].z - pts[-1].z).length()])
		if note.size(): bad += 1; print("%d  %.0f %.0f  %s" % [q.id, w.global_position.x, w.global_position.z, ", ".join(note.slice(0, 4))])
	print("went through %d of %d passages, %d with a fault" % [count, all.size(), bad])


func _block(w: Walker, to: Vector3) -> String:      # what stands in the way
	var c := w.move_and_collide(to.normalized() * 0.3, true)
	if c == null: return "nothing in the way"
	for k: Array in w.shapes:
		if w.shapes[k] == c.get_collider(): return "%s, %.2f m over the foot, normal %.1f %.1f %.1f" % [instance_from_id(k[0]).name, c.get_position().y - w.global_position.y, c.get_normal().x, c.get_normal().y, c.get_normal().z]
	return "?"
