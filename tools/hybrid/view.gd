## One photographed model alone on a flat ground: seconds instead of a city build. After hybrid.py atlas and skin:
##   godot --path . -s tools/hybrid/view.gd -- <sight> [night]
## Pictures go to shots/<sight>/: front, near, back, the two ends, air. The cameras stand by the model's own size and frame.
extends SceneTree


func _init() -> void: _go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args(); var sight := args[0]; var night := 1.0 if args.has("night") else 0.0
	var Q: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://tools/hybrid/%s.json" % sight))
	var A: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/skins/%s.atlas.json" % sight))
	root.size = Vector2i(1600, 900)
	var m := ShaderMaterial.new(); m.shader = load("res://assets/budapest/skin.gdshader")
	var im := Image.load_from_file(ProjectSettings.globalize_path("res://data/skins/%s.png" % sight)); im.generate_mipmaps(); m.set_shader_parameter("sheet", ImageTexture.create_from_image(im)); m.set_shader_parameter("night", night); m.set_shader_parameter("texel", 1.0 / float(A.size))
	for t: String in A.tiles: m.set_shader_parameter(t + "_rect", Vector4(A.tiles[t].rect[0], A.tiles[t].rect[1], A.tiles[t].rect[2], A.tiles[t].rect[3]) / float(A.size))
	var raw := FileAccess.get_file_as_bytes("res://data/skins/%s.bin" % sight); var b := raw.slice(12).decompress(raw.decode_u64(4), FileAccess.COMPRESSION_DEFLATE)
	var box := AABB(); var first := true
	for e: Array in JSON.parse_string(FileAccess.get_file_as_string("res://data/skins/%s.json" % sight)):
		var o := int(e[2]); var nv := int(e[3]); var ni := int(e[4]); var a := []; a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = b.slice(o, o + nv * 12).to_vector3_array(); o += nv * 12
		a[Mesh.ARRAY_TEX_UV] = b.slice(o, o + nv * 8).to_vector2_array(); o += nv * 8
		a[Mesh.ARRAY_TEX_UV2] = b.slice(o, o + nv * 8).to_vector2_array(); o += nv * 8
		a[Mesh.ARRAY_COLOR] = b.slice(o, o + nv * 16).to_color_array(); o += nv * 16
		a[Mesh.ARRAY_INDEX] = b.slice(o, o + ni * 4).to_int32_array()
		var mesh := ArrayMesh.new(); mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); var mi := MeshInstance3D.new(); mi.mesh = mesh; mi.material_override = m; root.add_child(mi)
		box = mesh.get_aabb() if first else box.merge(mesh.get_aabb()); first = false
	var F: Dictionary = Q.frame; var along := Vector3(F.along[0], 0, F.along[1]); var east := Vector3(F.east[0], 0, F.east[1])
	var mid := box.get_center(); var base := maxf(box.position.y, 0.0); mid.y = base + (box.end.y - base) * 0.4
	var R := maxf(box.size.x, maxf(box.size.z, box.size.y * 1.6))
	var ground := MeshInstance3D.new(); var pl := PlaneMesh.new(); pl.size = Vector2(R * 20.0, R * 20.0); ground.mesh = pl; ground.position = Vector3(mid.x, base - 0.1, mid.z); var gm := StandardMaterial3D.new(); gm.albedo_color = Color(0.22, 0.22, 0.2); ground.material_override = gm; root.add_child(ground)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-35, rad_to_deg(atan2(east.x, east.z)) + 30.0, 0); sun.light_energy = lerpf(1.2, 0.03, night); sun.shadow_enabled = true; sun.directional_shadow_max_distance = R * 3.0; root.add_child(sun)
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.55, 0.65, 0.8).lerp(Color(0.01, 0.015, 0.03), night)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.6, 0.65, 0.75); env.ambient_light_energy = lerpf(0.7, 0.05, night); env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we)
	var cam := Camera3D.new(); cam.far = 20000.0; root.add_child(cam); cam.current = true
	var dir := ProjectSettings.globalize_path("res://shots/%s/" % sight); DirAccess.make_dir_recursive_absolute(dir)
	var views := {"front": [east * 1.25, 0.12], "near": [(east + along * 0.7).normalized() * 0.55, 0.12], "back": [-east * 1.25, 0.12], "end_plus": [along * 1.1, 0.15], "end_minus": [-along * 1.1, 0.15], "air": [(east - along).normalized() * 1.1, 0.8]}
	for n: String in views:
		cam.fov = 45.0; cam.look_at_from_position(mid + views[n][0] * R + Vector3.UP * R * float(views[n][1]), mid)
		for i in 6:
			await process_frame
			RenderingServer.force_draw(false)
		root.get_texture().get_image().save_jpg(dir + n + ".jpg", 0.9)
	var org := Vector3(F.origin[0], 0, F.origin[1]); var pt := func(p: Array) -> Vector3: return org + along * float(p[0]) + east * float(p[1]) + Vector3.UP * float(p[2])
	for n: String in Q.get("cameras", {}):      # own cameras of the sight: eye and target as (s, e, h), angle of view
		var c: Array = Q.cameras[n]; cam.fov = c[2]; cam.look_at_from_position(pt.call(c[0]), pt.call(c[1]))
		for i in 6:
			await process_frame
			RenderingServer.force_draw(false)
		root.get_texture().get_image().save_jpg(dir + n + ".jpg", 0.9)
	print("view ok ", dir); quit()
