## Streams detailed trees, shrubs and grass around the camera, built on worker threads. A tree is a near model, a middle
## model or a distant picture; the shaders pick exactly one by its distance to cam_pos, which moves only when a build lands.
class_name Nature
extends Node3D

const GCELL := 0.42
var tiles := {}            # name -> {cell -> instance rows}
var news := []             # [name, tile or null], taken over between two builds
var cell := 125.0
var mms: Array[MultiMesh] = []          # near by variant, then middle by variant for each quarter around the camera
var nodes: Array[MultiMeshInstance3D] = []
var shades: Array[MultiMeshInstance3D] = []; var shade_mms: Array[MultiMesh] = []      # the shadows of the near ones
var mat: ShaderMaterial
var mid_mat: ShaderMaterial
var fars: Array[ShaderMaterial] = []      # distant trees from "all of them" to "a fifth, larger". Shared materials, because the engine has room for only 4096 instances with values of their own
const STEPS := 24
static func keep_of(step: int) -> float: return 1.0 - 0.8 * step / (STEPS - 1.0)
var r_near := 110.0
var r_mid := 250.0
var last := Vector3(INF, 0, INF)
var task := -1
var out: Array[PackedFloat32Array] = []
var grass: MultiMeshInstance3D
var grass_out := PackedFloat32Array()
# standing crops: the ground picture says by its alpha what grows (fields.py, landuse.py)
const CROP := {253: 3, 251: 3, 245: 3, 249: 10, 247: 11, 243: 12}      # cereals among the grass; maize, sunflower, reed with models of their own
var crops: Array[MultiMeshInstance3D] = []      # maize, sunflower, reed, clump of each for farther away
var crop_out := [PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]
var clump_out := PackedFloat32Array()
var clump_at := Vector3(INF, 0, INF)
var grass_task := -1
var ground_at: Callable      # CityTiles.ground_at
var height: Callable
var grass_at := Vector3(INF, 0, INF)
var grass_r := 42.0


func add(k: String, t: Dictionary) -> void: news.push_back([k, t])
func remove(k: String) -> void: news.push_back([k, null])
func _take() -> void:
	if news.is_empty(): return
	for e: Array in news:
		if e[1] != null: tiles[e[0]] = e[1]
		else: tiles.erase(e[0])
	news.clear(); last = Vector3(INF, 0, INF); grass_at = last      # the grass, too: it stands taller round the trunks


func setup(res: Resource, h: Callable, g: Callable) -> void:
	ground_at = g; cell = res.get_meta("cell"); height = h; var models: Array = res.get_meta("models"); var n := TreeKit.count()
	mat = load("res://assets/budapest/tree.tres"); mid_mat = mat.duplicate(); mid_mat.set_shader_parameter("lod", 1.0)
	for i in STEPS:
		var f: ShaderMaterial = load("res://assets/budapest/tree_far.tres"); if i > 0: f = f.duplicate(); f.set_shader_parameter("grow", sqrt(1.0 / keep_of(i)))
		fars.push_back(f)
	# One model for all trees that are not pictures, the light one with 340 triangles (looks as good as the full one with 2,600). The near ring is still a ring of its own, because its trees cast shadows as models.
	for i in n * 5:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = models[1][i % n]; Stream.fixed(mm); mms.push_back(mm)
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = mat if i < n else mid_mat; add_child(mi); nodes.push_back(mi)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for i in n:      # near trees throw the shadow of the middle model: 340 triangles for 2,600 in each of four shadow maps, 1 ms, and the shadow looks the same
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = models[1][i]; Stream.fixed(mm); shade_mms.push_back(mm)
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = mat; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; add_child(mi); shades.push_back(mi)
	grass = MultiMeshInstance3D.new(); grass.multimesh = MultiMesh.new(); grass.multimesh.transform_format = MultiMesh.TRANSFORM_3D; grass.multimesh.use_custom_data = true; Stream.fixed(grass.multimesh)
	grass.multimesh.mesh = _tuft(); grass.material_override = load("res://assets/budapest/grass.tres"); grass.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	Stream.holder(grass); add_child(grass)
	for m: Mesh in [_maize(), _sunflower(), _reed(), _clump()]:
		var c := MultiMeshInstance3D.new(); c.multimesh = MultiMesh.new(); c.multimesh.transform_format = MultiMesh.TRANSFORM_3D; c.multimesh.use_custom_data = true; Stream.fixed(c.multimesh); c.multimesh.mesh = m
		c.material_override = load("res://assets/budapest/crop.tres"); c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; Stream.holder(c); add_child(c); crops.push_back(c)


