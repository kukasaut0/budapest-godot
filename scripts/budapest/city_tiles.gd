## Shows the baked city by distance. Each region in city/ (the core, and the blocks round it) has a base scene that is always loaded and
## 1 km tiles in two levels, see bake_city.gd. Tiles are read, unpacked and given their buffers on worker threads; the main thread only
## hooks them in, one per frame. While a middle tile is missing, its coarse stand-in from the base scene is shown.
class_name CityTiles
extends Node3D

const TILE := 1000.0
const NEAR := 1080.0      # bake_city.gd puts what is drawn up to 1000 m into near tiles
const KEEP := 1.25        # unload only this much further out, or a camera on the line would load for ever
const JOBS := 3
const LOADING := -2
var mid_r := 6000.0
var detail: FacadeDetail
var nature: Nature
var traffic: Traffic
var regions := []         # {name, info, h, rect, mats, ground, tiles}
var tiles := []           # [region, id, rect, level 0 mid 1 near, node or null, task (-1 none, LOADING), box for the result]
var stand := {}           # "region/id" -> stand-ins
var busy := 0
var shared := []
var checked := Vector3(INF, 0, INF)


var sparse: Array[MultiMeshInstance3D] = []      # a fifth of the trees of a tile, seen from afar; nature.gd has their material
static var extra := []    # more regions, for tests; folders that begin with _ are otherwise left alone
static func names() -> Array:
	var l := Array(DirAccess.get_directories_at("res://city")).filter(func(d: String) -> bool: return d != "kit" and not d.begins_with("_") and ResourceLoader.exists("res://city/%s/region.res" % d)); l.erase("core"); l.sort(); return ["core"] + l + extra


func setup(which := names()) -> void:
	var flat := load("res://assets/budapest/terrain.tres") as ShaderMaterial
	for d: String in ["res://assets/budapest/", "res://city/kit/"]:      # everything tiles share is loaded here first: read on two threads at once, pictures come out broken
		for f in DirAccess.get_files_at(d): if f.ends_with(".tres") or d.ends_with("kit/"): shared.push_back(load(d + f))
	for n: String in which: _ask("res://city/%s/base.scn" % n); _ask("res://city/%s/region.res" % n)
	for i in which.size():
		var r: Resource = _wait("res://city/%s/region.res" % which[i]); var base := _open(_wait("res://city/%s/base.scn" % which[i]), {}); var m: Dictionary = r.get_meta("info"); var w: Array = m.get("world", [m.x0, m.z0, m.x1, m.z1]); var o := {"name": which[i], "info": m, "h": r.get_meta("h"), "rect": Rect2(w[0], w[1], w[2] - w[0], w[3] - w[1]), "mats": {}, "far": flat, "ground": null, "fine": []}
		for f: Dictionary in r.get_meta("windows", []):
			var fm := load("res://assets/budapest/%s.tres" % f.name) as ShaderMaterial; var j: Dictionary = f.info
			o.fine.push_back([Rect2(j.x0, j.z0, j.x1 - j.x0, j.z1 - j.z0), j, f.h, (fm.get_shader_parameter("ground") as Texture2D).get_image(), fm.get_shader_parameter("rect")])
		var gr := Vector4(m.x0, m.z0, m.x1 - m.x0, m.z1 - m.z0)
		if i == 0: o.ground = (load("res://assets/budapest/ground.res") as ImageTexture).get_image()
		else:
			o.small = r.get_meta("ground_far"); o.far = flat.duplicate(); o.far.set_shader_parameter("rect", gr); o.far.set_shader_parameter("ground", ImageTexture.create_from_image(r.get_meta("ground_far")))
		o.grect = gr; regions.push_back(o)
		if i == 0: beyond = r.get_meta("beyond", [])
		if i > 0:
			for cx in range(floori(w[0] / 2000.0), floori(w[2] / 2000.0) + 1):
				for cz in range(floori(w[1] / 2000.0), floori(w[3] / 2000.0) + 1): at.get_or_add(Vector2i(cx, cz), []).push_back(o)
		for n in base.get_children():
			if n is MultiMeshInstance3D and n.has_meta("tile"): sparse.push_back(n)
			if n.has_meta("tile"):
				if (n.name as String).begins_with("dist_terrain"): n.material_override = o.far
				stand.get_or_add("%s/%s" % [o.name, n.get_meta("tile")], []).push_back(n)
		add_child(base); var t: Dictionary = r.get_meta("tiles")
		for id: String in t:
			var rect := Rect2(int(id.get_slice("_", 0)) * TILE, int(id.get_slice("_", 1)) * TILE, TILE, TILE)
			for lv in 2: if int(t[id]) & (1 << lv): tiles.push_back([o, id, rect, lv, null, -1, {}])


