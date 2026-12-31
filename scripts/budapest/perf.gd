## What costs time: switches one thing off at a time and compares with everything on, measured before and after it. Needs a window.
##   godot --path . -s scripts/budapest/perf.gd -- [part of a view name | ride=part of a street in rides.json] [normal] [kinds: every kind of node by the first word of its name, moving traffic too] [levers: settings instead of kinds; with woods: those of trees] [street: the values for walking]
extends SceneTree
const VIEWS := ["air_gellert", "eye_andrassy"]
const N := 14
var main: Node3D
func _init() -> void: _go.call_deferred()
func _frame() -> void:      # macOS does not draw a covered window, so then it is asked for (as in shots.gd)
	await process_frame
	if not DisplayServer.window_can_draw(): RenderingServer.force_draw(false, root.get_process_delta_time())
func _ms() -> Vector3:      # frame, graphics card, processor (drawing)
	for i in 6: await _frame()
	var v := root.get_viewport_rid(); var t := Time.get_ticks_usec(); var g := 0.0; var c := 0.0
	for i in N: await _frame(); g += RenderingServer.viewport_get_measured_render_time_gpu(v); c += RenderingServer.viewport_get_measured_render_time_cpu(v) + RenderingServer.get_frame_setup_time_cpu()
	return Vector3((Time.get_ticks_usec() - t) / 1000.0, g, c) / N
func _layer(names: Array, on: bool) -> void:
	for n in main.city.find_children("*", "GeometryInstance3D", true, false):
		var s := n.name as String
		if names.any(func(k: String) -> bool: return s.begins_with(k)) and not n.has_meta("tile"): n.visible = on
