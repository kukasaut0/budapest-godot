## Real 3D facade ornament near the camera: window surrounds, sills, pediments, cornice brackets, balconies,
## gateways, shop piers, awnings and downpipes. Window positions come from FacadeGrid.window_cells, the same
## source the shader paints from, so the 3D frames sit on the painted windows. Built on a worker thread.
class_name FacadeDetail
extends Node3D

const STRIDE := 16         # ax az bx bz u0 v0 v1 base code seed slot nb r g b historic
const CELL := 60.0
enum { BOX, PEDIMENT, RAIL, BRACKET, AWNING, ARCH, FARBOX, PLANT, COUNT }      # FARBOX: boxes on houses further off, without a shadow
const CAP := [90000, 5000, 5000, 16000, 2500, 1500, 90000, 1500]
const SHADE := 80.0
var radius := 190.0
var walls: PackedFloat32Array      # of the tile being worked on, as spans
var tiles := {}            # name -> [records, spans, cell -> records], see _wall_records in bake_city.gd
var news := []             # [name, tile or null], taken over between two builds
var mms: Array[MultiMesh] = []
var mat: ShaderMaterial
var last := Vector3(INF, 0, INF)
var task := -1
var out: Array[PackedFloat32Array] = []
var stats := {}
## Castle Hill, seen from above: listed houses, no air conditioners on the walls.
## Andrássy út and Kodály körönd: world heritage, none there either.
const ANDRASSY: PackedVector2Array = [Vector2(-62, -237), Vector2(1648, -1937), Vector2(1712, -1873), Vector2(2, -173)]; const ROUND := Vector2(1128, -1356)
const CASTLE: PackedVector2Array = [Vector2(-2140, -790), Vector2(-1960, -880), Vector2(-1830, -870), Vector2(-1610, -830), Vector2(-1500, -560), Vector2(-1370, -230), Vector2(-1210, -10), Vector2(-1010, 190), Vector2(-1000, 390), Vector2(-1100, 370), Vector2(-1240, 230), Vector2(-1360, 120), Vector2(-1480, -110), Vector2(-1700, -310), Vector2(-1960, -520)]
const SHOP_TOP := 3.24      # shops.py: upper edge of the sign over the door
var spans := {}      # wall record -> stretches taken by real shopfronts, see bake_city.gd


func add(k: String, t: Array) -> void: news.push_back([k, t])
func remove(k: String) -> void: news.push_back([k, null])
func _take() -> void:
	if news.is_empty(): return
	for e: Array in news:
		if e[1]: tiles[e[0]] = e[1]
		else: tiles.erase(e[0])
	news.clear(); last = Vector3(INF, 0, INF)


func setup() -> void:
	mat = load("res://assets/budapest/trim.tres")
	for m: Mesh in [_box(), _pediment(), _rail(), _bracket(), _awning(), _arch(), _box(), _plant()]:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.mesh = m; Stream.fixed(mm)
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = mat; Stream.holder(mi)
		mi.gi_mode = GeometryInstance3D.GI_MODE_DYNAMIC; add_child(mi); mms.push_back(mm)
	(get_child(FARBOX) as MultiMeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## From higher up no moulding is within reach of the first shadow map (80 m), the only one they are drawn into: 2.5 million triangles for nothing.
var _casts := true
func cast(on: bool) -> void:
	if on == _casts: return
	_casts = on
	for i in COUNT: if i != FARBOX: (get_child(i) as MultiMeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if on else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## Above the roofs 160 m are enough: 1.4 to 2.8 ms, same picture; at 130 m balconies are missed.
var full_r := 210.0; var above := false
func from_above(on: bool) -> void:
	if on != above: above = on; set_radius(full_r)


func set_radius(r: float) -> void:
	full_r = r; r = minf(r, 160.0) if above else r
	if r == radius and last.x < INF: return      # working all of it out again takes a long frame
	radius = r; mat.set_shader_parameter("fade_end", r); last = Vector3(INF, 0, INF)


## Call every frame; rebuilds after 15 m of movement. `now` waits for the result (photos, tests).
func update(cam: Vector3, now := false) -> void:
	if task >= 0 and (now or WorkerThreadPool.is_task_completed(task)):
		WorkerThreadPool.wait_for_task_completion(task); task = -1; todo = COUNT
	if todo > 0:      # one kind of ornament per frame
		_apply(now)
		if not now: return
	if task < 0: _take()
	if task < 0 and cam.distance_squared_to(last) > 225.0:
		last = cam; task = WorkerThreadPool.add_task(_build.bind(cam), false, "facade detail")
		if now: WorkerThreadPool.wait_for_task_completion(task); task = -1; todo = COUNT; _apply(true)


## Do houses keep the sun from this place? Follows the ray over at most 140 m of the walls that are known round the camera.
func shaded(p: Vector3, sun: Vector3) -> bool:
	var flat := Vector2(sun.x, sun.z).length()
	if sun.y <= 0.0: return true
	if flat < 0.05: return false
	var dir := Vector2(sun.x, sun.z) / flat; var a := Vector2(p.x, p.z); var climb := sun.y / flat; var far := a + dir * 140.0; var seen := {}
	for s in range(0, 8):
		var k := Vector2i(((a + dir * (s * 20.0)) / CELL).floor())
		if seen.has(k): continue
		seen[k] = true
		for t: Array in tiles.values():
			var w: PackedFloat32Array = t[0]
			for i: int in (t[2] as Dictionary).get(k, []):
				var x: Variant = Geometry2D.segment_intersects_segment(a, far, Vector2(w[i], w[i + 1]), Vector2(w[i + 2], w[i + 3]))
				if x != null and w[i + 7] + w[i + 6] > p.y + a.distance_to(x) * climb and w[i + 7] + w[i + 5] < p.y + a.distance_to(x) * climb + 2.0: return true
	return false


func _exit_tree() -> void:
	if task >= 0: WorkerThreadPool.wait_for_task_completion(task); task = -1


var todo := 0
func _apply(all: bool) -> void:
	while todo > 0:
		todo -= 1; stats[todo] = out[todo].size() / 16; Stream.give(mms[todo], out[todo])
		if not all and stats[todo] > 0: return


func _build(cam: Vector3) -> void:
	out.clear()
	for i in COUNT: out.push_back(PackedFloat32Array())
	var c := Vector2(cam.x, cam.z); var reach := int(ceil(radius / CELL)); var k0 := Vector2i(floori(cam.x / CELL), floori(cam.z / CELL)); var near := []
	for x in range(-reach, reach + 1):
		for z in range(-reach, reach + 1):
			for t: Array in tiles.values():
				var g: Dictionary = t[2]; var k := k0 + Vector2i(x, z); walls = t[0]
				if not g.has(k): continue
				for i: int in g[k]:
					var a := Vector2(walls[i], walls[i + 1]); var b := Vector2(walls[i + 2], walls[i + 3]); var d := Geometry2D.get_closest_point_to_segment(c, a, b).distance_to(c)
					var h := cam.y - walls[i + 7] - walls[i + 6]; d = Vector2(d, maxf(h, 0.0)).length()
					if d < radius: near.push_back([d, i, t])
	near.sort_custom(func(p: Array, q: Array) -> bool: return p[0] < q[0])     # nearest first, so the caps cut the far end
	for e: Array in near: walls = e[2][0]; spans = e[2][1]; at = e[0]; _wall(e[1], e[0])


var at := 0.0      # distance of the wall being worked on
func _put(kind: int, p: Vector3, x: Vector3, y: Vector3, z: Vector3, col: Color) -> void:
	if kind == BOX and at > SHADE:
		kind = FARBOX
		if out[BOX].size() + out[FARBOX].size() >= CAP[BOX] * 16: return
	if out[kind].size() >= CAP[kind] * 16: return
	out[kind].append_array([x.x, y.x, z.x, p.x, x.y, y.y, z.y, p.y, x.z, y.z, z.z, p.z, col.r, col.g, col.b, col.a])


## Which rows of windows of an old house have round heads; MIRROR of building_facade.gdshader, style 1.
static func arched(sq: int, flr: int) -> bool: var q := FacadeGrid._whash2(0, 0, sq, 31); return flr == 0 and q < 0.46 or flr == 1 and q < 0.12
## Leaves of a shrub in a tub, 1 wide and 1 high, standing on its origin.
static func _plant() -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var rng := RandomNumberGenerator.new(); rng.seed = 7
	for i in 130:
		var y := (i + 0.5) / 130.0; var t := i * 2.39996; var r := 0.5 * sqrt(maxf(1.0 - pow(y * 1.9 - 0.8, 2.0) * 0.75, 0.02)) * rng.randf_range(0.65, 1.0); var c := Vector3(cos(t) * r, y, sin(t) * r)
		var u := Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.4, 1), rng.randf_range(-1, 1)).normalized() * 0.13; var v := u.cross(Vector3(cos(t), 0.5, sin(t))).normalized() * 0.075
		for q: Vector3 in [c - u, c + v, c + u, c - u, c + u, c - v]: st.set_normal(Vector3.UP); st.add_vertex(q)
	return st.commit()