## Distant forest: a chunk 2 km away does not need every tree. Fewer are drawn and each covers more ground.
var far: Array = []
func _thin(cam: Vector3) -> void:
	for e: Array in far:
		var d := Vector2(cam.x, cam.z).distance_to(e[1]) - 360.0; var step := clampi(roundi((1.0 - thin_from / maxf(d, 1.0)) / 0.8 * (STEPS - 1.0)), 0, STEPS - 1)
		if step == e[3]: continue
		var n := int(e[2] * keep_of(step)); e[3] = step; e[0].multimesh.visible_instance_count = n; e[0].material_override = fars[step]


var thin_from := 1000.0
func thin_now() -> void: if built_r != Vector2.ZERO: _thin(built_at)
func set_ranges(near: float, mid: float, grass_radius: float) -> void:
	if near == r_near and mid == r_mid and grass_radius == grass_r and last.x < INF: return
	r_near = near; r_mid = mid; grass_r = grass_radius; last = Vector3(INF, 0, INF); grass_at = last


## Call every frame. `now` waits for the result (photos, tests).
func update(cam: Vector3, now := false) -> void:
	if turn < 1.0: turn_to(1.0 if now or cam.distance_squared_to(built_at) > 3600.0 else turn + get_process_delta_time() / TURN)
	if task >= 0 and (now or WorkerThreadPool.is_task_completed(task)): WorkerThreadPool.wait_for_task_completion(task); task = -1; _apply()
	if now and grass_task >= 0: WorkerThreadPool.wait_for_task_completion(grass_task); grass_task = -1; grass_at = Vector3(INF, 0, INF)      # both read the tiles
	if task < 0 and (grass_task < 0 or now): _take()
	if task < 0 and cam.distance_squared_to(last) > 225.0 and (turn >= 1.0 or now):
		last = cam; task = WorkerThreadPool.add_task(_build.bind(cam, r_near, r_mid), false, "trees")
		if now: WorkerThreadPool.wait_for_task_completion(task); task = -1; _apply(); turn_to(1.0)
	if grass_task >= 0 and (now or WorkerThreadPool.is_task_completed(grass_task)):
		WorkerThreadPool.wait_for_task_completion(grass_task); grass_task = -1; Stream.give(grass.multimesh, grass_out)
		for i in 3: crops[i].visible = crop_out[i].size() > 0; Stream.give(crops[i].multimesh, crop_out[i])
		crops[3].visible = clump_out.size() > 0; Stream.give(crops[3].multimesh, clump_out.duplicate())
	elif grass_task < 0 and cam.distance_squared_to(grass_at) > 16.0: grass_at = cam; grass_task = WorkerThreadPool.add_task(_grass.bind(cam, grass_r, walls), false, "grass")


func _exit_tree() -> void:
	for t: int in [task, grass_task]:
		if t >= 0: WorkerThreadPool.wait_for_task_completion(t)
	task = -1; grass_task = -1


## A tree that changes between full model, middle model and picture dissolves from one into the other: the shaders know the rings as they were and as they are, turn = 0..1.
const TURN := 0.35      # seconds
var turn := 1.0; var was_at: Vector3; var was_r: Vector2
func turn_to(t: float) -> void:
	turn = minf(t, 1.0)
	for x: ShaderMaterial in [mat, mid_mat] + fars: x.set_shader_parameter("turn", turn)


