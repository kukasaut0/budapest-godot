## Presses the keys for map, names, kept views and photo mode, checks what happens and takes pictures: godot --audio-driver Dummy --path . -s scripts/budapest/map_test.gd -- <folder>   (half a minute)
extends SceneTree
var m: Node3D
var dir := ""
var bad := 0
func _init() -> void: _go.call_deferred()
func _wait(n: int) -> void: for i in n: await process_frame
func _press(k: Key, shift := false) -> void: var e := InputEventKey.new(); e.keycode = k; e.pressed = true; e.shift_pressed = shift; m._unhandled_input(e)
func _check(ok: bool, what: String) -> void: if not ok: bad += 1; print("FAULT: ", what)
func _shot(n: String) -> void: await _wait(3); await RenderingServer.frame_post_draw; root.get_texture().get_image().save_jpg(dir.path_join(n + ".jpg"), 0.9)
func _click(at: Vector2) -> void:
	for p: bool in [true, false]: var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = p; e.position = at; m.map._gui_input(e)
func _go() -> void:
	dir = OS.get_cmdline_user_args()[0]; DirAccess.make_dir_recursive_absolute(dir); var t := Time.get_ticks_msec(); m = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(m); print("start ", Time.get_ticks_msec() - t, " ms")
	m.keep_quality = true; m.photo_dir = dir; m.map.file = dir.path_join("views.json"); m.map.views = {}; if FileAccess.file_exists(m.map.file): DirAccess.remove_absolute(m.map.file)
	var n := 0; while m.map.tex == null and n < 600: await process_frame; n += 1
	_check(m.map.tex != null, "the map never comes"); print("map after ", Time.get_ticks_msec() - t, " ms"); await _wait(60); await _shot("small")
	var a: Vector3 = m.cam.position; _press(KEY_F1, true); _press(KEY_TAB); _check(m.map.large, "Tab opens no map"); m.map.zoom = 0.035; await _shot("large_city"); m.map.zoom = 0.6; await _shot("large_streets")
	m.map.zoom = 0.25; m.map.centre = Vector2(500, 0); _click(m.map.size * 0.5 + Vector2(100, 40)); await _wait(2); var f: Vector3 = -m.cam.basis.z; var c: Vector3 = m.cam.position; var hit: Vector2 = Vector2(c.x, c.z) + Vector2(f.x, f.z) * (c.y - m.ground(900.0, 160.0)) / -f.y
	_check(not m.map.large and hit.distance_to(Vector2(900, 160)) < 5.0, "a click on the map leads to %s" % hit); _press(KEY_O); await _wait(50); await _shot("names")
	_check(m.names.chosen.size() > 3, "no names"); _press(KEY_F1); await _wait(2); _check(m.cam.position.distance_to(a) < 0.5, "the kept view is elsewhere"); await _wait(40); await _shot("names_kept"); _press(KEY_O)
	var again: Variant = JSON.parse_string(FileAccess.get_file_as_string(m.map.file)); _check(again is Dictionary and again.has("1"), "the view is not in the file"); _press(KEY_F5); _check((m.note.text as String).begins_with("No view"), "an empty key says nothing")
	_press(KEY_P); _check(m.photos.on and not m.info.get_parent().visible, "photo mode leaves the writing"); m.photos.sharp = 150.0; _press(KEY_K); for i in 8: _press(KEY_Z)
	await _wait(20); await _shot("photo_mode"); _press(KEY_ENTER); await _wait(40); var made := Array(DirAccess.get_files_at(dir)).filter(func(x: String) -> bool: return x.begins_with("budapest_")); _check(made.size() > 0, "no picture saved")
	_check(m.photos.on and m.photos.visible, "photo mode ends with the picture"); _press(KEY_P); await _wait(3); _check(m.info.get_parent().visible and not m.photos.on and m.cam.fov == 58.0 and not m.attrs.dof_blur_far_enabled and absf(m.cam.rotation.z) < 0.001, "photo mode leaves something behind")
	print("map test: ", "all right" if bad == 0 else "%d faults" % bad); quit()