## Height of the ground from the 12.5 m grid of whichever region is there; beyond them all, that of the horizon (horizon.py): a 100 m grid with uneven lines, then one of 240 m.
var at := {}      # 2 km cell -> blocks that reach into it; only read after setup, because worker threads ask too
func _region(x: float, z: float) -> Dictionary:
	var p := Vector2(x, z)
	if not (regions[0].rect as Rect2).has_point(p):
		for q: Dictionary in at.get(Vector2i(floori(x / 2000.0), floori(z / 2000.0)), []): if (q.rect as Rect2).has_point(p): return q
	return regions[0]
var beyond := []      # [lines along x, lines along z, heights, [start, step, number] of the coarse grid]
func _beyond(x: float, z: float) -> float:
	var xs: PackedFloat32Array = beyond[0]; var zs: PackedFloat32Array = beyond[1]; var h: PackedFloat32Array = beyond[2]; var w := xs.size(); var i := 0; var j := 0; var u := 0.0; var v := 0.0; var o := 0
	if x > xs[0] and x < xs[-1] and z > zs[0] and z < zs[-1]:
		i = xs.bsearch(x, false) - 1; j = zs.bsearch(z, false) - 1; i = clampi(i, 0, w - 2); j = clampi(j, 0, zs.size() - 2); u = (x - xs[i]) / (xs[i + 1] - xs[i]); v = (z - zs[j]) / (zs[j + 1] - zs[j])
	else:
		var b: Array = beyond[3]; o = w * zs.size(); w = int(b[2]); u = clampf((x - b[0]) / b[1], 0, w - 1.001); v = clampf((z - b[0]) / b[1], 0, w - 1.001); i = int(u); j = int(v); u -= i; v -= j
	o += j * w + i; var a := h[o]; var c := h[o + 1]; var d := h[o + w]; var e := h[o + w + 1]
	return a + (c - a) * u + (d - a) * v if u + v <= 1.0 else e + (d - e) * (1.0 - u) + (c - e) * (1.0 - v)
func height(x: float, z: float) -> float:
	var r := _region(x, z)
	if beyond.size() and r == regions[0] and not (r.rect as Rect2).has_point(Vector2(x, z)): return _beyond(x, z)
	for f: Array in r.fine: if (f[0] as Rect2).has_point(Vector2(x, z)): return Stream.grid(f[1], f[2], x, z)
	return Stream.grid(r.info, r.h, x, z)


## [picture of the ground, its rectangle, finer windows] at a place, for grass
func ground_at(x: float, z: float) -> Array: var r := _region(x, z); return [r.ground if r.get("ground") else r.small, r.grect, r.fine]


## Files are read by Godot's own background loader; a plain load() on a worker thread hangs for ever in 4.6.1.
func _ask(path: String) -> void: ResourceLoader.load_threaded_request(path, "", false, ResourceLoader.CACHE_MODE_IGNORE)
func _wait(path: String) -> Resource:
	while ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: _serve()
	return ResourceLoader.load_threaded_get(path)