func _apply() -> void:
	for x: ShaderMaterial in [mat, mid_mat] + fars: x.set_shader_parameter("cam_pos", built_at); x.set_shader_parameter("ranges", built_r); x.set_shader_parameter("cam_was", was_at); x.set_shader_parameter("ranges_was", was_r)
	turn_to(0.0 if was_r.x > 0.0 else 1.0)
	_thin(built_at)
	if crowns:
		walls = squares
		if crown_tex: crown_tex.update(crowns); land_tex.update(land)
		else:
			crown_tex = ImageTexture.create_from_image(crowns); land_tex = ImageTexture.create_from_image(land); RenderingServer.global_shader_parameter_set("crown_map", crown_tex); RenderingServer.global_shader_parameter_set("crown_land", land_tex)
			var all := _png("res://city/sky/far.png")
			if all: var q: Array = JSON.parse_string(FileAccess.get_file_as_string("res://city/sky/info.json")).rect; crown_far = ImageTexture.create_from_image(all); RenderingServer.global_shader_parameter_set("crown_far", crown_far); RenderingServer.global_shader_parameter_set("crown_rect2", Vector4(q[0], q[1], 1.0 / q[2], 1.0 / q[3]))
		RenderingServer.global_shader_parameter_set("crown_rect", Vector4(crown_at.x, crown_at.y, 1.0 / (CROWN_M * CROWN_N), 0.86)); crowns = null
	for i in shades.size(): shades[i].visible = out[i].size() > 0; Stream.give(shade_mms[i], out[i].duplicate())
	for i in mms.size():
		nodes[i].visible = out[i].size() > 0; Stream.give(mms[i], out[i])
		# the true bounds: with those of the whole city the engine drew also the quarters behind the camera
		var q := i / TreeKit.count() - 1; var r := maxf(built_r.y, was_r.y + was_at.distance_to(built_at) if was_r.x > 0.0 else 0.0) / 0.88 + 12.0
		nodes[i].custom_aabb = AABB(built_at + Vector3(-r, -300.0, -r), Vector3(2.0 * r, 600.0, 2.0 * r)) if q < 0 else AABB(built_at + Vector3(-12.0 if q % 2 else -r, -300.0, -12.0 if q / 2 else -r), Vector3(r + 12.0, 600.0, r + 12.0))
	near_count = 0; perches.clear()      # for sound.gd: how green it is here, and crowns in which a bird may sit
	for v in TreeKit.count():
		if v / TreeKit.SHAPES == TreeKit.SHRUB: continue
		var b := out[v]; near_count += b.size() / 16
		for i in range(0, b.size(), 16 * maxi(1, b.size() / 128)): perches.push_back(Vector3(b[i + 3], b[i + 7] + 5.0 * b[i + 5], b[i + 11]))


var near_count := 0
var perches: Array[Vector3] = []


## Which part of the sky is hidden from the ground round the camera: by houses (squares of 1 km from skylight.py) and by crowns, soft discs laid over them.
## Read in night.gdshaderinc: sky_ground(), sky_thing(), sky_wall().
const CROWN_M := 1.25; const CROWN_N := 640; const LAND_N := 48
var crowns: Image; var land: Image; var crown_tex: ImageTexture; var land_tex: ImageTexture; var crown_far: ImageTexture; var crown_at: Vector2; var discs: Array[Image] = []; var squares := {}
static func _png(f: String) -> Image: var im := Image.new(); return im if FileAccess.file_exists(f) and im.load_png_from_buffer(FileAccess.get_file_as_bytes(f)) == OK else null
func _shade(cam: Vector3, bufs: Array[PackedFloat32Array], from: PackedInt32Array) -> void:
	if discs.is_empty():
		for r in range(1, 16):
			var m := Image.create_empty(2 * r + 1, 2 * r + 1, false, Image.FORMAT_RGBA8)
			for x in 2 * r + 1:
				for y in 2 * r + 1: var q := minf(Vector2(x - r, y - r).length() / (r + 0.5), 1.0); m.set_pixel(x, y, Color(0.18, 0.18, 0.18, 0.52 * (1.0 - smoothstep(0.15, 1.0, q))))
			discs.push_back(m)
	var im := Image.create_empty(CROWN_N, CROWN_N, false, Image.FORMAT_RGBA8); var wide := CROWN_M * CROWN_N; var o := (Vector2(cam.x, cam.z) / CROWN_M).floor() * CROWN_M - Vector2.ONE * wide / 2; var used := {}
	for x in range(floori(o.x / 1000.0), floori((o.x + wide) / 1000.0) + 1):
		for z in range(floori(o.y / 1000.0), floori((o.y + wide) / 1000.0) + 1):
			var id := Vector2i(x, z); var s: Image = squares[id] if squares.has(id) else _png("res://city/sky/%d_%d.png" % [x, z]); used[id] = s
			if s == null: continue
			if s.get_width() < 800: s.convert(Image.FORMAT_RGBA8); s.resize(800, 800, Image.INTERPOLATE_BILINEAR)
			im.blit_rect(s, Rect2i(0, 0, 800, 800), Vector2i(roundi((x * 1000.0 - o.x) / CROWN_M), roundi((z * 1000.0 - o.y) / CROWN_M)))
	squares = used
	for e in from.size() / 2:
		var buf := bufs[from[e * 2]]; var i := from[e * 2 + 1]
		if int(buf[i + 12] + 0.5) / TreeKit.SHAPES == TreeKit.SHRUB: continue
		var r := clampi(roundi(buf[i + 14] * Vector2(buf[i], buf[i + 8]).length() * 1.2 / CROWN_M), 1, 15)
		im.blend_rect(discs[r - 1], Rect2i(0, 0, 2 * r + 1, 2 * r + 1), Vector2i(roundi((buf[i + 3] - o.x) / CROWN_M) - r, roundi((buf[i + 11] - o.y) / CROWN_M) - r))
	var l := Image.create_empty(LAND_N, LAND_N, false, Image.FORMAT_RH)
	for x in LAND_N:
		for y in LAND_N: l.set_pixel(x, y, Color(height.call(o.x + (x + 0.5) * wide / LAND_N, o.y + (y + 0.5) * wide / LAND_N), 0, 0))
	land = l; crowns = im; crown_at = o


