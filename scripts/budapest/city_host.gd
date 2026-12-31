## Mesh sink that godot-osm-city's MassingComposer writes into. Upstream keeps this in the
## unpublished game's main.gd; this is a from-scratch implementation of the same contract:
##   UV = metres in the solved bay run / metres of height, UV2 = facade code / packed rhythm.
class_name CityHost
extends RefCounted

var chunks := {}            # Vector2i -> arrays for the walls
var trims := {}             # the same for cornices and parapets, which are only drawn nearby
var trim := false
var key := Vector2i.ZERO
var base_y := 0.0
var top_h := 0.0            # height whose roof is supplied by the pre-triangulated OSM crown
var seed_a := 0.0
var walls := PackedFloat32Array()   # one FacadeDetail record per wall with a window grid
var historic := false
var cuts := {}              # passages.py: 10 m square -> [from, to, height of the top]
var gaps := {}              # record in `walls` -> stretches without windows round such an opening: from, to, 100 + height; or because the ground covers them: 200 + height


func set_cuts(f: PackedFloat32Array) -> void:
	for i in range(0, f.size(), 5):
		var m := Vector2(f[i] + f[i + 2], f[i + 1] + f[i + 3]) * 0.5; cuts.get_or_add(Vector2i(floori(m.x / 10.0), floori(m.y / 10.0)), []).push_back([Vector2(f[i], f[i + 1]), Vector2(f[i + 2], f[i + 3]), f[i + 4]])


var ground := Callable()      # height of the ground at x, z
## Where the ground rises along a wall, its lowest windows would sink into it: [from, to, height without windows], whole bays and storeys.
func sunken(p: Vector2, q: Vector2, l: float, u0: float, nb: int, bw: float, fh: float) -> Array:
	var out := []
	for k in nb:
		var to := l if k == nb - 1 else clampf((k + 1) * bw - u0, 0.0, l); var mid := (k + 0.5) * bw - u0; var c := p.lerp(q, clampf((mid - 0.6) / l, 0.0, 1.0)); var d := p.lerp(q, clampf((mid + 0.6) / l, 0.0, 1.0))
		var m := ceili((maxf(ground.call(c.x, c.y), ground.call(d.x, d.y)) - base_y - 0.75) / fh)
		if m <= 0: continue
		var from := 0.0 if k == 0 else clampf(k * bw - u0, 0.0, l); var top := m * fh
		if out.size() and out[-1][2] == top and absf(out[-1][1] - from) < 0.001: out[-1][1] = to
		else: out.push_back([from, to, top])
	return out


## Openings in the wall from p to q, in their order: [from, to, height above base_y].
func openings(p: Vector2, q: Vector2) -> Array:
	var out := []; if cuts.is_empty(): return out
	var l := p.distance_to(q); var seen := {}
	for k in int(l / 5.0) + 2:
		var c := p.lerp(q, minf(k * 5.0 / l, 1.0)); var c0 := Vector2i(floori(c.x / 10.0), floori(c.y / 10.0))
		for x in range(-1, 2):
			for z in range(-1, 2):
				var id := c0 + Vector2i(x, z); if seen.has(id): continue
				seen[id] = true
				for o: Array in cuts.get(id, []):
					if Geometry2D.get_closest_point_to_segment(o[0], p, q).distance_to(o[0]) > 0.06 or Geometry2D.get_closest_point_to_segment(o[1], p, q).distance_to(o[1]) > 0.06: continue
					var u := p.distance_to(o[0]); var v := p.distance_to(o[1]); out.push_back([minf(u, v), maxf(u, v), o[2] - base_y])
	out.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0]); return out


func _buf() -> Dictionary:
	var into := trims if trim else chunks
	if not into.has(key):
		into[key] = {"i": PackedInt32Array(), "v": PackedVector3Array(), "n": PackedVector3Array(), "c": PackedColorArray(),
			"uv": PackedVector2Array(), "uv2": PackedVector2Array()}
	return into[key]