func _path(t: Array) -> String: return "res://city/%s/%s.%s.scn" % [t[0].name, t[1], ["mid", "near"][t[3]]]
## A block's pictures of the ground, the street names and the signs: 12 MB each block, 1.8 GB for all, so they come with its first tile and go with its last.
signal pictured
func _pics(r: Dictionary, now := false) -> bool: return r.name == "core" or r.has("pics") or _fetch(r, now)      # there already?
func _fetch(r: Dictionary, now: bool) -> bool:
	var path := "res://city/%s/pics.res" % r.name
	if not r.has("asked"): r.asked = true; _ask(path)
	if not now and ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: return false
	var q := _wait(path); r.erase("asked"); r.ground = q.get_meta("ground")
	if not r.has("pics"): r.pics = {"names": q.get_meta("names"), "plates": q.get_meta("plates")}
	pictured.emit(); return true
## The grass and the sounds read the ground picture where the camera is; elsewhere only the graphics card needs it.
var own := {}
func _own(cam: Vector3, now: bool) -> void:
	var r := _region(cam.x, cam.z)
	if is_same(r, own) and r.has("ground"): return
	if not is_same(r, own): var old := own; own = r; _spare(old)
	if not r.has("ground") and r.has("pics"): _fetch(r, now)
func _spare(r: Dictionary) -> void:
	if r and r.name != "core" and not is_same(r, own) and r.mats.has("terrain"): r.erase("ground")
func _unpic(r: Dictionary) -> void:
	if r.name == "core" or not r.has("pics") or tiles.any(func(t: Array) -> bool: return is_same(t[0], r) and (t[4] != null or t[5] != -1)): return
	if night: for m: ShaderMaterial in r.mats.values(): night.forget(m)
	r.mats = {}; r.erase("pics"); r.erase("ground")
func _start(t: Array, ps: PackedScene) -> void: t[5] = WorkerThreadPool.add_task(_open.bind(ps, t[6]), false, "city tile")


## On a worker thread. Tried there and slower (28 December): the pictures of a block's ground and signs, and throwing away `kits`; both hold up the main thread.
func _open(ps: PackedScene, box: Dictionary) -> Node3D:
	var n: Node3D = ps.instantiate(); var kit := {}; var seats := []
	for c in n.get_children():
		if c is MultiMeshInstance3D and c.has_meta("instances") and Walker.is_solid(c.name): Walker.sort_in(kit, (c.name as String).rsplit("_", true, 3)[0], c.multimesh.mesh, c.get_meta("instances"))
		for k: String in Traffic.SEATS: if (c.name as String).begins_with(k + "_") and c.has_meta("instances"): Traffic.sit(seats, k, c.get_meta("instances"))
		if c is MultiMeshInstance3D and c.has_meta("instances"): var buf: PackedFloat32Array = c.get_meta("instances"); c.multimesh.instance_count = buf.size() / 16; c.multimesh.buffer = buf; c.set_meta("n", buf.size() / 16); c.remove_meta("instances")
	box.seats = Traffic.by_square(seats)
	if n.has_meta("walks"): box.walks = Traffic.prepare(n.get_meta("walks"))
	if not kit.get("at", {}).is_empty():
		var a := Vector2i(1 << 30, 1 << 30); var b := -a
		for k: Vector2i in kit.at: a = a.min(k); b = b.max(k)
		box.span = Rect2i(a, b - a + Vector2i.ONE)
	box.kit = kit; box.node = n; return n


var kits := {}      # tile -> its street furniture and parked cars by squares of 9 m, see Walker.sort_in
var spans := {}      # tile -> the squares its street furniture reaches over
var night: NightLight
func _mat(r: Dictionary, n: String) -> ShaderMaterial:      # a block has its own pictures of the ground and of the signs
	if not r.mats.has(n):
		var m := (load("res://assets/budapest/%s.tres" % n) as ShaderMaterial).duplicate() as ShaderMaterial
		if n == "terrain": m.set_shader_parameter("rect", r.grect); m.set_shader_parameter("ground", ImageTexture.create_from_image(r.ground))      # freed in _show
		else: m.set_shader_parameter("plates", ImageTexture.create_from_image(r.pics[n])); r.pics[n] = null      # only the graphics card needs it
		r.mats[n] = m
		if night: night.use(m)
	return r.mats[n]


