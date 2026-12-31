## Presses the keys for date, season and weather and measures each kind of weather: godot --path . -s scripts/budapest/weather_test.gd   (under a minute)
extends SceneTree
func _init() -> void: _go.call_deferred()
func _press(m: Node, k: Key) -> void: var e := InputEventKey.new(); e.keycode = k; e.pressed = true; m._unhandled_input(e)
func _go() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0; var m: Node3D = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(m); m.keep_quality = true
	m.go(0, true); for i in 60: await process_frame
	var bad := 0
	for i in 2:      # the first change makes the other shaders
		var t := Time.get_ticks_msec(); m.weather.be("rain" if i == 0 else "fair", true); var worst := 0
		for j in 40: var f := Time.get_ticks_usec(); await process_frame; worst = maxi(worst, Time.get_ticks_usec() - f)
		print("change to %s: %d ms, longest frame %d ms" % ["rain" if i == 0 else "fair", Time.get_ticks_msec() - t, worst / 1000])
	for k: Key in [KEY_N, KEY_N, KEY_LEFT, KEY_RIGHT, KEY_UP, KEY_DOWN, KEY_B, KEY_B, KEY_B, KEY_B, KEY_B, KEY_B, KEY_B]: _press(m, k); await process_frame
	if m.date != 244.0 or m.snow != 0.0: bad += 1; print("season keys do not come round: ", m.date, " ", m.snow)
	for hour: float in [15.5, 21.5]:
		m.set_hour(hour)
		for w: String in Weather.KINDS:
			var t0 := Time.get_ticks_msec(); m.weather.be(w); while m.weather.now != Weather.KINDS[w] and Time.get_ticks_msec() - t0 < 14000: m.weather._process(0.1); await process_frame
			if m.weather.now != Weather.KINDS[w]: bad += 1; print(w, " is never reached")
			for i in 4: await process_frame
			while m.painter.busy(): await process_frame
			var a := Time.get_ticks_usec(); for i in 24: await process_frame
			print("%4.1f h  %-20s %5.1f ms" % [hour, w, (Time.get_ticks_usec() - a) / 24000.0])
	print("weather test: ", "all right" if bad == 0 else "%d faults" % bad); quit()