var built_at: Vector3
var built_r: Vector2
func _build(cam: Vector3, near: float, mid: float) -> void:
	was_at = built_at; was_r = built_r if built_at.distance_squared_to(cam) < 3600.0 else Vector2.ZERO; built_at = cam; var n := TreeKit.count(); out.clear()
	for i in mms.size(): out.push_back(PackedFloat32Array())
	var reach := maxf(mid, was_r.y + was_at.distance_to(cam) if was_r.y > 0.0 else 0.0) / 0.88; var k := int(ceil(reach / cell)); var c := Vector2i(floori(cam.x / cell), floori(cam.z / cell))
	var bufs: Array[PackedFloat32Array] = []; var from := PackedInt32Array(); var dist := PackedFloat32Array(); var old := PackedFloat32Array(); var sorted := PackedFloat32Array()
	for x in range(c.x - k, c.x + k + 1):
		for z in range(c.y - k, c.y + k + 1):
			for t: Dictionary in tiles.values():
				if not t.has(Vector2i(x, z)): continue
				var buf: PackedFloat32Array = t[Vector2i(x, z)]; bufs.push_back(buf)
				for i in range(0, buf.size(), 16):
					var p := Vector3(buf[i + 3], buf[i + 7], buf[i + 11]); var ph := 0.88 + 0.24 * fposmod(buf[i + 15] * 7.3, 1.0); var d := cam.distance_to(p) * ph; var w := was_at.distance_to(p) * ph      # = tree_dist() in the shaders
					if d > mid + 0.5 and w > was_r.y + 0.5: continue
					from.push_back(bufs.size() - 1); from.push_back(i); dist.push_back(d); old.push_back(w)
					if d < mid + 0.5 and int(buf[i + 12] + 0.5) / TreeKit.SHAPES != TreeKit.SHRUB: sorted.push_back(d)
	# in a wood the rings are narrower: only so many trees as full and as middle models
	sorted.sort(); var most_near := int(near * 2.5); var most_mid := int(mid * 8.5)
	if sorted.size() > most_near: near = clampf(sorted[most_near], near * 0.45, near)
	if sorted.size() > most_mid: mid = clampf(sorted[most_mid], mid * 0.55, mid)
	built_r = Vector2(near, mid); _shade(cam, bufs, from); _scrub(cam, near, mid, n)
	for e in dist.size():
		var d := dist[e]; var w := old[e]; var full := d < near + 0.5 or w < was_r.x + 0.5; var half := d > near - 0.5 and d < mid + 0.5 or w > was_r.x - 0.5 and w < was_r.y + 0.5
		if not full and not half: continue
		var buf := bufs[from[e * 2]]; var i := from[e * 2 + 1]; var v := int(buf[i + 12] + 0.5); var row := buf.slice(i, i + 16)
		if full: out[v].append_array(row)
		if half: out[n * (1 + int(buf[i + 3] > cam.x) + 2 * int(buf[i + 11] > cam.z)) + v].append_array(row)


