## Pictures of the same places in the street with the values of Ultra, of the street, and of its last step, side by side: shots/street/. For the eye, not for times.
##   godot --path . -s scripts/budapest/street_look.gd -- [part of a street's name]
extends SceneTree
const AT := [["Andrássy út", 13.0, 0.0], ["Istenhegyi út", 16.0, 0.0], ["Szilágyi Erzsébet fasor", 11.0, 0.0], ["Rákóczi út", 21.0, 0.0], ["Kazinczy utca", 12.0, 1.0]]
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var main: Node3D = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(main); await process_frame
	while not main.started: await process_frame
	var dir := ProjectSettings.globalize_path("res://shots/street/"); DirAccess.make_dir_recursive_absolute(dir); var rides: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://tools/budapest/rides.json")); main.info.get_parent().visible = false
	for v: Array in AT:
		if OS.get_cmdline_user_args().size() and not (v[0] as String).contains(OS.get_cmdline_user_args()[0]): continue
		var q: Array = rides[v[0]]; var k := mini(q.size() / 3 / 2 * 2, q.size() - 4); var d := Vector2(q[k + 2] - q[k], q[k + 3] - q[k + 1])
		if main.walker.on: main.set_walking(false)
		main.set_date(20.0 if v[2] > 0.0 else 200.0, v[2]); main.set_hour(v[1]); main.cam.position = Vector3(q[k], main.ground(q[k], q[k + 1]) + 4.0, q[k + 1]); main.yaw = atan2(-d.x, -d.y); main.pitch = -0.05; await main.set_walking(true)
		for i in 3:
			main.keep_quality = false; main.street_on_foot = i > 0; main._was_step = 4 if i == 2 else 0; main.set_quality(true); main.city.checked = Vector3(INF, 0, INF); main.city.update(main.cam.position, true); main.keep_quality = true      # holds the step
			for j in 50: await process_frame
			var im := root.get_texture().get_image(); im.convert(Image.FORMAT_RGB8); im.save_png(dir + "%s_%d.png" % [v[0].get_slice(" ", 0), i])
	print("done"); quit()
