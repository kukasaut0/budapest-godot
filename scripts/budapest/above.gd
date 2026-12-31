## Pictures straight down in plain linear light, to compare the city with what a satellite measures (tools/budapest/satellite.py). Needs a window:
##   godot --path . -s scripts/budapest/above.gd -- <label> [day hour]
## The sun stands as on 20 June 2025, 11:57 summer time, when Sentinel-2 passed. shots/<label>/above_<place>.png and above.json: where each lies, and the light on a flat card that throws back 0.3.
extends SceneTree
const PLACES := {"inner_pest": [47.5010, 19.0650], "city_park": [47.5150, 19.0850], "castle": [47.4960, 19.0370], "normafa": [47.5080, 18.9650], "rozsadomb": [47.5240, 19.0190], "bekasmegyer": [47.5960, 19.0520], "kobanya": [47.4830, 19.1450], "wekerle": [47.4480, 19.1230],
	"csepel": [47.4270, 19.0680], "rakosmente": [47.4870, 19.2650], "soroksar": [47.3960, 19.1200], "ujpalota": [47.5480, 19.1370], "kelenfold": [47.4650, 19.0300], "airport": [47.4380, 19.2500]}
const UP := 3000.0
func _init() -> void: _go.call_deferred()
func _frame(n := 1) -> void:
	for i in n:
		await process_frame
		if not DisplayServer.window_can_draw(): RenderingServer.force_draw(false, root.get_process_delta_time())
func _go() -> void:
	var args := OS.get_cmdline_user_args(); var dir := ProjectSettings.globalize_path("res://shots/" + args[0]); DirAccess.make_dir_recursive_absolute(dir); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); var out := {}
	var main: Node3D = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(main); await _frame(); main.info.get_parent().visible = false; main.set_quality(true); main.keep_quality = true
	main.hour = float(args[2]) if args.size() > 2 else 11.95; main.weather.be("fair", true); main.set_date(float(args[1]) if args.size() > 1 else 171.0, 0.0); await _frame(40)      # the loading screen goes away by itself
	main.set_process(false)
	var e: Environment = main.env; e.tonemap_mode = Environment.TONE_MAPPER_LINEAR; e.glow_enabled = false; e.fog_enabled = false; e.volumetric_fog_enabled = false; e.adjustment_enabled = false; e.ssr_enabled = false; main.cam.attributes = null; main.cam.fov = 30.0
	main.sun.directional_shadow_max_distance = 5000.0; main.traffic.set_enabled(false)
	var card := MeshInstance3D.new(); var q := PlaneMesh.new(); q.size = Vector2(70, 70); card.mesh = q; var s := StandardMaterial3D.new(); s.albedo_color = Color(0.3, 0.3, 0.3).linear_to_srgb(); s.roughness = 1.0; s.metallic_specular = 0.0; card.material_override = s; card.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; root.add_child(card)
	for k: String in PLACES:
		var x := deg_to_rad(PLACES[k][1] - 19.055) * 6378137.0 * cos(deg_to_rad(47.4975)); var z := -deg_to_rad(PLACES[k][0] - 47.4975) * 6378137.0; var g: float = maxf(main.ground(x, z), 0.0); var a := Vector3(x, g + UP, z); main.cam.position = a; main.yaw = 0.0; main.pitch = -PI * 0.5; main._apply()
		card.position = Vector3(x, g + 200.0, z); Stream.follow(a); main.city.update(a, true); main.nature.update(a, true); main.detail.update(a, true); await _frame(14); RenderingServer.global_shader_parameter_set("cloud_rect", Vector4(1e7, 1e7, 1e-4, 0.0))      # no shadows of clouds
		var c := Vector3.ZERO; var im: Image
		for ex: float in [0.25, 1.0]:      # the exposure at which the card is half as bright as white
			e.tonemap_exposure = ex if ex < 1.0 else 0.35 / maxf(c.y, 0.001) * 0.25; await _frame(6); im = root.get_texture().get_image(); c = Vector3.ZERO
			for i in range(-8, 9): for j in range(-8, 9): var v := im.get_pixel(im.get_width() / 2 + i, im.get_height() / 2 + j).srgb_to_linear(); c += Vector3(v.r, v.g, v.b) / 289.0
		im.save_png(dir.path_join("above_%s.png" % k)); out[k] = {"x": x, "z": z, "up": UP, "fov": 30.0, "card": [c.x, c.y, c.z], "size": [im.get_width(), im.get_height()]}; print(k, " card ", c)
	FileAccess.open(dir.path_join("above.json"), FileAccess.WRITE).store_string(JSON.stringify(out, "\t")); print("above ok"); quit()