## Does this window have a roller shutter? MIRROR: roll_down in building_facade.gdshader, which paints it and its crossbars.
static func rolls(style: int, small: bool, panel: bool, bay: int, flr: int, sq: int) -> bool:
	var q := FacadeGrid._whash2(0, 0, sq, 51); var share := (0.0 if q < 0.40 else 0.92) if small else (0.0 if q < 0.28 else 0.30 if q < 0.70 else 0.55) if style == 1 else (0.10 if q < 0.30 else 0.35) if panel else (0.10 if q < 0.18 else 0.50 if q < 0.50 else 0.92) if style == 0 else (0.0 if q < 0.35 else 0.90) if style == 7 else 0.0
	return FacadeGrid._whash2(bay, flr, sq, 52) < share


static func _r(seed_q: int, salt: int) -> float: return float(FacadeGrid._pcg(seed_q * 31 + salt)) / 4294967296.0


## Windows of a wall record, as _wall draws them: used by the bake to hang plates between them.
static func openings(w: PackedFloat32Array, i: int) -> Array:
	var code := int(w[i + 8]); var style := code & 7; var shops := (code & 8) != 0; var role := (code >> BuildingArchitecture.ROLE_SHIFT) & BuildingArchitecture.ROLE_MASK
	if role == BuildingArchitecture.EdgeRole.PARTY: return []
	return FacadeGrid.window_cells(w[i + 4], Vector2(w[i + 2] - w[i], w[i + 3] - w[i + 1]).length(), w[i + 5], w[i + 6], 1.0, style, shops, (code & 16) != 0, role, w[i + 9], int(w[i + 10]), int(w[i + 11]), (code & 32) != 0, not shops and style == 0 and ((code >> 20) & 3) in [0, 3])