## Bushes of scrub land (alpha 239, landuse.py) and the few under the trees of a wood: too many to be stored, so they grow round the camera.
var thicket: FastNoiseLite
func _scrub(cam: Vector3, near: float, mid: float, n: int) -> void:
	const G := 3.1; var reach := minf(mid, 240.0) * 0.86
	if cam.y - height.call(cam.x, cam.z) > reach: return
	var pic: Array = ground_at.call(cam.x, cam.z); var im: Image = pic[0]; var rect: Vector4 = pic[1]; var iw := im.get_width(); var ih := im.get_height(); var k := int(reach / G); var bx := floori(cam.x / G); var bz := floori(cam.z / G)
	if thicket == null: thicket = FastNoiseLite.new(); thicket.seed = 7; thicket.frequency = 0.045; thicket.fractal_octaves = 2
	for i in range(bx - k, bx + k + 1):
		for j in range(bz - k, bz + k + 1):
			var h := fposmod(sin(i * 12.9898 + j * 78.233) * 43758.5453, 1.0); var h2 := fposmod(h * 91.7, 1.0); var x := (i + h2) * G; var z := (j + fposmod(h * 37.3, 1.0)) * G; var flat := Vector2(x - cam.x, z - cam.z).length()
			if flat > reach or h > 1.15 - 0.75 * flat / reach: continue
			var px := int((x - rect.x) / rect.z * iw); var py := int((z - rect.y) / rect.w * ih)
			if px < 1 or py < 1 or px >= iw - 1 or py >= ih - 1: continue
			var g := im.get_pixel(px, py); var wood := g.a8 == 255 and g.g < 0.42 and g.g - maxf(g.r, g.b) > 0.05
			if g.a8 != 239 and not wood: continue
			if h > (0.10 + 0.95 * smoothstep(-0.10, 0.28, thicket.get_noise_2d(x, z)) if not wood else 0.34 * smoothstep(0.05, 0.40, thicket.get_noise_2d(x, z))): continue
			var clear := true
			for q: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				var o := im.get_pixel(px + q.x, py + q.y)
				if o.a8 != g.a8 or absf(o.g - g.g) > 0.06: clear = false; break
			if not clear: continue
			for f: Array in pic[2]: if (f[0] as Rect2).has_point(Vector2(x, z)): clear = false      # these places have bushes of their own
			if not clear: continue
			var y: float = height.call(x, z); var d := cam.distance_to(Vector3(x, y, z)) * (0.88 + 0.24 * fposmod(h2 * 7.3, 1.0))
			if d > mid + 0.5: continue
			var w := was_at.distance_to(Vector3(x, y, z)) * (0.88 + 0.24 * fposmod(h2 * 7.3, 1.0))
			var s := (0.75 + 1.05 * h2 * h2 + 0.25 * flat / reach) * (0.75 if wood else 1.0); var a := h * 50.0; var c := cos(a) * s; var q_ := sin(a) * s; var v := TreeKit.SHRUB * TreeKit.SHAPES + int(h2 * 2.999)
			var row := PackedFloat32Array([c, 0.0, q_, x, 0.0, s * (0.85 + 0.35 * h), 0.0, y - 0.1, -q_, 0.0, c, z, float(v), h, TreeKit.extent(v), (int(h2 * 4.99) + 0.48 + 0.5 * fposmod(h2 * 17.0, 1.0)) / 5.3])      # the last: none of the evergreen ones (tree_common.gdshaderinc)
			if d < near + 0.5 or w < was_r.x + 0.5: out[v].append_array(row)
			if d > near - 0.5 or w > was_r.x - 0.5 and w < was_r.y + 0.5: out[n * (1 + int(x > cam.x) + 2 * int(z > cam.z)) + v].append_array(row)


var walls := {}      # = squares, for the other thread
func _by_wall(sq: Dictionary, x: float, z: float) -> float:      # 0..1: how close a house stands, from the map of hidden sky
	var im: Image = sq.get(Vector2i(floori(x / 1000.0), floori(z / 1000.0))); if im == null: return 0.0
	return smoothstep(0.34, 0.46, im.get_pixel(clampi(int(fposmod(x, 1000.0) * 0.8), 0, 799), clampi(int(fposmod(z, 1000.0) * 0.8), 0, 799)).a)


