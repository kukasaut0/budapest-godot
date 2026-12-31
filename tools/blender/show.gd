## Pictures of one vehicle on a plain floor, for comparing models: Godot --path . -s tools/blender/show.gd -- <out name> [old [kind ...]]
extends SceneTree
const Transit := preload("res://scripts/budapest/transit_kit.gd")
const Traffic := preload("res://scripts/budapest/traffic.gd")


func _initialize() -> void:
	var args := OS.get_cmdline_user_args(); var root_ := Node3D.new(); root.add_child(root_); root.size = Vector2i(1200, 700); root.msaa_3d = Viewport.MSAA_4X
	var env := Environment.new(); env.background_mode = Environment.BG_SKY; env.sky = Sky.new(); env.sky.sky_material = ProceduralSkyMaterial.new(); env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.tonemap_mode = Environment.TONE_MAPPER_AGX
	var w := WorldEnvironment.new(); w.environment = env; root_.add_child(w)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-42, -35, 0); sun.shadow_enabled = true; root_.add_child(sun)
	var floor_ := MeshInstance3D.new(); floor_.mesh = PlaneMesh.new(); floor_.mesh.size = Vector2(200, 200); var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.18, 0.17, 0.16); floor_.material_override = fm; root_.add_child(floor_)
	var traffic := Traffic.new(); var mat: ShaderMaterial = traffic._material(); var kit := Transit.new()
	if args.size() > 1 and args[1] in ["old", "cafold"]: Transit.drawn = false; (load("res://scripts/budapest/vehicle_kit.gd") as GDScript).set("drawn", false)
	var at := 0.0
	var caf := args.size() > 1 and args[1].begins_with("caf"); if args.size() > 1 and args[1] == "caf": Transit.drawn = true
	var list: Array = Array(args.slice(2)) if args.size() > 2 else ["caf_end", "caf_mid"] if caf else ["tram_end", "tram_mid"]
	for n: String in list:
		var mi := MeshInstance3D.new(); mi.mesh = kit.vehicle(n); if mi.mesh == null: mi.mesh = (load("res://scripts/budapest/vehicle_kit.gd") as GDScript).new().vehicle(n)
		traffic.dress_mesh(mi, mi.mesh, mat); mi.position.z = at; root_.add_child(mi); at -= 7.66 if n.get_slice(".", 0).ends_with("_a") else 13.0 if args.size() > 2 else 6.9 if caf else 9.15
	var ahead := maxf((root_.get_child(3) as MeshInstance3D).mesh.get_aabb().end.z - 4.6, 0.0) if args.size() > 2 else 0.0      # long cars: stand before their front
	var cam := Camera3D.new(); root_.add_child(cam); cam.fov = 40.0
	var box := (root_.get_child(3) as MeshInstance3D).mesh.get_aabb(); var far := maxf(box.size.z / 22.0, 1.0); if far > 1.0: ahead = 0.0      # boats: from farther off
	var views := [[Vector3(-4.2, 2.3, 7.2), Vector3(0, 1.6, 1.0)], [Vector3(-8.5, 2.6, 13.5), Vector3(0, 1.8, 0.0)], [Vector3(-13.0, 2.2, -3.0), Vector3(0, 1.8, -3.0)]]
	for i in views.size():
		await process_frame; var d := Vector3(0, 0, ahead if i < 2 else 0.0); cam.look_at_from_position(views[i][0] * far + d, views[i][1] * far + d)
		for k in 12: await process_frame
		root.get_texture().get_image().save_jpg("res://shots/tram/%s_%d.jpg" % [args[0], i], 0.9)
	quit()
