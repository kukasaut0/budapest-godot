## Everything that moves: cars that follow lanes, queue and obey signals; trams on their tracks with stops; people on
## checked walking stretches; boats on the Danube. One worker-thread step every 0.1 s, blended by vehicle.gdshader.
class_name Traffic
extends Node3D

const STEP := 0.1
const PAINTS := [0xE4E3DF, 0xD8D9D8, 0x1B1C1E, 0x2B2D30, 0x54575A, 0x8E9193, 0x1D2B45, 0x7A1414, 0x2F4636, 0x4A6079, 0x5E5243, 0xDADBD9, 0x27416B, 0x85888B, 0x941C1A, 0x46494C]
const KINDS := ["sedan", "estate", "hatch", "city", "suv", "van", "bus", "bus_a", "trolley", "trolley_a", "bus_b", "trolley_b", "boat", "barge", "person", "tram_end", "tram_mid", "caf_end", "caf_mid",
	"tatra", "ganz_end", "ganz_mid", "tw_end", "hev_end", "hev_mid", "m2_end", "m2_mid", "m3_end", "m3_mid", "emu_end", "emu_mid", "engine", "wagon", "loco", "coach", "cog", "ferry", "taxi", "bike"]
const TAXI := 99      # in the place of the paint: an estate that is a taxi
const FORE := [2.3, 2.25, 2.1, 1.9, 2.2, 2.85, 2.65, 2.65, 2.65, 2.65]      # metres of a road vehicle before and behind the point that follows the lane: the middle of a car, the front axle of a bus
const AFT := [2.3, 2.25, 2.1, 1.9, 2.2, 2.85, 9.3, 15.3, 9.3, 15.3]
const LIFT := 0.24
## Trains of cars (tools/budapest/lines.py names them): mesh of each car from the front, - = turned round; metres from car to car; half the distance of the bogies; height above the path
const SETS := {
	"combino": ["tram_end tram_mid tram_mid tram_mid tram_mid -tram_end", 9.15, 3.4, 0.30], "cafl": ["caf_end caf_mid caf_mid caf_mid caf_mid caf_mid caf_mid -caf_end", 6.95, 2.5, 0.30], "caf": ["caf_end caf_mid caf_mid caf_mid -caf_end", 6.95, 2.5, 0.30],
	"tatra": ["tatra tatra", 15.0, 3.4, 0.30], "ganz": ["ganz_end ganz_mid -ganz_end", 8.95, 3.0, 0.30], "ganz2": ["ganz_end ganz_mid -ganz_end ganz_end ganz_mid -ganz_end", 8.95, 3.0, 0.30], "tw": ["tw_end -tw_end", 13.9, 4.6, 0.30],
	"hev": ["hev_end hev_mid -hev_end hev_end hev_mid -hev_end", 17.6, 5.6, 0.30], "hev3": ["hev_end hev_mid -hev_end", 17.6, 5.6, 0.30], "m2": ["m2_end m2_mid m2_mid m2_mid -m2_end", 20.0, 6.8, 0.30], "m3": ["m3_end m3_mid m3_mid m3_mid m3_mid -m3_end", 19.4, 6.5, 0.30],
	"emu": ["emu_end emu_mid emu_mid -emu_end", 18.5, 6.4, 0.30], "ic": ["engine wagon wagon wagon wagon wagon wagon", 26.5, 9.0, 0.30], "child": ["loco coach coach coach coach", 11.2, 3.6, 0.30], "cog": ["cog -cog", 13.6, 4.6, 0.30], "ferry": ["ferry", 20.0, 6.0, 0.0]}
const FLOW := [0.18, 0.12, 0.08, 0.08, 0.14, 0.35, 0.7, 1.0, 1.0, 0.9, 0.85, 0.85, 0.85, 0.85, 0.9, 1.0, 1.0, 1.0, 0.95, 0.8, 0.6, 0.5, 0.4, 0.28]      # cars and people in the streets by the hour (a guess)
var nodes := []; var edges := []; var out := []          # lane graph
var cum := []                                                 # running length along each edge
var boats := []; var egrid := {}
var lines := []; var buses := []; var riding := {}; var turn := 0      # lines on tracks; bus lines; trips whose bus is on the road
var jumped := false
var tod := 55800.0      # second of the day at clock 0
var into := []
var ahead := {}; var held := {}; var clus := PackedInt32Array(); var rad := PackedFloat32Array()      # junction -> {car: [from, lane, to]}
var cars := {}                                                # id -> [edge, s, v, lane, next edge, kind, paint, x, y, z, yaw]
var on := {}                                                  # edge -> car ids
var next_id := 0; var clock := 0.0; var acc := 0.0; var task := -1; var bufs: Array[PackedFloat32Array] = []; var prev := {}; var fresh := {}
## The models of cars.bin behind the six kinds of cars; [full, light] places in mms. How common each is: cars_hu.json
const MODELS := ["c_passat c_bmw3 c_logan c_kiri10 c_kiri86", "c_a4 c_scenic", "c_i30 c_felicia", "c_clio c_punto c_milano c_micra c_trabant", "c_vitara c_duster c_tucson", "van c_ducato c_sprinter c_lorry"]
const FULL := 45.0      # metres to which a car is drawn in full
const LIGHT := 90.0      # and as the light model; from there on 330 triangles are enough
## Trams, buses and trains nearer than NEAR metres are drawn in detail (transit_kit.gd); buses come in several makes
const Transit := preload("res://scripts/budapest/transit_kit.gd"); const NEAR := 70.0
const FINE := {"bus": ["bus", "bus.man"], "bus_a": ["bus_a", "bus_a.con"], "bus_b": ["bus_b", "bus_b.con"]}
var fine := {}; var eye := Vector3.ZERO
func _detail(kit: VehicleKit) -> void:
	for k: String in KINDS:
		for n: String in FINE.get(k, [k]):
			var mesh := kit.vehicle(n)
			if mesh == null: continue
			var i := _add(mesh, mat); fine[KINDS.find(k)] = fine.get(KINDS.find(k), []) + [i]
			if BEAM.has(k): _beam(i, BEAM[k])
## People: every one of people_kit.gd in full close by and light farther off; folk = [share up to here, full, light]
const PeopleKit := preload("res://scripts/budapest/people_kit.gd"); const PERSON := 14; const FACE := 30.0
var folk := []; var brolly := 0; var rain := false      # brolly: umbrellas, up while it rains
func _folk() -> void:
	fine[PERSON] = []
	for p: Array in PeopleKit.all(): walkers.push_back(p[4]); folk.push_back([0.0, _add(p[2], p[4]), _add(p[3], p[4]), p[1], p[0], p[5]]); fine[PERSON] += [folk[-1][1], folk[-1][2]]
	brolly = _add(PeopleKit.umbrella(), walkers[0]) if walkers.size() else 0; dress(244.0)
## Clothes by the day of the year: no bare arms in the cold months, few jackets in the heat.
var iced := false; var market := false      # the rinks and the Christmas markets are open, xmas.gdshader
func dress(day: float) -> void:
	if task >= 0: WorkerThreadPool.wait_for_task_completion(task); task = -1; _apply()
	iced = day < 69.0 or day > 319.0; market = day < 7.0 or day > 319.0; var cold := day < 95.0 or day > 295.0; chilly = cold; var hot := day > 150.0 and day < 262.0; var sum := 0.0; var list := folk.duplicate(true)
	for r: Array in list: sum += r[3] * (0.0 if cold and r[4] in PeopleKit.BARE else 0.25 if hot and r[4] in PeopleKit.WARM else 1.0); r[0] = sum
	for r: Array in list: r[0] /= sum
	folk = list
const Lights := preload("res://scripts/budapest/traffic_lights.gd"); var lamps: Lights      # traffic lights
var pool := []; var many := 0; var models := PackedInt32Array()
func _add(mesh: Mesh, m: ShaderMaterial) -> int:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = mesh; Stream.fixed(mm); mms.push_back(mm); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; dress_mesh(mi, mesh, m)
	Stream.holder(mi); add_child(mi); nodes3.push_back(mi); return mms.size() - 1
var panes: ShaderMaterial      # the see-through glass of detailed trams, a second surface of their mesh
func dress_mesh(mi: GeometryInstance3D, mesh: Mesh, m: ShaderMaterial) -> void:
	if mesh.get_surface_count() < 2: mi.material_override = m; return
	if panes == null: panes = ShaderMaterial.new(); panes.shader = load("res://assets/budapest/vehicle_glass.gdshader"); panes.set_shader_parameter("moving", true); panes.set_shader_parameter("signs", _signs())
	mesh.surface_set_material(0, m); mesh.surface_set_material(1, panes)
func _beam(at_: int, z: float) -> void:      # headlights on the road
	var q := PlaneMesh.new(); q.size = Vector2(7.0, 24.0); q.center_offset = Vector3(0, 0.07, z + 12.0); var bm := MultiMesh.new(); bm.transform_format = MultiMesh.TRANSFORM_3D; bm.use_custom_data = true; bm.mesh = q; Stream.fixed(bm)
	var bi := MultiMeshInstance3D.new(); bi.multimesh = bm; bi.material_override = glow; bi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; Stream.holder(bi); add_child(bi); beams[at_] = bm