func _wall(i: int, dist: float) -> void:
	var w := walls; var a := Vector3(w[i], w[i + 7], w[i + 1]); var e := Vector3(w[i + 2] - w[i], 0, w[i + 3] - w[i + 1]); var l := e.length(); var d := e / l
	var n := Vector3(d.z, 0, -d.x); var v0 := w[i + 5]; var v1 := w[i + 6]; var code := int(w[i + 8]); var sd := w[i + 9]; var slot := int(w[i + 10]); var nb := int(w[i + 11])
	var col := Color(w[i + 12], w[i + 13], w[i + 14], 1.0); var hist := w[i + 15] > 0.5; var style := code & 7; var shops := (code & 8) != 0; var street := (code & 16) != 0
	var role := (code >> BuildingArchitecture.ROLE_SHIFT) & BuildingArchitecture.ROLE_MASK; var sq := int(sd * 255.0 + 0.5); var fh := RhythmTable.floor_h(slot)
	var trim := col.lightened(0.10 + 0.22 * _r(sq, 1)); trim.a = 1.0
	var red := col.get_luminance() < 0.2 and col.s > 0.62      # brick or brick red, always with dressings of pale stone
	if hist and style == 1: trim = Color(0.66, 0.62, 0.52) if red else col.lightened(0.03 + 0.08 * _r(sq, 1)) if col.get_luminance() < 0.2 else (Color(0.70, 0.66, 0.56) if _r(sq, 2) < 0.6 else trim); trim.a = 1.0      # sooty all over, or painted anew with pale dressings
	elif style == 5 or _r(sq, 2) < 0.18: trim = Color(0.56, 0.52, 0.44)      # bare limestone dressings
	var iron := Color(0.025, 0.028, 0.03, 0.0); var up := Vector3.UP; var fine := dist < radius * 0.55; var ground_wall := v0 < 0.1
	var bar := func(u: float, y: float, bw: float, bh: float, dep: float, c: Color) -> void: _put(BOX, a + d * u + up * y + n * dep * 0.5, d * bw, up * bh, n * dep, c)
	var panel := not shops and style == 0 and ((code >> 20) & 3) in [0, 3]
	var bent := nb > 0 and (w[i + 4] > 0.01 or w[i + 4] + l < nb * RhythmTable.bay_w(slot) - 0.01)      # a piece of a rounded corner
	var blind := role == BuildingArchitecture.EdgeRole.PARTY      # recorded for its door alone
	if blind: street = false; hist = false
	var cells: Array = [] if blind else FacadeGrid.window_cells(w[i + 4], l, v0, v1, 1.0, style, shops, street, role, sd, slot, nb, (code & 32) != 0, panel)
	var front := hist and role != 3 and role != 4; var kind := int(_r(sq, 3) * 4.0); var floors := int(v1 / fh)
	var mid := nb / 2; var balc_every := 0 if _r(sq, 4) > 0.55 else (3 if _r(sq, 5) > 0.5 else 0); var has_balc := front and street and floors >= 2 and _r(sq, 6) < 0.6
	var taken: PackedFloat32Array = spans.get(i, PackedFloat32Array())
	var cuts := []      # shopfronts in their order along the wall
	var gaps := []; var breaks := []      # passages through the house (city_host.gd); what interrupts a moulding: from, to, lowest, highest
	var sunk := []      # windows that the ground would cover (city_host.gd)
	for t in range(0, taken.size(), 3):
		if taken[t + 2] > 150.0: sunk.push_back(Vector3(taken[t], taken[t + 1], taken[t + 2] - 200.0))
		elif taken[t + 2] < 0.5: cuts.push_back(Vector3(taken[t], taken[t + 1], -taken[t + 2])); breaks.push_back(Vector4(taken[t], taken[t + 1], -taken[t + 2] - 0.3, SHOP_TOP - taken[t + 2]))
		elif taken[t + 2] > 50.0: gaps.push_back(Vector3(taken[t], taken[t + 1], taken[t + 2] - 100.0)); breaks.push_back(Vector4(taken[t], taken[t + 1], -99.0, taken[t + 2] - 100.15))
	cuts.sort(); breaks.sort()
	if sunk.size(): cells = cells.filter(func(c: FacadeGrid.Cell) -> bool: return not sunk.any(func(t: Vector3) -> bool: return c.u > t.x and c.u < t.y and c.y < t.z))
	var walks := []      # galleries of a yard: from, to, width
	for t in range(0, taken.size(), 3): if taken[t + 2] > 7.5 and taken[t + 2] < 50.0: walks.push_back(Vector3(taken[t], taken[t + 1], (taken[t + 2] - 8.0) * 10.0))
	var plain := walks.size() > 0 and _r(sq, 47) < 0.75; if plain: trim = col.lightened(0.03); trim.a = 1.0      # no dressings round the windows of a yard
	var doors := []; var own := -1.0      # doors.py: middle, width, kind, height of the step over the foot of the wall; on an old front the entrance is a gateway
	if ground_wall:
		for t in range(0, taken.size(), 3):
			if taken[t + 2] < 1.5 or taken[t + 2] > 7.5: continue
			var dk := int(taken[t + 2]); var du := (taken[t] + taken[t + 1]) * 0.5; var dw := taken[t + 1] - taken[t]
			if cuts.any(func(q: Vector3) -> bool: return du + dw * 0.5 > q.x and du - dw * 0.5 < q.y) or breaks.any(func(q: Vector4) -> bool: return q.z < -50.0 and du + dw * 0.5 > q.x and du - dw * 0.5 < q.y): continue
			if dk == 2 and front and l > 3.6: own = clampf(du, 1.5, l - 1.5); continue
			var near := 1.35; var at_u := du; var cover := 0.0      # over the window it would cut through, or in the staircase
			if dk == 2 and not front and style == 0:
				var core := int(FacadeGrid._whash(0, 0, sq, 6) * 6.0); var bw := RhythmTable.bay_w(slot)
				for b in range(core, nb, 6):
					if absf((b + 0.5) * bw - w[i + 4] - du) < 2.6: at_u = (b + 0.5) * bw - w[i + 4]; near = 0.0
			for c: FacadeGrid.Cell in cells: if c.flr == 0 and absf(c.u - du) < near: near = absf(c.u - du); at_u = c.u; dw = maxf(dw, minf(c.w, dw + 0.5)); cover = c.y + c.h * 0.5 + 0.05
			doors.push_back([clampf(at_u, dw * 0.5 + 0.05, maxf(l - dw * 0.5 - 0.05, dw * 0.5 + 0.05)), dw, dk, (taken[t + 2] - dk) * 10.0, cover])
	if panel and not blind: _loggias(i, sq, slot, nb, role, code, col, fine, doors, cuts, gaps + sunk)
	var gate := -1.0      # carriage gateway of an old front
	if front and ground_wall and l > 2.5:
		if street and l > 9.0:
			gate = clampf((mid + 0.5) * RhythmTable.bay_w(slot) - w[i + 4], 1.8, l - 1.8)
			if range(2, taken.size(), 3).any(func(k: int) -> bool: return taken[k] < 1.5 or taken[k] > 50.0 and taken[k] < 150.0):      # shops on this wall: the gate goes where shops.py left room for it
				gate = -1.0
				for k in range(0, taken.size(), 3):
					if taken[k + 2] > 0.5 and taken[k + 2] < 1.5: gate = (taken[k] + taken[k + 1]) * 0.5
		if own > 0.0: gate = own
	var course := func(y: float, bw: float, bh: float, dep: float) -> void:      # a moulding along the wall, broken off where a shopfront stands
		var u0 := (l - bw) * 0.5; var u1 := l - u0
		for t: Vector4 in breaks:
			if y < t.z or y > t.w: continue
			if t.x - 0.06 > u0: bar.call((u0 + t.x - 0.06) * 0.5, y, t.x - 0.06 - u0, bh, dep, trim)
			u0 = maxf(u0, t.y + 0.06)
		if u1 > u0: bar.call((u0 + u1) * 0.5, y, u1 - u0, bh, dep, trim)
	for c: FacadeGrid.Cell in cells:
		if gaps.any(func(t: Vector3) -> bool: return c.u > t.x and c.u < t.y and c.y < t.z): continue
		if gate > 0.0 and c.flr == 0 and absf(c.u - gate) < c.w * 0.5 + 1.25: continue
		if doors.size() and c.flr == 0 and doors.any(func(q: Array) -> bool: return absf(c.u - q[0]) < (c.w + q[1]) * 0.5): continue
		if cuts.size():      # behind a shopfront; what looks out over its sign is walled up
			var over := -1.0
			for t: Vector3 in cuts: if c.u + c.w * 0.5 > t.x and c.u - c.w * 0.5 < t.y and c.y - c.h * 0.5 < t.z + SHOP_TOP - 0.1 and c.y + c.h * 0.5 > t.z + 0.1: over = t.z + SHOP_TOP
			if over > 0.0:
				var top := c.y + c.h * 0.5 + 0.12; if top > over: bar.call(c.u, (top + over) * 0.5 - 0.05, c.w + 0.30, top - over + 0.10, 0.06, trim)
				continue
		var j := 0.13 if hist else 0.07; var dep := 0.09 if front else 0.05; var y0 := c.y - c.h * 0.5; var y1 := c.y + c.h * 0.5
		if y1 > v1 - 0.25: continue
		var entry := walks.size() > 0 and c.flr >= 1 and _r(sq * 5 + c.flr * 17 + c.bay, 43) < 0.50 and walks.any(func(q: Vector3) -> bool: return c.u - c.w * 0.5 > q.x and c.u + c.w * 0.5 < q.y)
		if entry:      # a flat's door onto the gallery: panels below, glass above
			var foot := c.flr * fh + 0.02; var leaf: Color = [Color(0.11, 0.055, 0.028, 0.5), Color(0.17, 0.09, 0.045, 0.5), Color(0.03, 0.055, 0.04, 0.5), Color(0.42, 0.40, 0.35, 0.5)][int(_r(sq * 3 + c.bay * 7 + c.flr, 44) * 3.99)]; var ph := y0 + 0.12 - foot
			bar.call(c.u, foot + ph * 0.5, c.w, ph, 0.07, leaf)
			for s: float in [-1.0, 1.0]: bar.call(c.u + s * (c.w + j) * 0.5, foot + (y0 - foot) * 0.5, j, y0 - foot, dep, trim)
			if fine: bar.call(c.u, foot + ph * 0.5, c.w * 0.62, ph * 0.62, 0.085, leaf.lightened(0.05)); bar.call(c.u + c.w * 0.36, y0 + 0.02, 0.04, 0.16, 0.13, Color(0.45, 0.30, 0.08, 0.0)); bar.call(c.u, foot + 0.02, c.w + 0.1, 0.03, 0.42, Color(0.10, 0.075, 0.05, 0.0) if c.bay % 2 else Color(0.09, 0.10, 0.08, 0.0))      # handle and doormat
		else: bar.call(c.u, y0 - 0.06, c.w + (0.42 if hist else 0.2), 0.11, 0.24 if hist else 0.14, trim)
		var head := style == 1 and arched(sq, c.flr); var rise := minf(c.w * 0.5, c.h * 0.45) if head else 0.0
		if head:      # frame of a round-headed window with a keystone
			for s: float in [-1.0, 1.0]: bar.call(c.u + s * (c.w + j) * 0.5, c.y - rise * 0.5, j, c.h - rise, dep, trim)
			var m := 8 if fine else 5; var rx := (c.w + j) * 0.5; var ry := rise + j * 0.5
			for k in m:
				var t0 := PI * k / m; var t1 := PI * (k + 1) / m; var q0 := Vector2(cos(t0) * rx, sin(t0) * ry); var q1 := Vector2(cos(t1) * rx, sin(t1) * ry); var along := q1 - q0; var mid_q := (q0 + q1) * 0.5; var len_q := along.length() + 0.03; along = along.normalized()
				_put(BOX, a + d * (c.u + mid_q.x) + up * (y1 - rise + mid_q.y) + n * dep * 0.5, (d * along.x + up * along.y) * len_q, (up * along.x - d * along.y) * j, n * dep, trim)
			if kind != 3: bar.call(c.u, y1 + 0.06, 0.24, 0.40, 0.17, trim)
		elif hist or fine:
			bar.call(c.u - c.w * 0.5 - j * 0.5, c.y, j, c.h, dep, trim); bar.call(c.u + c.w * 0.5 + j * 0.5, c.y, j, c.h, dep, trim); bar.call(c.u, y1 + j * 0.5, c.w + j * 2.0, j, dep, trim)
		if fine:                                                             # casement bars
			var sash := Color(0.62, 0.60, 0.55, 0.5) if _r(sq, 12) < (0.25 if plain else 0.6) else (Color(0.13, 0.075, 0.04, 0.5) if hist else Color(0.55, 0.56, 0.57, 0.5))
			var covered := not head and rolls(style, (code & 32) != 0, panel, c.bay, c.flr, sq)
			if not covered: bar.call(c.u, c.y, 0.07, c.h, 0.05, sash); bar.call(c.u, y1 - c.h * 0.28, c.w, 0.06, 0.05, sash)
			for s: float in [-1.0, 1.0] if not covered else []: bar.call(c.u + s * (c.w * 0.5 - 0.035), c.y - rise * 0.5, 0.07, c.h - rise, 0.04, sash)
			var odd := _r(sq * 13 + c.flr * 61 + c.bay, 21)
			if c.flr >= 1 and street and odd < (0.10 if hist else 0.05):       # window box with flowers
				bar.call(c.u, y0 + 0.08, c.w * 0.86, 0.17, 0.44, Color(0.16, 0.07, 0.04, 0.5)); var fc: Color = [Color(0.50, 0.03, 0.04, 0.5), Color(0.55, 0.10, 0.25, 0.5), Color(0.60, 0.55, 0.50, 0.5)][int(odd * 1000.0) % 3]
				for f in 7: _put(BOX, a + d * (c.u + (f - 3) * c.w * 0.125) + up * (y0 + 0.22 + 0.05 * (f % 2)) + n * (0.34 + 0.05 * (f % 3 - 1)), d * 0.15, up * 0.16, n * 0.15, fc if f % 3 == 1 else Color(0.05, 0.12, 0.03, 0.5))
			elif c.flr >= 1 and odd > (0.975 if street and hist else 0.90) and not Geometry2D.is_point_in_polygon(Vector2(a.x, a.z), CASTLE) and not Geometry2D.is_point_in_polygon(Vector2(a.x, a.z), ANDRASSY) and Vector2(a.x - ROUND.x, a.z - ROUND.y).length() > 95.0:    # air conditioner beside the window
				var au: float = c.u + c.w * 0.5 + 0.62
				if au + 0.45 < l: bar.call(au, y0 + 0.35, 0.80, 0.55, 0.34, Color(0.58, 0.58, 0.56, 0.5)); bar.call(au - 0.12, y0 + 0.35, 0.44, 0.44, 0.35, Color(0.07, 0.07, 0.075, 0.0)); bar.call(au + 0.34, y0 - 0.9, 0.04, 2.0, 0.05, Color(0.5, 0.5, 0.48, 0.5))
		if not front: continue
		var noble := c.flr == 1 and floors >= 2; var p := a + d * c.u + up * (y1 + j)
		if y1 + 0.75 < v1 and not head:
			if noble and kind != 3 and (kind == 0 or c.bay % 2 == 0): _put(PEDIMENT, p + up * 0.16, d * (c.w + 0.75), up * 0.42, n * 0.26, trim); bar.call(c.u, y1 + j + 0.10, c.w + 0.75, 0.12, 0.26, trim)
			elif noble or kind == 1: bar.call(c.u, y1 + j + 0.20, c.w + 0.66, 0.13, 0.27, trim); bar.call(c.u, y1 + j + 0.08, c.w + 0.40, 0.12, 0.13, trim)
			elif kind == 2 and fine: bar.call(c.u, y1 + j * 0.5 + 0.10, 0.26, 0.42, 0.17, trim)         # keystone
			if noble and fine:
				for s: float in [-1.0, 1.0]: _put(BRACKET, a + d * (c.u + s * (c.w * 0.5 + 0.16)) + up * (y1 + j + 0.02), d * 0.14, up * 0.34, n * 0.2, trim)
		var bal := has_balc and ((c.bay == mid and c.flr < mini(floors, 4)) or (balc_every > 0 and c.bay % balc_every == 1 and c.flr == 1))
		if bal and y0 - 0.5 > 0.0:
			var bw := c.w + 1.0; bar.call(c.u, y0 - 0.17, bw, 0.16, 1.0, trim)
			for s: float in [-0.36, 0.36]: _put(BRACKET, a + d * (c.u + s * bw) + up * (y0 - 0.25), d * 0.2, up * 0.6, n * 0.8, trim)
			_put(RAIL, a + d * c.u + up * (y0 - 0.09) + n * 0.95, d * bw, up * 0.95, n * 0.05, iron)
			for s: float in [-0.5, 0.5]: _put(RAIL, a + d * (c.u + s * bw * 0.99) + up * (y0 - 0.09) + n * 0.48, n * 0.95, up * 0.95, d * 0.05, iron)
		elif noble and kind == 3 and fine: bar.call(c.u, y0 - 0.36, c.w + 0.26, 0.42, 0.07, trim)     # apron panel
	if walks.size() and dist < radius * 0.9:      # stone brackets under the galleries, and flowers on some railings
		var stone_ := (Color(0.33, 0.31, 0.27).lerp(col, 0.35) * 0.92); stone_.a = 1.0
		for q: Vector3 in walks:
			var m := maxi(int((q.y - q.x) / 1.9), 1)
			for g in int((q.y - q.x) / 3.2) if ground_wall and fine else 0:      # at the foot of the wall: dustbins, tubs with plants
				var x := q.x + 1.6 + g * 3.2; var r := _r(sq * 7 + int(q.x * 3.0) * 31 + g, 46)
				if r > 0.40 or doors.any(func(e2: Array) -> bool: return absf(e2[0] - x) < e2[1] * 0.5 + 1.2) or gaps.any(func(t: Vector3) -> bool: return x > t.x - 1.2 and x < t.y + 1.2): continue
				if r < 0.15:
					for b in 1 + int(r * 60.0) % 3:
						var lid: Color = [Color(0.05, 0.055, 0.06, 0.5), Color(0.05, 0.055, 0.06, 0.5), Color(0.42, 0.30, 0.02, 0.5), Color(0.02, 0.07, 0.22, 0.5)][(int(r * 700.0) + b) % 4]; var bx := x - 0.65 + b * 0.62
						_put(BOX, a + d * bx + up * 0.52 + n * 0.42, d * 0.46, up * 0.90, n * 0.52, Color(0.045, 0.05, 0.055, 0.5)); _put(BOX, a + d * bx + up * 1.0 + n * 0.44, d * 0.52, up * 0.07, n * 0.62, lid); _put(BOX, a + d * bx + up * 0.98 + n * 0.10, d * 0.42, up * 0.05, n * 0.07, lid)
				else:
					var big_ := 0.8 + r; _put(BOX, a + d * x + up * 0.21 * big_ + n * 0.45, d * 0.42 * big_, up * 0.42 * big_, n * 0.42 * big_, Color(0.24, 0.10, 0.055, 0.5) if g % 3 else Color(0.30, 0.29, 0.27, 0.5))
					_put(PLANT, a + d * x + up * 0.40 * big_ + n * 0.45, d * 0.62 * big_, up * (0.75 + 0.6 * fposmod(r * 37.0, 1.0)) * big_, n * 0.62 * big_, Color(0.040, 0.095, 0.024, 0.5) if g % 2 else Color(0.065, 0.125, 0.032, 0.5))
			for k in range(1, int((v1 + 0.02) / fh)):
				if v1 - k * fh < 2.1: break
				for g in m + 1:
					var u := clampf(lerpf(q.x, q.y, float(g) / m), q.x + 0.12, q.y - 0.12); _put(BRACKET, a + d * u + up * (k * fh - 0.13), d * 0.13, up * 0.34, n * (q.z - 0.22), stone_)
					if fine and g < m and _r(sq * 11 + k * 53 + g, 45) < 0.13:
						var x := u + 0.9; _put(BOX, a + d * x + up * (k * fh + 0.93) + n * (q.z + 0.10), d * 0.8, up * 0.17, n * 0.18, Color(0.20, 0.09, 0.05, 0.5)); var fc: Color = [Color(0.50, 0.03, 0.04, 0.5), Color(0.55, 0.10, 0.25, 0.5), Color(0.60, 0.55, 0.50, 0.5)][(k + g) % 3]
						_put(PLANT, a + d * x + up * (k * fh + 0.98) + n * (q.z + 0.10), d * 0.92, up * 0.30, n * 0.34, Color(0.05, 0.12, 0.03, 0.5))
						for e2 in 4: _put(BOX, a + d * (x + (e2 - 1.5) * 0.19) + up * (k * fh + 1.14 + 0.05 * (e2 % 2)) + n * (q.z + 0.13 + 0.05 * (e2 % 3 - 1)), (d + up * 0.4) * 0.08, (up - d * 0.4) * 0.07, n * 0.08, fc)
	if front and ground_wall and (l > 2.5 or bent):
		# string courses, frieze and bracketed cornice
		if floors >= 2:
			course.call(fh + 0.02, l + 0.2, 0.20, 0.20); course.call(fh * 2.0 - 0.02, l + 0.1, 0.12, 0.13)
			if floors >= 4: bar.call(l * 0.5, (floors - 1) * fh, l + 0.1, 0.12, 0.13, trim)
			var m := maxi(int(l / 0.95), 1)
			if dist < radius * 0.8:
				for k in m: _put(BRACKET, a + d * (l * (k + 0.5) / m) + up * (v1 - 0.56), d * 0.18, up * 0.42, n * 0.40, trim)
			bar.call(l * 0.5, v1 - 1.05, l, 0.09, 0.09, trim)
		if _r(sq, 7) < 0.30 and floors >= 3 and fine and nb > 2 and not bent:          # giant pilasters
			for b in range(0, nb + 1, 1 if _r(sq, 8) < 0.4 else 2):
				var u := clampf(b * RhythmTable.bay_w(slot) - w[i + 4], 0.25, l - 0.25); var hh := v1 - 1.1 - fh; bar.call(u, fh + hh * 0.5, 0.42, hh, 0.12, trim); bar.call(u, v1 - 1.25, 0.58, 0.26, 0.2, trim); bar.call(u, fh + 0.24, 0.56, 0.28, 0.18, trim)
		elif _r(sq, 9) < 0.45 and fine and l > 5.0:                        # corner quoins
			var q := 0
			while fh + q * 0.42 < v1 - 1.3:
				var qw := 0.62 if q % 2 == 0 else 0.40; bar.call(qw * 0.5, fh + 0.35 + q * 0.42, qw, 0.36, 0.06, trim); bar.call(l - qw * 0.5, fh + 0.35 + q * 0.42, qw, 0.36, 0.06, trim); q += 1
		if street and fine:      # barred cellar windows below the ground floor, clear of gate and shops
			for k in nb:
				var cu := (k + 0.5) * RhythmTable.bay_w(slot) - w[i + 4]; var free := cu > 0.8 and cu < l - 0.8 and (gate < 0.0 or absf(cu - gate) > 1.9)
				for t in range(0, taken.size(), 3): free = free and (cu < taken[t] - 0.5 or cu > taken[t + 1] + 0.5)
				if not free: continue
				bar.call(cu, 0.36, 0.86, 0.42, 0.05, trim); bar.call(cu, 0.36, 0.70, 0.28, 0.06, Color(0.012, 0.012, 0.014, 0.0))
				for f in 5: bar.call(cu + (f - 2) * 0.13, 0.36, 0.022, 0.28, 0.075, iron)
		if gate > 0.0:                                                       # carriage gateway
			var u := gate; var gh := minf(fh - 0.35, 3.5); var wood := Color(0.11, 0.055, 0.028, 0.5) if _r(sq, 10) < 0.6 else Color(0.03, 0.055, 0.04, 0.5)
			_put(ARCH, a + d * u + n * 0.02, d * 2.5, up * gh, n * 0.2, trim); bar.call(u, gh * 0.40, 2.05, gh * 0.8, 0.10, wood); bar.call(u, gh * 0.40, 0.06, gh * 0.8, 0.14, wood)
			if fine:
				bar.call(u, 0.05, 2.3, 0.10, 0.34, Color(0.40, 0.38, 0.34)); bar.call(u + 1.52, 1.45, 0.15, 0.30, 0.05, Color(0.42, 0.42, 0.41, 0.0)); bar.call(u + 1.52, 1.40, 0.10, 0.14, 0.06, Color(0.03, 0.03, 0.03, 0.0))      # step, door phone
				bar.call(u + 0.12, 1.12, 0.05, 0.22, 0.20, Color(0.45, 0.30, 0.08, 0.0)); bar.call(u - 0.55, 1.18, 0.34, 0.05, 0.145, Color(0.45, 0.30, 0.08, 0.0))      # brass handle and letter slot
				for s: float in [-0.5, 0.5]:
					for y: float in [0.2, 0.5]: bar.call(u + s, gh * y, 0.72, gh * 0.22, 0.13, wood.lightened(0.05))
	if dist < radius * 0.9:
		for q: Array in doors:
			var u: float = q[0]; var dw: float = q[1]; var dh := 2.35 if q[2] == 2 else 2.12; var y0 := clampf(q[3], 0.06, maxf(v1 - dh - 0.25, 0.06)); var r := _r(sq, 31); var stone := Color(0.40, 0.38, 0.34, 1.0)
			var leaf: Color = [Color(0.11, 0.055, 0.028, 0.5), Color(0.16, 0.085, 0.04, 0.5), Color(0.52, 0.51, 0.48, 0.5), Color(0.03, 0.055, 0.04, 0.5), Color(0.07, 0.075, 0.08, 0.5)][int(r * 4.99)]
			var high := maxf(y0 + dh + 0.14, q[4]); bar.call(u, high * 0.5, dw + 0.30, high, 0.06, trim)
			if y0 > 0.1 and q[2] != 4: bar.call(u, y0 * 0.5, dw + 0.5, y0, 0.95, stone); if y0 > 0.3: bar.call(u, y0 * 0.25, dw + 0.5, y0 * 0.5, 1.3, stone)      # steps
			match int(q[2]):
				2:      # two glazed leaves under a slab, bells beside them
					var frame: Color = [Color(0.40, 0.40, 0.39, 0.5), Color(0.07, 0.075, 0.08, 0.5), Color(0.13, 0.075, 0.04, 0.5)][int(_r(sq, 32) * 2.99)]; bar.call(u, y0 + dh * 0.5, dw, dh, 0.09, Color(0.030, 0.038, 0.042, 0.0))
					if fine:
						for x: float in [-0.5, 0.0, 0.5]: bar.call(u + x * (dw - 0.08), y0 + dh * 0.5, 0.09, dh, 0.13, frame)
						for y: float in [0.10, 0.92, dh - 0.35, dh - 0.04]: bar.call(u, y0 + y, dw, 0.20 if y < 0.5 else 0.07, 0.12, frame)
						bar.call(u + dw * 0.5 + 0.32, y0 + 1.45, 0.17, 0.30, 0.05, Color(0.42, 0.42, 0.41, 0.0))
					var how := _r(sq, 34); var slab := Color(trim.r * 0.85, trim.g * 0.85, trim.b * 0.85, 1.0); var steel := Color(0.09, 0.095, 0.10, 0.5); var top := y0 + dh + 0.24
					var post := func(x: float, z: float, y: float, bw: float, bh: float, dep: float, c3: Color) -> void: _put(BOX, a + d * x + up * y + n * z, d * bw, up * bh, n * dep, c3)
					if panel and how < 0.36:      # between two walls that keep the wind off
						bar.call(u, top, dw + 1.5, 0.14, 1.65, slab)
						for x: float in [-1.0, 1.0]: bar.call(u + x * (dw * 0.5 + 0.62), top * 0.5, 0.14, top, 1.45, Color(col.r * 0.92, col.g * 0.92, col.b * 0.92, 1.0))
					elif panel and how < 0.66:      # on two posts
						bar.call(u, top, dw + 1.2, 0.14, 1.75, slab)
						for x: float in [-1.0, 1.0]: post.call(u + x * (dw * 0.5 + 0.42), 1.55, top * 0.5, 0.08, top, 0.08, steel)
					elif how > 0.72 or not panel and how < 0.30:      # a pane of glass on steel arms
						bar.call(u, top + 0.02, dw + 0.9, 0.025, 1.15, Color(0.16, 0.21, 0.21, 0.0)); bar.call(u, top, 0.05, 0.06, 1.1, steel)
						for x: float in [-1.0, 1.0]: bar.call(u + x * (dw * 0.5 + 0.30), top, 0.05, 0.06, 1.1, steel)
					else: bar.call(u, top, dw + 0.8, 0.12, 1.05, slab)
					if fine and y0 > 0.3:      # handrails beside the steps
						for x: float in [-1.0, 1.0]:
							var h_ := u + x * (dw * 0.5 + 0.20); bar.call(h_, y0 + 0.92, 0.04, 0.04, 1.25, steel)
							for z: float in [0.55, 1.2]: post.call(h_, z, (y0 + 0.92) * 0.5, 0.04, y0 + 0.92, 0.04, steel)
				4:      # garage: a leaf in four panels
					bar.call(u, y0 + dh * 0.5, dw, dh, 0.08, leaf)
					if fine:
						for k in 4: bar.call(u, y0 + dh * (k + 0.5) / 4.0, dw - 0.16, dh / 4.0 - 0.07, 0.10, leaf.lightened(0.05))
				_:
					var c2 := leaf if q[2] == 3 else Color(0.26, 0.27, 0.27, 0.5); bar.call(u, y0 + dh * 0.5, dw - 0.12, dh, 0.09, c2)
					if fine:
						if q[2] == 3: bar.call(u, y0 + 1.58, (dw - 0.12) * 0.45, 0.62, 0.10, Color(0.030, 0.038, 0.042, 0.0)); bar.call(u, y0 + 0.62, (dw - 0.12) * 0.62, 0.70, 0.105, c2.lightened(0.06))
						bar.call(u + dw * 0.5 - 0.16, y0 + 1.04, 0.05, 0.18, 0.15, Color(0.36, 0.34, 0.28, 0.0))
						if q[2] == 3 and _r(sq, 33) < 0.45: bar.call(u, y0 + dh + 0.24, dw + 0.5, 0.07, 0.75, Color(0.12, 0.065, 0.035, 0.5))
	if fine and ground_wall and l > 4.0 and role != 3 and not blind and ((code & 32) == 0 or _r(sq + int(l * 10.0), 14) < 0.5):      # downpipe: zinc, or painted like the wall; a small house has one on every other wall
		bar.call(l - 0.14, v1 * 0.5, 0.085, v1 - 0.4, 0.105, Color(0.27, 0.275, 0.27, 0.3) if _r(sq, 15) < 0.6 else Color(col.r * 0.8, col.g * 0.8, col.b * 0.8, 0.8))
	if shops and ground_wall and dist < radius * 0.8:
		var su := 0; bar.call(l * 0.5, 3.24, l, 0.12, 0.22, trim)
		for u in FacadeGrid.shop_lines(w[i + 4], l):
			bar.call(u, 1.5, 0.30, 3.0, 0.10, trim); var r := _r(sq * 7 + su, 11); su += 1
			if r < 0.24 and u + 2.7 < l:
				var ac: Color = [Color(0.26, 0.05, 0.05, 0.5), Color(0.05, 0.14, 0.09, 0.5), Color(0.55, 0.50, 0.40, 0.5), Color(0.06, 0.08, 0.16, 0.5)][int(r * 100.0) % 4]
				_put(AWNING, a + d * (u + 1.35) + up * 2.72, d * 2.4, up * 0.62, n * 1.25, ac)