## On Normal small things disappear sooner: benches, lamps, chimneys, parked cars at 0.6 of their distance (1.3 to 2.3 ms).
var nearness := 1.0
func set_nearness(f: float) -> void:
	if is_equal_approx(f, nearness): return
	for g in get_children(): _nearer(g, f / nearness)
	nearness = f
func _nearer(g: Node, by: float) -> void:
	for n in g.get_children():
		if not n is MultiMeshInstance3D or (n.name as String).begins_with("far") or n.visibility_range_end <= 0.0: continue
		var k := by * by if (n.name as String).begins_with("blooms") or HIGH.any(func(h: String) -> bool: return (n.name as String).begins_with(h)) else by      # flower beds: 0.3 million triangles close by; on foot little is seen of the roofs
		n.visibility_range_begin *= k      # where the coarse model takes over, also if that is seen from very far
		if n.visibility_range_end < 1500.0: n.visibility_range_end *= k


## On foot the coarse forms of streets, roofs and street furniture (coarse.gd) take over this many metres sooner than the 650 m that suit the view from the air.
var sooner := 0.0
func set_sooner(m: float) -> void:
	if m == sooner: return
	for g in get_children(): _sooner(g, m - sooner)
	sooner = m
func _sooner(g: Node, by: float) -> void:
	var done := {}
	for n in g.get_children():
		var s: String = n.name
		if s.begins_with("props_") and n is MeshInstance3D and maxf(n.visibility_range_begin, n.visibility_range_end) < 1000.0:      # small pieces and slivers, and what stands for them farther away
			var f := 0.6 if by > 0.0 else 1.0 / 0.6; n.visibility_range_begin *= f; n.visibility_range_end *= f; continue
		if not s.begins_with("afar") or not n is MeshInstance3D: continue
		n.visibility_range_begin -= by; if n.visibility_range_end > 0.0: n.visibility_range_end -= by
		var o := s.substr(s.find("_") + 1); if done.has(o): continue
		done[o] = true; var full := g.get_node_or_null(o) as MeshInstance3D
		if full and full.visibility_range_end > 0.0: full.visibility_range_end -= by


func _show(t: Array) -> void:
	var n: Node3D = t[6].node; var key := "%s/%s" % [t[0].name, t[1]]; t[4] = n; kits["%s.%d" % [key, t[3]]] = t[6].get("kit", {}); spans["%s.%d" % [key, t[3]]] = t[6].get("span", Rect2i())
	if t[0].name != "core":
		for c in n.get_children():
			var k := (c.name as String).get_slice("_", 0)
			if k in ["terrain", "names", "plates"]: c.material_override = _mat(t[0], k)
	if t[3] == 0:
		for c in n.get_children(): if (c.name as String).begins_with("far0"): var q: Vector3 = c.custom_aabb.get_center(); c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON; nature.far.push_back([c, Vector2(q.x, q.z), c.get_meta("n"), -1])
		nature.thin_now(); _stand(key, false)
	else:
		if n.has_meta("walls"): detail.add(key, [n.get_meta("walls"), n.get_meta("spans"), n.get_meta("wcells")])
		for o: Array in n.get_meta("occluders", []): var oc := ArrayOccluder3D.new(); oc.set_arrays(o[0], o[1]); var oi := OccluderInstance3D.new(); oi.occluder = oc; n.add_child(oi)
		if n.has_meta("trees"): nature.add(key, n.get_meta("trees"))
		if t[6].has("walks"): traffic.add_walks(key, t[6].walks)
		traffic.add_walks("s:" + key, t[6].get("seats", {}))
		for c in n.get_children(): if c is GeometryInstance3D and c.cast_shadow != 0: _caster(c)
		if not _blooming: for c in n.get_children(): if (c.name as String).begins_with("blooms"): c.visible = false
		if not _festive: for c in n.get_children(): if (c.name as String).begins_with("xm_"): c.visible = false
	if nearness != 1.0: _nearer(n, nearness)
	if sooner != 0.0: _sooner(n, sooner)
	add_child(n); t[6] = {}; _spare(t[0])