func _fleet(kit: VehicleKit) -> void:
	var F: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/budapest/cars_hu.json"))
	for l: String in MODELS:
		var rows := []; var sum := 0.0
		for n in l.split(" "):
			var w := 0.0; for k: String in ["car", "hatch", "van"]: w += F[k].get(n, 0.0)
			sum += w; var i := KINDS.find(n); rows.push_back([sum, i, i, i] if i >= 0 else [sum, _add(kit.vehicle(n), mat), _add(kit.vehicle(n + "_lo"), mat), _add(kit.vehicle(n + "_mid"), mat)])
			if i < 0: models.append_array(PackedInt32Array([rows[-1][1], rows[-1][2], rows[-1][3]]))
		for r: Array in rows: r[0] /= sum
		pool.push_back(rows)
	taxi_near = _add(kit.vehicle("taxi_near"), mat); taxi_far = _add(kit.vehicle("taxi_mid"), mat); models.append_array(PackedInt32Array([taxi_near, taxi_far])); _beam(-1, 2.05); many = mms.size()
func _shape(id: int, c: Array, p: Vector3, cam: Vector3) -> int:
	var d := p.distance_squared_to(cam) * (2.5 if street else 1.0); var level := 1 if d < FULL * FULL else 2 if d < LIGHT * LIGHT else 3
	if c[6] == TAXI: return [0, taxi_near, taxi, taxi_far][level]
	var h := fposmod(id * 0.6180340, 1.0)
	for r: Array in pool[c[5]]: if h <= r[0]: return r[level]
	return c[5]
var taxi_near := 0; var taxi_far := 0
var mms: Array[MultiMesh] = []; var nodes3: Array[MultiMeshInstance3D] = []; var mat: ShaderMaterial; var walkers: Array[ShaderMaterial] = []; var water: ShaderMaterial
## Cars and people share one limit, so that a place without cars can have more people: cars take at most CARS of it, people (walking, waiting, sitting, talking) what is left.
var most := 480; const CARS := 0.55; var alive := 0
var street := false      # on foot or on the scooter: full models closer by, boats and trains less far
## What stands behind the camera is worked out but not drawn: one batch holds all cars of a model, so the engine can only draw all of them or none. Sound still hears them.
var look := Vector2.ZERO      # where the camera looks; zero when it looks steeply down and sees all round
var back: Array[PackedFloat32Array] = []
func _unseen(q: Vector3) -> bool: var d := Vector2(q.x - eye.x, q.z - eye.z); return d.dot(look) < 0.17 * d.length() - 15.0 and look != Vector2.ZERO
var height: Callable      # height of the ground, to leave out trains in tunnels
var enabled := true; var rng := RandomNumberGenerator.new(); var wake := PackedVector4Array()


func setup() -> void:
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://city/traffic.json")); nodes = j.nodes; rng.seed = 5
	for i in nodes.size(): out.push_back(PackedInt32Array()); into.push_back(PackedInt32Array())
	for e: Dictionary in j.edges:
		var p := _pts(e.p); var c := _cum(p); var i := edges.size(); edges.push_back([p, int(e.a), int(e.b), PackedFloat32Array(e.o), float(e.v), int(e.m), c[c.size() - 1], int(e.get("bl", 0)), float(e.get("s", 0.0))]); cum.push_back(c)
		if int(e.m) == 2: continue      # only for buses
		out[int(e.a)].push_back(i); into[int(e.b)].push_back(i)
		for k in range(0, p.size(), 6):
			var g := Vector2i(floori(p[k].x / 200.0), floori(p[k].z / 200.0))
			if i not in egrid.get_or_add(g, []): egrid[g].push_back(i)
	_clusters()
	for t: Dictionary in j.lines:
		var p := _pts(t.p); var c := _cum(p); var a := Rect2(p[0].x, p[0].z, 0, 0); var S: Array = SETS[t.k]; var cars_ := []
		for q in p: a = a.expand(Vector2(q.x, q.z))
		for n: String in (S[0] as String).split(" "): cars_.push_back([KINDS.find(n.trim_prefix("-")), n.begins_with("-")])
		lines.push_back([p, c, _times(t.r), PackedInt32Array(t.t), int(t.n), cars_, S[1], S[2], S[3], a])
	for t: Dictionary in j.buses:
		var e := PackedInt32Array(t.e); var o := PackedFloat32Array(); var s := 0.0
		for k in e: o.push_back(s); s += edges[k][6]
		buses.push_back([e, o, _times(t.r), PackedInt32Array(t.t), int(t.n), {"bus": 6, "artic": 7, "trolley": 8, "trolley2": 9}[t.k], s])
	for b: Dictionary in j.boats: var p := _pts(b.p); boats.push_back([p, _cum(p)])
	for l: Array in j.get("cycles", []):
		var p := _pts(l); var box := AABB(p[0], Vector3.ZERO)
		for q in p: box = box.expand(q)
		tours.push_back([p, _cum(p), box.grow(300.0)])
	for x: Array in j.get("stops", []):
		var q := PackedFloat32Array(x.slice(1)); halts.get_or_add(Vector2i(floori(q[0] / 100.0), floori(q[2] / 100.0)), []).push_back([q, clampf(64000.0 / x[0], 90.0, 1500.0), halts_n]); halts_n += 1
	for x: Dictionary in j.get("gates", []):
		for e: Array in x.e: stops_at.get_or_add(int(e[0]), []).push_back([float(e[1]), gates.size()])
		gates.push_back([Vector2(x.c[0], x.c[1]), x.l, 0.0, false])
	for x: Array in (j.get("lights", {}) as Dictionary).get("over", []):      # crossings with lights where people go over; turning cars wait for them as at a barrier
		for e: Array in x[12]: stops_at.get_or_add(int(e[0]), []).push_back([float(e[1]), gates.size()])
		var q := PackedFloat32Array(x.slice(0, 12)); over.get_or_add(Vector2i(floori(q[3] / 100.0), floori(q[5] / 100.0)), []).push_back([q, gates.size()]); gates.push_back([Vector2(q[3], q[5]), [], 0.0, false])
	kit_mat = load("res://assets/budapest/kit.tres"); glow = ShaderMaterial.new(); glow.shader = load("res://assets/budapest/beam.gdshader"); mat = _material(); water = load("res://assets/budapest/water.tres"); var kit := VehicleKit.new(); var tram_kit := Transit.new()
	for k: String in KINDS:
		if k == "bike": bike = mms.size(); walkers.push_back(PeopleKit.plain()); _add(PeopleKit.bicycle(), walkers[0]); continue
		if k == "person": _add(ArrayMesh.new(), mat); continue      # only its number: _folk() brings the people
		var far := tram_kit.vehicle(k + "~"); var i := _add(far if far != null else kit.vehicle(k), mat)
		if BEAM.has(k): _beam(i, BEAM[k])
	_fleet(kit); _detail(tram_kit); _folk(); many = mms.size()
	if j.has("lights"): lamps = Lights.new(); add_child(lamps); lamps.setup(j.lights)


func _material() -> ShaderMaterial:
	var x := ShaderMaterial.new(); x.shader = load("res://assets/budapest/vehicle.gdshader"); x.set_shader_parameter("moving", true); x.set_shader_parameter("signs", _signs()); x.set_shader_parameter("paints", PackedColorArray(PAINTS.map(func(h: int) -> Color: return Color.hex((h << 8) | 255)))); return x


static var sign_sheet: Texture2D
static func _signs() -> Texture2D:
	if sign_sheet == null:
		var im := Image.new()
		if im.load_png_from_buffer(FileAccess.get_file_as_bytes("res://city/signs.png")) != OK: im = Image.create(16, 32, false, Image.FORMAT_L8)
		im.generate_mipmaps(); sign_sheet = ImageTexture.create_from_image(im)
	return sign_sheet


## Jump to another hour of the timetable; the clock then runs in real time.
func set_hour(h: float) -> void:
	var d := fposmod(h * 3600.0 - tod - clock, 86400.0)
	if d > 60.0 and d < 86340.0: tod += d; jumped = true


## Walking stretches come and go with the near tiles; walk_tiles: name -> {cell -> [[points, running length, kind, number], ...]}
var heard: Callable      # sound.gd listens here to where the vehicles are
var walk_tiles := {}; var walk_news := []
static func prepare(l: Array) -> Dictionary:
	var g := {}
	for w: Array in l: var p: PackedVector3Array = w[0]; var q := p[p.size() / 2]; g.get_or_add(Vector2i(floori(q.x / 60.0), floori(q.z / 60.0)), []).push_back([p, _cum(p), w[1], posmod(hash(Vector2(p[0].x, p[-1].z)), 600000)])
	return g
func add_walks(k: String, g: Dictionary) -> void: walk_news.push_back([k, g])
func remove_walks(k: String) -> void: walk_news.push_back([k, null])
func _take_walks() -> void:      # only while no step is being worked out
	for e: Array in walk_news:
		var into_: Dictionary = seat_tiles if (e[0] as String).begins_with("s:") else walk_tiles
		if e[1] != null: into_[e[0]] = e[1]
		else: into_.erase(e[0])
	walk_news.clear()


func _pts(a: Array) -> PackedVector3Array:
	var p := PackedVector3Array()
	for i in range(0, a.size(), 3): p.push_back(Vector3(a[i], a[i + 1], a[i + 2]))
	return p


static func _cum(p: PackedVector3Array) -> PackedFloat32Array:
	var c := PackedFloat32Array([0.0])
	for i in range(1, p.size()): c.push_back(c[i - 1] + Vector2(p[i].x - p[i - 1].x, p[i].z - p[i - 1].z).length())
	return c


