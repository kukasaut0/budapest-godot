## A against B: times single settings in the same run, A B A B ..., because the Mac warms up and runs one after another mislead. Needs a window and a quiet Mac.
##   godot --path . -s scripts/budapest/ab.gd -- [views, with commas] [tests, with commas] [normal] [look]
## Pictures of both go to shots/ab/. Old shaders to compare with: shots/ab/<props|trim>_old.gdshader.
extends SceneTree
const VIEWS := "eye_andrassy,eye_kazinczy,syn_rumbach,andrassy_opera,air_gellert"
var main: Node3D
func _init() -> void: _go.call_deferred()
var _then := 0; var _slow := 0
func _frame() -> void:
	await process_frame
	var t := Time.get_ticks_msec(); if _then and t - _then > 1800 and t - _then < 2600: _slow += 1
	_then = t
	if _slow >= 4: print("frames of 2 s (Metal waits for a fence): times are worthless. can_draw %s, focused %s, %d MB" % [DisplayServer.window_can_draw(), DisplayServer.window_is_focused(), Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0]); quit(); await create_timer(9.0).timeout
	if not DisplayServer.window_can_draw(): RenderingServer.force_draw(false, root.get_process_delta_time())
func _ms(n: int) -> Vector2:
	for i in 8: await _frame()
	var r := root.get_viewport_rid(); var t := Time.get_ticks_usec(); var g := 0.0
	for i in n: await _frame(); g += RenderingServer.viewport_get_measured_render_time_gpu(r)
	return Vector2((Time.get_ticks_usec() - t) / 1000.0, g) / n
func _splits(a: float, b: float, c: float) -> void:
	main.sun.directional_shadow_split_1 = a; main.sun.directional_shadow_split_2 = b; main.sun.directional_shadow_split_3 = c; main._split()
func _shader(n: String, old: bool) -> void:
	var m: ShaderMaterial = load("res://assets/budapest/%s.tres" % n); var code := FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://shots/ab/%s_old.gdshader" % n)).replace("#include \"", "#include \"res://assets/budapest/")
	if not has_meta(n): var s := Shader.new(); s.code = code; set_meta(n, [m.shader, s])
	m.shader = get_meta(n)[1 if old else 0]