func _quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, col: Color,
		uva: Vector2, uvb: Vector2, uvc: Vector2, uvd: Vector2, uv2: Vector2) -> void:
	var o := _buf()
	var off := Vector3(0, base_y, 0)
	var i0: int = o.v.size(); o.i.append_array([i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3])
	o.v.append_array([a + off, b + off, c + off, d + off])
	o.uv.append_array([uva, uvb, uvc, uvd])
	for i in 4:
		o.n.push_back(n); o.c.push_back(col); o.uv2.push_back(uv2)


## Rounded corners: runs of short pieces of wall that turn the same way get one common grid of windows. For each such piece: [metres from the start of its run, length of the run]; with sharper angles, as on a bay of three or five sides, one window a piece: [-1, 0].
static func bends(ring: PackedVector2Array, codes: PackedInt32Array) -> Dictionary:
	var n := ring.size(); var out := {}
	if n < 5: return out
	var dir := PackedVector2Array(); var lens := PackedFloat32Array(); var ok := []; var first := -1
	for i in n:
		var e := ring[(i + 1) % n] - ring[i]; lens.push_back(e.length()); dir.push_back(e.normalized()); ok.push_back(lens[i] < 2.9 and lens[i] > 0.03 and ((codes[i] >> BuildingArchitecture.ROLE_SHIFT) & BuildingArchitecture.ROLE_MASK) != BuildingArchitecture.EdgeRole.PARTY)
	for i in n: if not ok[i]: first = i; break
	if first < 0: first = n - 1      # round all over: a tower
	var run := []; var sign_ := 0.0; var sharp := 0.0
	for k in range(1, n + 2):
		var i := (first + k) % n; var turn: float = 0.0 if run.is_empty() else dir[run[-1]].angle_to(dir[i])
		if k <= n and ok[i] and (run.is_empty() or codes[i] == codes[run[-1]] and absf(turn) < 1.0 and turn * sign_ >= -0.002): run.push_back(i); sign_ += turn; sharp = maxf(sharp, absf(turn)); continue
		var total := 0.0
		for j: int in run: total += lens[j]
		if run.size() > 2 and total > 4.0 and absf(sign_) > 0.35:
			var at := 0.0
			for j: int in run:
				if sharp < 0.45: out[j] = [at, total]; at += lens[j]
				elif lens[j] > 1.75: out[j] = [-1.0, 0.0]
		run = [i] if k <= n and ok[i] else []; sign_ = 0.0; sharp = 0.0
	return out


