## Records what one would hear at several places: godot --audio-driver Dummy --path . -s scripts/budapest/sound_test.gd -- <folder>   (about a minute, silent)
extends SceneTree
# name, place [lat, lon, height], hour, day, weather, on foot
const AT := [["korut", [47.5052, 19.0637, 1.7], 17.0, 137, "fair", true], ["andrassy", [47.5056, 19.0647, 1.7], 10.0, 137, "fair", false], ["quay", [47.5005, 19.0452, 1.7], 13.0, 244, "fair", false], ["normafa_dawn", [47.5025, 18.9630, 1.7], 5.3, 130, "fair", false],
	["varosliget_night", [47.5135, 19.0850, 1.7], 23.0, 210, "fair", false], ["rain", [47.5056, 19.0647, 1.7], 10.0, 290, "rain", true], ["high", [47.5056, 19.0647, 900.0], 13.0, 244, "fair", false], ["noon_basilica", [47.5003, 19.0530, 1.7], 11.9995, 244, "fair", false], ["below", [47.494329, 19.059608, -2.1], 13.0, 244, "fair", true]]
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var dir := OS.get_cmdline_user_args()[0]; DirAccess.make_dir_recursive_absolute(dir); var m: Node3D = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(m); await process_frame
	var rec := AudioEffectRecord.new(); AudioServer.add_bus_effect(0, rec)
	var only := OS.get_cmdline_user_args().slice(1)      # names of places, all without
	for p: Array in AT:
		if only.size() and not p[0] in only: continue
		m.set_walking(false); var x := deg_to_rad(p[1][1] - 19.055) * 6378137.0 * cos(deg_to_rad(47.4975)); var z := -deg_to_rad(p[1][0] - 47.4975) * 6378137.0
		if m.fly: m.fly.kill()
		m.cam.position = Vector3(x, maxf(m.ground(x, z), 0.0) + p[1][2], z); m.hour = p[2]; m.weather.be(p[4], true); m.set_date(p[3], 0.0); m.city.update(m.cam.position, true); m.nature.update(m.cam.position, true)
		if p[5]: await m.set_walking(true)
		var t := Time.get_ticks_msec(); while Time.get_ticks_msec() - t < 2500: await process_frame
		var noon: bool = p[0] == "noon_basilica"; if noon: m.hour = 11.9999; await process_frame; m.set_hour(12.0001); for e: Array in m.sound.queue: e[0] = minf(e[0], 0.5 + 0.1 * (e[1][0] - x) / 343.0 * signf(e[1][0] - x))
		rec.set_recording_active(true); t = Time.get_ticks_msec(); var heard := {}; var frames := 0; var cost := 0; var most := 0; var deep := 99.0
		while Time.get_ticks_msec() - t < (7000 if noon else 4500):
			cost += m.sound.cost; most = maxi(most, m.sound.cost)
			if p[5]: m.cam.position = m.walker.walk(Vector3(1.6, 0, 0.4), false, 1.0 / 60.0); deep = minf(deep, m.cam.position.y - m.ground(m.cam.position.x, m.cam.position.z))
			await process_frame; frames += 1
			for n: String in m.sound.beds: if m.sound.beds[n][2] > 0.01: heard[n] = snappedf(m.sound.beds[n][2], 0.01)
			for g: Dictionary in m.sound.wheels: for q: Array in g.players: if q[4] > 0.02: heard[g.row[0]] = snappedf(maxf(heard.get(g.row[0], 0.0), q[4]), 0.01)
			for o: AudioStreamPlayer3D in m.sound.once + m.sound.ringers: if o.playing: for w: String in m.sound.wav: if m.sound.wav[w] == o.stream: heard[w] = "o"
			if m.sound.river.playing: heard["river"] = "o"
			if m.sound.step_player.playing: heard["steps"] = "o"
		rec.set_recording_active(false); rec.get_recording().save_to_wav(dir.path_join(p[0] + ".wav")); print("%-17s %4.2f ms (most %4.2f) people %d trees %d  %s%s" % [p[0], cost / 1000.0 / frames, most / 1000.0, m.sound.people, m.nature.near_count, heard, "  eyes %.1f m over the street" % deep if p[5] else ""])
	print("sound test done"); quit()