func _go() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0; var a := OS.get_cmdline_user_args(); var ultra := not a.has("normal")
	main = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(main); await _frame(); main.set_quality(ultra); main.keep_quality = true; main.info.get_parent().visible = false; await _frame(); main.set_process(false); main._exit_tree();      # the loading picture
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	var e: Environment = main.env; var sun: DirectionalLight3D = main.sun; var vp := root; var dir := ProjectSettings.globalize_path("res://shots/ab/"); DirAccess.make_dir_recursive_absolute(dir)
	var tests := {      # B is the change
		"material": func(b: bool) -> void: _shader("props", not b); _shader("trim", not b),
		"splits": func(b: bool) -> void: if b: _splits(0.05, 0.15, 0.45) else: _splits(0.1, 0.2, 0.5),
		"splits2": func(b: bool) -> void: if b: _splits(0.075, 0.18, 0.45) else: _splits(0.1, 0.2, 0.5),
		"blend": func(b: bool) -> void: sun.directional_shadow_blend_splits = b,
		"occlusion": func(b: bool) -> void: vp.use_occlusion_culling = b,
		"sdfgi": func(b: bool) -> void: e.sdfgi_enabled = b,
		"high": func(b: bool) -> void: main.detail.cast(not b); main.city.christmas(not b),      # what cannot be seen from above or out of season
		"airwide": func(b: bool) -> void: if b: _splits(0.125, 0.27, 0.52) else: _splits(0.05, 0.15, 0.45),
		"airlight": func(b: bool) -> void: RenderingServer.directional_shadow_atlas_set_size(4096 if b else 8192, true); if b: _splits(0.125, 0.27, 0.52) else: _splits(0.05, 0.15, 0.45),
		"merge": func(b: bool) -> void: _merge(b),
		"no_leaf_shadow": func(b: bool) -> void: _leaves(func(i: int, n: int) -> void: if i < n: main.nature.nodes[i].cast_shadow = 0 if b else 1),
		"mid_shadow": func(b: bool) -> void: _stand_ins(b),
		"plain_air": func(b: bool) -> void: e.ssao_enabled = not b; e.ssil_enabled = not b and ultra,
		"shadow500": func(b: bool) -> void: _far_shadow(500.0 if b else 900.0),
		"three_maps": func(b: bool) -> void: sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if b else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS,
		"quick": func(b: bool) -> void: _quick(b),
		"scale50": func(b: bool) -> void: vp.scaling_3d_scale = 0.5 if b else 0.6,
		"lod3": func(b: bool) -> void: vp.mesh_lod_threshold = 4.0 if b else 1.5,
		"nossao": func(b: bool) -> void: e.ssao_enabled = not b,
		"noglow": func(b: bool) -> void: e.glow_enabled = not b,
		"nearer": func(b: bool) -> void: _nearer(0.6 if b else 1.0),
		"reach160": func(b: bool) -> void: main.detail.set_radius(160.0 if b else 210.0); main.detail.update(main.cam.position, true),
		"reach130": func(b: bool) -> void: main.detail.set_radius(130.0 if b else 210.0); main.detail.update(main.cam.position, true),
		"no_near_trees": func(b: bool) -> void: _leaves(func(i: int, n: int) -> void: if i < n: main.nature.nodes[i].visible = not b),
		"no_mid_trees": func(b: bool) -> void: _leaves(func(i: int, n: int) -> void: if i >= n: main.nature.nodes[i].visible = not b),
		"no_far_trees": func(b: bool) -> void: for f: Array in main.nature.far: f[0].visible = not b,
		"no_grass": func(b: bool) -> void: main.nature.grass.visible = not b,
		"nomsaa": func(b: bool) -> void: vp.msaa_3d = Viewport.MSAA_DISABLED if b else _msaa,
		"nocoverage": func(b: bool) -> void: _plain(b),
		"ssao": func(b: bool) -> void: e.ssao_enabled = b,
		"nossil": func(b: bool) -> void: e.ssil_enabled = not b and ultra}
	if a.size() and a[0] == "sky": await _sky(dir); quit(); return
	_msaa = vp.msaa_3d
	var look := a.has("look")      # pictures only: may run beside other work
	var names := (a[0] if a.size() and a[0] != "normal" else VIEWS).split(","); var want := a[1].split(",") if a.size() > 1 and a[1] != "normal" else PackedStringArray(tests.keys())
	for v: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://tools/budapest/views.json")):
		if v.name not in names: continue
		main.set_hour(v.hour); var p := _at(v.from); var d := _at(v.to) - p; main.cam.position = p; main.yaw = atan2(-d.x, -d.z); main.pitch = atan2(d.y, Vector2(d.x, d.z).length()); main._apply()
		var low: bool = p.y < main.ground(p.x, p.z) + 45.0; vp.use_occlusion_culling = low; Stream.follow(p); main.lamps.follow(p); main.city.update(p, true); main._near_effects(p.y - main.ground(p.x, p.z)); main.detail.update(p, true); main.nature.update(p, true); main.parked.update(p, 0.0, true); main.traffic.set_enabled(false); main._near_effects(p.y - main.ground(p.x, p.z))
		for i in 60: await _frame()
		print("%s: %d draws, %.1f M triangles, %d MB video memory" % [v.name, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1e6])
		if want.has("memory"): _memory(); return quit()
		for k: String in want:
			var s := [Vector2.ZERO, Vector2.ZERO]; var info := ["", ""]
			for r in (1 if look else 4):
				for b in 2:
					tests[k].call(b == 1)
					if r == 0: for i in 50: await _frame()      # new shaders and exposure settle; SDFGI needs its rays
					if not look: s[b] += await _ms(12)
					if r == 0: info[b] = "%d draws %.1f M" % [Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6]; root.get_texture().get_image().save_jpg(dir + "%s_%s_%s.jpg" % [v.name, k, ["A", "B"][b]], 0.9)
			tests[k].call(k in ["material", "splits"] or k in ["occlusion", "ssao"] and low)
			if not look: print("   %-10s frame %5.1f -> %5.1f ms, card %5.1f -> %5.1f   (%s -> %s)" % [k, s[0].x / 4, s[1].x / 4, s[0].y / 4, s[1].y / 4, info[0], info[1]])
	quit()
