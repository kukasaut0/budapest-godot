## What one hears (key L: on and off). All sounds are made by tools/budapest/sounds.py. Beds lie under everything and swell with what is near;
## wheels follow the nearest vehicles; birds, bells and steps are played once. Far bells are late by the time sound needs to come over.
class_name CitySound
extends Node

const DIR := "res://city/sounds/"
# sound, kinds of traffic.gd (KINDS), how many at once, heard up to (m), loudness, full pitch at (m/s)
const WHEELS := [["car", ["sedan", "estate", "hatch", "city", "suv", "van", "taxi"], 5, 130.0, 0.50, 13.0], ["bus", ["bus", "bus_a", "trolley", "trolley_a"], 3, 170.0, 0.75, 11.0],
	["tram", ["tram_end", "tram_mid", "caf_end", "caf_mid", "tatra", "ganz_end", "ganz_mid", "tw_end", "cog"], 3, 230.0, 0.85, 12.0], ["train", ["hev_end", "hev_mid", "emu_end", "emu_mid", "engine", "wagon", "loco", "coach", "m2_end", "m3_end"], 3, 420.0, 1.0, 20.0], ["boat", ["boat", "barge", "ferry"], 2, 380.0, 0.7, 4.0]]
var main: Node
var on := true
var wav := {}
var beds := {}      # name -> [player, wanted loudness]
var wheels := []      # {row of WHEELS, kinds, players: [player, position, speed, wanted]}
var once: Array[AudioStreamPlayer3D] = []
var ringers: Array[AudioStreamPlayer3D] = []
var step_player: AudioStreamPlayer
var river: AudioStreamPlayer3D
var springs: Array[AudioStreamPlayer3D] = []
var points := {"bells": [], "fountains": []}
var queue := []      # [seconds left, church, strokes, pause between them]
var rng := RandomNumberGenerator.new()
var people := 0
var walked := 0.0
var last := Vector3.ZERO
var shore: Image
var rect: Vector4
var muffle: AudioEffectLowPassFilter
var _look := 0.0
var _bird := 2.0
var _gong := {}
var _quarter := -1


func setup(m: Node) -> void:
	main = m; if not FileAccess.file_exists(DIR + "sounds.json"): on = false; return
	var b := AudioServer.bus_count; AudioServer.add_bus(b); AudioServer.set_bus_name(b, "City"); AudioServer.set_bus_send(b, "Master"); muffle = AudioEffectLowPassFilter.new(); muffle.cutoff_hz = 20000.0; muffle.resonance = 0.3; AudioServer.add_bus_effect(b, muffle)
	AudioServer.add_bus_effect(0, AudioEffectHardLimiter.new()); var l: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DIR + "sounds.json")); points = l.points
	for n: String in l.loops + l.once:
		var w := AudioStreamWAV.load_from_file(DIR + n + ".wav"); wav[n] = w
		if n in l.loops: w.loop_mode = AudioStreamWAV.LOOP_FORWARD; w.loop_begin = 0; w.loop_end = w.data.size() / 2
	for n: String in ["hum", "wind", "leaves", "rain", "crickets", "crowd", "metro"]:
		var p := AudioStreamPlayer.new(); p.stream = wav[n]; p.volume_db = -80.0; p.bus = "City"; add_child(p); beds[n] = [p, 0.0, 0.0]
	for r: Array in WHEELS:
		var g := {"row": r, "kinds": (r[1] as Array).map(func(k: String) -> int: return Traffic.KINDS.find(k)), "players": []}
		if r[0] == "car": g.kinds.append_array(Array(main.traffic.models))
		for k: int in g.kinds.duplicate(): g.kinds.append_array(main.traffic.fine.get(k, []))
		for i in int(r[2]): g.players.push_back([_far(wav[r[0]], 9.0, r[3]), Vector3.ZERO, Vector3.ZERO, 0.0, 0.0, false])
		wheels.push_back(g)
	for i in 8: once.push_back(_far(null, 7.0, 260.0))
	for i in 8: ringers.push_back(_far(null, 160.0, 3200.0))
	river = _far(wav.river, 14.0, 260.0); for i in 2: springs.push_back(_far(wav.fountain, 6.0, 90.0))
	step_player = AudioStreamPlayer.new(); step_player.bus = "City"; add_child(step_player); step_player.volume_db = -13.0
	var wm := load("res://assets/budapest/water.tres") as ShaderMaterial; shore = (wm.get_shader_parameter("shore_tex") as Texture2D).get_image(); if shore.is_compressed(): shore.decompress()
	rect = wm.get_shader_parameter("shore_rect"); main.traffic.heard = _heard