## Second colour, parapet and column of a block of flats made of panels. MIRROR: building_facade.gdshader, "pan_rail".
const SECOND := [Color(0.50, 0.30, 0.13), Color(0.42, 0.17, 0.10), Color(0.22, 0.30, 0.19), Color(0.20, 0.27, 0.35), Color(0.25, 0.24, 0.22), Color(0.55, 0.42, 0.22)]
static func scheme(sq: int, code: int, col: Color) -> Array:
	var second: Color = SECOND[int(FacadeGrid._whash2(0, 0, sq, 22) * 6.0) % 6]; var pat := FacadeGrid._whash2(0, 0, sq, 23); var pq := FacadeGrid._whash2(0, 0, sq, 25); var renewed := ((code >> 16) & 15) == 0
	var pale := Color(0.62, 0.60, 0.56); var column := col.lerp(second, 0.8) if renewed and ((code >> 20) & 3) == 3 and pat < 0.60 else col
	var rail := (second if pq < 0.50 else pale if pq < 0.75 else column * 0.80) if renewed else (Color(col.lerp(pale, 0.35) * 1.05) if pq < 0.50 else second * 0.80 if pq < 0.70 else Color(0.27, 0.29, 0.30))
	rail.a = 1.0; column.a = 1.0; return [rail, column]