## Types with headlights and where these sit in front of the middle.
const BEAM := {"taxi": 2.2, "sedan": 2.2, "estate": 2.2, "hatch": 1.95, "city": 1.7, "suv": 2.1, "van": 2.45, "bus": 6.0, "bus_a": 6.0, "trolley": 6.0, "trolley_a": 6.0}
var beams := {}; var glow: ShaderMaterial; var dark := false
func set_night(n: float) -> void:
	for x: ShaderMaterial in walkers + [mat, glow] + ([panes] if panes else []): x.set_shader_parameter("night", n)
	if lamps: lamps.mat.set_shader_parameter("night", n)
	dark = n > 0.05


func set_enabled(v: bool) -> void:
	enabled = v; visible = v
	if not v: water.set_shader_parameter("boats", _zero())


func _zero() -> PackedVector4Array: var z := PackedVector4Array(); z.resize(8); return z


## Position and heading at distance s along a line, `side` metres to the right.
static func at(p: PackedVector3Array, c: PackedFloat32Array, s: float, side: float) -> Array:
	var i := clampi(c.bsearch(s) - 1, 0, p.size() - 2); var L := maxf(c[i + 1] - c[i], 0.001); var f := clampf((s - c[i]) / L, 0.0, 1.0); var d := p[i + 1] - p[i]; var q := p[i].lerp(p[i + 1], f); var yaw := atan2(d.x, d.z)
	# ease the heading round corners
	var near := minf(3.0 / L, 0.5)
	if f > 1.0 - near and i + 2 < p.size(): var e := p[i + 2] - p[i + 1]; yaw = lerp_angle(yaw, atan2(e.x, e.z), (f - 1.0 + near) / near * 0.5)
	elif f < near and i > 0: var e := p[i] - p[i - 1]; yaw = lerp_angle(yaw, atan2(e.x, e.z), (near - f) / near * 0.5)
	return [q + Vector3(-cos(yaw), 0, sin(yaw)) * side, yaw, d.y / L]


## Call every frame. `now` steps the world once straight away (photos, tests).
func update(cam: Vector3, dt: float, now := false) -> void:
	if not enabled: return
	acc += dt
	if task >= 0 and (now or (acc >= STEP and WorkerThreadPool.is_task_completed(task))): WorkerThreadPool.wait_for_task_completion(task); task = -1; _apply(); acc = 0.0 if now else minf(acc - STEP, STEP)
	if task < 0: _take_walks(); clock += STEP; task = WorkerThreadPool.add_task(_step.bind(cam, clock), false, "traffic")
	mat.set_shader_parameter("near_eye", Vector4(cam.x, cam.y, cam.z, 0.0))
	for x: ShaderMaterial in walkers + [mat, glow] + ([panes] if panes else []): x.set_shader_parameter("blend", clampf(acc / STEP, 0.0, 1.0))
	if lamps: lamps.mat.set_shader_parameter("clock", fposmod(clock - STEP + acc, 44.0))


func _exit_tree() -> void:
	if task >= 0: WorkerThreadPool.wait_for_task_completion(task); task = -1


func _apply() -> void:
	for i in mms.size():
		var n := bufs[i].size() / 16; nodes3[i].visible = n > 0
		if beams.has(i): Stream.give(beams[i], bufs[i].duplicate() if dark else PackedFloat32Array())
	var all := PackedFloat32Array()
	if dark: for i in models: all.append_array(bufs[i])
	Stream.give(beams[-1], all)
	for i in mms.size(): Stream.give(mms[i], bufs[i])
	water.set_shader_parameter("boats", wake)
	if shut.size() == 8: kit_mat.set_shader_parameter("shut", shut)
	if heard.is_valid():
		var both := bufs.duplicate()
		for i in both.size(): if back[i].size(): both[i] = bufs[i] + back[i]
		heard.call(both)


func _put(kind: int, key: int, q: Vector3, yaw: float, slope: float, paint: float) -> void:
	var dry := 0.0
	if kind == PERSON:
		if alive >= most - cars.size(): return
		alive += 1; var face := 16.0 if street else FACE
		var h := fposmod(float(key & 0xFFFFFF) * 0.6180340, 1.0); var near := 1 if q.distance_squared_to(eye) < face * face else 2
		for r: Array in folk:
			if h > r[0]: continue
			kind = r[near]
			if rain and paint < 255.5 and r[5] > 1.5 and fposmod(h * 7.31, 1.0) < 0.62: paint += 512.0; dry = r[5] / 1.75
			break
	elif fine.has(kind) and q.distance_squared_to(eye) < NEAR * NEAR: var f: Array = fine[kind]; kind = f[int(fposmod(float(key & 0xFFFFFF) * 0.6180340, 1.0) * f.size())]
	var was: Array = prev.get(key, [q, yaw]); fresh[key] = [q, yaw]; var d: Vector3 = q - was[0]
	if d.length_squared() > 100.0: d = Vector3.ZERO      # newly arrived, not moved
	var cy := cos(yaw); var sy := sin(yaw); var k := 1.0 / sqrt(1.0 + slope * slope)      # columns: right, up, forward
	var to := back if _unseen(q) else bufs; to[kind].append_array([cy, -sy * slope * k, sy * k, q.x, 0.0, k, slope * k, q.y, -sy, -cy * slope * k, cy * k, q.z, paint, d.x, d.z, wrapf(yaw - was[1], -PI, PI)])
	if dry > 0.0: to[brolly].append_array([cy * dry, 0.0, sy * dry, q.x, 0.0, dry, 0.0, q.y, -sy * dry, 0.0, cy * dry, q.z, paint, d.x, d.z, wrapf(yaw - was[1], -PI, PI)])


## About one car in twelve is a taxi in the inner city, one in fifty farther out (a guess).
var taxi := KINDS.find("taxi")
func _paint(kind: int, p: Vector3) -> int:
	return TAXI if kind == 1 and rng.randf() < (0.52 if Vector2(p.x - 1100.0, p.z).length() < 3300.0 else 0.12) else rng.randi() % 16


## Level crossings: closed from 25 seconds before a train until its last car has passed.
var gates := []; var stops_at := {}; var kit_mat: ShaderMaterial; var shut := PackedVector4Array()      # [place, [[line, metres along it]], how far down, closed]; lane -> [[where cars stop, gate]]
func _gates(cam: Vector3, t: float) -> void:
	shut = PackedVector4Array(); var now := fposmod(tod + t, 86400.0); var flat := Vector2(cam.x, cam.z); var tick := int(round(t / STEP)); var i := -1
	for g: Array in gates:
		i += 1
		if (g[1] as Array).is_empty(): continue      # not a railway: _crossers()
		if flat.distance_to(g[0]) > 1500.0: g[2] = 0.0; g[3] = false; continue
		if (tick + i) % 5 == 0:
			g[3] = false
			for x: Array in g[1]: if not g[3]: g[3] = _coming(lines[int(x[0])], float(x[1]), now)
		g[2] = clampf(g[2] + (0.02 if g[3] else -0.02), 0.0, 1.0)      # five seconds up or down
		if g[2] > 0.0 and shut.size() < 8: shut.push_back(Vector4(g[0].x, g[0].y, 32.0, g[2]))
	while shut.size() < 8: shut.push_back(Vector4.ZERO)
## People at crossings with lights: each waits at the kerb, goes over when the figure turns green and waits on the other side for the next one, all from the clock alone. At crossings without lights the cars stop three seconds before someone steps out. How many is a guess.
var over := {}; var busy := PackedInt32Array()      # square of 100 m -> [[the crossing as in trafficlights.py, its place in `gates`], ...]; crossings with someone on the roadway
func _crossers(cam: Vector3, t: float) -> void:
	for i in busy: gates[i][3] = false
	busy.clear(); var g := Vector2i(floori(cam.x / 100.0), floori(cam.z / 100.0)); var flow := _flow(t) * (0.6 if foul else 1.0); var n := 0
	for x in range(-2, 3):
		for z in range(-2, 3):
			for o: Array in over.get(g + Vector2i(x, z), []):
				var q: PackedFloat32Array = o[0]; var M := Vector3(q[3], q[4], q[5])
				if M.distance_squared_to(cam) > 36000.0: continue
				var free := q[10] > 1.5; var u := t + q[9] + (0.0 if q[10] > 0.5 else 22.0); var ph := fposmod(u, 44.0); var id: int = o[1]; var h := fposmod(id * 0.6180340, 1.0); var way := Vector3(q[0] - q[6], 0, q[2] - q[8]).normalized(); var side := Vector3(-way.z, 0, way.x)
				for i in int((3.4 * h * h if free else 4.6 * h) * flow + (0.4 if free else 0.6)):
					if n >= 90: return
					var r := fposmod(id * 0.754877 + i * 0.569840, 1.0); var from := 1.0 if (int(floorf(u / 44.0)) + i + id) % 2 == 0 else -1.0; var far := q[11] + 0.9 + 0.9 * r; var v := 1.25 + 0.35 * fposmod(r * 7.3, 1.0); var go := 23.3 + 1.6 * fposmod(r * 3.7, 1.0) + 0.3 * i
					var s := clampf(far - (ph - go) * v, -far, far); var done := go + 2.0 * far / v; var p := M + way * (s * from) + side * ((i % 4 - 1.5) * 0.75 + 0.3 * r); var e := clampf(absf(s) / (q[11] + 0.9), 0.0, 1.0); var end := 0 if s * from > 0.0 else 6
					p.y = lerpf(q[4], q[end + 1], e) + (0.23 if absf(s) < q[11] else 0.34); var yaw := atan2(-way.x * from, -way.z * from) + PI * smoothstep(done + 0.6, done + 1.8, ph)
					if (absf(s) < q[11] or free and ph > go - 3.0 and ph < done) and not gates[id][3]: gates[id][3] = true; busy.push_back(id)
					n += 1; _put(PERSON, 160000000 + id * 8 + i, p, yaw, 0.0, int(r * 991.0) % 256)