## ab.gd -- sky : the computed clouds (A) and those of the photograph (B) at several hours, and the frames of a repaint
func _sky(dir: String) -> void:
	main.traffic.set_enabled(false); main.attrs.auto_exposure_speed = 20.0
	for v: Array in [["noon", [47.4995, 19.0365, 45.0], [47.5005, 19.0520, 60.0], 12.5, "fair"], ["low", [47.5145, 19.0400, 30.0], [47.5000, 19.0300, 70.0], 18.0, "fair"], ["clear", [47.4995, 19.0365, 45.0], [47.5005, 19.0520, 60.0], 10.0, "clear"], ["high", [47.4860, 19.0440, 150.0], [47.5100, 19.0520, 120.0], 15.0, "fair"]]:
		var p := _at(v[1]); var d := _at(v[2]) - p; main.cam.position = p; main.yaw = atan2(-d.x, -d.z); main.pitch = atan2(d.y, Vector2(d.x, d.z).length()); main._apply(); Stream.follow(p); main.lamps.follow(p); main.city.update(p, true); main.detail.update(p, true); main.nature.update(p, true); main.parked.update(p, 0.0, true); main.weather.be(v[4], true)
		for b in 2:
			main.painter.use_photo(b == 1); main.painter.first = false; main.set_hour(v[3] - 0.3)
			while main.painter.busy(): await _frame()
			for i in 30: await _frame()
			var calm := await _ms(20); main.set_hour(v[3]); var n := 0; var worst := 0.0; var sum := 0.0
			while main.painter.busy() or n < 4: var t := Time.get_ticks_usec(); await _frame(); var ms := (Time.get_ticks_usec() - t) / 1000.0; worst = maxf(worst, ms); sum += ms - calm.x; n += 1
			for i in 40: await _frame()
			root.get_texture().get_image().save_jpg(dir + "sky_%s_%s.jpg" % [v[0], ["A", "B"][b]], 0.9); print("%s %s: calm %.1f ms; repaint %d frames, worst %.1f ms, %.0f ms more in all" % [v[0], ["computed", "photo"][b], calm.x, n, worst, sum])
func _leaves(f: Callable) -> void: var n: int = main.nature.nodes.size() / 5; for i in main.nature.nodes.size(): f.call(i, n)
func _far_shadow(m: float) -> void:
	main.sun.directional_shadow_max_distance = m; _splits(80.0 / m, 0.15 if m > 600.0 else 0.25, 0.45 if m > 600.0 else 0.5)
	for x: ShaderMaterial in main.nature.fars: x.set_shader_parameter("shadow_end", m)
func _quick(b: bool) -> void: main.set_quality(not b); main._near_effects(main.cam.position.y - main.ground(main.cam.position.x, main.cam.position.z)); main.detail.update(main.cam.position, true); main.nature.update(main.cam.position, true)      # Ultra against Normal
var _ranges := {}
func _nearer(f: float) -> void:      # everything repeated disappears sooner
	if _ranges.is_empty():
		for n in main.city.find_children("*", "MultiMeshInstance3D", true, false): if n.visibility_range_end > 0.0 and n.visibility_range_end < 1500.0 and n.material_override and not (n.name as String).begins_with("far"): _ranges[n] = Vector2(n.visibility_range_begin, n.visibility_range_end)
	for n: GeometryInstance3D in _ranges: n.visibility_range_begin = _ranges[n].x * f; n.visibility_range_end = _ranges[n].y * f
var _ins := []
func _stand_ins(on: bool) -> void:      # the near trees cast the shadow of the middle model
	var n: int = main.nature.nodes.size() / 5
	if _ins.is_empty():
		for i in n:
			var m: MultiMesh = main.nature.mms[i]; var c := MultiMesh.new(); c.transform_format = MultiMesh.TRANSFORM_3D; c.use_custom_data = true; c.mesh = main.nature.mms[i + n].mesh; c.instance_count = m.instance_count; c.buffer = m.buffer; c.visible_instance_count = m.visible_instance_count
			var mi := MultiMeshInstance3D.new(); mi.multimesh = c; mi.material_override = main.nature.mat; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; mi.custom_aabb = main.nature.nodes[i].custom_aabb; main.add_child(mi); _ins.push_back(mi)
		print("   triangles of a tree, near and middle: ", range(0, n, 5).map(func(i: int) -> Array: return [main.nature.mms[i].mesh.surface_get_array_index_len(0) / 3, main.nature.mms[i + n].mesh.surface_get_array_index_len(0) / 3]))
	for mi: Node3D in _ins: mi.visible = on
	_leaves(func(i: int, k: int) -> void: if i < k: main.nature.nodes[i].cast_shadow = 0 if on else 1)