func _add_wall_ring(ring: PackedVector2Array, y0: float, y1: float, v0: float, v1: float,
		col: Color, codes: PackedInt32Array, extra: int, weather: float, slot := 0) -> void:
	var bw := RhythmTable.bay_w(slot); var bend := bends(ring, codes)
	for i in ring.size():
		var p := ring[i]
		var q := ring[(i + 1) % ring.size()]
		var l := p.distance_to(q)
		if l < 0.03:
			continue
		var nb := BuildingRhythm.solve_bays(l, bw)
		var u0 := BuildingRhythm.run_u0(l, bw, nb)
		if bend.has(i) and bend[i][0] < 0.0:
			if nb == 0: nb = 1; u0 = (bw - l) * 0.5
		elif bend.has(i): nb = BuildingRhythm.solve_bays(bend[i][1], bw); u0 = BuildingRhythm.run_u0(bend[i][1], bw, nb) + bend[i][0]
		var uv2 := Vector2(float(codes[i] | extra), BuildingRhythm.uv2_y(weather, nb, slot))
		if l > 1.8 or bend.has(i) and l > 0.3:      # a blind one stays only if it has a door (_wall_records in bake_city.gd)
			walls.append_array([p.x, p.y, q.x, q.y, u0, v0, v1, base_y + y0 - v0, codes[i], col.a, slot, nb, col.r, col.g, col.b, 1.0 if historic else 0.0])
		var n := Vector3(q.y - p.y, 0, p.x - q.x) / l; var hs := openings(p, q).filter(func(o: Array) -> bool: return o[2] > y0 + 0.5 and o[2] < y1 - 0.1)
		var piece := func(a: float, b: float, ya: float, yb: float, plain: bool) -> void:
			if b - a < 0.005 or yb - ya < 0.005: return
			var s := p.lerp(q, a / l); var t := p.lerp(q, b / l); var va := v0 + ya - y0; var vb := v0 + yb - y0
			_quad(Vector3(t.x, ya, t.y), Vector3(t.x, yb, t.y), Vector3(s.x, yb, s.y), Vector3(s.x, ya, s.y), n, col, Vector2(u0 + b, va), Vector2(u0 + b, vb), Vector2(u0 + a, vb), Vector2(u0 + a, va), Vector2(uv2.x, BuildingRhythm.uv2_y(weather, 0, slot)) if plain else uv2)      # no bays: the same wall without windows
		var fh := RhythmTable.floor_h(slot)
		if hs.is_empty():
			var low := sunken(p, q, l, u0, nb, bw, fh) if ground.is_valid() and nb > 0 and absf(y0) < 0.01 and absf(v0) < 0.01 and not bend.has(i) else []; var from := 0.0; var blank := PackedFloat32Array()
			for e: Array in low:
				var top := minf(e[2], y1); piece.call(from, e[0], y0, y1, false); piece.call(e[0], e[1], y0, top, true); piece.call(e[0], e[1], top, y1, false); from = e[1]; blank.append_array([e[0], e[1], 200.0 + top])
			piece.call(from, l, y0, y1, false)
			if low.size() and l > 1.8: gaps[walls.size() - 16] = blank
			continue
		var groups := []      # plain wall from one bay edge to another, so that no window is cut in two
		for o: Array in hs:
			var a := maxf(floorf((o[0] - 0.25 + u0) / bw) * bw - u0, 0.0) if nb > 0 else 0.0; var b := minf(ceilf((o[1] + 0.25 + u0) / bw) * bw - u0, l) if nb > 0 else l; var top := minf(ceilf((o[2] + v0 - y0 + 0.28) / fh) * fh - v0 + y0, y1)
			if a < 0.6: a = 0.0
			if b > l - 0.6: b = l
			if groups.size() and a < groups[-1][1] + 0.01: groups[-1][1] = maxf(b, groups[-1][1]); groups[-1][2] = maxf(top, groups[-1][2]); groups[-1][3].push_back(o)
			else: groups.push_back([a, b, top, [o]])
		var at := 0.0; var g := PackedFloat32Array()
		for e: Array in groups:
			piece.call(at, e[0], y0, y1, false); piece.call(e[0], e[1], e[2], y1, false); at = e[1]; g.append_array([e[0], e[1], 100.0 + e[2] + v0 - y0]); var u: float = e[0]
			for o: Array in e[3]: piece.call(u, o[0], y0, e[2], true); piece.call(o[0], o[1], o[2], e[2], true); u = o[1]
			piece.call(u, e[1], y0, e[2], true)
		piece.call(at, l, y0, y1, false)
		if walls.size() and (l > 1.8 or bend.has(i) and l > 0.3) and walls[-16] == p.x and walls[-15] == p.y: gaps[walls.size() - 16] = g


func _add_building_roof(pts: PackedVector2Array, h: float, col: Color, uv2: Vector2) -> void:
	if h >= top_h - 0.05:
		return                                   # crown comes from the OSM roof-shape mesh
	var tri := Geometry2D.triangulate_polygon(Transform2D(0.0, -pts[0]) * pts)      # from its own corner: far from the middle of the city the products of the coordinates lose their digits
	var o := _buf()
	for k in range(0, tri.size(), 3):
		var t := [pts[tri[k]], pts[tri[k + 1]], pts[tri[k + 2]]]
		if (t[1] - t[0]).cross(t[2] - t[0]) < 0.0:
			t.reverse()
		for p in t:
			o.i.push_back(o.v.size()); o.v.push_back(Vector3(p.x, h + base_y, p.y)); o.n.push_back(Vector3.UP); o.c.push_back(col)
			o.uv.push_back(p); o.uv2.push_back(Vector2(uv2.x, BuildingRhythm.uv2_y(uv2.y, 0, 0)))