func _go() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0; var a := OS.get_cmdline_user_args(); var ultra := not a.has("normal")
	main = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(main); await _frame(); main.walker.on = a.has("street"); main.set_quality(ultra); main.set_process(false); var vp := root; var rid := root.get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(rid, true)
	var e: Environment = main.env; var sun: DirectionalLight3D = main.sun
	var tests := {
		"shadows": func(on: bool) -> void: sun.shadow_enabled = on,
		"soft sun": func(on: bool) -> void: sun.light_angular_distance = 0.5 if on else 0.0,
		"shadow 8192->4096": func(on: bool) -> void: RenderingServer.directional_shadow_atlas_set_size(8192 if on else 4096, true),
		"ssao": func(on: bool) -> void: e.ssao_enabled = on, "ssil": func(on: bool) -> void: e.ssil_enabled = on, "ssr": func(on: bool) -> void: e.ssr_enabled = on,
		"fog volume": func(on: bool) -> void: e.volumetric_fog_enabled = on, "glow": func(on: bool) -> void: e.glow_enabled = on,
		"taa": func(on: bool) -> void: vp.use_taa = on, "msaa 4x->off": func(on: bool) -> void: vp.msaa_3d = Viewport.MSAA_4X if on else Viewport.MSAA_DISABLED, "msaa 4x->2x": func(on: bool) -> void: vp.msaa_3d = Viewport.MSAA_4X if on else Viewport.MSAA_2X,
		"scale 1->0.67": func(on: bool) -> void: vp.scaling_3d_scale = 1.0 if on else 0.67,
		"trees near": func(on: bool) -> void: main.nature.visible = on, "trees far": func(on: bool) -> void: _layer(["far"], on), "facade detail": func(on: bool) -> void: main.detail.visible = on,
		"walls": func(on: bool) -> void: _layer(["facade"], on), "roofs": func(on: bool) -> void: _layer(["roof"], on), "props": func(on: bool) -> void: _layer(["props"], on), "ground": func(on: bool) -> void: _layer(["terrain"], on),
		"streets": func(on: bool) -> void: _layer(["street", "road"], on), "small things": func(on: bool) -> void: _layer(["cornice", "fence", "shops", "plates", "names", "chimney", "dormer", "lamp", "pool", "sedan", "estate", "hatch", "city", "suv", "van", "bench", "bin", "grate", "bollard"], on)}
	if not ultra: for k: String in ["soft sun", "shadow 8192->4096", "ssil", "ssr", "fog volume", "taa", "msaa 4x->off", "msaa 4x->2x"]: tests.erase(k)
	if a.has("kinds"): tests = {"shadows": tests["shadows"], "glow": tests["glow"], "trees near": tests["trees near"], "facade detail": tests["facade detail"], "traffic": func(on: bool) -> void: main.traffic.visible = on, "parked near": func(on: bool) -> void: main.parked.visible = on, "grass": func(on: bool) -> void: main.nature.grass.visible = on,
		"scale 0.6->0.5": func(on: bool) -> void: vp.scaling_3d_scale = 0.6 if on else 0.5, "lod 1.5->4": func(on: bool) -> void: vp.mesh_lod_threshold = 1.5 if on else 4.0, "occlusion": func(on: bool) -> void: vp.use_occlusion_culling = on, "middle trees": func(on: bool) -> void: for i in main.nature.nodes.size(): if i >= main.nature.nodes.size() / 5: main.nature.nodes[i].visible = on,
		"shadow 500->250": func(on: bool) -> void: sun.directional_shadow_max_distance = 500.0 if on else 250.0; sun.directional_shadow_split_1 = 80.0 / sun.directional_shadow_max_distance, "far tree shadows": func(on: bool) -> void: for f: Array in main.nature.far: f[0].cast_shadow = 1 if on else 0,
		"sky": func(on: bool) -> void: e.background_mode = Environment.BG_SKY if on else Environment.BG_COLOR, "all houses etc.": func(on: bool) -> void: main.city.visible = on}
	if a.has("levers"):      # settings against each other, not kinds of things
		var again := func() -> void: main.city.checked = Vector3(INF, 0, INF); main.city.update(main.cam.position, true)
		var r0: float = main.city.mid_r; var s0: float = vp.scaling_3d_scale; var l0: float = vp.mesh_lod_threshold; var far0: float = sun.directional_shadow_max_distance; var most0: int = main.traffic.most
		tests = {"middle tiles to 2/3": func(on: bool) -> void: main.city.mid_r = r0 if on else r0 * 0.667; again.call(), "middle tiles to 1/2": func(on: bool) -> void: main.city.mid_r = r0 if on else r0 * 0.5; again.call(),
			"scale 0.8 of it": func(on: bool) -> void: vp.scaling_3d_scale = s0 if on else s0 * 0.8, "lod x4": func(on: bool) -> void: vp.mesh_lod_threshold = l0 if on else l0 * 4.0,
			"shadow to 1/2": func(on: bool) -> void: sun.directional_shadow_max_distance = far0 if on else far0 * 0.5; sun.directional_shadow_split_1 = 80.0 / sun.directional_shadow_max_distance, "two maps": func(on: bool) -> void: sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if on else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS,
			"shadows": tests["shadows"], "facade detail": tests["facade detail"], "trees near": tests["trees near"], "fog volume": tests.get("fog volume", tests["shadows"]), "ssr": tests.get("ssr", tests["shadows"]),
			"small things at 0.6": func(on: bool) -> void: main.city.set_nearness(1.0 if on else 0.6), "far trees thinner": func(on: bool) -> void: main.nature.thin_from = 1000.0 if on else 500.0; main.nature.thin_now(), "far trees": func(on: bool) -> void: for f: Array in main.nature.far: f[0].visible = on,
			"coarse houses": func(on: bool) -> void: for l: Array in main.city.stand.values(): for n: Node3D in l: if (n.name as String).begins_with("dist_shell"): n.transparency = 0.0; n.layers = 1 if on else 0,
			"traffic": func(on: bool) -> void: main.traffic.visible = on}
		if a.has("woods"): tests = {"shadows": tests["shadows"], "shadow maps 2048": func(on: bool) -> void: RenderingServer.directional_shadow_atlas_set_size(4096 if on else 2048, true), "hard shadows": func(on: bool) -> void: RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_LOW if on else RenderingServer.SHADOW_QUALITY_HARD),
			"far tree shadows": func(on: bool) -> void: for f: Array in main.nature.far: f[0].cast_shadow = 1 if on else 0, "near tree shadows": func(on: bool) -> void: for n: Node3D in main.nature.shades: n.visible = on, "shadow to 1/2": tests["shadow to 1/2"], "far trees": tests["far trees"], "trees near": tests["trees near"], "grass": func(on: bool) -> void: main.nature.grass.visible = on,
			"glow": func(on: bool) -> void: e.glow_enabled = on, "fog": func(on: bool) -> void: e.fog_enabled = on, "scale": tests["scale 0.8 of it"], "terrain": func(on: bool) -> void: _layer(["terrain"], on)}
		if a.has("pixels"):
			tests = {}
			for q: float in [0.5, 0.67, 0.77, 1.0]: tests["%.2f (saves less than 0: costs)" % q] = func(on: bool) -> void: vp.scaling_3d_scale = s0 if on else q
			tests["batches"] = func(on: bool) -> void: main.traffic.visible = on; main.detail.visible = on; main.nature.visible = on; main.parked.visible = on
			for t: String in ["traffic", "facade detail", "trees near"]: tests[t] = {"traffic": func(on: bool) -> void: main.traffic.visible = on, "facade detail": func(on: bool) -> void: main.detail.visible = on, "trees near": func(on: bool) -> void: main.nature.visible = on}[t]
			tests["looking back"] = func(on: bool) -> void: main.yaw += PI; main._apply()
		if a.has("empty"):      # what is left when nothing stands there: _bare hides the city, then the rest goes one by one
			tests = {"the picture itself": func(on: bool) -> void: main.city.visible = on; for n: Node3D in [main.traffic, main.detail, main.nature, main.parked, main.birds, main.avatar]: n.visible = on}
			tests["city hidden: glow"] = func(on: bool) -> void: e.glow_enabled = on
			tests["city hidden: fog"] = func(on: bool) -> void: e.fog_enabled = on
			tests["city hidden: sky"] = func(on: bool) -> void: e.background_mode = Environment.BG_SKY if on else Environment.BG_COLOR
			tests["city hidden: adjustments"] = func(on: bool) -> void: e.adjustment_enabled = on
			tests["city hidden: exposure"] = func(on: bool) -> void: main.attrs.auto_exposure_enabled = on
			tests["city hidden: shadows"] = func(on: bool) -> void: sun.shadow_enabled = on
			tests["city hidden: MetalFX"] = func(on: bool) -> void: vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_METALFX_TEMPORAL if on else Viewport.SCALING_3D_MODE_BILINEAR
			tests["city hidden: MetalFX spatial"] = func(on: bool) -> void: vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_METALFX_TEMPORAL if on else Viewport.SCALING_3D_MODE_METALFX_SPATIAL
			tests["city hidden: water"] = func(on: bool) -> void: for n in main.get_children(): if n is MeshInstance3D: n.visible = on
			tests["city hidden: cloud painter"] = func(on: bool) -> void: for q in main.painter.find_children("*", "SubViewport", true, false): q.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE if on else SubViewport.UPDATE_DISABLED
		if main.street: tests.erase("two maps"); tests.erase("fog volume"); tests.erase("ssr"); tests.erase("small things at 0.6"); tests.erase("far trees thinner")
	var views: Array = JSON.parse_string(FileAccess.get_file_as_string("res://tools/budapest/views.json"))
	if a.size() and a[0].begins_with("ride="):      # a place of ride_test.gd: ride=Andrássy
		var rides: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://tools/budapest/rides.json"))
		for n: String in rides:
			if not n.contains(a[0].trim_prefix("ride=")): continue
			var q: Array = rides[n]; var k := 0; var l := 0.0
			while l < 360.0 and k < q.size() - 6: l += Vector2(q[k], q[k + 1]).distance_to(Vector2(q[k + 2], q[k + 3])); k += 2
			var ll := func(i: int, h: float) -> Array: return [47.4975 - rad_to_deg(q[i + 1] / 6378137.0), 19.055 + rad_to_deg(q[i] / (6378137.0 * cos(deg_to_rad(47.4975)))), h]
			views = [{"name": a[0], "hour": 13.0, "from": ll.call(k, 2.5), "to": ll.call(k + 4, 2.0)}]
	for v: Dictionary in views:
		if (a.size() and a[0] != "normal" and not (v.name as String).contains(a[0])) or ((a.is_empty() or a[0] == "normal") and v.name not in VIEWS): continue
		main.set_hour(v.hour); var p := _at(v.from); var d := _at(v.to) - p; main.cam.position = p; main.yaw = atan2(-d.x, -d.z); main.pitch = atan2(d.y, Vector2(d.x, d.z).length()); main._apply()
		root.use_occlusion_culling = p.y < main.ground(p.x, p.z) + 45.0; main.city.update(p, true); main.detail.update(p, true); main.nature.update(p, true); main.traffic.set_enabled(a.has("kinds") or a.has("levers")); if a.has("street"): main.city.set_far_view(16000.0 if main.ground(p.x, p.z) > 95.0 else 4500.0)
		main._near_effects(p.y - main.ground(p.x, p.z))
		if a.has("kinds") or a.has("levers"): main.parked.update(p, 0.0, true); main.traffic.look = Vector2(-sin(main.yaw), -cos(main.yaw)); for i in 8: main.traffic.update(p, 0.1, true)
		if a.has("kinds"): _kinds(tests)
		for i in 40: await _frame()
		var base := await _ms(); print("%s: frame %.1f ms, card %.1f, processor %.1f, %d draws, %.1f M triangles" % [v.name, base.x, base.y, base.z, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6]); var rows := []
		if a.has("kinds"):      # leave out what draws next to nothing here
			for k: String in tests.keys():
				if not k.begins_with("- "): continue
				for i in 2: await _frame()
				var all := Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME); tests[k].call(false)
				for i in 2: await _frame()
				var less := all - Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME); tests[k].call(true)
				if less < 80000: tests.erase(k)
		if a.has("empty"): var all0 := await _ms(); print("with everything: card %.1f" % all0.y); tests["the picture itself"].call(false); tests.erase("the picture itself"); base = await _ms(); print("empty: frame %.1f, card %.1f, %d draws, %.2f M" % [base.x, base.y, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6])
		for k: String in tests: var m0 := Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME); tests[k].call(false); var off := await _ms(); var m1 := Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME); tests[k].call(true); var again := await _ms(); rows.push_back([(base.y + again.y) * 0.5 - off.y if a.has("empty") else (base.x + again.x) * 0.5 - off.x, k, (base.z + again.z) * 0.5 - off.z, (m0 - m1) / 1e6]); _say(a, rows[-1]); base = again
		rows.sort_custom(func(x: Array, y: Array) -> bool: return x[0] > y[0])
		for r: Array in rows: if not (a.has("kinds") or a.has("levers")) or not a.has("levers") and r[0] > 0.12 or r[3] > 0.1 and not a.has("levers"): print("   without %-18s saves %5.1f ms  (processor %5.1f)  %6.2f M triangles" % [r[1], r[0], r[2], r[3]])
	quit()
func _say(a: PackedStringArray, r: Array) -> void: if a.has("levers"): print("   %-22s saves %5.1f ms, %6.2f M triangles" % [r[1], r[0], r[3]])
func _kinds(tests: Dictionary) -> void:
	var by := {}; var cam: Vector3 = main.cam.position
	for n: GeometryInstance3D in main.city.find_children("*", "GeometryInstance3D", true, false):
		if not n.is_visible_in_tree(): continue
		var k := (n.name as String).get_slice("_", 0).rstrip("0123456789"); by.get_or_add("- " + k, []).push_back(n)
	for k: String in by: var l: Array = by[k]; tests[k] = func(on: bool) -> void: for n: GeometryInstance3D in l: n.visible = on
func _at(p: Array) -> Vector3:
	var x := deg_to_rad(p[1] - 19.055) * 6378137.0 * cos(deg_to_rad(47.4975)); var z := -deg_to_rad(p[0] - 47.4975) * 6378137.0; return Vector3(x, maxf(main.ground(x, z), 0.0) + p[2], z)