func _coming(B: Array, at_: float, now: float) -> bool:
	var T: Array = B[2]; var dep: PackedInt32Array = B[3]; var long: float = B[6] * (B[5] as Array).size()
	for day: float in [0.0, 86400.0]:
		var u := now + day; var k := dep.bsearch(int(u - T[-1][2]))
		while k < dep.size() and dep[k] + T[0][1] <= u + 25.0:
			if _along(T, u + 25.0 - dep[k], 1.0) > at_ - 8.0 and (dep[k] + T[0][1] > u or _along(T, u - dep[k], 1.0) - long < at_ + 8.0): return true
			k += 1
	return false


func _step(cam: Vector3, t: float) -> void:
	bufs.clear(); fresh = {}
	if jumped: prev = {}; jumped = false
	back.clear()
	for i in many: bufs.push_back(PackedFloat32Array()); back.push_back(PackedFloat32Array())
	eye = cam; alive = 0; _gates(cam, t); _crossers(cam, t); _cars(cam, t); _trams(cam, t); _waiting(cam, t); _people(cam, t); _guests(cam, t); _riders(cam, t); _tours(cam, t); _boats(cam, t); prev = fresh


# ---------------------------------------------------------------- cars
func _axis(e: int, start: bool) -> int:      # which of two crossing directions an edge belongs to at a junction; those with lights are turned along their streets
	var N: Array = nodes[edges[e][1 if start else 2]]; var turn: float = N[3] if N.size() > 3 else 0.0
	var p: PackedVector3Array = edges[e][0]; var d := p[1] - p[0] if start else p[p.size() - 1] - p[p.size() - 2]; return int(fposmod(atan2(d.x, d.z) - turn + PI / 4, PI) < PI / 2)


func _green(e: int, t: float) -> bool:
	var n: int = edges[e][2]
	if not nodes[n][2]: return true
	var ph := fposmod(t + nodes[n][2] - 1.0, 44.0); return ph < 19.0 if _axis(e, false) else (ph > 22.0 and ph < 41.0)


func _choose(e: int, lane := 0) -> int:
	var o: PackedInt32Array = out[edges[e][2]]; var p: PackedVector3Array = edges[e][0]; var d := (p[p.size() - 1] - p[p.size() - 2]).normalized(); var best := o[0]; var top := -INF
	for k in o:
		var q: PackedVector3Array = edges[k][0]; var c := d.dot((q[1] - q[0]).normalized()); var w: float = c * 1.2 + rng.randf() * 1.3 + edges[k][5] * 0.7 + 0.25 * (mini(_lanes(k), 3) - 1) - (6.0 if c < -0.8 else 0.0); var b := _bend(e, k); w -= 3.0 if (b > 0.4 and lane < edges[e][3].size() - 1 - edges[e][7]) or (b < -0.4 and lane > 0) else 0.0
		if w > top: top = w; best = k
	return best


## The lanes round the camera with the cars they carry on a working day, added up, so that a car can be put by lot where cars are: avenues full, side streets nearly empty.
## Cars for each km and lane: a guess, 18 on roads with three lanes a direction or more, 15 with two, 8 with one, 1.5 in one-way side streets.
var share_e := PackedInt32Array(); var share_n := PackedFloat32Array(); var share_at := Vector2i(1 << 30, 0)
func _lanes(e: int) -> int: return (edges[e][3] as PackedFloat32Array).size() - int(edges[e][7])
func _shares(g: Vector2i) -> void:
	share_at = g; share_e.clear(); share_n.clear(); var sum := 0.0; var had := {}
	for x in range(-4, 5):
		for z in range(-4, 5):
			for e: int in egrid.get(g + Vector2i(x, z), []):
				if had.has(e): continue
				var n := _lanes(e); had[e] = true; sum += n * edges[e][6] / 1000.0 * ((18.0 if n > 2 else 15.0 if n > 1 else 8.0) if edges[e][5] else 1.5); share_e.push_back(e); share_n.push_back(sum)


func _cars(cam: Vector3, t: float) -> void:
	var R := 750.0; var flat := Vector2(cam.x, cam.z)
	if cam.y > 1200.0: cars.clear(); on.clear(); held.clear(); riding.clear(); return
	var g := Vector2i(floori(cam.x / 200.0), floori(cam.z / 200.0))
	if g != share_at: _shares(g)
	var many := int(minf(most * CARS, 0.55 * (share_n[-1] if share_n.size() else 0.0)) * _flow(t))      # the circle is a little more than half of the square of cells
	# arrivals: fill lanes around the camera; close ones only when the area is first filled
	var first := cars.size() < many / 3
	_buses(flat, t, R, first)
	for tries in (many * 4 if first else 14):
		if cars.size() >= many: break
		var e := share_e[mini(share_n.bsearch(rng.randf() * share_n[-1]), share_e.size() - 1)]
		var L: float = edges[e][6]; var s := rng.randf() * L
		if s < rad[edges[e][1]] + 3.0 or s > L - rad[edges[e][2]] - 4.0: continue
		var q: Array = at(edges[e][0], cum[e], s, 0.0); var d := Vector2(q[0].x, q[0].z).distance_to(flat)
		if d > R or (not first and d < R * 0.62): continue
		var lane := rng.randi() % ((edges[e][3] as PackedFloat32Array).size() - int(edges[e][7])); var clear := true
		for id: int in on.get(e, []): if cars[id][3] == lane and absf(cars[id][1] - s) < 14.0: clear = false
		if not clear: continue
		var r := rng.randf(); var kind := 0 if r < 0.24 else (1 if r < 0.35 else (2 if r < 0.53 else (3 if r < 0.80 else (4 if r < 0.92 else 5))))
		cars[next_id] = [e, s, edges[e][4] * 0.7, lane, _choose(e, lane), kind, _paint(kind, q[0]), -1, q[1], lane, -1, 0.0, q[0] + Vector3(-cos(q[1]), 0, sin(q[1])) * edges[e][3][lane]]; on.get_or_add(e, []).push_back(next_id); next_id += 1
	var gone := []; var tails := {}      # buses whose rear is still on the street they come from
	for id: int in cars:
		var c: Array = cars[id]
		if c.size() > 13 and c[7] >= 0 and c[1] < AFT[c[5]]: tails.get_or_add(c[7], []).push_back(id)
	for e: int in on.keys():
		var ids: Array = on[e]
		if ids.is_empty(): on.erase(e); continue
		ids.sort_custom(func(a: int, b: int) -> bool: return cars[a][1] > cars[b][1]); var E: Array = edges[e]; var L: float = E[6]; var lead := {}; var green := _green(e, t)
		for id: int in ids:
			var c: Array = cars[id]; var gap := INF; var lv := 0.0
			if lead.has(c[3]): var a: Array = cars[lead[c[3]]]; gap = a[1] - c[1] - AFT[a[5]] - FORE[c[5]]; lv = a[2]
			else:      # first in the lane: look past the junction, and stop for red
				if c[11] > 20.0 and c.size() <= 13 and c[10] < 0 and L - c[1] > _cut(e) and fposmod(c[11], 4.0) < STEP and _full(id, c[4], _next_lane(c)):      # tired of waiting: another way, if that one is free
					var other := _choose(e, c[3])
					if other != c[4] and not _full(id, other, _lane(e, c[3], other)): c[4] = other
				var nl := _next_lane(c)
				for o: int in on.get(c[4], []):
					var x: float = L - c[1] + cars[o][1] - AFT[cars[o][5]] - FORE[c[5]]
					if o != id and cars[o][3] == nl and x < gap: gap = x; lv = cars[o][2]
				for o: int in tails.get(e, []):
					var x: float = L - c[1] + cars[o][1] - AFT[cars[o][5]] - FORE[c[5]]
					if o != id and cars[o][9] == c[3] and x < gap: gap = x; lv = cars[o][2]
				var L2: float = edges[c[4]][6]
				if gap == INF and L2 < 30.0 and (c[10] < 0 or c[11] < 12.0):      # short link: also watch the roads after it
					for k: int in out[edges[c[4]][2]]:
						for o: int in on.get(k, []):
							var x: float = L - c[1] + L2 + cars[o][1] - AFT[cars[o][5]] - FORE[c[5]]
							if o != id and cars[o][1] < 9.0 and x < gap: gap = x; lv = cars[o][2]
			var n: int = E[2]; var q: int = clus[n]; var stop: float = L - (E[8] if E[8] > 0.0 else minf(maxf(rad[n] + 1.0, 9.0 if nodes[n][2] else 0.0), L * 0.5)) - FORE[c[5]] - c[1]
			if c.size() > 13:
				var h := _halt(c)
				if h < gap: gap = h; lv = 0.0
				if E[5] == 2 and edges[c[4]][5] != 2 and L - c[1] < 12.0 and not _free(n, c[4]): gap = minf(gap, maxf(L - c[1] - 4.0, 0.0) + 0.2); lv = 0.0
			if (q >= 0 or nodes[n][2]) and (q < 0 or c[10] != q) and stop < 3.0 + c[2] * c[2] / 5.0 and (q >= 0 or stop > -1.0):
				if not (green and (q < 0 or _enter(id, c, e, q))):
					if stop > -2.5: gap = minf(gap, maxf(stop, 0.0) + 1.6); lv = 0.0
					elif q >= 0: _release(id, c); held.get_or_add(q, {})[id] = [e, c[3], c[4]]; c[10] = q      # already inside
			for x: Array in stops_at.get(e, []):      # a closed level crossing
				var bar: Array = gates[x[1]]; var rest: float = x[0] - FORE[c[5]] - c[1]
				if (bar[3] or bar[2] > 0.35) and rest > -1.0 and rest > c[2] * c[2] / 13.0 - 1.0 and rest + 1.6 < gap: gap = maxf(rest, 0.0) + 1.6; lv = 0.0
			lead[c[3]] = id; var want: float = E[4]; var left: float = L - c[1]; var turn: float = _turn(e, c[4])
			if left < 22.0: want = minf(want, lerpf(maxf(want * (1.0 - turn), 3.4), want, clampf((left - 4.0) / 18.0, 0, 1)))
			var v: float = c[2]; var ideal := 1.6 + v * 1.25 + v * (v - lv) / 6.2; var ac := 2.0 * (1.0 - pow(v / want, 4.0) - (pow(maxf(ideal, 0.0) / maxf(gap, 0.1), 2.0) if gap < 120.0 else 0.0))      # intelligent driver model
			c[2] = maxf(v + clampf(ac, -7.0, 2.0) * STEP, 0.0)
			if gap < 0.3: c[2] = 0.0
			if c[10] >= 0 and clus[E[1]] == c[10] and (clus[n] != c[10] or L >= 14.0) and c[1] - AFT[c[5]] > minf(rad[E[1]], L * 0.5): _release(id, c)
	for id: int in cars.keys():
		var c: Array = cars[id]; c[1] += c[2] * STEP; var e: int = c[0]
		if c[1] >= edges[e][6]:
			if c.size() > 13 and c[14] + 1 >= buses[c[13]][0].size(): gone.push_back(id); continue
			var nl := _next_lane(c); c[1] -= edges[e][6]; (on[e] as Array).erase(id); c[7] = e; c[9] = c[3]; c[0] = c[4]; c[3] = nl; on.get_or_add(c[0], []).push_back(id); e = c[0]
			if c.size() > 13: c[14] += 1; c[4] = _follow(c[13], c[14] + 1)
			else: c[4] = _choose(e, c[3])
		var q := at(edges[e][0], cum[e], c[1], _off(c)); var L: float = edges[e][6]
		if L - c[1] < _cut(e) and c[4] != e: q = _corner(e, c[3], c[4], _cut(e) - L + c[1], _next_lane(c))
		elif c[7] >= 0 and c[1] < _cut(e): q = _corner(c[7], c[9], e, _cut(c[7]) + c[1], c[3])
		var p: Vector3 = q[0]
		c[11] = c[11] + STEP if c[2] < 0.2 else 0.0; var far := Vector2(p.x, p.z).distance_to(flat)
		if far > R + 120.0 or (c[11] > 50.0 and far > 160.0): gone.push_back(id); continue      # a jam far away dissolves
		if c.size() > 13: _draw_bus(id, c, p); continue
		var yaw: float = rotate_toward(c[8], q[1], c[2] * STEP / 4.5 + 0.002)      # turning circle
		c[8] = yaw; c[12] = p
		_put(_shape(id, c, p, cam), id, p + Vector3(0, LIFT, 0), yaw, q[2], c[6])
	for id: int in gone:
		if cars[id].size() > 13: riding.erase(cars[id][16])
		_release(id, cars[id]); (on.get(cars[id][0], []) as Array).erase(id); cars.erase(id)