var _msaa: Viewport.MSAA
var _plain_was := []
func _plain(on: bool) -> void:      # leaves with a hard edge, without alpha to coverage
	if _plain_was.is_empty():
		var s := Shader.new(); s.code = FileAccess.get_file_as_string("res://assets/budapest/tree.gdshader").replace("#include \"", "#include \"res://assets/budapest/").replace(", alpha_to_coverage", "").replace("ALPHA_ANTIALIASING_EDGE = 0.55; ALPHA_TEXTURE_COORDINATE = UV * 512.0;", ""); _plain_was = [main.nature.mat.shader, s]
	for m: ShaderMaterial in [main.nature.mat, main.nature.mid_mat]: m.shader = _plain_was[1 if on else 0]
var _big := []; var _small := []
func _merge(on: bool) -> void:      # the far houses and hills in pieces of 1.6 km instead of 0.6 to 1 km
	if _big.is_empty():
		var by := {}
		for k: String in main.city.stand:
			for n: Node3D in main.city.stand[k]:
				if n.visible and n is MeshInstance3D and (n.name as String).begins_with("dist"): var c: Vector3 = n.global_transform * n.mesh.get_aabb().get_center(); by.get_or_add([k.get_slice("/", 0), n.material_override, floori(c.x / 1600.0), floori(c.z / 1600.0)], []).push_back(n); _small.push_back(n)
		for k: Array in by:
			var t := SurfaceTool.new(); for n: MeshInstance3D in by[k]: t.append_from(n.mesh, 0, n.global_transform)
			var m := MeshInstance3D.new(); m.mesh = t.commit(); m.material_override = k[1]; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; main.add_child(m); _big.push_back(m)
		print("   merged %d pieces into %d" % [_small.size(), _big.size()])
	for n in _small: n.visible = not on
	for n in _big: n.visible = on
func _memory() -> void:      # what fills the video memory: meshes by the first word of their node, textures by size
	print("textures %d MB, buffers %d MB" % [Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1e6, Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED) / 1e6]); var by := {}; var seen := {}
	for g in main.find_children("*", "GeometryInstance3D", true, false):
		var m: Mesh = g.multimesh.mesh if g is MultiMeshInstance3D and g.multimesh else (g.mesh if g is MeshInstance3D else null); var k := (g.name as String).get_slice("_", 0); var at := "core" if g.get_parent().name.begins_with("core") else ""
		if g is MultiMeshInstance3D and g.multimesh: by["instances"] = by.get("instances", 0.0) + g.multimesh.instance_count * 64.0
		if m == null or seen.has(m): continue
		seen[m] = 1
		for i in m.get_surface_count(): var f: int = m.surface_get_format(i) if m is ArrayMesh else 0; var n: int = m.surface_get_array_len(i) if m is ArrayMesh else 0; by[k + at] = by.get(k + at, 0.0) + n * float(RenderingServer.mesh_surface_get_format_vertex_stride(f, n) + RenderingServer.mesh_surface_get_format_normal_tangent_stride(f, n) + RenderingServer.mesh_surface_get_format_attribute_stride(f, n)) + (m.surface_get_array_index_len(i) if m is ArrayMesh else 0) * 4.0
	var ks := by.keys(); ks.sort_custom(func(x: String, y: String) -> bool: return by[x] > by[y]); print("meshes: ", ", ".join(ks.slice(0, 22).map(func(k: String) -> String: return "%s %d" % [k, by[k] / 1e6])))
func _at(p: Array) -> Vector3:
	var x := deg_to_rad(p[1] - 19.055) * 6378137.0 * cos(deg_to_rad(47.4975)); var z := -deg_to_rad(p[0] - 47.4975) * 6378137.0; return Vector3(x, maxf(main.ground(x, z), 0.0) + p[2], z)
