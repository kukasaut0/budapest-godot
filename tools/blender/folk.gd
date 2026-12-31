## Pictures of all people standing in a row: Godot --path . -s tools/blender/folk.gd -- <out name>
extends SceneTree
const PeopleKit := preload("res://scripts/budapest/people_kit.gd")


func _initialize() -> void:
	var name_: String = OS.get_cmdline_user_args()[0]; var top := Node3D.new(); root.add_child(top); root.size = Vector2i(1600, 700); root.msaa_3d = Viewport.MSAA_4X
	var env := Environment.new(); env.background_mode = Environment.BG_SKY; env.sky = Sky.new(); env.sky.sky_material = ProceduralSkyMaterial.new(); env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.tonemap_mode = Environment.TONE_MAPPER_AGX
	var w := WorldEnvironment.new(); w.environment = env; top.add_child(w)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-35, -25, 0); sun.shadow_enabled = true; top.add_child(sun)
	var ground := MeshInstance3D.new(); ground.mesh = PlaneMesh.new(); ground.mesh.size = Vector2(100, 100); var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.18, 0.17, 0.16); ground.material_override = fm; top.add_child(ground)
	var i := 0
	for p: Array in PeopleKit.all():
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = p[2]; mm.instance_count = 1
		mm.set_instance_transform(0, Transform3D(Basis(), Vector3((i - 6.5) * 0.75, 0, 0))); mm.set_instance_custom_data(0, Color(float(i * 19 % 256), 0, 0, 0))
		var m := MultiMeshInstance3D.new(); m.multimesh = mm; m.material_override = p[4]; top.add_child(m); i += 1
	var cam := Camera3D.new(); top.add_child(cam); cam.fov = 30.0
	var views := [[Vector3(-3.0, 1.6, -4.0), Vector3(-2.6, 1.1, 0)], [Vector3(-6.0, 1.6, 2.6), Vector3(-3.4, 1.1, 0)], [Vector3(0, 1.5, 13.0), Vector3(0, 0.95, 0)], [Vector3(-2.6, 1.65, 3.2), Vector3(-2.6, 1.2, 0)], [Vector3(2.2, 1.65, 3.2), Vector3(2.2, 1.2, 0)]]
	for k in views.size():
		await process_frame; cam.look_at_from_position(views[k][0], views[k][1])
		for f in 12: await process_frame
		root.get_texture().get_image().save_jpg("res://shots/folk/%s_%d.jpg" % [name_, k], 0.92)
	quit()