var weekend := false      # by the calendar of 2026, main.gd; on such days the streets fill late and never quite
func _flow(t: float) -> float:
	var h := fposmod(tod + t, 86400.0) / 3600.0; var f := lerpf(FLOW[int(h)], FLOW[(int(h) + 1) % 24], h - floorf(h)); return f * lerpf(0.45, 0.80, smoothstep(7.0, 11.0, h)) if weekend and h > 4.0 else f


# ---------------------------------------------------------------- buses: cars with a route [13 line, 14 place in the route, 15 next stop, 16 trip, 17 seconds at the stop, 18 trail]
func _follow(b: int, k: int) -> int: var e: PackedInt32Array = buses[b][0]; return e[mini(k, e.size() - 1)]


func _kerb(b: int, k: int) -> int:      # the lane by the kerb, the inner one before a left turn
	var e := _follow(b, k); return 0 if _bend(e, _follow(b, k + 1)) < -0.4 else (edges[e][3] as PackedFloat32Array).size() - 1


func _next_lane(c: Array) -> int: return _kerb(c[13], c[14] + 1) if c.size() > 13 else _lane(c[0], c[3], c[4])


func _halt(c: Array) -> float:      # metres to the next stop as a gap to a vehicle standing there; INF when there is none near
	var T: Array = buses[c[13]][2]
	while c[15] < T.size() and (T[c[15]][3] < 0.5 or T[c[15]][0] < buses[c[13]][1][c[14]] + c[1] - 4.0): c[15] += 1; c[17] = 0.0
	if c[15] >= T.size(): return INF
	var d: float = T[c[15]][0] - buses[c[13]][1][c[14]] - c[1]
	if d > 90.0: return INF
	if d < 2.5 and c[2] < 0.3:
		c[17] += STEP; c[11] = 0.0
		if c[17] > 14.0: c[15] += 1; c[17] = 0.0; return INF
	return maxf(d, 0.0) + 1.0


func _free(n: int, to: int) -> bool:      # may a bus leave its own lane for the street?
	for e: int in into[n]:
		for o: int in on.get(e, []):
			if edges[e][6] - cars[o][1] < 22.0 and cars[o][2] > 0.5: return false
	for o: int in on.get(to, []):
		if cars[o][1] - AFT[cars[o][5]] < 5.0: return false
	return true


func _buses(flat: Vector2, t: float, R: float, first: bool) -> void:      # trips whose bus should be near and is not there yet
	if buses.is_empty(): return
	var now := tod + t; var todo := buses.size() if first else buses.size() / 20 + 1
	for x in todo:
		turn = (turn + 1) % buses.size(); var B: Array = buses[turn]; var T: Array = B[2]; var dep: PackedInt32Array = B[3]
		for day: float in [0.0, 86400.0]:
			var u := fposmod(now, 86400.0) + day; var k := dep.bsearch(int(u - T[-1][1]))
			while k < dep.size() and dep[k] + T[0][2] <= u:
				var trip := turn * 4096 + k; k += 1
				if riding.has(trip): continue
				var s := _along(T, u - dep[k - 1], 0.0); var o: PackedFloat32Array = B[1]; var i := clampi(o.bsearch(s, false) - 1, 0, o.size() - 1); var e: int = B[0][i]; var at_ := s - o[i]
				if B[6] - s < 60.0: continue
				var q := at(edges[e][0], cum[e], at_, 0.0); var d := Vector2(q[0].x, q[0].z).distance_to(flat)
				if d > R or (not first and d < R * 0.62): continue
				var clear := true; var lane := _kerb(turn, i)
				for id: int in on.get(e, []): if cars[id][3] == lane and absf(cars[id][1] - at_) < 24.0: clear = false
				if not clear or (edges[e][6] > 30.0 and (at_ < rad[edges[e][1]] + 3.0 or at_ > edges[e][6] - rad[edges[e][2]] - 4.0)): continue
				var n := 0
				while n < T.size() and T[n][0] < s + 2.0: n += 1
				var trail := PackedVector3Array(); var off: float = edges[e][3][lane]
				for m in range(16, -1, -1):
					var h := at(edges[e][0], cum[e], maxf(at_ - m, 0.0), off); trail.push_back(h[0] - Vector3(sin(h[1]), 0.0, cos(h[1])) * maxf(m - at_, 0.0))
				riding[trip] = true; cars[next_id] = [e, at_, 6.0, lane, _follow(turn, i + 1), B[5], B[4], -1, q[1], lane, -1, 0.0, trail[-1], turn, i, n, trip, 0.0, trail]; on.get_or_add(e, []).push_back(next_id); next_id += 1


func _draw_bus(id: int, c: Array, p: Vector3) -> void:      # the rear wheels follow the trail of the front axle
	var tr: PackedVector3Array = c[18]
	if tr[-1].distance_squared_to(p) > 0.16:
		tr.push_back(p)
		if tr.size() > 60: tr = tr.slice(tr.size() - 48)
		c[18] = tr
	c[12] = p; var up := Vector3(0, LIFT, 0); var r := _behind(tr, p, 5.9); var d := (p - r).normalized(); var yaw := atan2(d.x, d.z); c[8] = yaw; var fl := maxf(Vector2(d.x, d.z).length(), 0.1)
	_put(c[5], id, p + up, yaw, d.y / fl, c[6])
	if c[5] in [7, 9]:
		var j := p - d * 7.6; var f := (j - _behind(tr, p, 11.9)).normalized(); _put(10 if c[5] == 7 else 11, id + (1 << 41), j + up, atan2(f.x, f.z), f.y / maxf(Vector2(f.x, f.z).length(), 0.1), c[6])