## The balconies the shader paints on such a block, as real ones: slabs and parapets, in most blocks between two walls from the ground to the top.
func _loggias(i: int, sq: int, slot: int, nb: int, role: int, code: int, col: Color, fine: bool, doors: Array, cuts: Array, gaps: Array) -> void:
	var w := walls; var a := Vector3(w[i], w[i + 7], w[i + 1]); var e := Vector3(w[i + 2] - w[i], 0, w[i + 3] - w[i + 1]); var l := e.length(); var d := e / l; var n := Vector3(d.z, 0, -d.x); var up := Vector3.UP
	var bw := RhythmTable.bay_w(slot); var fh := RhythmTable.floor_h(slot); var v0 := w[i + 5]; var floors := int((w[i + 6] + 0.02) / fh); var core := int(FacadeGrid._whash(0, 0, sq, 6) * 6.0)
	var s := scheme(sq, code, col); var rail: Color = s[0]; var column: Color = s[1]; var open := _r(sq, 41) < 0.35; var dep: float = [0.55, 0.85, 1.10][int(_r(sq, 42) * 2.99)]; var white := Color(0.62, 0.61, 0.58, 0.5); var wide := bw * 0.8
	for b in nb:
		var u := (b + 0.5) * bw - w[i + 4]
		if b % 6 == core or FacadeGrid._whash2(b, 0, sq, 0) >= 0.32 or u - wide * 0.5 < 0.05 or u + wide * 0.5 > l - 0.05: continue
		var low := v0      # above doors, shopfronts and passages
		for q: Array in doors: if absf(u - q[0]) < (wide + q[1]) * 0.5 + 0.1: low = maxf(low, 2.6)
		for q: Vector3 in cuts: if u + wide * 0.5 > q.x and u - wide * 0.5 < q.y: low = maxf(low, q.z + SHOP_TOP)
		for q: Vector3 in gaps: if u + wide * 0.5 > q.x and u - wide * 0.5 < q.y: low = maxf(low, q.z)
		var from := ceili(low / fh - 0.12); var last_y := -1.0; var first_y := -1.0
		for f in range(from, floors):
			if not BuildingArchitecture.opening_allowed(role, b, f, sq): continue
			var y := (f + 0.10) * fh; var p := a + d * u; last_y = (f + 1.10) * fh; if first_y < 0.0: first_y = y
			_put(BOX, p + up * y + n * dep * 0.5, d * wide, up * 0.16, n * dep, column)
			_put(BOX, p + up * (y + 0.52) + n * (dep - 0.04), d * (wide - 0.02), up * 1.04, n * 0.08, rail)
			if open:
				for x: float in [-0.5, 0.5]: _put(BOX, p + d * x * (wide - 0.08) + up * (y + 0.52) + n * dep * 0.5, d * 0.07, up * 1.04, n * (dep - 0.02), rail)
			if FacadeGrid._whash2(b, f, sq, 24) < 0.24:      # closed in with glass by the owner
				var h := fh - 1.12; var mid := p + up * (y + 1.04 + h * 0.5); _put(BOX, mid + n * (dep - 0.10) * 0.5, d * (wide - 0.10), up * h, n * (dep - 0.10), Color(0.030, 0.038, 0.042, 0.0))
				if fine:
					var frame := white if FacadeGrid._whash2(b, f, sq, 26) < 0.7 else Color(0.13, 0.075, 0.04, 0.5)
					for k in 5: _put(BOX, mid + d * (k - 2) * (wide - 0.14) * 0.25 + n * (dep - 0.07), d * 0.06, up * h, n * 0.07, frame)
					for y2: float in [-0.5, 0.5]: _put(BOX, mid + up * y2 * (h - 0.07) + n * (dep - 0.07), d * (wide - 0.10), up * 0.07, n * 0.07, frame)
			elif fine: _put(BOX, p + up * (y + 1.07) + n * (dep - 0.04), d * wide, up * 0.05, n * 0.13, Color(0.30, 0.30, 0.29, 0.5))      # handrail
		if last_y < 0.0: continue
		_put(BOX, a + d * u + up * last_y + n * dep * 0.5, d * wide, up * 0.14, n * dep, column)
		if not open:
			var y0 := 0.0 if from == 0 else first_y - 0.08
			for x: float in [-0.5, 0.5]: _put(BOX, a + d * (u + x * (wide + 0.10)) + up * (y0 + last_y + 0.07) * 0.5 + n * (dep + 0.05) * 0.5, d * 0.14, up * (last_y + 0.07 - y0), n * (dep + 0.05), column)