func _hide(t: Array) -> void:
	var key := "%s/%s" % [t[0].name, t[1]]; var n: Node3D = t[4]; t[4] = null; var kk := "%s.%d" % [key, t[3]]; spans.erase(kk)
	if kits.has(kk): dropping.push_back(kits[kk]); kits.erase(kk)      # thousands of small lists: 10 to 50 ms
	if t[3] == 0: nature.far = nature.far.filter(func(e: Array) -> bool: return e[0].get_parent() != n); _stand(key, true)
	else: detail.remove(key); nature.remove(key); traffic.remove_walks(key); traffic.remove_walks("s:" + key)
	n.visible = false; going.push_back(n); _unpic(t[0])


## A tile has hundreds of nodes: freed all at once they held the picture up for 60 to 160 ms. Now it is out of sight at once and goes bit by bit.
var going: Array[Node3D] = []
var dropping: Array[Dictionary] = []      # on a worker thread it held up this one
func _clear(budget: int) -> void:
	var t := Time.get_ticks_usec()
	while not going.is_empty() and Time.get_ticks_usec() - t < budget:
		var n: Node3D = going[0]
		if n.get_child_count() > 0: n.get_child(-1).free()
		else: going.pop_front(); n.free()
	while not dropping.is_empty() and Time.get_ticks_usec() - t < budget:
		var d: Dictionary = dropping[0].get("at", {})
		for k: Vector2i in d.keys().slice(0, 20): d.erase(k)
		if d.is_empty(): dropping.pop_front()


## Small things cast shadows only close by, flat ground never; walls, roofs and hills always do. Every caster costs its share in each of the four shadow maps.
const HIGH := ["turret", "chimney", "dormer", "lift", "hvac", "rooflight", "vent", "fan", "stack", "roofdome", "aerial", "pylon", "catmast", "gantry", "mast"]      # on roofs, or tall
var thin := []      # [node, box, metres, casts now]
var turn := 0
func _caster(c: GeometryInstance3D) -> void:
	var n: String = c.name; var far := 0.0; var b := c.get_aabb()
	if n.begins_with("props_small"): far = 400.0
	elif n.begins_with("props_thin"): far = 120.0
	elif n.begins_with("terrain") and not n.begins_with("terrain_cut"):
		if b.size.y < 12.0: c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		return
	elif c is MultiMeshInstance3D and c.material_override and c.material_override.resource_path.ends_with("/kit.tres"): far = 500.0 if HIGH.any(func(k: String) -> bool: return n.begins_with(k)) else 200.0
	if far > 0.0: var e := [c, b, far, true]; thin.push_back(e); _shade(e)
func _shade(e: Array) -> void:
	var b: AABB = e[1]; var on: bool = checked.distance_squared_to(checked.clamp(b.position, b.end)) < e[2] * e[2]
	if on != e[3]: e[3] = on; e[0].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if on else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## On foot on low ground the coarse houses beyond 3 to 4.5 km cannot be seen (3 ms on Andrássy út); on the hills they are the view, so there they stay. The bare hills always stay.
var far_view := 16000.0
func set_far_view(m: float) -> void:
	if m == far_view: return
	far_view = m
	for l: Array in stand.values():
		for n: Node3D in l: if n is GeometryInstance3D and not (n.name as String).begins_with("dist_terrain"): n.visibility_range_end = m


## Flower beds are bare soil from November to March (bloom.gdshader), but cost 1 ms all the same.
var _blooming := true
func flowers(on: bool) -> void:
	if on == _blooming: return
	_blooming = on
	for n in get_children(): for c in n.get_children(): if (c.name as String).begins_with("blooms"): c.visible = on