static func _behind(tr: PackedVector3Array, p: Vector3, m: float) -> Vector3:
	var a := p
	for i in range(tr.size() - 1, -1, -1):
		var l := a.distance_to(tr[i])
		if l >= m: return a.lerp(tr[i], m / l)
		m -= l; a = tr[i]
	return a + (tr[0] - tr[mini(4, tr.size() - 1)]).normalized() * m


func _cut(e: int) -> float: return minf(6.5, edges[e][6] * 0.4)


## Curve from the end of lane a into lane b; u = metres since the curve began.
func _corner(a: int, lane: int, b: int, u: float, to: int) -> Array:
	var oa: PackedFloat32Array = edges[a][3]; var ob: PackedFloat32Array = edges[b][3]; var L: float = edges[a][6]; var fa := oa[mini(lane, oa.size() - 1)]; var fb := ob[mini(to, ob.size() - 1)]
	var A := at(edges[a][0], cum[a], L - _cut(a), fa); var C := at(edges[b][0], cum[b], _cut(b), fb); var M: Vector3 = (at(edges[a][0], cum[a], L, fa)[0] + at(edges[b][0], cum[b], 0.0, fb)[0]) * 0.5
	var t := clampf(u / (_cut(a) + _cut(b)), 0.0, 1.0); var d: Vector3 = (M - A[0]).lerp(C[0] - M, t); return [(A[0] as Vector3).lerp(M, t).lerp(M.lerp(C[0], t), t), atan2(d.x, d.z) if d.length_squared() > 0.01 else A[1], d.y / maxf(Vector2(d.x, d.z).length(), 0.1)]


## Junctions are reserved. Nodes joined by links under 14 m count as one junction; `clus` -1 = just a bend, nothing to reserve.
func _clusters() -> void:
	var up := PackedInt32Array(); var ext := {}
	for i in nodes.size(): up.push_back(i); rad.push_back(3.0)
	var top := func(i: int) -> int:
		while up[i] != i: i = up[i]
		return i
	for e: Array in edges:
		if e[5] == 2: continue
		if e[6] < 14.0: up[top.call(e[1])] = top.call(e[2])
		for n: int in [e[1], e[2]]: rad[n] = maxf(rad[n], absf(e[3][e[3].size() - 1]) + 2.2)
	for e: Array in edges:
		var a: int = top.call(e[1]); var b: int = top.call(e[2])
		if a != b and e[5] != 2: ext.get_or_add(a, {})[e[2]] = 1; ext.get_or_add(b, {})[e[1]] = 1
	for i in nodes.size():
		var t: int = top.call(i); clus.push_back(t if ext.get(t, {}).size() > 2 else -1)


## Is there no room for another car at the beginning of this lane?
func _full(id: int, e: int, lane: int) -> bool:
	for o: int in on.get(e, []): if o != id and cars[o][3] == lane and cars[o][2] < 1.0 and cars[o][1] - AFT[cars[o][5]] < rad[edges[e][1]] + 5.5: return true
	return false


## May car c on edge e enter the junction ahead? Compatible with those inside: same lane, a lane that does not merge, or oncoming traffic going straight.
func _enter(id: int, c: Array, e: int, q: int) -> bool:
	var to: int = c[4]; var nl := _next_lane(c); var T: Array = edges[to]
	for o: int in held.get(q, {}).keys():
		var h: Array = held[q][o]
		if c[11] > 45.0 and cars.has(o) and cars[o][11] > 20.0: continue      # past one that cannot move itself
		if h[0] == e and (h[1] == c[3] or h[2] != to or _lane(e, h[1], to) != nl): continue
		if h[0] != e and _axis(h[0], false) == _axis(e, false) and h[2] != to and _turn(e, to) < 0.25 and _turn(h[0], h[2]) < 0.25: continue
		return false
	if clus[T[2]] != q:      # keep the junction clear: the exit must have room
		for o: int in on.get(to, []):
			var k: Array = cars[o]
			if k[3] == nl and k[2] < 2.0 and k[1] - AFT[k[5]] < rad[T[1]] + FORE[c[5]] + AFT[c[5]] + 1.0: return false
	_release(id, c); held.get_or_add(q, {})[id] = [e, c[3], to]; c[10] = q; return true


func _release(id: int, c: Array) -> void:
	if c[10] >= 0: (held[c[10]] as Dictionary).erase(id); c[10] = -1


## Lane in the next road: counted from the kerb after a right turn, otherwise from the middle.
func _lane(a: int, lane: int, b: int) -> int:
	var na: int = edges[a][3].size() - edges[a][7]; var nb: int = edges[b][3].size() - edges[b][7]; var bend := _bend(a, b)
	if bend > 0.4: return clampi(nb - na + lane, 0, nb - 1)
	if bend < -0.4 or nb < 2 or lane >= na: return clampi(lane, 0, nb - 1)
	var k := Vector3i(a, lane, b)      # straight on: the lane that lies in front, also where another one opens at the left
	if not ahead.has(k):
		var p: Vector3 = at(edges[a][0], cum[a], edges[a][6], edges[a][3][lane])[0]; var best := 0; var least := INF
		for m in nb:
			var d := p.distance_squared_to(at(edges[b][0], cum[b], 0.0, edges[b][3][m])[0])
			if d < least: least = d; best = m
		ahead[k] = best
	return ahead[k]


func _bend(a: int, b: int) -> float:      # + right, - left
	var p: PackedVector3Array = edges[a][0]; var q: PackedVector3Array = edges[b][0]; var d := (p[p.size() - 1] - p[p.size() - 2]).normalized(); var f := (q[1] - q[0]).normalized(); return f.x * -d.z + f.z * d.x


func _off(c: Array) -> float: return edges[c[0]][3][c[3]]


func _turn(e: int, n: int) -> float:
	var p: PackedVector3Array = edges[e][0]; var q: PackedVector3Array = edges[n][0]; return clampf(1.0 - (p[p.size() - 1] - p[p.size() - 2]).normalized().dot((q[1] - q[0]).normalized()), 0.0, 1.0)


# ---------------------------------------------------------------- lines on tracks: position is a pure function of the time of day
static func _times(r: Array) -> Array:      # [[metres, arrival, departure, stops here?], ...]
	var T := []
	for i in range(0, r.size(), 4): T.push_back([float(r[i]), float(r[i + 1]), float(r[i + 2]), float(r[i + 3])])
	return T


## Metres along the way `u` seconds after departure: pull away and brake with `ac` m/s2 at stops (0 = evenly, for buses that drive themselves).
static func _along(T: Array, u: float, ac: float) -> float:
	var a := 0; var b := T.size() - 1
	if u >= T[b][1]: return T[b][0]
	while b - a > 1:
		var m := (a + b) / 2
		if T[m][1] <= u: a = m
		else: b = m
	var t: float = u - T[a][2]
	if t <= 0.0: return T[a][0]
	var tt: float = maxf(T[b][1] - T[a][2], 0.1); var D: float = T[b][0] - T[a][0]; var n: float = T[a][3] + T[b][3]
	if ac <= 0.0 or n < 0.5: return T[a][0] + D * t / tt
	var root := tt * tt - 2.0 * n * D / ac; ac = ac if root > 0.0 else 2.0 * n * D / (tt * tt); var v := ac * (tt - sqrt(maxf(root, 0.0))) / n; var up := v / ac      # top speed and the seconds to reach it
	if T[a][3] > 0.5:
		if t < up: return T[a][0] + 0.5 * ac * t * t
		if T[b][3] > 0.5 and t > tt - up: return T[b][0] - 0.5 * ac * (tt - t) * (tt - t)
		return T[a][0] + v * (t - 0.5 * up)
	if t > tt - up: return T[b][0] - 0.5 * ac * (tt - t) * (tt - t)
	return T[a][0] + v * t


func _trams(cam: Vector3, t: float) -> void:
	var now := fposmod(tod + t, 86400.0); var flat := Vector2(cam.x, cam.z); var far := 1000.0 if street else 1800.0; var above: bool = height.is_valid() and cam.y > height.call(cam.x, cam.z) - 1.0
	for i in lines.size():
		var B: Array = lines[i]
		if not (B[9] as Rect2).grow(far).has_point(flat): continue
		var T: Array = B[2]; var dep: PackedInt32Array = B[3]; var c: PackedFloat32Array = B[1]; var cars_: Array = B[5]; var step: float = B[6]; var reach: float = B[7]; var L := c[c.size() - 1]
		for day: float in [0.0, 86400.0]:
			var u := now + day; var k := dep.bsearch(int(u - T[-1][2]))
			while k < dep.size() and dep[k] + T[0][1] <= u:
				var s := _along(T, u - dep[k], 1.0); var h: Vector3 = at(B[0], c, clampf(s - step * 0.5 * cars_.size(), 0.0, L), 0.0)[0]; k += 1
				if Vector2(h.x - cam.x, h.z - cam.z).length() > far or above and h.y < height.call(h.x, h.z) - 6.0: continue      # in a tunnel
				for m in cars_.size():
					var x := s - m * step - step * 0.5
					if x < 1.0 or x > L - 1.0: continue
					var a := at(B[0], c, minf(x + reach, L), 0.0); var b := at(B[0], c, maxf(x - reach, 0.0), 0.0); var p: Vector3 = (a[0] + b[0]) * 0.5; var d: Vector3 = a[0] - b[0]
					var yaw := atan2(d.x, d.z); var sl := d.y / maxf(Vector2(d.x, d.z).length(), 0.1)
					if cars_[m][1]: yaw += PI; sl = -sl
					_put(cars_[m][0], (1 << 40) + ((i * 4096 + k) * 2 + int(day > 0.0)) * 16 + m, p + Vector3(0, B[8], 0), yaw, sl, B[4])