# ---- unit meshes: x -0.5..0.5 along the wall, y up, z 0..1 out of the wall (BOX is centred)
func _st() -> SurfaceTool: var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); return s
func _q(s: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	var n := (c - a).cross(b - a).normalized()
	for v: Vector3 in [a, b, c, a, c, d]: s.set_normal(n); s.set_color(Color.WHITE); s.add_vertex(v)
func _prism(s: SurfaceTool, p: PackedVector2Array, z0: float, z1: float, side := false) -> void:   # polygon in xy (or zy when side) extruded
	var f := func(q: Vector2, t: float) -> Vector3: return Vector3(t, q.y, q.x) if side else Vector3(q.x, q.y, t)
	for i in p.size(): _q(s, f.call(p[i], z0), f.call(p[(i + 1) % p.size()], z0), f.call(p[(i + 1) % p.size()], z1), f.call(p[i], z1))
	var t := Geometry2D.triangulate_polygon(p)
	for z: float in [z0, z1]:
		for i in t.size(): s.set_normal((Vector3(1, 0, 0) if side else Vector3(0, 0, 1)) * (1.0 if z == z1 else -1.0)); s.set_color(Color.WHITE); s.add_vertex(f.call(p[t[i]], z))
func _box() -> Mesh: var s := _st(); _prism(s, [Vector2(-0.5, -0.5), Vector2(0.5, -0.5), Vector2(0.5, 0.5), Vector2(-0.5, 0.5)], -0.5, 0.5); return s.commit()
func _pediment() -> Mesh:
	var s := _st(); _prism(s, [Vector2(-0.44, 0), Vector2(0.44, 0), Vector2(0, 0.82)], 0.0, 0.45)
	_prism(s, [Vector2(-0.52, 0.0), Vector2(-0.44, 0.0), Vector2(0, 0.80), Vector2(0.44, 0.0), Vector2(0.52, 0.0), Vector2(0, 1.0)], 0.0, 1.0); return s.commit()
func _rail() -> Mesh:
	var s := _st()
	for y: float in [0.05, 0.97]: _prism(s, [Vector2(-0.5, y - 0.03), Vector2(0.5, y - 0.03), Vector2(0.5, y + 0.03), Vector2(-0.5, y + 0.03)], -0.5, 0.5)
	for i in 15: var x := -0.5 + i / 14.0; _prism(s, [Vector2(x - 0.006, 0.05), Vector2(x + 0.006, 0.05), Vector2(x + 0.006, 0.97), Vector2(x - 0.006, 0.97)], -0.25, 0.25)
	for i in 14:
		var x := -0.5 + (i + 0.5) / 14.0; _prism(s, [Vector2(x - 0.028, 0.5), Vector2(x, 0.38), Vector2(x + 0.028, 0.5), Vector2(x, 0.62)], -0.2, 0.2)
	return s.commit()
func _bracket() -> Mesh: var s := _st(); _prism(s, [Vector2(0, 0), Vector2(1, 0), Vector2(0.95, -0.22), Vector2(0.55, -0.45), Vector2(0.3, -0.85), Vector2(0, -1)], -0.5, 0.5, true); return s.commit()
func _awning() -> Mesh: var s := _st(); _prism(s, [Vector2(0, 0.05), Vector2(0, 0), Vector2(1, -1.0), Vector2(1, -1.28), Vector2(1.02, -1.28), Vector2(1.02, -0.96)], -0.5, 0.5, true); return s.commit()
func _arch() -> Mesh:
	var s := _st(); var o := PackedVector2Array([Vector2(-0.5, 0)]); var inn := PackedVector2Array()
	o.push_back(Vector2(-0.5, 1.0)); o.push_back(Vector2(0.5, 1.0)); o.push_back(Vector2(0.5, 0)); o.push_back(Vector2(0.41, 0))
	for i in 9: var t := PI * i / 8.0; inn.push_back(Vector2(cos(t) * 0.41, 0.66 + sin(t) * 0.27))
	o.append_array(inn); o.push_back(Vector2(-0.41, 0)); _prism(s, o, 0.0, 1.0); return s.commit()