## Out of season xmas.gdshader folds the decorations away, but the graphics card still went through all of them (0.6 million triangles over the inner city).
var _festive := true
func christmas(on: bool) -> void:
	if on == _festive: return
	_festive = on
	for n in get_children(): for c in n.get_children(): if (c.name as String).begins_with("xm_"): c.visible = on


func _stand(key: String, on: bool) -> void:
	for n: Node3D in stand.get(key, []): n.visible = on


## Call every frame. `now` waits until everything within reach is there (start, photos, tests).
func update(cam: Vector3, now := false) -> void:
	if own.has("asked"): _fetch(own, false)
	_clear(1500 * (1 + going.size() + dropping.size()))      # more when flying fast, or the old tiles pile up in memory
	for i in mini(150, thin.size()):      # a few every frame
		if thin.is_empty(): break
		turn = (turn + 1) % thin.size()
		if is_instance_valid(thin[turn][0]): _shade(thin[turn])
		else: thin[turn] = thin[-1]; thin.pop_back()      # its tile has gone
	if busy > 0:
		for t: Array in tiles:
			if t[5] == LOADING and _pics(t[0]) and ResourceLoader.load_threaded_get_status(_path(t)) != ResourceLoader.THREAD_LOAD_IN_PROGRESS: _start(t, ResourceLoader.load_threaded_get(_path(t)))
			if t[5] >= 0 and WorkerThreadPool.is_task_completed(t[5]): WorkerThreadPool.wait_for_task_completion(t[5]); t[5] = -1; busy -= 1; _show(t); break
	elif not now and cam.distance_squared_to(checked) < 400.0: return
	var up := maxf(cam.y - height(cam.x, cam.z), 0.0); var p := Vector2(cam.x, cam.z); var want := []; var gone := false; checked = cam
	if now: thin = thin.filter(func(e: Array) -> bool: return is_instance_valid(e[0])); thin.map(_shade)
	for t: Array in tiles:
		var r: Rect2 = t[2]; var d := Vector2(p.distance_to(p.clamp(r.position, r.end)), up).length(); var reach := mid_r if t[3] == 0 else NEAR
		if t[4] == null and t[5] == -1 and d < reach: want.push_back([d / reach, t])
		elif t[4] != null and not gone and d > reach * KEEP: _hide(t); gone = not now
	_own(cam, now)
	if now: _clear(1 << 40)      # before the new ones come, or both are in memory
	want.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	if gone or want.size() > JOBS - busy: checked = Vector3(INF, 0, INF)      # look again next frame
	for e: Array in want:
		if busy >= JOBS and not now: break
		var t: Array = e[1]; t[5] = LOADING; _pics(t[0]); _ask(_path(t)); busy += 1
	if now:
		for t: Array in tiles: if t[5] == LOADING: _pics(t[0], true); _start(t, _wait(_path(t)))
		for t: Array in tiles: if t[5] >= 0: _finish(t[5]); WorkerThreadPool.wait_for_task_completion(t[5]); t[5] = -1; busy -= 1; _show(t)


## Meshes made on a worker thread are handed over by the main thread, so it must not simply sleep while it waits.
var waited := -1      # the frame in which files were last waited for: macOS hands over keys meanwhile, and main.gd must not act on them half way
func _serve() -> void: waited = Engine.get_process_frames(); RenderingServer.force_sync(); OS.delay_usec(300)
func _finish(task: int) -> void:
	while not WorkerThreadPool.is_task_completed(task): _serve()


func _exit_tree() -> void:
	for r: Dictionary in regions: if r.has("asked"): _fetch(r, true)
	for t: Array in tiles:
		if t[5] == LOADING: _wait(_path(t)); t[5] = -1
		if t[5] >= 0: _finish(t[5]); WorkerThreadPool.wait_for_task_completion(t[5]); t[5] = -1; t[6].node.free()