func _far(s: AudioStream, unit: float, reach: float) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new(); p.stream = s; p.unit_size = unit; p.max_distance = reach; p.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE; p.bus = "City"; p.volume_db = -80.0; p.attenuation_filter_cutoff_hz = 9000.0; p.attenuation_filter_db = -14.0; add_child(p); return p


func set_on(v: bool) -> void: on = v and not wav.is_empty(); AudioServer.set_bus_mute(0, not v)


## Called by traffic.gd ten times a second with the vehicles it draws: 16 numbers each, place in 3, 7, 11, way since the last step in 13, 14.
func _heard(bufs: Array[PackedFloat32Array]) -> void:
	if not on: return
	var c: Vector3 = main.cam.position
	for g: Dictionary in wheels:
		var near := []; var reach: float = g.row[3]
		for k: int in g.kinds:
			var b := bufs[k]
			for i in range(0, b.size(), 16):
				var p := Vector3(b[i + 3], b[i + 7] + 1.0, b[i + 11]); var d := p.distance_squared_to(c); if d < reach * reach: near.push_back([d, p, Vector3(b[i + 13], 0, b[i + 14]) * 10.0])
		near.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0]); near.resize(mini(near.size(), g.players.size())); var free := []
		for q: Array in g.players:      # a player stays with its vehicle
			var best := -1; var bd := 36.0
			if q[5]:
				for i in near.size(): var d := (near[i][1] as Vector3).distance_squared_to(q[1]); if d < bd: bd = d; best = i
			if best >= 0: q[1] = near[best][1]; q[2] = near[best][2]; near.remove_at(best)
			else: free.push_back(q)
		for q: Array in free:
			q[5] = not near.is_empty()
			if q[5]: var n: Array = near.pop_front(); q[1] = n[1]; q[2] = n[2]; q[4] = 0.0
	people = 0
	for k: int in main.traffic.fine.get(Traffic.PERSON, []):
		var w := bufs[k]
		for i in range(0, w.size(), 16): if Vector3(w[i + 3], w[i + 7], w[i + 11]).distance_squared_to(c) < 1600.0: people += 1


func _play(p: AudioStreamPlayer3D, n: String, at: Vector3, loud: float, pitch := 1.0) -> void: p.stream = wav[n]; p.position = at; p.volume_db = linear_to_db(loud); p.pitch_scale = pitch; p.play()
func _spare(l: Array[AudioStreamPlayer3D]) -> AudioStreamPlayer3D:
	for p in l: if not p.playing: return p
	return null
func _wet(p: Vector2) -> bool:
	var u := Vector2((p.x - rect.x) / rect.z, (p.y - rect.y) / rect.w); return u.x > 0 and u.y > 0 and u.x < 1 and u.y < 1 and shore.get_pixel(int(u.x * shore.get_width()), int(u.y * shore.get_height())).r < 0.4


var cost := 0      # microseconds of the last frame, for tests
func _process(dt: float) -> void:
	if not on or main.keep_quality: return
	if main.drawn < 8: last = main.cam.position; return      # silent until there is something to see
	var t := Time.get_ticks_usec(); _hear(dt); cost = Time.get_ticks_usec() - t