# ---------------------------------------------------------------- people: walk to the end of a stretch and back
## At the stops people gather until the next bus or tram should be there and get in one after the other (waiting.py).
var halts := {}; var halts_n := 0      # square of 100 m -> [[x, y, z, yaw of each place], seconds between two trips, number]
func _waiting(cam: Vector3, t: float) -> void:
	var g := Vector2i(floori(cam.x / 100.0), floori(cam.z / 100.0)); var flow := _flow(t); var n := 0
	for x in range(-3, 4):
		for z in range(-3, 4):
			for h: Array in halts.get(g + Vector2i(x, z), []):
				var q: PackedFloat32Array = h[0]; var every: float = h[1]
				if Vector3(q[0], q[1], q[2]).distance_to(cam) > 230.0: continue
				var phase := fposmod(t / every + h[2] * 0.6180339, 1.0) * every
				for i in q.size() / 4:
					var r := fposmod(h[2] * 0.754877 + i * 0.569840, 1.0)
					if n >= 140 or r > flow * 0.95 or (phase < every * r and phase > 1.6 * i + 2.0): continue
					n += 1; _put(14, 60000000 + h[2] * 16 + i, Vector3(q[i * 4], q[i * 4 + 1], q[i * 4 + 2]), q[i * 4 + 3], 0.0, int(r * 991.0) % 256)
## Guests on terraces and people on benches: kind of furniture -> [[place of the seat, direction one looks], ...], taken from the furniture of the near tiles (city_tiles.gd)
const SEATS := {"cafe": [[Vector3(0.70, 0, 0), Vector3(-1, 0, 0)], [Vector3(-0.70, 0, 0), Vector3(1, 0, 0)]], "bench": [[Vector3(-0.58, 0, 0.02), Vector3(0, 0, 1)], [Vector3(0.02, 0, 0.02), Vector3(0, 0, 1)], [Vector3(0.60, 0, 0.02), Vector3(0, 0, 1)]],
	"xm_hut": [[Vector3(0.5, 0.1, 0.1), Vector3(0, 0, 1)], [Vector3(-0.75, 0, 1.75), Vector3(0.1, 0, -1)], [Vector3(0.35, 0, 1.8), Vector3(-0.2, 0, -1)], [Vector3(-0.2, 0, 2.6), Vector3(0.6, 0, -1)]]}      # who sells, and who stands before the counter
var seat_tiles := {}; var foul := false; var chilly := false      # foul: rain or snow falls, nobody sits outside
static func sit(to: Array, kind: String, b: PackedFloat32Array) -> void:
	for i in range(0, b.size(), 16):
		var m := Transform3D(Vector3(b[i], b[i + 4], b[i + 8]), Vector3(b[i + 1], b[i + 5], b[i + 9]), Vector3(b[i + 2], b[i + 6], b[i + 10]), Vector3(b[i + 3], b[i + 7], b[i + 11]))
		var own := posmod(hash(Vector2(m.origin.x, m.origin.z)), 250007) * 4      # the table or bench; its places are own, own + 1 ...
		for j in SEATS[kind].size(): var s: Array = SEATS[kind][j]; var f := m.basis * (s[1] as Vector3); var p := m * (s[0] as Vector3); to.push_back([p, atan2(f.x, f.z), ["bench", "cafe", "xm_hut"].find(kind), own + j])
static func by_square(l: Array) -> Dictionary:
	var g := {}
	for s: Array in l: g.get_or_add(Vector2i(floori(s[0].x / 60.0), floori(s[0].z / 60.0)), []).push_back(s)
	return g
func _guests(cam: Vector3, t: float) -> void:
	if foul: return
	var g := Vector2i(floori(cam.x / 60.0), floori(cam.z / 60.0)); var h := fposmod(tod + t, 86400.0) / 3600.0; var n := 0
	var cafe := (0.0 if chilly else 0.55) * smoothstep(8.0, 11.5, h) * (1.0 - smoothstep(22.0, 24.0, h)); var bench := (0.05 if chilly else 0.24) * smoothstep(7.0, 10.0, h) * (1.0 - smoothstep(19.0, 22.0, h)); var buyers := []; var fair := (0.45 + 0.5 * smoothstep(14.0, 17.0, h)) * smoothstep(9.8, 10.5, h) * (1.0 - smoothstep(20.5, 21.3, h)) if market else 0.0
	for x in range(-2, 3):
		for z in range(-2, 3):
			for tile: Dictionary in seat_tiles.values():
				for s: Array in tile.get(g + Vector2i(x, z), []):
					var id: int = s[3]; var all := id / 4; var r := fposmod(id * 0.6180340, 1.0); var turn := floorf(t / 1500.0 + fposmod(all * 0.6180340, 1.0))      # other guests after 25 minutes
					if s[2] == 2:      # market: customers change every four minutes; those further back talk
						var buys := id % 4; var visit := 0.0 if buys == 0 else floorf(t / 240.0 + r)
						if fposmod(id * 0.7548777 + visit * 0.4142136, 1.0) < (1.0 if buys == 0 else 0.9 if buys < 3 else 0.6) * fair + (0.0 if fair < 0.05 or buys > 0 else 1.0) and (s[0] as Vector3).distance_squared_to(cam) < 10000.0: buyers.push_back([(s[0] as Vector3).distance_squared_to(cam), 90000000 + id * 8 + int(visit) % 8, s, (2048 if buys == 3 or r < 0.3 else 0) + int(fposmod(r + visit * 0.37, 1.0) * 255.0)])
						continue
					if n >= 110 or fposmod(all * 0.7548777 + turn * 0.4142136, 1.0) > (cafe if s[2] == 1 else bench) or (id % 4 > 0 and fposmod(id * 0.5698403 + turn * 0.7320508, 1.0) > (0.85 if s[2] == 1 else 0.4)) or (s[0] as Vector3).distance_squared_to(cam) > 16900.0: continue
					n += 1; _put(PERSON, 90000000 + id * 8 + int(turn) % 8, s[0], s[1], 0.0, 256 + int(r * 991.0) % 256)
	buyers.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for a: Array in buyers.slice(0, 120): _put(PERSON, a[1], a[2][0], a[2][1], 0.0, a[3])
## Cyclists: along the streets like cars, at the right-hand edge, past waiting cars, never into a street for buses only; they stop at red lights and closed barriers.
## How many there are is a guess: 34 within 300 m at the busiest hour of a summer day, few in winter and in rain.
var bike := 0; var riders := {}; var next_rider := 0      # number -> [edge, metres along it, speed, next edge, place, heading, who, clothes]
func _beside(e: int) -> float: var o: PackedFloat32Array = edges[e][3]; return o[o.size() - 1] + 1.05
func _riders(cam: Vector3, t: float) -> void:
	var flat := Vector2(cam.x, cam.z); var many := int(34.0 * _flow(t) * (0.2 if chilly else 1.0) * (0.25 if foul else 1.0)); var first := riders.is_empty(); var g := Vector2i(floori(cam.x / 200.0), floori(cam.z / 200.0))
	if cam.y > 700.0 or bike == 0 or folk.is_empty(): riders.clear(); return
	for tries in (300 if first else 4):
		if riders.size() >= many: break
		var cell: Array = egrid.get(g + Vector2i(rng.randi_range(-2, 2), rng.randi_range(-2, 2)), [])
		if cell.is_empty(): continue
		var e: int = cell[rng.randi() % cell.size()]
		if edges[e][5] == 2 or edges[e][6] < 25.0 or edges[e][4] > 9.0 and rng.randf() < 0.75: continue
		var s := rng.randf_range(6.0, edges[e][6] - 8.0)
		if riders.values().any(func(r: Array) -> bool: return r[0] == e and absf(r[1] - s) < 45.0): continue      # one here, one there, no queue
		var q := at(edges[e][0], cum[e], s, _beside(e)); var d := Vector2(q[0].x, q[0].z).distance_to(flat)
		if d > 300.0 or not first and d < 150.0: continue
		var fit := folk.filter(func(r: Array) -> bool: return r[4] in PeopleKit.RIDES and not (chilly and r[4] in PeopleKit.BARE)); next_rider += 1
		riders[next_rider] = [e, s, 4.0, _choose(e, 9), q[0], q[1], fit[next_rider * 7 % fit.size()], rng.randi() % 256]
	for id: int in riders.keys():
		var c: Array = riders[id]; var e: int = c[0]; var L: float = edges[e][6]; var want := 4.0 + 1.6 * fposmod(id * 0.6180340, 1.0); var left: float = L - c[1]; var n: int = edges[e][2]
		var line: float = left - (edges[e][8] if edges[e][8] > 0.0 else maxf(rad[n], 3.0) + 1.0)      # where one waits for green
		if nodes[n][2] and line > -1.0 and line < 9.0 and not _green(e, t): want = clampf(line * 0.7, 0.0, want) if line > 0.4 else 0.0
		for x: Array in stops_at.get(e, []):
			var rest: float = x[0] - 2.0 - c[1]
			if (gates[x[1]][3] or gates[x[1]][2] > 0.35) and rest > -1.0 and rest < 9.0: want = minf(want, clampf(rest * 0.7, 0.0, want) if rest > 0.4 else 0.0)
		if left < 9.0: want = minf(want, lerpf(want, 2.2, _turn(e, c[3])))
		for o: Array in riders.values():      # does not ride into the one ahead
			if o != c and o[0] == e and o[1] > c[1] and o[1] - c[1] < 4.0: want = minf(want, o[2] * (0.6 if o[1] - c[1] < 2.6 else 0.95))
		c[2] = move_toward(c[2], want, (3.0 if want < c[2] else 1.1) * STEP); c[1] += c[2] * STEP
		if c[1] >= L: c[1] -= L; c[0] = c[3]; e = c[0]; c[3] = _choose(e, 9); L = edges[e][6]
		var a := at(edges[e][0], cum[e], minf(c[1] + 2.6, L), _beside(e)); var aim: Vector3 = a[0] if c[1] + 2.6 <= L else at(edges[c[3]][0], cum[c[3]], minf(c[1] + 2.6 - L, edges[c[3]][6]), _beside(c[3]))[0]
		var d: Vector3 = aim - c[4]; var far := Vector2(c[4].x, c[4].z).distance_to(flat)      # towards a point a little ahead: rounds the corners by itself
		if far > 340.0 or d.length() > 25.0: riders.erase(id); continue
		if c[2] > 0.05: c[5] = lerp_angle(c[5], atan2(d.x, d.z), 0.45); var go := minf(c[2] * STEP * clampf(d.length() / 2.6, 0.7, 1.35), d.length()); c[4] += d.normalized() * go
		var slope := clampf(d.y / maxf(Vector2(d.x, d.z).length(), 0.5), -0.2, 0.2); var who: Array = c[6]
		_put(who[1 if (c[4] as Vector3).distance_squared_to(cam) < FACE * FACE else 2], 120000000 + id * 2, c[4], c[5], slope, 1024.0 + c[7]); _put(bike, 120000001 + id * 2, c[4], c[5], slope, float(c[7]))