func _grass(cam: Vector3, r: float, sq: Dictionary) -> void:
	grass_out = PackedFloat32Array(); crop_out = [PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]; var pic: Array = ground_at.call(cam.x, cam.z); _clumps(cam, pic, r); var ground_img: Image = pic[0]; var rect: Vector4 = pic[1]; var iw := ground_img.get_width(); var ih := ground_img.get_height()
	if r <= 0.0 or cam.y - height.call(cam.x, cam.z) > 30.0: return
	var n := int(r / GCELL); var bx := int(cam.x / GCELL); var bz := int(cam.z / GCELL)
	for i in range(-n, n + 1):
		for j in range(-n, n + 1):
			var gx := bx + i; var gz := bz + j; var h := fposmod(sin(gx * 12.9898 + gz * 78.233) * 43758.5453, 1.0); var h2 := fposmod(h * 91.7, 1.0)
			var x := (gx + h) * GCELL; var z := (gz + h2) * GCELL; var d := Vector2(x - cam.x, z - cam.z).length()
			if d > r or h > 1.25 - d / r: continue
			var px := int((x - rect.x) / rect.z * iw); var py := int((z - rect.y) / rect.w * ih)
			if px < 0 or py < 0 or px >= iw or py >= ih: continue
			var g := ground_img.get_pixel(px, py)
			var fine := false
			for f: Array in pic[2]:
				var hr: Vector4 = f[4]; var hi: Image = f[3]; var hu := (x - hr.x) / hr.z; var hv := (z - hr.y) / hr.w
				if hu > 0.0 and hv > 0.0 and hu < 1.0 and hv < 1.0: fine = true; g = hi.get_pixel(int(hu * hi.get_width()), int(hv * hi.get_height()))
			var crop := 0 if fine else _crop(ground_img, px, py)      # hand-made ground has no fields, its alpha only fades it out
			if crop:
				var tall := crop >= 10; var row := absi(gx) % 2; var many := 2 if crop == 10 and row == 0 else 0 if crop == 10 else 1      # maize in rows 84 cm apart
				for k in many:
					var px_ := x if not tall or crop == 12 else (gx + 0.5 + 0.16 * (h - 0.5)) * GCELL; var pz_ := z if crop != 10 else (gz + 0.25 + 0.5 * k + 0.1 * h2) * GCELL
					var s_ := (0.86 + 0.24 * fposmod(h2 + 0.37 * k, 1.0)); var a_ := (h + 0.31 * k) * TAU if crop != 11 else (h - 0.5) * 0.7; var c_ := cos(a_) * s_; var n_ := sin(a_) * s_
					var to: PackedFloat32Array = crop_out[crop - 10] if tall else grass_out
					to.append_array([c_, 0.0, n_, px_, 0.0, s_, 0.0, height.call(px_, pz_) - 0.02, -n_, 0.0, c_, pz_, h, h2, float(crop - 10) if tall else g.g, 0.0 if tall else float(crop)])
					if tall: crop_out[crop - 10] = to
					else: grass_out = to
				continue
			if g.a < 0.9 or g.a8 == 254 or g.g - maxf(g.r, g.b) < 0.05: continue      # 254: on or right beside paving (bare.py)
			var ex := clampi(int((x + (1.3 if h > 0.5 else -1.3) - rect.x) / rect.z * iw), 0, iw - 1); var ez := clampi(int((z + (1.3 if h2 > 0.5 else -1.3) - rect.y) / rect.w * ih), 0, ih - 1); var e := ground_img.get_pixel(ex, ez)
			if not fine and e.g - maxf(e.r, e.b) < 0.05: continue      # thinner towards paving, whose edge the picture knows only to 2 m
			var s := (0.5 + 0.6 * h2) * (0.7 if g.g > 0.45 else 1.1) * (1.0 + 0.75 * _by_wall(sq, x, z) * float(g.g > 0.42)); var a := h * TAU; var cx := cos(a) * s; var sx := sin(a) * s
			grass_out.append_array([cx, 0.0, sx, x, 0.0, s, 0.0, height.call(x, z) - 0.02, -sx, 0.0, cx, z, h, h2, g.g, 0.0 if g.g > 0.42 or (h2 > 0.80 and h2 < 0.985) else (1.0 if h2 >= 0.985 else 2.0)])      # 0 grass, 1 fern, 2 fallen leaves (woods)
	var k := int(ceil(r / cell)); var cc := Vector2i(floori(cam.x / cell), floori(cam.z / cell))      # no mower reaches the foot of a trunk: the grass stands taller there
	for cx in range(cc.x - k, cc.x + k + 1):
		for cz in range(cc.y - k, cc.y + k + 1):
			for t: Dictionary in tiles.values():
				if not t.has(Vector2i(cx, cz)): continue
				var buf: PackedFloat32Array = t[Vector2i(cx, cz)]
				for i in range(0, buf.size(), 16):
					var tx := buf[i + 3]; var tz := buf[i + 11]; var sp := int(buf[i + 12] + 0.5) / TreeKit.SHAPES
					if Vector2(tx - cam.x, tz - cam.z).length() > r * 0.8 or sp == TreeKit.SHRUB: continue
					var g := ground_img.get_pixel(clampi(int((tx - rect.x) / rect.z * iw), 0, iw - 1), clampi(int((tz - rect.y) / rect.w * ih), 0, ih - 1))
					if g.a < 0.9 or g.a8 == 254 or g.g - maxf(g.r, g.b) < 0.05 or g.g <= 0.42: continue
					var rad: float = TreeKit.SPECIES[sp][5] * 1.45 * Vector2(buf[i], buf[i + 2]).length() + 0.05
					for q in 9:
						var h := fposmod(buf[i + 13] * 31.7 + q * 0.618, 1.0); var a := (q + h) * TAU / 9.0; var x := tx + cos(a) * rad; var z := tz + sin(a) * rad; var s := 0.55 + 0.5 * h; var c := cos(a * 3.0) * s; var n_ := sin(a * 3.0) * s
						grass_out.append_array([c * 0.7, 0.0, n_ * 0.7, x, 0.0, s, 0.0, height.call(x, z) - 0.02, -n_ * 0.7, 0.0, c * 0.7, z, h * 0.5, h, g.g, 0.0])