var foot := Vector3.ZERO
func _hear(dt: float) -> void:
	var c: Vector3 = main.cam.position; var gy: float = main.ground(c.x, c.z); var up := maxf(c.y - gy, 0.0); var h: float = main.hour; var day: float = main.date; var sky: Dictionary = main.weather.now; var low := 1.0 - smoothstep(25.0, 140.0, up)
	var under: bool = main.walker.on and c.y < gy - 1.2; var roof: bool = main.weather._roofed; var v := c.distance_to(last) / maxf(dt, 0.001); var stepped := c - last; last = c
	muffle.cutoff_hz = lerpf(muffle.cutoff_hz, 700.0 if under else (3200.0 if roof else 20000.0 - 9000.0 * main.snow), minf(dt * 4.0, 1.0))
	var flow: float = main.traffic._flow(main.traffic.clock); var trees: int = main.nature.near_count; var green := smoothstep(4.0, 60.0, trees); var leafy := smoothstep(110.0, 135.0, day) * (1.0 - smoothstep(295.0, 320.0, day)); var sun: float = SkyClock.sun(day, h).y; var gust := 0.6 + 0.4 * sin(Time.get_ticks_msec() * 0.00023)
	var cars_near: float = (wheels[0].players as Array).filter(func(q: Array) -> bool: return q[5]).size() / 5.0
	beds.hum[1] = (0.16 + 0.34 * flow) * (0.55 + 0.45 * cars_near) * lerpf(0.30, 1.0, 1.0 - smoothstep(150.0, 1800.0, up)) * (1.0 - 0.35 * green); beds.wind[1] = 0.02 + 0.50 * smoothstep(40.0, 700.0, up) + 0.35 * smoothstep(30.0, 400.0, v) * float(not main.walker.on)
	beds.leaves[1] = 0.30 * green * leafy * gust * low; beds.rain[1] = 0.65 * sky.rain * (1.0 - smoothstep(200.0, 900.0, up)); beds.crowd[1] = 0.42 * smoothstep(1.0, 45.0, people) * (1.0 - smoothstep(15.0, 60.0, up))
	beds.crickets[1] = 0.10 * smoothstep(175.0, 195.0, day) * (1.0 - smoothstep(262.0, 285.0, day)) * (1.0 - smoothstep(-0.10, 0.05, sun)) * (0.15 + 0.85 * green) * low * (1.0 - sky.rain); beds.metro[1] = 0.25 * float(under) * (0.4 + 0.6 * sin(Time.get_ticks_msec() * 0.00013) ** 2.0)
	if under: for n: String in ["wind", "leaves", "rain", "crickets"]: beds[n][1] = 0.0      # nothing of the open air below the street
	for n: String in beds:
		var b: Array = beds[n]; b[2] = lerpf(b[2], b[1], minf(dt * 1.5, 1.0)); var p: AudioStreamPlayer = b[0]; p.volume_db = linear_to_db(maxf(b[2], 0.0001))
		if b[2] > 0.003 and not p.playing: p.play(rng.randf() * 5.0)
		elif b[2] <= 0.002 and p.playing: p.stop()
	for g: Dictionary in wheels:
		for q: Array in g.players:
			var p: AudioStreamPlayer3D = q[0]; q[1] += q[2] * dt; var s: float = (q[2] as Vector3).length(); var r: Array = g.row
			var want: float = r[4] * (lerpf(0.10 if r[0] != "bus" else 0.4, 1.0, smoothstep(0.3, r[5], s)) if q[5] else 0.0); q[4] = lerpf(q[4], want, minf(dt * 5.0, 1.0)); p.position = q[1]; p.volume_db = linear_to_db(maxf(q[4], 0.0001)); p.pitch_scale = 0.72 + 0.34 * clampf(s / float(r[5]), 0.0, 1.4)
			if q[4] > 0.004 and not p.playing: p.play(rng.randf() * 4.0)
			elif q[4] <= 0.003 and p.playing: p.stop()
			if r[0] == "tram" and q[5]:      # the bell when a tram moves off
				var id := p.get_instance_id(); if s > 0.8 and _gong.get(id, false) and p.position.distance_to(c) < 90.0 and rng.randf() < 0.5: var o := _spare(once); if o: _play(o, "gong", p.position + Vector3(0, 1.5, 0), 0.5, rng.randf_range(0.96, 1.04))
				_gong[id] = s < 0.2
	_look -= dt
	if _look <= 0.0: _look = 0.6; _surroundings(c, up)
	if not under: _birds(dt, c, day, h, sun, green, trees, up, sky.rain)
	_bells(dt, c, h)
	if main.walker.on and main.walker.standing and not main.avatar.riding:
		stepped = main.walker.global_position - foot; foot = main.walker.global_position; v = stepped.length() / maxf(dt, 0.001); stepped.y = 0.0; walked += minf(stepped.length(), 1.0); if walked > (0.76 if v < 3.0 else 1.25): walked = 0.0; _step(c)


func _surroundings(c: Vector3, up: float) -> void:
	var at := Vector3(INF, 0, 0)
	for r: float in [0.0, 12.0, 30.0, 60.0, 110.0, 180.0]:
		for i in (12 if r > 0.0 else 1):
			var q := Vector2(c.x, c.z) + Vector2.from_angle(TAU * i / 12.0) * r; if _wet(q): at = Vector3(q.x, 0.5, q.y); break
		if at.x < INF: break
	if at.x < INF:
		river.position = at; river.volume_db = -4.0; if not river.playing: river.play(rng.randf() * 6.0)
	elif river.playing: river.stop()
	var l := []
	for f: Array in points.fountains: var d := Vector2(f[0], f[1]).distance_to(Vector2(c.x, c.z)); if d < 90.0: l.push_back([d, f])
	l.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0]); var runs: bool = main.date > 95.0 and main.date < 300.0      # fountains rest in winter
	for i in springs.size():
		if i < l.size() and runs: springs[i].position = Vector3(l[i][1][0], main.ground(l[i][1][0], l[i][1][1]) + 1.0, l[i][1][1]); springs[i].volume_db = -7.0; if not springs[i].playing: springs[i].play(rng.randf() * 4.0)
		elif springs[i].playing: springs[i].stop()