## Blank band standing proud of the wall: parapet or projecting eaves cornice.
func band(ring: PackedVector2Array, y0: float, y1: float, out: float, col: Color, code: int,
		weather: float, skip := PackedByteArray()) -> void:
	var uv2 := Vector2(float(code), BuildingRhythm.uv2_y(weather, 0, 0)); trim = true
	for i in ring.size():
		var p := ring[i]
		var q := ring[(i + 1) % ring.size()]
		var l := p.distance_to(q)
		if l < 0.3 or (not skip.is_empty() and skip[i] == 2):
			continue
		if y0 < 7.0 and openings(p, q).any(func(o: Array) -> bool: return o[2] > y0 - 0.05): continue      # no moulding across a gateway
		var n := Vector2(q.y - p.y, p.x - q.x) / l
		var d := (q - p) / l * out
		var a := p + n * out - d
		var b := q + n * out + d
		var n3 := Vector3(n.x, 0, n.y)
		var z := Vector2(-9, 0.6)
		_quad(Vector3(b.x, y0, b.y), Vector3(b.x, y1, b.y), Vector3(a.x, y1, a.y), Vector3(a.x, y0, a.y), n3, col, z, z, z, z, uv2)
		_quad(Vector3(q.x, y0, q.y), Vector3(b.x, y0, b.y), Vector3(a.x, y0, a.y), Vector3(p.x, y0, p.y), Vector3.DOWN, col, z, z, z, z, uv2)
		_quad(Vector3(b.x, y1, b.y), Vector3(q.x, y1, q.y), Vector3(p.x, y1, p.y), Vector3(a.x, y1, a.y), Vector3.UP, col, z, z, z, z, uv2)
		if y1 > top_h + 0.01:                    # parapets are seen from the roof side too
			_quad(Vector3(p.x, top_h, p.y), Vector3(p.x, y1, p.y), Vector3(q.x, y1, q.y), Vector3(q.x, top_h, q.y), -n3, col, z, z, z, z, uv2)
	trim = false


func _add_parapet(ring: PackedVector2Array, top: float, pp: float, col: Color, style: int,
		_arch: int, weather: float, form: Dictionary, _mat := 0) -> void:
	band(ring, top - 0.25, top + pp * float(form["height_mul"]), 0.12, col, style, weather)


func _area(pts: PackedVector2Array) -> float:
	return absf(MassingComposer._polygon_area(pts))


func _tower_inset(pts: PackedVector2Array, d: float, _a: float) -> PackedVector2Array:
	var best := PackedVector2Array()
	for r in Geometry2D.offset_polygon(pts, -d, Geometry2D.JOIN_MITER):
		if best.is_empty() or _area(r) > _area(best):
			best = r
	return best


func _add_roof_extras(_p, _h, _c, _s, _a, _prm, _e) -> void: pass
func _add_gable_roof(_p, _h, _r, _c, _u) -> bool: return true
func _form_bump(_a, _b, _c) -> void: pass
func _form_exempt(_a, _b) -> void: pass


func mesh(o: Dictionary) -> ArrayMesh:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = o.v; a[Mesh.ARRAY_NORMAL] = o.n; a[Mesh.ARRAY_COLOR] = o.c
	a[Mesh.ARRAY_TEX_UV] = o.uv; a[Mesh.ARRAY_TEX_UV2] = o.uv2; a[Mesh.ARRAY_INDEX] = o.i
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m