## On cycle paths of their own (cyclepaths.py): to and fro at the right-hand edge, by the clock alone, so nothing has to be remembered. One rider for 170 m at the busiest hour, a guess.
var tours := []
func _tours(cam: Vector3, t: float) -> void:
	if cam.y > 700.0 or bike == 0 or folk.is_empty() or tours.is_empty(): return
	var share := _flow(t) * (0.2 if chilly else 1.0) * (0.25 if foul else 1.0); var fit := folk.filter(func(r: Array) -> bool: return r[4] in PeopleKit.RIDES and not (chilly and r[4] in PeopleKit.BARE)); var n := 0
	if fit.is_empty(): return
	const SIDE := 0.6; const TURN := PI * SIDE
	for i in tours.size():
		var w: Array = tours[i]; var c: PackedFloat32Array = w[1]; var L := c[c.size() - 1]
		if not (w[2] as AABB).has_point(cam): continue
		for k in int(L / 170.0 * share + fposmod(i * 0.6180340, 1.0)):
			var r := fposmod(i * 0.7548777 + k * 0.5698403, 1.0); var u := fposmod(t * (3.9 + 1.7 * r) + r * 7919.0, 2.0 * (L + TURN)); var s := u; var side := SIDE; var turn := 0.0
			if u > 2.0 * L + TURN: var a := (u - 2.0 * L - TURN) / SIDE; s = -sin(a) * SIDE; side = -cos(a) * SIDE; turn = PI + a      # the turn at the start
			elif u > L + TURN: s = 2.0 * L + TURN - u; side = -SIDE; turn = PI
			elif u > L: var a := (u - L) / SIDE; s = L + sin(a) * SIDE; side = cos(a) * SIDE; turn = a
			var q := at(w[0], c, clampf(s, 0.0, L), side); var p: Vector3 = q[0]; var far := Vector2(p.x, p.z).distance_squared_to(Vector2(cam.x, cam.z))
			if far > 90000.0: continue
			if s < 0.0 or s > L: p += Vector3(sin(q[1]), 0, cos(q[1])) * (s if s < 0.0 else s - L)
			n += 1
			if n > 40: return
			var who: Array = fit[(i * 31 + k * 7) % fit.size()]; var id := 140000000 + i * 512 + (k % 256) * 2; var look := int(r * 991.0) % 256; var slope: float = clampf(q[2], -0.2, 0.2) * (-1.0 if turn > 1.6 and turn < 4.7 else 1.0)
			_put(who[1 if far < FACE * FACE else 2], id, p, q[1] + turn, slope, 1024.0 + look); _put(bike, id + 1, p, q[1] + turn, slope, float(look))
## Two or three people who stand together and talk, at the ends of the free stretches of pavement, for a quarter of an hour. How many is a guess.
func _talkers(near: Array, t: float) -> void:
	if foul: return
	var n := 0; var share := _flow(t) * (0.5 if chilly else 1.0)
	for e: Array in near:
		if e[0] > 140.0: return
		var w: Array = e[1]; var p: PackedVector3Array = w[0]; var id: int = w[3]
		for end in 2:
			var r := fposmod(id * 0.6180340 + end * 0.37, 1.0); var turn := floorf(t / 900.0 + r); var x := fposmod(id * 0.7548777 + end * 0.29 + turn * 0.4142136, 1.0)
			if x > [0.42, 0.20, 0.08, 0.6][w[2]] * share: continue
			var a := p[0] if end == 0 else p[p.size() - 1]; var b := p[1] if end == 0 else p[p.size() - 2]; var c := a + (b - a).normalized() * 0.55 + Vector3(0, [0.17, 0.34, 0.34, 0.0][w[2]], 0); var many := 3 if fposmod(x * 97.0, 1.0) > 0.7 else 2; var from := r * TAU
			for i in many:
				if n >= 36: return
				var v := from + TAU * i / many + 0.25 * sin(id + i * 2.0); n += 1
				_put(PERSON, 150000000 + (id % 1000000) * 8 + end * 4 + i, c + Vector3(sin(v), 0, cos(v)) * (0.46 if many == 2 else 0.54), v + PI, 0.0, 2048 + (int(fposmod(x * 517.0, 1.0) * 255.0) + i * 85) % 256)
func _people(cam: Vector3, t: float) -> void:
	var g := Vector2i(floori(cam.x / 60.0), floori(cam.z / 60.0)); var near := []; var flow := _flow(t)
	for x in range(-4, 5):
		for z in range(-4, 5):
			for tile: Dictionary in walk_tiles.values():
				for w: Array in tile.get(g + Vector2i(x, z), []):
					var d := (w[0][w[0].size() / 2] as Vector3).distance_to(cam)
					if d < 230.0 and w[2] < 3 or w[2] == 3 and iced and d < 330.0: near.push_back([d, w])
	near.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0]); var n := 0; _talkers(near, t)
	for e: Array in near:
		var w: Array = e[1]; var c: PackedFloat32Array = w[1]; var L := c[c.size() - 1] - 3.4; var id: int = w[3]; var many: float = L / [9.0, 24.0, 55.0, 6.5][w[2]] * flow; var h := fposmod(id * 0.6180339, 1.0); var k := int(many + h)
		for i in k:
			if alive >= most - cars.size(): return
			n += 1; var r := fposmod(id * 0.754877 + i * 0.569840, 1.0)
			if w[2] == 3:      # skaters go round, all the same way, some fast and some slowly
				var o := at(w[0], c, fposmod(t * (1.5 + 3.0 * r * r) + r * 517.0, L + 3.4), 0.9 * sin(t * 0.23 + r * 40.0)); _put(14, 160000000 + (id % 100000) * 128 + i, o[0], o[1], 0.0, 4096 + (int(r * 991.0) % 256 & 252)); continue
			var v := 1.05 + 0.55 * r; var u := fposmod(t * v + r * 517.0 + i * L * 2.0 / k, 2.0 * L); var back := u > L; var s := (2.0 * L - u if back else u) + 1.7      # the ends are left to those who stand there
			var q := at(w[0], c, s, 0.45 * (1.0 if not back else -1.0) * r); _put(14, 20000000 + id * 16 + i, q[0] + Vector3(0, 0.17 if w[2] == 0 else 0.34, 0), q[1] + (PI if back else 0.0), 0.0, int(r * 991.0) % 256)


func _boats(cam: Vector3, t: float) -> void:
	wake = _zero(); var n := 0
	for i in boats.size():
		var c: PackedFloat32Array = boats[i][1]; var L := c[c.size() - 1]
		var many := maxi(roundi(L / 1000.0), 1)      # a boat for each kilometre
		for k in many:
			var barge := k % 3 == 2; var s := fposmod(t * (3.9 if i == 0 else 3.0) + L * (k + 0.37 * i) / many, L); var a := at(boats[i][0], c, minf(s + 14.0, L), 0.0); var b := at(boats[i][0], c, maxf(s - 14.0, 0.0), 0.0); var d: Vector3 = a[0] - b[0]; var p: Vector3 = (a[0] + b[0]) * 0.5; var yaw := atan2(d.x, d.z)
			if Vector2(p.x - cam.x, p.z - cam.z).length() > (1500.0 if street else 2500.0): continue      # 9,000 triangles each, and the whole river had 70
			_put(13 if barge else 12, 30000000 + i * 100 + k, p + Vector3(0, 0.12 * sin(t * 0.7 + k), 0), yaw, 0.0, 0)
			if n < 8 and Vector2(p.x - cam.x, p.z - cam.z).length() < 2200.0: wake[n] = Vector4(p.x, p.z, sin(yaw) * (35.0 if barge else 15.0), cos(yaw) * (35.0 if barge else 15.0)); n += 1