## Who sings when: [name, how many versions, first and last day (over New Year if turned round), loudness, where]
const BIRDS := [["blackbird", 5, 60, 200, 0.5, "tree"], ["tit", 3, 35, 170, 0.32, "tree"], ["sparrow", 5, 1, 366, 0.32, "tree"], ["dove", 2, 45, 290, 0.45, "tree"], ["pigeon", 2, 1, 366, 0.35, "square"], ["swift", 3, 122, 222, 0.40, "sky"], ["rook", 3, 300, 70, 0.45, "sky"]]
func _birds(dt: float, c: Vector3, day: float, h: float, sun: float, green: float, trees: int, up: float, rain: float) -> void:
	_bird -= dt; if _bird > 0.0: return
	var dawn := smoothstep(-0.14, 0.0, sun) * (1.0 - smoothstep(0.10, 0.45, sun)); _bird = rng.randf_range(0.6, 3.2) / (0.35 + green + dawn)
	if sun < -0.12 or up > 70.0 or rain > 0.5: return
	var b: Array = BIRDS[rng.randi() % BIRDS.size()]; var a: int = b[2]; var z: int = b[3]
	if (day < a or day > z) if a < z else (day < a and day > z): return
	if b[0] == "blackbird" and rng.randf() > 0.25 + dawn: return
	if b[5] == "tree" and trees < 3 or b[5] == "square" and people < 6: return
	var at := c + Vector3(rng.randf_range(-30, 30), 0, rng.randf_range(-30, 30)); var perches: Array = main.nature.perches
	if b[5] == "tree" and perches.size(): at = perches[rng.randi() % perches.size()]
	elif b[5] == "sky": at.y = main.ground(at.x, at.z) + rng.randf_range(18, 35)
	else: at.y = main.ground(at.x, at.z) + 0.3
	var o := _spare(once); if o: _play(o, "%s%d" % [b[0], rng.randi() % int(b[1])], at, b[4], rng.randf_range(0.94, 1.06))


## Towers strike the quarters and the hours; at noon they ring, as all over Hungary, and briefly at 6 in the evening.
func _bells(dt: float, c: Vector3, h: float) -> void:
	var q := int(h * 4.0)
	if q != _quarter:
		if _quarter >= 0 and (q - _quarter) in [1, -95]:
			for b: Array in points.bells:      # x, z, height of the bells, size 0-4
				var d := Vector2(b[0], b[1]).distance_to(Vector2(c.x, c.z)); if d > 2600.0: continue
				var late := rng.randf_range(0.0, 14.0) + d / 343.0
				if q % 4 == 0 and int(h) >= 7 and int(h) <= 21 and int(b[3]) <= 3: var n := int(h) % 12; queue.push_back([late, b, 12 if n == 0 else n, 2.0])
				elif int(h) >= 7 and int(h) <= 21 and int(b[3]) <= 2: queue.push_back([late, b, q % 4, 1.6])
				if q == 48: queue.push_back([late + 28.0, b, 70, 1.25 + 0.22 * (4 - int(b[3]))])
				if q == 72: queue.push_back([late + 22.0, b, 30, 1.25 + 0.22 * (4 - int(b[3]))])
		_quarter = q
	for i in range(queue.size() - 1, -1, -1):
		var e: Array = queue[i]; e[0] -= dt; if e[0] > 0.0: continue
		var p := _spare(ringers); var b: Array = e[1]
		var here := Vector3(b[0], main.ground(b[0], b[1]) + b[2], b[1])
		if p == null:      # a near bell takes the place of the farthest one
			for o in ringers: if p == null or o.position.distance_squared_to(c) > p.position.distance_squared_to(c): p = o
			if p.position.distance_squared_to(c) < here.distance_squared_to(c): p = null
		if p: _play(p, ["bell_g", "bell_c", "bell_e", "bell_a", "bell_d"][int(b[3])], here, 0.62, 1.0 + 0.09 * sin(b[0] * 0.7)); e[2] -= 1; e[0] += e[3]
		if e[2] <= 0: queue.remove_at(i)


func _step(c: Vector3) -> void:
	var a: Array = main.city.ground_at(c.x, c.z); var im: Image = a[0]; var r: Vector4 = a[1]; var u := Vector2((c.x - r.x) / r.z, (c.z - r.y) / r.w).clamp(Vector2.ZERO, Vector2(0.9999, 0.9999)); var n := "stone"
	var g := im.get_pixel(int(u.x * im.get_width()), int(u.y * im.get_height())) if not im.is_compressed() else Color.GRAY
	if absf(c.y - Walker.EYE - main.ground(c.x, c.z)) < 0.35 and g.g > maxf(g.r, g.b) + 0.02: n = "grass"
	if main.snow > 0.4 and c.y > main.ground(c.x, c.z): n = "snow"
	step_player.stream = wav["step_%s%d" % [n, rng.randi() % 4]]; step_player.pitch_scale = rng.randf_range(0.92, 1.08); step_player.play()
