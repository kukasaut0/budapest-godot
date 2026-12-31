## Plays like a person: keys, clicks and mouse already while the city loads, then every key in turn, on foot and in the air. Any script error is a fault.
##   godot --audio-driver Dummy --path . -s scripts/budapest/play_test.gd -- <folder>   (about a minute)
extends SceneTree
const KEYS := [KEY_V, KEY_W, KEY_SPACE, KEY_O, KEY_TAB, KEY_W, KEY_TAB, KEY_C, KEY_C, KEY_C, KEY_V, KEY_B, KEY_N, KEY_L, KEY_K, KEY_M, KEY_T, KEY_LEFT, KEY_UP, KEY_T, KEY_P, KEY_Z, KEY_K, KEY_R, KEY_L, KEY_V, KEY_P, KEY_V, KEY_3, KEY_F2, KEY_X, KEY_G, KEY_G, KEY_F, KEY_ESCAPE, KEY_H, KEY_H, KEY_1, KEY_R, KEY_W, KEY_A, KEY_R, KEY_R, KEY_V]
func _init() -> void: _go.call_deferred()
func _key(k: Key, down: bool) -> void: var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = down; Input.parse_input_event(e)
func _mouse(down: bool) -> void:
	var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = down; e.position = Vector2(700, 400); Input.parse_input_event(e)
	var m := InputEventMouseMotion.new(); m.relative = Vector2(20, 5); m.position = e.position; Input.parse_input_event(m)
func _go() -> void:
	var dir := OS.get_cmdline_user_args()[0]; var m: Node3D = (load("res://main.tscn") as PackedScene).instantiate()
	var early := []      # macOS hands over keys in the middle of loading: here at every part that the city adds to itself
	for k: Key in [KEY_P, KEY_V, KEY_1, KEY_TAB, KEY_C, KEY_N]: var e := InputEventKey.new(); e.keycode = k; e.pressed = true; early.push_back(e)
	for down: bool in [true, false]: var c := InputEventMouseButton.new(); c.button_index = MOUSE_BUTTON_LEFT; c.pressed = down; early.push_back(c)
	var send := func(_n: Node) -> void: for e: InputEvent in early: m._unhandled_input(e)
	m.child_entered_tree.connect(send); m.ready.connect(func() -> void: m.child_entered_tree.disconnect(send))
	root.add_child(m); m.map.file = dir.path_join("play_views.json"); m.map.views = {}; m.photo_dir = dir
	print("loaded: photo mode ", m.photos.on, ", on foot ", m.walker.on); for i in 30: await process_frame
	for k: Key in KEYS:
		var t := Time.get_ticks_msec(); _key(k, true); _mouse(true)
		while Time.get_ticks_msec() - t < 700: await process_frame
		_key(k, false); _mouse(false); await process_frame
	print("play test: through, ", KEYS.size(), " keys, on foot ", m.walker.on, ", photo mode ", m.photos.on); quit()