## What is sown at this pixel. A single pixel of such a number is only the soft edge of something else.
static func _crop(im: Image, px: int, py: int) -> int:
	var a := im.get_pixel(px, py).a8; var kind: int = CROP.get(a, 0)
	if kind == 0: return 0
	var same := 0
	for o: Vector2i in [Vector2i(-1, 0), Vector2i(1, 0), Vector2i(0, -1), Vector2i(0, 1)]: same += int(im.get_pixel(clampi(px + o.x, 0, im.get_width() - 1), clampi(py + o.y, 0, im.get_height() - 1)).a8 == a)
	return kind if same >= 2 else 0


## Farther away one clump stands for a few square metres of tall crop.
func _clumps(cam: Vector3, pic: Array, r: float) -> void:
	if r <= 0.0 or cam.y - height.call(cam.x, cam.z) > 90.0: clump_out = PackedFloat32Array(); clump_at = Vector3(INF, 0, INF); return
	if cam.distance_squared_to(clump_at) < 100.0: return
	clump_at = cam; clump_out = PackedFloat32Array(); var im: Image = pic[0]; var rect: Vector4 = pic[1]; var iw := im.get_width(); var ih := im.get_height(); const G := 2.4; var n := int(180.0 / G); var bx := floori(cam.x / G); var bz := floori(cam.z / G)
	for i in range(bx - n, bx + n + 1):
		for j in range(bz - n, bz + n + 1):
			var px := int((i * G - rect.x) / rect.z * iw); var py := int((j * G - rect.y) / rect.w * ih)
			if px < 0 or py < 0 or px >= iw or py >= ih: continue
			var a8 := im.get_pixel(px, py).a8
			if a8 != 249 and a8 != 247 and a8 != 243 or _crop(im, px, py) == 0: continue
			var h := fposmod(sin(i * 12.9898 + j * 78.233) * 43758.5453, 1.0); var h2 := fposmod(h * 91.7, 1.0); var x := (i + 0.35 * (h - 0.5)) * G; var z := (j + 0.35 * (h2 - 0.5)) * G; var a := h * TAU; var s := 0.9 + 0.2 * h2; var c := cos(a) * s; var q := sin(a) * s
			clump_out.append_array([c, 0.0, q, x, 0.0, s, 0.0, height.call(x, z) - 0.05, -q, 0.0, c, z, h, h2, float(CROP[a8] - 10), 1.0])


static func _v(s: SurfaceTool, p: Vector3, tall: float, part := 0.0) -> void: s.set_normal(Vector3(p.x, 0.3, p.z).normalized()); s.set_uv(Vector2(0, clampf(p.y / tall, 0.0, 1.0))); s.set_color(Color(part, 0, 0)); s.add_vertex(p)
static func _tri(s: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, tall: float, part := 0.0) -> void: _v(s, a, tall, part); _v(s, b, tall, part); _v(s, c, tall, part)
static func _stalk(s: SurfaceTool, top: float, w: float, tall: float) -> void:
	for d: Vector3 in [Vector3(w, 0, 0), Vector3(0, 0, w)]: _tri(s, -d, d, Vector3(0, top, 0) + d * 0.4, tall); _tri(s, -d, Vector3(0, top, 0) + d * 0.4, Vector3(0, top, 0) - d * 0.4, tall)
func _maize() -> Mesh:
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); const T := 2.35; _stalk(s, 2.1, 0.018, T)
	for i in 9:      # leaves left and right in turn, arched
		var y := 0.30 + i * 0.20; var a := (i % 2) * PI + (i * 7 % 5 - 2) * 0.16; var o := Vector3(cos(a), 0, sin(a)); var w := Vector3(-o.z, 0, o.x); var L := 0.62 if i > 0 and i < 7 else 0.42; var b := Vector3(0, y, 0); var m := b + o * L * 0.5 + Vector3(0, 0.26, 0); var e := b + o * L + Vector3(0, 0.02 + 0.03 * (i % 3), 0)
		_tri(s, b - w * 0.02, b + w * 0.02, m + w * 0.045, T); _tri(s, b - w * 0.02, m + w * 0.045, m - w * 0.045, T); _tri(s, m - w * 0.045, m + w * 0.045, e, T)
	for i in 4: var a := i * 1.7; _tri(s, Vector3(0, 2.02, 0), Vector3(0.02, 2.05, 0.01), Vector3(cos(a) * 0.12, 2.34, sin(a) * 0.12), T, 0.5)
	return s.commit()
func _sunflower() -> Mesh:
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); const T := 1.75; _stalk(s, 1.6, 0.017, T)
	for i in 9:
		var y := 0.35 + i * 0.13; var a := i * 2.4; var o := Vector3(cos(a), 0, sin(a)); var w := Vector3(-o.z, 0, o.x); var b := Vector3(0, y, 0); var m := b + o * 0.16 + Vector3(0, 0.05, 0); var e := b + o * 0.34 - Vector3(0, 0.05, 0)
		_tri(s, b, m + w * 0.12, e, T); _tri(s, b, e, m - w * 0.12, T)
	var c := Vector3(0.09, 1.62, 0); var x := Vector3(0, 0, 1); var u := Vector3(0.45, 0.9, 0).normalized()      # the head nods to the east
	for i in 9:
		var p := x * cos(TAU * i / 9.0) + u * sin(TAU * i / 9.0); var q := x * cos(TAU * (i + 1) / 9.0) + u * sin(TAU * (i + 1) / 9.0)
		_tri(s, c, c + p * 0.095, c + q * 0.095, T, 1.0); _tri(s, c + p * 0.09, c + q * 0.09, c + (p + q) * 0.10 + Vector3(0.02, 0, 0), T, 0.5)
	return s.commit()
func _reed() -> Mesh:
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); const T := 2.7; var g := RandomNumberGenerator.new(); g.seed = 5
	for i in 7:
		var b := Vector3(g.randf_range(-0.24, 0.24), 0, g.randf_range(-0.24, 0.24)); var y := g.randf_range(1.9, 2.6); var e := b + Vector3(g.randf_range(-0.12, 0.12), y, g.randf_range(-0.12, 0.12)); var a := g.randf() * TAU; var w := Vector3(cos(a), 0, sin(a)) * 0.006
		_tri(s, b - w, b + w, e, T)
		for k in 3: var m := b.lerp(e, 0.35 + 0.2 * k); var f := a + k * 2.2; var o := Vector3(cos(f), 0, sin(f)); var h := Vector3(0, 0.011, 0); var n := m + o * 0.20 + Vector3(0, 0.13 - 0.03 * k, 0); _tri(s, m - h, m + h, n + h, T); _tri(s, m - h, n + h, n - h, T); _tri(s, n - h, n + h, m + o * 0.46 + Vector3(0, 0.19 - 0.07 * k, 0), T)
		var u := Vector3(0, 1, 0); _tri(s, e - u * 0.22, e - u * 0.02 + w * 4.0, e + u * 0.13 + w * 2.0, T, 0.5); _tri(s, e - u * 0.22, e + u * 0.13 + w * 2.0, e - u * 0.04 - w * 2.5, T, 0.5)
	return s.commit()
func _clump() -> Mesh:      # three crossed sheets; the shader cuts the plants out of them
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); const T := 2.35
	for k in 3:
		var a := k * PI / 3.0 + 0.2; var d := Vector3(cos(a), 0, sin(a)); var n := Vector3(-d.z, 0, d.x); var o := n * (0.35 * (k - 1))
		for q: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]: s.set_normal(n); s.set_uv(Vector2(q.x + k, q.y)); s.set_color(Color(0, 0, 0)); s.add_vertex(o + d * (q.x - 0.5) * 3.0 + Vector3(0, q.y * T, 0))
	return s.commit()


## Twelve bent blades. The mesh holds only their middle lines; the shader gives each kind of plant its own width along NORMAL (UV.x = side, UV.y = height, COLOR.r = chance of the blade).
func _tuft() -> Mesh:
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); var r := RandomNumberGenerator.new(); r.seed = 2
	for i in 12:
		var a := r.randf() * TAU; var o := Vector3(r.randf_range(-0.2, 0.2), 0, r.randf_range(-0.2, 0.2)); var d := Vector3(cos(a), 0, sin(a)); var out_ := Vector3(-d.z, 0, d.x) * r.randf_range(0.05, 0.17); var y := r.randf_range(0.15, 0.33); var lot := r.randf()
		var m := o + out_ * 0.34 + Vector3(0, y * 0.68, 0); var e := o + out_ + Vector3(0, y, 0)
		for v: Array in [[o, -1.0, 0.0], [m, -1.0, 0.6], [o, 1.0, 0.0], [o, 1.0, 0.0], [m, -1.0, 0.6], [m, 1.0, 0.6], [m, -1.0, 0.6], [e, 0.0, 1.0], [m, 1.0, 0.6]]:
			s.set_normal(d); s.set_uv(Vector2(v[1], v[2])); s.set_color(Color(lot, 0, 0)); s.add_vertex(v[0])
	return s.commit()
