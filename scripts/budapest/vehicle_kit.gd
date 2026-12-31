## Vehicles, boats and people; most cars are free models thinned by tools/budapest/carmodels.py (c_...; c_..._lo = the light version, c_..._mid = the one from 90 m on). Same vertex layout as PropKit, plus UV2.x = light:
## 1 headlamp, 2 tail lamp, 3 lit window; people use UV2.y = limb (-1 / 1 swing, 0 still). Bodies are smooth lofted hulls.
class_name VehicleKit
extends PropKit

const CARS := ["sedan", "estate", "hatch", "city", "suv", "van", "taxi"]
static var book := {}      # cars.bin: roles [r, g, b, a, roughness, metallic, light] and the place of each car
static var store := PackedByteArray()
static var made := {}
## Models made with Blender (tools/blender): assets/budapest/blender.bin, 14 floats a corner
static var drawn := true      # false: without them, for comparing
static var models := {}
static var sheet := PackedFloat32Array()
static func model(n: String) -> ArrayMesh:
	if models.is_empty():
		var b := FileAccess.get_file_as_bytes("res://assets/budapest/blender.bin")
		if b.is_empty(): return null
		var l := b.decode_u32(0); models = JSON.parse_string(b.slice(4, 4 + l).get_string_from_utf8()); sheet = b.slice(4 + l).to_float32_array()
	if not drawn or not models.has(n): return null
	if made.has("@" + n): return made["@" + n]
	var o := int(models[n][0]) * 14; var c := int(models[n][1]); var a := []; a.resize(Mesh.ARRAY_MAX); var P := PackedVector3Array(); var N := PackedVector3Array(); var C := PackedColorArray(); var U := PackedVector2Array(); var W := PackedVector2Array()
	P.resize(c); N.resize(c); C.resize(c); U.resize(c); W.resize(c)
	for i in c:
		var j := o + i * 14; P[i] = Vector3(sheet[j], sheet[j + 1], sheet[j + 2]); N[i] = Vector3(sheet[j + 3], sheet[j + 4], sheet[j + 5]); C[i] = Color(sheet[j + 6], sheet[j + 7], sheet[j + 8], sheet[j + 9]); U[i] = Vector2(sheet[j + 10], sheet[j + 11]); W[i] = Vector2(sheet[j + 12], sheet[j + 13])
	a[Mesh.ARRAY_VERTEX] = P; a[Mesh.ARRAY_NORMAL] = N; a[Mesh.ARRAY_COLOR] = C; a[Mesh.ARRAY_TEX_UV] = U; a[Mesh.ARRAY_TEX_UV2] = W; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); made["@" + n] = m; return m
static func shapes() -> Array:      # c_clio and so on, without the light versions
	if book.is_empty():
		var b := FileAccess.get_file_as_bytes("res://assets/budapest/cars.bin"); var l := b.decode_u32(0); book = JSON.parse_string(b.slice(4, 4 + l).get_string_from_utf8()); store = b.slice(4 + l)
	return book.cars.keys().filter(func(k: String) -> bool: return not (k.ends_with("_lo") or k.ends_with("_mid")))
## Parked cars by hour and weekday (guesses): share of those there at the fullest hour. Homes empty in the morning and fill after work, places of work the other way round; parking.py marks which is which.
const HOMES := [1.0, 1.0, 1.0, 1.0, 1.0, 0.98, 0.92, 0.80, 0.68, 0.62, 0.60, 0.60, 0.60, 0.60, 0.62, 0.66, 0.73, 0.82, 0.90, 0.94, 0.96, 0.98, 1.0, 1.0]
const WORK := [0.10, 0.10, 0.10, 0.10, 0.12, 0.18, 0.35, 0.65, 0.92, 1.0, 1.0, 1.0, 0.98, 0.98, 0.98, 0.92, 0.78, 0.58, 0.42, 0.32, 0.22, 0.15, 0.12, 0.10]
static var filled := Vector4.ONE
static func fill(hour: float, weekend: bool) -> void:
	var i := int(hour) % 24; var j := (i + 1) % 24; var k := hour - floorf(hour); var h := lerpf(HOMES[i], HOMES[j], k); var w := lerpf(WORK[i], WORK[j], k)
	filled = Vector4(lerpf(h, 1.0, 0.6), lerpf(0.10, w, 0.30), 0.80, 1.0) if weekend else Vector4(h, w, 0.86 + 0.12 * w, 1.0); RenderingServer.global_shader_parameter_set("parked", filled)
static func away(v: float) -> bool: return fposmod(fposmod(v, 1.0) * 97.31, 1.0) > filled[int(v) - 1]
static func is_car(n: String) -> bool: return n in CARS or n.begins_with("c_")
## A car of cars.bin; `yellow`: a taxi, with the paint of its own
static func shape(n: String, yellow := false) -> ArrayMesh:
	var key := n + ("!" if yellow else ""); shapes()
	if made.has(key): return made[key]
	var q: Array = book.cars[n]; var o := int(q[0]); var c := int(q[1]); var a := []; a.resize(Mesh.ARRAY_MAX); var P := PackedVector3Array(); var N := PackedVector3Array(); var C := PackedColorArray(); var U := PackedVector2Array(); var W := PackedVector2Array(); var I := PackedInt32Array()
	P.resize(c); N.resize(c); C.resize(c); U.resize(c); W.resize(c); I.resize(int(q[3])); var R: Array = book.roles.map(func(r: Array) -> Array: return [Color(r[0], r[1], r[2], r[3]), Vector2(r[4], r[5]), Vector2(r[6], 0.0)])
	if yellow: R[0] = [CAB, Vector2(0.28, 0.0), Vector2.ZERO]
	for i in c:
		var j := o + i * 10; P[i] = Vector3(store.decode_s16(j), store.decode_s16(j + 2), store.decode_s16(j + 4)) * 0.0002; N[i] = Vector3(store.decode_s8(j + 6), store.decode_s8(j + 7), store.decode_s8(j + 8)).normalized(); var r: Array = R[store[j + 9]]; C[i] = r[0]; U[i] = r[1]; W[i] = r[2]
	o = int(q[2])
	for i in range(0, I.size(), 3): I[i] = store.decode_u16(o + i * 2); I[i + 1] = store.decode_u16(o + i * 2 + 4); I[i + 2] = store.decode_u16(o + i * 2 + 2)      # Godot counts the other way round
	a[Mesh.ARRAY_VERTEX] = P; a[Mesh.ARRAY_NORMAL] = N; a[Mesh.ARRAY_COLOR] = C; a[Mesh.ARRAY_TEX_UV] = U; a[Mesh.ARRAY_TEX_UV2] = W; a[Mesh.ARRAY_INDEX] = I; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); made[key] = m; return m
var glow := 0.0
var limb := 0.0


func tri(a: Vector3, b: Vector3, d: Vector3) -> void:
	var n := (d - a).cross(b - a).normalized()
	for v: Vector3 in [a, b, d]: _v(v, n)


func _v(p: Vector3, n: Vector3) -> void: s.set_normal(n); s.set_color(c); s.set_uv(m); s.set_uv2(Vector2(glow, limb)); s.add_vertex(p)


## Smooth body through stations [z, half width, y bottom, y top, taper at the top]; e = corner sharpness (small = boxy).
## pick(i, k) names the material of each patch; k runs round the section from the right side over the top.
func hull(st: Array, n: int, e: float, pick: Callable, at := 0.0) -> void:
	var P := []; var N := []
	for q: Array in st:
		var row := PackedVector3Array()
		for k in n:
			var a := TAU * (k + 0.5) / n; var cx := cos(a); var sy := sin(a); var x := signf(cx) * pow(absf(cx), e); var y := signf(sy) * pow(absf(sy), e); var t := y * 0.5 + 0.5
			row.push_back(Vector3(at + x * q[1] * lerpf(1.0, q[4], t * t), lerpf(q[2], q[3], t), q[0]))
		P.push_back(row)
	for i in P.size():
		var row := PackedVector3Array()
		for k in n:
			var u: Vector3 = P[i][(k + 1) % n] - P[i][(k + n - 1) % n]; var w: Vector3 = P[mini(i + 1, P.size() - 1)][k] - P[maxi(i - 1, 0)][k]; row.push_back(w.cross(u).normalized())
		N.push_back(row)
	var mid: Vector3 = (P[1][0] + P[1][n / 2]) * 0.5; var sgn := 1.0 if (N[1][0] as Vector3).dot(P[1][0] - mid) > 0.0 else -1.0
	for i in P.size() - 1:
		for k in n:
			use(pick.call(i, k)); var j := (k + 1) % n; var q := [[i, k], [i + 1, k], [i + 1, j], [i, k], [i + 1, j], [i, j]]
			for h: Array in q: _v(P[h[0]][h[1]], N[h[0]][h[1]] * sgn)
	for i: int in [0, P.size() - 1]:
		var mid2 := Vector3.ZERO; var f := Vector3(0, 0, signf(st[i][0] - st[P.size() / 2][0]))
		for p: Vector3 in P[i]: mid2 += p / n
		use(pick.call(mini(i, P.size() - 2), 0))
		for k in n: _v(mid2, f); _v(P[i][k], f); _v(P[i][(k + 1) % n], f)


func vehicle(kind: String) -> Mesh:
	if kind.begins_with("c_"): return shape(kind)
	s = SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); glow = 0.0; limb = 0.0
	match kind:
		"tram_end", "tram_mid": _tram(kind == "tram_end")
		"caf_end", "caf_mid": _tram(kind == "caf_end", 3.3)
		"bus": _bus(0, SKY)
		"bus_a": _bus(1, SKY)
		"bus_b": _bus(2, SKY)
		"trolley": _bus(0, RED, true)
		"trolley_a": _bus(1, RED)
		"trolley_b": _bus(2, RED, true)
		"tatra": _car_body({l = 7.2, w = 1.25, top = 3.12, base = 0.42, low = SUN, mid = CREAM, sill = 1.35, head = 2.42, nose = 0.55, cabs = 2, doors = [-4.6, 0.0, 4.6], panto = 3.0})
		"ganz_end": _car_body({l = 4.3, w = 1.15, top = 3.15, base = 0.45, low = SUN, mid = CREAM, sill = 1.40, head = 2.45, nose = 0.75, cabs = 1, doors = [-2.2, 1.6]})
		"ganz_mid": _car_body({l = 4.2, w = 1.15, top = 3.15, base = 0.45, low = SUN, mid = CREAM, sill = 1.40, head = 2.45, nose = 0.0, cabs = 0, doors = [0.0], panto = 0.0})
		"tw_end": _car_body({l = 6.8, w = 1.20, top = 3.30, base = 0.50, low = SUN, mid = CREAM, sill = 1.55, head = 2.60, nose = 0.95, cabs = 1, doors = [-3.6, 0.2, 3.4], panto = -4.5})
		"hev_end": _car_body({l = 8.55, w = 1.30, top = 3.55, base = 0.75, low = GREEN, mid = GREEN, stripe = Color(0.66, 0.67, 0.66), band = [1.12, 1.66], sill = 1.75, head = 2.75, nose = 0.35, cabs = 1, doors = [-5.4, 0.0, 5.0], panto = -5.5, high = true})
		"hev_mid": _car_body({l = 8.55, w = 1.30, top = 3.55, base = 0.75, low = GREEN, mid = GREEN, stripe = Color(0.66, 0.67, 0.66), band = [1.12, 1.66], sill = 1.75, head = 2.75, nose = 0.0, cabs = 0, doors = [-5.4, 0.0, 5.4], high = true})
		"m2_end": _car_body({l = 9.8, w = 1.37, top = 3.55, base = 0.85, low = Color(0.70, 0.70, 0.69), mid = Color(0.06, 0.06, 0.07), sill = 1.80, head = 2.80, nose = 0.95, cabs = 1, doors = [-7.0, -2.4, 2.2, 6.4], door = Color(0.62, 0.03, 0.03), stripe = Color(0.62, 0.03, 0.03), high = true})
		"m2_mid": _car_body({l = 9.8, w = 1.37, top = 3.55, base = 0.85, low = Color(0.70, 0.70, 0.69), mid = Color(0.06, 0.06, 0.07), sill = 1.80, head = 2.80, nose = 0.0, cabs = 0, doors = [-7.0, -2.4, 2.4, 7.0], door = Color(0.62, 0.03, 0.03), stripe = Color(0.62, 0.03, 0.03), high = true})
		"m3_end": _car_body({l = 9.5, w = 1.36, top = 3.60, base = 0.85, low = Color(0.05, 0.16, 0.42), mid = Color(0.68, 0.69, 0.70), sill = 1.80, head = 2.75, nose = 0.25, cabs = 1, doors = [-6.6, -2.2, 2.2, 6.2], door = Color(0.68, 0.69, 0.70), high = true})
		"m3_mid": _car_body({l = 9.5, w = 1.36, top = 3.60, base = 0.85, low = Color(0.05, 0.16, 0.42), mid = Color(0.68, 0.69, 0.70), sill = 1.80, head = 2.75, nose = 0.0, cabs = 0, doors = [-6.6, -2.2, 2.2, 6.6], door = Color(0.68, 0.69, 0.70), high = true})
		"emu_end": _car_body({l = 9.2, w = 1.44, top = 3.95, base = 0.55, low = Color(0.70, 0.71, 0.72), mid = Color(0.05, 0.14, 0.40), sill = 1.70, head = 2.85, nose = 1.9, cabs = 1, doors = [-3.0, 3.0], door = Color(0.78, 0.55, 0.03), stripe = Color(0.78, 0.55, 0.03), high = true})
		"emu_mid": _car_body({l = 9.0, w = 1.44, top = 3.95, base = 0.55, low = Color(0.70, 0.71, 0.72), mid = Color(0.05, 0.14, 0.40), sill = 1.70, head = 2.85, nose = 0.0, cabs = 0, doors = [-3.0, 3.0], door = Color(0.78, 0.55, 0.03), stripe = Color(0.78, 0.55, 0.03), panto = 5.5, high = true})
		"engine": _car_body({l = 9.6, w = 1.48, top = 3.95, base = 0.75, low = Color(0.05, 0.13, 0.36), mid = Color(0.05, 0.13, 0.36), sill = 1.9, head = 2.9, nose = 0.9, cabs = 2, doors = [], blind = true, stripe = Color(0.78, 0.55, 0.03), panto = 5.8, high = true})
		"wagon": _car_body({l = 13.0, w = 1.42, top = 4.00, base = 0.90, low = Color(0.05, 0.13, 0.36), mid = Color(0.70, 0.71, 0.72), sill = 1.95, head = 2.95, nose = 0.0, cabs = 0, doors = [-11.9, 11.9], high = true})
		"ferry": _ferry()
		"loco": _train(5.0, 1.24, 3.05, [Color(0.55, 0.05, 0.04), Color(0.72, 0.72, 0.70), Color(0.04, 0.12, 0.36)], 2)
		"coach": _train(5.3, 1.10, 2.95, [Color(0.55, 0.05, 0.04), Color(0.72, 0.70, 0.62), Color(0.72, 0.70, 0.62)], 0)
		"cog": _train(6.6, 1.30, 3.45, [Color(0.60, 0.05, 0.04), Color(0.72, 0.72, 0.70), Color(0.60, 0.05, 0.04)], 1)
		"boat":
			if model(kind): s.append_from(model(kind), 0, Transform3D.IDENTITY)
			else: _boat()
		"barge":
			if model(kind): s.append_from(model(kind), 0, Transform3D.IDENTITY)
			else: _barge()
		"taxi": s.append_from(shape("c_kiri10_lo", true), 0, Transform3D.IDENTITY); _sign_taxi()
		"taxi_mid": s.append_from(shape("c_kiri10_mid", true), 0, Transform3D.IDENTITY); _sign_taxi()
		"taxi_near": s.append_from(shape("c_kiri10", true), 0, Transform3D.IDENTITY); _sign_taxi()
		_: _body(kind)
	s.index(); s.optimize_indices_for_cache(); return s.commit()


## Road cars, front towards +z. f, r: ends; w: half width; lo: sill; R: wheels at the axles ax; belt: foot of the side windows and deck: middle of bonnet and boot, both
## along z; cowl, rf, rr, rb: foot and head of the windscreen, head and foot of the rear window; top, side: roof in the middle and over the doors; posts: pillars.
const ROAD := {
	"sedan": {f = 2.25, r = -2.25, w = 0.89, lo = 0.20, R = 0.325, ax = [1.36, -1.33], belt = [2.25, 0.70, 1.85, 0.80, 0.95, 0.92, -1.40, 0.98, -2.25, 0.93], deck = [2.25, 0.72, 1.85, 0.86, 0.95, 0.99, -1.66, 1.04, -2.25, 1.00], cowl = 0.98, rf = 0.20, rr = -0.98, rb = -1.74, top = 1.44, side = 1.34, posts = [-0.28], end = 0.34},
	"estate": {f = 2.25, r = -2.25, w = 0.89, lo = 0.20, R = 0.325, ax = [1.36, -1.33], belt = [2.25, 0.70, 1.85, 0.80, 0.95, 0.92, -1.40, 0.98, -2.25, 1.00], deck = [2.25, 0.72, 1.85, 0.86, 0.95, 0.99, -1.66, 1.02, -2.25, 1.02], cowl = 0.98, rf = 0.20, rr = -1.84, rb = -2.15, top = 1.47, side = 1.37, posts = [-0.28, -1.16], end = 0.16},
	"hatch": {f = 1.96, r = -1.96, w = 0.875, lo = 0.20, R = 0.315, ax = [1.18, -1.32], belt = [1.96, 0.72, 1.60, 0.82, 0.92, 0.95, -1.30, 1.02, -1.96, 1.02], deck = [1.96, 0.75, 1.60, 0.88, 0.92, 1.01, -1.40, 1.04, -1.96, 1.04], cowl = 0.96, rf = 0.24, rr = -1.32, rb = -1.84, top = 1.48, side = 1.38, posts = [-0.30], end = 0.30},
	"city": {f = 1.72, r = -1.72, w = 0.80, lo = 0.20, R = 0.285, ax = [1.10, -1.16], belt = [1.72, 0.74, 1.42, 0.84, 0.90, 0.96, -1.10, 1.02, -1.72, 1.02], deck = [1.72, 0.77, 1.42, 0.90, 0.90, 1.02, -1.20, 1.04, -1.72, 1.04], cowl = 0.95, rf = 0.34, rr = -1.20, rb = -1.62, top = 1.50, side = 1.40, posts = [-0.34], end = 0.28},
	"suv": {f = 2.12, r = -2.12, w = 0.92, lo = 0.28, R = 0.365, ax = [1.30, -1.30], belt = [2.12, 0.86, 1.75, 0.96, 0.95, 1.07, -1.40, 1.14, -2.12, 1.14], deck = [2.12, 0.90, 1.75, 1.04, 0.95, 1.14, -1.55, 1.16, -2.12, 1.16], cowl = 0.97, rf = 0.24, rr = -1.74, rb = -2.02, top = 1.67, side = 1.56, posts = [-0.28, -1.12], end = 0.18},
	"van": {f = 2.46, r = -2.46, w = 0.95, lo = 0.24, R = 0.335, ax = [1.60, -1.42], belt = [2.46, 0.86, 2.20, 0.98, 1.70, 1.12, -1.50, 1.16, -2.46, 1.16], deck = [2.46, 0.90, 2.20, 1.05, 1.70, 1.20, -1.50, 1.20, -2.46, 1.20], cowl = 1.80, rf = 1.14, rr = -2.36, rb = -2.43, top = 2.02, side = 1.90, posts = [0.62], end = 0.0}}
const TRIM := Color(0.006, 0.006, 0.007)      # rubber round the windows
const ACROSS := [-1.0, -0.82, -0.50, 0.0, 0.50, 0.82, 1.0]      # columns over a bonnet, roof or window
const RISE := [0.0, 0.14, 0.36, 0.64, 0.86, 1.0]      # rows from the sill to the foot of the windows: bumper, side, lamps
var car := {}
func _along(tab: Array, z: float) -> float:
	for i in range(0, tab.size() - 2, 2):
		if z >= tab[i + 2]: return lerpf(tab[i + 1], tab[i + 3], clampf((tab[i] - z) / (tab[i] - tab[i + 2]), 0.0, 1.0))
	return tab[-1]
func _flank(y: float, z: float) -> float:      # half width of the body at this height and place
	var u := clampf((y - car.lo) / (_along(car.belt, z) - car.lo), 0.0, 1.0); var v := u * 2.0 - 0.95; var side := 1.0 - 0.055 * v * v * (1.0 if v > 0.0 else 0.7)
	return car.w * side * (1.0 - 0.17 * pow(clampf((z - car.f + 0.62) / 0.52, 0.0, 1.0), 2.2) - 0.11 * pow(clampf((car.r + 0.60 - z) / 0.50, 0.0, 1.0), 2.2))
func _arch(z: float) -> float:      # lower edge of the body, up and over the wheels
	for a: float in car.ax:
		var d: float = absf(z - a); var r: float = car.R + 0.055
		if d < r - 0.002: return maxf(car.lo, car.R + sqrt(r * r - d * d))
	return car.lo
func _sheet(P: Array, pick: Callable) -> void:      # a smooth grid of points; pick(row, column) names the material
	var N := []
	for i in P.size():
		var row := PackedVector3Array()
		for k in P[i].size():
			var u: Vector3 = P[i][mini(k + 1, P[i].size() - 1)] - P[i][maxi(k - 1, 0)]; var v: Vector3 = P[mini(i + 1, P.size() - 1)][k] - P[maxi(i - 1, 0)][k]; row.push_back(u.cross(v).normalized())
		N.push_back(row)
	_grid(P, N, pick)
func _grid(P: Array, N: Array, pick: Callable) -> void:
	for i in P.size() - 1:
		for k in P[i].size() - 1:
			glow = 0.0; pick.call(i, k)
			for h: Array in [[i, k], [i + 1, k], [i + 1, k + 1], [i, k], [i + 1, k + 1], [i, k + 1]]: _v(P[h[0]][h[1]], N[h[0]][h[1]])
	glow = 0.0
func _pane(b: float, t: float, v: float) -> Vector3:      # a point of the side of the cabin, from z = b at the foot to z = t at the roof
	var y0 := _along(car.belt, b); return Vector3(lerpf(_flank(y0, b) * 0.985, car.w * (0.91 if car.end == 0.0 else 0.755), v) + 0.10 * v * (1.0 - v), lerpf(y0, car.side, v), lerpf(b, t, v))
func _groove(pts: Array, wide: float, mat: Variant) -> void:      # the gap round a door, a strip along the side
	for x: float in [-1.0, 1.0]:
		use(mat)
		for i in pts.size() - 1:
			var a: Vector2 = pts[i]; var b: Vector2 = pts[i + 1]; var n := maxi(int(a.distance_to(b) / 0.22), 1); var o := (b - a).normalized().orthogonal() * wide * 0.5
			for k in n:
				var v := []
				for h: Vector2 in [a.lerp(b, float(k) / n) - o, a.lerp(b, float(k + 1) / n) - o, a.lerp(b, float(k + 1) / n) + o, a.lerp(b, float(k) / n) + o]: v.push_back(Vector3(x * (_flank(h.y, h.x) + 0.007), h.y, h.x))
				_patch(v, Vector3(x, 0, 0))
func _wheel(z: float, x: float) -> void:
	var R: float = car.R; var out: float = _flank(R, z) - 0.012; var n := 16; use(TYRE); rod(Vector3(x * (out - 0.21), R, z), Vector3(x * (out - 0.02), R, z), R, R, n, false)
	var ring := func(r0: float, r1: float, x0: float, x1: float, m: int) -> void:
		for k in m:
			var a := TAU * k / m; var b := TAU * (k + 1) / m; var v := []
			for q: Array in [[r0, x0, a], [r0, x0, b], [r1, x1, b], [r1, x1, a]]: v.push_back(Vector3(x * q[1], R + sin(q[2]) * q[0], z + cos(q[2]) * q[0]))
			_patch(v, Vector3(x, 0, 0))
	ring.call(R, R * 0.68, out - 0.02, out, n); use("steel"); ring.call(R * 0.69, R * 0.61, out - 0.001, out - 0.022, n)
	use(BLACK); ring.call(R * 0.62, 0.0, out - 0.055, out - 0.06, 10); use("steel"); ring.call(R * 0.17, 0.0, out - 0.012, out - 0.008, 8)
	for k in 5:
		var a := TAU * k / 5.0 + 0.3; var d := Vector3(0, sin(a), cos(a)); var e := Vector3(0, cos(a), -sin(a)); var o := Vector3(x * (out - 0.014), R, z); var q := Vector3(x * (out - 0.022), R, z)
		_patch([o + d * R * 0.10 - e * 0.036, q + d * R * 0.65 - e * 0.030, q + d * R * 0.65 + e * 0.030, o + d * R * 0.10 + e * 0.036], Vector3(x, 0, 0))


func _body(kind: String) -> void:
	car = ROAD[kind]; var f: float = car.f; var r: float = car.r; var van: bool = kind == "van"; var zs := [f - 0.10, f - 0.20, f - 0.34, f - 0.52]; var reach: float = car.R + 0.055
	for a: float in car.ax:
		for k: float in [1.03, 0.999, 0.90, 0.62, 0.22, -0.22, -0.62, -0.90, -0.999, -1.03]: zs.push_back(a + reach * k)
	zs.append_array([0.45, -0.05, -0.55, r + 0.42, r + 0.26, r + 0.09]); zs = zs.filter(func(z: float) -> bool: return z <= f - 0.0999 and z >= r + 0.0899); zs.sort(); zs.reverse()
	for x: float in [-1.0, 1.0]:      # the sides
		var P := []; var N := []
		for z: float in zs:
			var low := _arch(z); var belt := _along(car.belt, z); var row := PackedVector3Array(); var nn := PackedVector3Array()
			for t: float in RISE:
				var y := maxf(lerpf(car.lo, belt, t), low + (belt - low) * t * 0.35); row.push_back(Vector3(x * _flank(y, z), y, z))
				nn.push_back(Vector3(x, -(_flank(y + 0.02, z) - _flank(y - 0.02, z)) / 0.04, -(_flank(y, z + 0.03) - _flank(y, z - 0.03)) / 0.06).normalized())
			P.push_back(row); N.push_back(nn)
		_grid(P, N, func(i: int, k: int) -> void:
			if k == 3 and zs[i] > f - 0.33: glow = 1.0; use(Color(0.34, 0.37, 0.40), 0.05)
			elif k == 3 and zs[i + 1] < r + 0.27: glow = 2.0; use(Color(0.36, 0.012, 0.010), 0.15)
			else: use(BLACK if k == 0 and (kind == "suv" or kind == "van") else PAINT))
		use(BLACK)
		for i in zs.size() - 1:      # inside of the wheel arches
			var a: Vector3 = P[i][0]; var b: Vector3 = P[i + 1][0]
			if maxf(a.y, b.y) > car.lo + 0.01: _patch([a, b, b - Vector3(x * 0.26, 0, 0), a - Vector3(x * 0.26, 0, 0)], Vector3(0, -1, 0))
	use(BLACK); box(Vector3(0, car.lo + 0.27, (f + r) * 0.5), Vector3((car.w - 0.25) * 2.0, 0.50, f - r - 0.30))
	var deck := []; var few := zs.filter(func(z: float) -> bool: return not car.ax.any(func(a: float) -> bool: return absf(z - a) < reach * 1.1 and absf(z - a) > 0.01) or z > f - 0.5 or z < r + 0.45)
	for z: float in few:
		var row := PackedVector3Array(); var b := _along(car.belt, z)
		for u: float in ACROSS: row.push_back(Vector3(u * _flank(b, z), b + (_along(car.deck, z) - b) * (1.0 - pow(absf(u), 3.0)), z))
		deck.push_back(row)
	_sheet(deck, func(_i: int, _k: int) -> void: use(PAINT))
	for e: Array in [[1.0, f, 0.10, 0], [-1.0, r, 0.09, zs.size() - 1]]:      # front and rear
		var z: float = zs[e[3]]; var rows := []; var b := _along(car.belt, z)
		for t: float in RISE:
			var row := PackedVector3Array(); var y := lerpf(car.lo, b, t)
			for u: float in ACROSS: row.push_back(Vector3(u * _flank(y, z), y, z + e[0] * (e[2] * (1.0 - pow(absf(u), 2.6)) - 0.05 * (1.0 - u * u) * pow(absf(t * 1.7 - 0.7), 2.0))))
			rows.push_back(row)
		rows.push_back(deck[0 if e[0] > 0.0 else -1])
		_sheet(rows, func(i: int, k: int) -> void:
			if i == 3 and (k in [0, 5] or k in [1, 4] and e[0] > 0.0): glow = 1.0 if e[0] > 0.0 else 2.0; use(Color(0.34, 0.37, 0.40) if e[0] > 0.0 else Color(0.36, 0.012, 0.010), 0.06 if e[0] > 0.0 else 0.15)
			elif i == 0 or e[0] > 0.0 and (i == 1 and k in [1, 2, 3, 4] or i == 3): use(BLACK)
			else: use(PAINT))
		var py: float = car.lo + (b - car.lo) * (0.47 if e[0] > 0.0 else 0.58); use(Color(0.62, 0.62, 0.60)); box(Vector3(0, py, e[1] - e[0] * 0.004), Vector3(0.52, 0.11, 0.03)); use(Color(0.02, 0.07, 0.36)); box(Vector3(-0.24 * e[0], py, e[1] - e[0] * 0.002), Vector3(0.04, 0.11, 0.03))
		if e[0] > 0.0: use("steel"); box(Vector3(0, car.lo + (b - car.lo) * 0.74, f - 0.008), Vector3(0.13, 0.08, 0.02))
	# ---- the cabin
	var b0: float = car.cowl; var t0: float = car.rf; var b1: float = car.rb; var t1: float = car.rr; var cols := [[b0, t0], [b0 - 0.12, t0 - 0.05]]; var mats := [PAINT]
	for q: float in car.posts: cols.append_array([[q + 0.05, q + 0.045], [q - 0.05, q - 0.045]]); mats.append_array([GLASS, TRIM])
	if not van: cols.push_back([b1 + car.end, t1 + car.end * 0.42]); mats.push_back(GLASS)
	cols.push_back([b1, t1]); mats.push_back(PAINT)
	for x: float in [-1.0, 1.0]:
		var rows := []
		for v: float in [0.0, 0.07, 0.5, 0.90, 1.0]:
			var row := PackedVector3Array()
			for q: Array in cols: var p := _pane(q[0], q[1], v); row.push_back(Vector3(p.x * x, p.y, p.z))
			rows.push_back(row)
		_sheet(rows, func(i: int, k: int) -> void: use(PAINT if i == 3 or mats[k] is String and mats[k] == PAINT else TRIM if i == 0 else mats[k], 0.35))
	var crown := func(u: float) -> float: return (car.top - car.side) * (1.0 - pow(absf(u), 2.6))
	for e: Array in [[b0, t0, 0.11], [b1, t1, -0.05]]:
		var rows := []
		for v: float in [0.0, 0.08, 0.5, 0.93, 1.0]:
			var row := PackedVector3Array(); var p := _pane(e[0], e[1], v)
			for u: float in [-1.0, -0.93, -0.5, 0.0, 0.5, 0.93, 1.0]: row.push_back(Vector3(u * p.x, p.y + v * crown.call(u) + (1.0 - v) * (1.0 - u * u) * 0.05, p.z + e[2] * (1.0 - u * u)))
			rows.push_back(row)
		_sheet(rows, func(i: int, k: int) -> void: use(PAINT if k in [0, 5] or van and e[2] < 0.0 and (i == 1) else TRIM if i in [0, 3] else GLASS, 0.35))
	var roof := []
	for i in 5:
		var row := PackedVector3Array(); var h := i / 4.0; var p := _pane(b0, t0, 1.0); var q := _pane(b1, t1, 1.0)
		for u: float in [-1.0, -0.93, -0.5, 0.0, 0.5, 0.93, 1.0]: row.push_back(Vector3(u * lerpf(p.x, q.x, h), car.side + crown.call(u) + 0.03 * sin(PI * h) * (1.0 - u * u), lerpf(p.z + 0.11 * (1.0 - u * u), q.z - 0.05 * (1.0 - u * u), h)))
		roof.push_back(row)
	_sheet(roof, func(_i: int, _k: int) -> void: use(PAINT))
	# ---- doors, handles, mirrors, wheels
	var low: float = car.lo + 0.13; var d0: float = car.ax[0] - reach - 0.10; var m: float = car.posts[0]; var d2: float = car.ax[1] + reach + 0.05; var top := func(z: float) -> float: return _along(car.belt, z) - 0.004
	_groove([Vector2(d0, top.call(d0)), Vector2(d0 + 0.03, low + 0.25), Vector2(d0 - 0.02, low), Vector2(m, low), Vector2(m, top.call(m))], 0.014, SEAM)
	if kind in ["sedan", "estate", "hatch", "suv"]: _groove([Vector2(m, low), Vector2(d2, low), Vector2(d2 - 0.02, low + 0.22), Vector2(d2 - 0.34, top.call(d2) - 0.12), Vector2(d2 - 0.34, top.call(d2 - 0.34))], 0.014, SEAM)
	elif van: _groove([Vector2(m - 1.12, low), Vector2(m - 1.12, top.call(m - 1.12))], 0.014, SEAM); _groove([Vector2(m - 0.05, top.call(m) - 0.06), Vector2(r + 0.30, top.call(r + 0.3) - 0.06)], 0.022, SEAM)
	var shelf := func(z: float) -> float: return _along(car.belt, z) - 0.13
	for hz: float in ([m + 0.15, d2 - 0.16] if kind in ["sedan", "estate", "hatch", "suv"] else [m + 0.15]):
		for x: float in [-1.0, 1.0]: use(PAINT if kind != "van" else BLACK); box(Vector3(x * (_flank(shelf.call(hz), hz) + 0.014), shelf.call(hz), hz), Vector3(0.024, 0.028, 0.18))
	for x: float in [-1.0, 1.0]:
		var mz: float = b0 - 0.24; var my := _along(car.belt, mz) + 0.10; use(BLACK); box(Vector3(x * (_flank(my - 0.10, mz) + 0.015), my - 0.055, mz), Vector3(0.12, 0.03, 0.05)); use(PAINT); hull([[mz + 0.075, 0.045, my - 0.035, my + 0.035, 0.9], [mz + 0.03, 0.085, my - 0.065, my + 0.07, 0.9], [mz - 0.05, 0.095, my - 0.07, my + 0.075, 0.9]], 8, 0.6, func(_i: int, _k: int) -> Variant: return PAINT, x * (_flank(my - 0.10, mz) + 0.105))
		for z: float in car.ax: _wheel(z, x)


func _sign_taxi() -> void:
	var y := 1.47 + 0.10; use(BLACK); box(Vector3(0, y - 0.075, -0.25), Vector3(0.62, 0.035, 0.12)); glow = 3.0; use(Color(0.86, 0.84, 0.76), 0.3); box(Vector3(0, y, -0.25), Vector3(0.56, 0.13, 0.14)); glow = 0.0; use(BLACK)
	var dots := ["XXX", ".X.", ".X.", ".X.", ".X.", "", ".X.", "X.X", "XXX", "X.X", "X.X", "", "X.X", "X.X", ".X.", "X.X", "X.X", "", "X", "X", "X", "X", "X"]      # T A X I, 3 x 5 fields each
	for face: float in [1.0, -1.0]:
		var x := -0.205
		for l in 4:
			var w := 1 if l == 3 else 3
			for r in 5:
				var row: String = dots[l * 6 + r]
				for c_ in w:
					if row[c_] == "X": box(Vector3((x + (c_ + 0.5) * 0.034) * face, y + 0.040 - r * 0.020, -0.25 + 0.072 * face), Vector3(0.034, 0.020, 0.004))
			x += w * 0.034 + 0.028


const TYRE := Color(0.016, 0.016, 0.018); const SEAM := Color(0.02, 0.02, 0.022)
## A line on the bodywork through points (z, y).
func _seam(st: Array, e: float, side: float, pts: Array, width: float, lift: float) -> void:
	for i in pts.size() - 1:
		var a: Vector2 = pts[i]; var b: Vector2 = pts[i + 1]; var n := maxi(int(a.distance_to(b) / 0.35), 1); var o := (b - a).normalized().orthogonal() * width * 0.5
		for k in n:
			var p := a.lerp(b, float(k) / n); var q := a.lerp(b, float(k + 1) / n); var v := []
			for h: Vector2 in [p - o, q - o, q + o, p + o]: v.push_back(Vector3(side * (_skin(st, e, h.x, h.y) + lift), h.y, h.x))
			_patch(v, Vector3(side, 0, 0))
## A corner point of a hull of 12 sides.
func _corner(q: Array, k: int) -> Vector3:
	var a := TAU * (k + 0.5) / 12.0; var x := signf(cos(a)) * pow(absf(cos(a)), 0.40); var y := signf(sin(a)) * pow(absf(sin(a)), 0.40); var t := y * 0.5 + 0.5
	return Vector3(x * q[1] * lerpf(1.0, q[4], t * t), lerpf(q[2], q[3], t), q[0])
## A painted strip along the upper edge of the cabin from station i to the next: so wide on the side and on the glass in front or behind.
func _pillar(st: Array, i: int, side: float, wide: float, front: float) -> void:
	var k := [1, 0, 2] if side > 0.0 else [4, 5, 3]; var out := Vector3(side, 0.9, signf(float(st[i][0]) - float(st[i + 1][0])) * (1.0 if i == 0 else -1.0)).normalized() * 0.010
	for h: Array in [[1, wide], [2, front]]:
		var v := []
		for e: Array in [[i, 0], [i + 1, 0], [i + 1, 1], [i, 1]]:
			var a := _corner(st[e[0]], k[0]); var b := _corner(st[e[0]], k[h[0]]); v.push_back((a if e[1] == 0 else a.lerp(b, minf(float(h[1]) / maxf(a.distance_to(b), 0.001), 1.0))) + out)
		_patch(v, out)
func _patch(v: Array, out: Vector3) -> void:
	if (v[2] - v[0]).cross(v[1] - v[0]).dot(out) > 0.0: tri(v[0], v[1], v[2]); tri(v[0], v[2], v[3])
	else: tri(v[0], v[2], v[1]); tri(v[0], v[3], v[2])


## Where the skin of a hull is, seen from its middle: half its width at z and height y.
func _skin(st: Array, e: float, z: float, y: float) -> float:
	for i in st.size() - 1:
		var p: Array = st[i]; var q: Array = st[i + 1]; if (z - p[0]) * (z - q[0]) > 0.0001: continue
		var k: float = (z - p[0]) / (q[0] - p[0]); var t := clampf((y - lerpf(p[2], q[2], k)) / (lerpf(p[3], q[3], k) - lerpf(p[2], q[2], k)), 0.0, 1.0)
		return pow(sqrt(maxf(1.0 - pow(absf(t * 2.0 - 1.0), 2.0 / e), 0.0)), e) * lerpf(p[1], q[1], k) * lerpf(1.0, lerpf(p[4], q[4], k), t * t)
	return 0.0
## A lamp that lies on the bodywork, from the end z0 round the corner to z1.
func _lamp(st: Array, e: float, side: float, z0: float, z1: float, inner: float, y0: float, y1: float, lift := 0.016) -> void:
	var out := signf(z0) * lift; var rows := []
	for h: float in [y0, (y0 + y1) * 0.5, y1]:
		var row := [Vector3(side * inner, h, z0 + out)]
		for k in 5: var z := lerpf(z0, z1, k / 4.0); row.push_back(Vector3(side * (_skin(st, e, z, h) + lift - 0.004), h, z + out * (1.0 - k / 4.0)))
		rows.push_back(row)
	for i in 2:
		for k in 5:
			var a: Vector3 = rows[i][k]; var b: Vector3 = rows[i][k + 1]; var d: Vector3 = rows[i + 1][k + 1]; var g: Vector3 = rows[i + 1][k]
			if (d - a).cross(b - a).dot(Vector3(side, 0, signf(z0))) > 0.0: tri(a, b, d); tri(a, d, g)
			else: tri(a, d, b); tri(a, g, d)


func _disc(p: Vector3, side: float, r: float, n: int) -> void:
	for k in n:
		var a := TAU * k / n; var b := TAU * (k + 1) / n; var q := p + Vector3(0, sin(a), cos(a)) * r; var t := p + Vector3(0, sin(b), cos(b)) * r
		if side > 0.0: tri(p, q, t)
		else: tri(p, t, q)


const YELLOW := Color(0.80, 0.52, 0.02)
func _tram(end: bool, L := 4.4) -> void:      # one section of a low-floor tram, 9 m or shorter, front towards +z
	var st := [[-L, 1.16, 0.30, 3.28, 0.93], [L, 1.16, 0.30, 3.28, 0.93]]
	if end: st = [[-L, 1.16, 0.30, 3.28, 0.93], [L - 1.6, 1.16, 0.30, 3.28, 0.93], [L - 0.5, 1.12, 0.34, 3.18, 0.90], [L + 0.15, 0.98, 0.42, 2.3, 0.92], [L + 0.32, 0.80, 0.50, 1.2, 0.95]]
	var yel := func(i: int, k: int) -> Variant: return YELLOW if k not in [1, 2, 3, 4] else GLASS if end and i > 1 else Color(0.50, 0.50, 0.48)      # roof, and the windscreen that runs down the nose
	hull(st, 14, 0.30, yel); glow = 3.0; use(GLASS)
	var z1 := L - (1.7 if end else 0.35)
	for x: float in [-1.0, 1.0]:
		var q := [Vector3(x * 1.168, 1.25, -L + 0.35), Vector3(x * 1.168, 1.25, z1), Vector3(x * 1.135, 2.55, z1), Vector3(x * 1.135, 2.55, -L + 0.35)]
		if x > 0.0: quad(q[0], q[1], q[2], q[3])
		else: quad(q[3], q[2], q[1], q[0])
	glow = 0.0
	for x: float in [-1.0, 1.0]:      # the windows are one dark band; doors with yellow leaves
		use(BLACK)
		for i in 5: box(Vector3(x * 1.152, 1.9, -L + 0.4 + i * (z1 + L - 0.4) / 4.0), Vector3(0.05, 1.34, 0.07))
		use(YELLOW)
		if x < 0.0 or not end:
			for d: float in [-0.72, 0.0, 0.72]: box(Vector3(x * 1.165, 1.45, -L * 0.18 + d), Vector3(0.05, 2.1, 0.06))
			box(Vector3(x * 1.165, 2.52, -L * 0.18), Vector3(0.05, 0.10, 1.5))
	use(BLACK); box(Vector3(0, 0.28, 0), Vector3(1.9, 0.36, 2 * L - 0.6)); box(Vector3(0, 1.75, -L - 0.25), Vector3(2.0, 2.6, 0.55))
	use("zinc"); box(Vector3(0, 3.42, -0.6), Vector3(1.5, 0.34, 4.2))
	if not end: use("iron"); rod(Vector3(-0.5, 3.6, 0.8), Vector3(-0.5, 4.8, -0.5), 0.03, 0.03, 4, false); rod(Vector3(0.5, 3.6, 0.8), Vector3(0.5, 4.8, -0.5), 0.03, 0.03, 4, false); rod(Vector3(-0.5, 4.8, -0.5), Vector3(0, 5.95, 0.5), 0.03, 0.03, 4, false); rod(Vector3(0.5, 4.8, -0.5), Vector3(0, 5.95, 0.5), 0.03, 0.03, 4, false); box(Vector3(0, 5.97, 0.5), Vector3(1.5, 0.05, 0.12))
	else:
		glow = 1.0; use(Color(0.8, 0.82, 0.84), 0.1)
		for x: float in [-0.62, 0.62]: box(Vector3(x, 0.92, L + 0.24), Vector3(0.26, 0.15, 0.12))
		sign_(Vector3(0, 2.90, L - 0.26), 0.92, 0.32, 0.74)


## Lamps with the number of the line, facing +z (or -z); the shader takes the number from city/signs.png.
func sign_(p: Vector3, w: float, h: float, lean := 0.0, back := false) -> void:
	glow = 4.0; c = Color.BLACK; var e := -1.0 if back else 1.0; var t := lean * h; var q := [Vector3(-w * 0.5 * e, -h * 0.5, t * 0.5 * e), Vector3(w * 0.5 * e, -h * 0.5, t * 0.5 * e), Vector3(w * 0.5 * e, h * 0.5, -t * 0.5 * e), Vector3(-w * 0.5 * e, h * 0.5, -t * 0.5 * e)]; var uv := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
	for i: int in [0, 2, 1, 0, 3, 2]: m = uv[i]; _v(p + q[i], Vector3(0, 0, e))
	glow = 0.0


const SUN := Color(0.80, 0.52, 0.02); const CREAM := Color(0.66, 0.64, 0.56); const GREEN := Color(0.015, 0.22, 0.155); const SKY := Color(0.015, 0.27, 0.58); const RED := Color(0.55, 0.035, 0.03)
## Cars of trams, HÉV, metro and trains. l half length, w half width, top, base = lower edge, sill and head of the windows, low and mid = colours below and between the windows,
## nose = how far the front leans back, cabs 0 none, 1 in front, 2 both ends, doors = places along the car, panto = place of the pantograph, high = wheels of a railway.
func _car_body(o: Dictionary) -> void:
	var L: float = o.l; var w: float = o.w; var T: float = o.top; var B: float = o.base; var a: float = o.sill; var b: float = o.head; var N: float = o.nose; var low: Color = o.low; var mid: Color = o.mid; var cabs: int = o.cabs; var zf := L - N if cabs > 0 else L; var zb := -L + N if cabs > 1 else -L
	var roof := func(_i: int, k: int) -> Variant: return Color(0.42, 0.42, 0.41) if k in [1, 2, 3, 4] else low
	var st := [[zb, w, B, T, 0.90], [zf, w, B, T, 0.90]]
	if cabs > 0: st.append_array([[zf + N * 0.55, w * 0.97, B, lerpf(a, T, 0.62), 0.92], [L, w * 0.90, B + 0.08, a, 0.95]])
	if cabs > 1: st = [[-L, w * 0.90, B + 0.08, a, 0.95], [zb - N * 0.55, w * 0.97, B, lerpf(a, T, 0.62), 0.92]] + st
	hull(st, 14, 0.26, roof); var wide := func(y: float) -> float: var t: float = (y - B) / (T - B); return w * lerpf(1.0, 0.90, t * t)
	for x: float in [-1.0, 1.0]:
		var side := func(y0: float, y1: float, z0: float, z1: float, out: float) -> void:
			var q := [Vector3(x * (wide.call(y0) + out), y0, z0), Vector3(x * (wide.call(y0) + out), y0, z1), Vector3(x * (wide.call(y1) + out), y1, z1), Vector3(x * (wide.call(y1) + out), y1, z0)]
			if x > 0.0: quad(q[0], q[3], q[2], q[1])
			else: quad(q[0], q[1], q[2], q[3])
		if mid != low: use(mid); side.call(a - 0.10, b + 0.12, zb, zf, 0.006)
		if o.has("stripe"): use(o.stripe); var h: Array = o.get("band", [a - 0.34, a - 0.16]); side.call(h[0], h[1], zb, zf, 0.008)
		if not o.has("blind"):
			glow = 3.0; use(GLASS); var D: Array = o.doors; var E := [zb + 0.25]
			for z: float in D: E.append_array([z - 0.68, z + 0.68])
			E.push_back(zf - 0.15)
			for i in range(0, E.size(), 2):
				var g: float = E[i + 1] - E[i]; var n := maxi(roundi(g / 1.45), 1)
				if g > 0.5:
					for k in n: side.call(a, b, E[i] + g * k / n + 0.05, E[i] + g * (k + 1) / n - 0.05, 0.014)
			for z: float in D: side.call(a - 0.35, b + 0.05, z - 0.52, z - 0.05, 0.022); side.call(a - 0.35, b + 0.05, z + 0.05, z + 0.52, 0.022)
			glow = 0.0; use(o.get("door", low))
			for z: float in D: side.call(B + 0.05, b + 0.16, z - 0.62, z + 0.62, 0.018)
		else: glow = 3.0; use(GLASS); side.call(a, b, zf - 0.9, zf - 0.15, 0.014); side.call(a, b, zb + 0.15, zb + 0.9, 0.014); glow = 0.0
	for e: float in ([1.0, -1.0] if cabs == 2 else ([1.0] if cabs == 1 else [])):
		var y1: float = lerpf(a, T, 0.62); var q := [Vector3(-w * 0.80, a + 0.02, e * (L + 0.01)), Vector3(w * 0.80, a + 0.02, e * (L + 0.01)), Vector3(w * 0.82, y1, e * (L - N * 0.45 + 0.03)), Vector3(-w * 0.82, y1, e * (L - N * 0.45 + 0.03))]
		glow = 3.0; use(GLASS)
		if e > 0.0: quad(q[0], q[3], q[2], q[1])
		else: quad(q[0], q[1], q[2], q[3])
		glow = 0.0; use(BLACK); box(Vector3(0, y1 + 0.17, e * (L - N * 0.72)), Vector3(w * 1.30, 0.30, 0.30 + N * 0.35)); sign_(Vector3(0, y1 + 0.17, e * (L - N * 0.72 + 0.155 + N * 0.175)), 0.80, 0.27, 0.0, e < 0.0)
		glow = 1.0 if e > 0.0 else 2.0; use(Color(0.8, 0.82, 0.84) if e > 0.0 else Color(0.34, 0.012, 0.01), 0.1)
		for x: float in [-w * 0.62, w * 0.62]: box(Vector3(x, a - 0.42, e * (L - 0.01)), Vector3(0.24, 0.17, 0.10))
		glow = 0.0
		if o.has("band"): use(o.stripe); box(Vector3(0, (o.band[0] + o.band[1]) * 0.5, e * (L - 0.03)), Vector3(w * 1.72, o.band[1] - o.band[0], 0.08))
		use(BLACK); box(Vector3(0, B + 0.12, e * (L - 0.02)), Vector3(w * 1.5, 0.22, 0.14))
	use(BLACK); box(Vector3(0, B - 0.05, 0), Vector3(w * 1.6, 0.30, 2 * L - 1.0)); var wheel := 0.46 if o.has("high") else 0.33; var bogie: float = L - (2.9 if L > 8.0 else 2.0 if L > 6.0 else 1.4)
	for z: float in ([bogie, -bogie] if L > 6.0 else [0.0]):
		box(Vector3(0, wheel + 0.06, z), Vector3(w * 1.45, 0.34, 2.9)); use("steel")
		for d: float in [-1.05, 1.05]:
			for x: float in [-0.76, 0.76]: rod(Vector3(x - 0.05, wheel, z + d), Vector3(x + 0.05, wheel, z + d), wheel, wheel, 10)
		use(BLACK)
	if cabs < 2 and not o.has("blind"): box(Vector3(0, (B + b) * 0.5 + 0.30, -L - 0.22), Vector3(w * 1.55, b - B + 0.30, 0.50))
	use("zinc")
	for z: float in [-L * 0.45, L * 0.30]: box(Vector3(0, T + 0.08, z), Vector3(w * 1.05, 0.26, minf(L * 0.42, 2.6)))
	if o.has("panto"):
		var z0: float = o.panto; use("iron")
		for x: float in [-0.5, 0.5]: rod(Vector3(x, T + 0.1, z0 + 0.8), Vector3(x, T + 1.35, z0 - 0.5), 0.03, 0.03, 4, false); rod(Vector3(x, T + 1.35, z0 - 0.5), Vector3(x * 0.4, 5.72, z0 + 0.5), 0.03, 0.03, 4, false)
		box(Vector3(0, 5.74, z0 + 0.5), Vector3(1.5, 0.05, 0.12))


## Buses: part 0 whole (12 m), 1 front half, 2 rear half of an articulated one. The origin is the front axle; of the rear half the joint.
func _bus(part: int, col: Color, poles := false) -> void:
	var z1 := 2.65; var z0: float = [-9.3, -7.35, -7.6][part]; var w := 1.26; var T := 3.02
	if part == 2: z1 = -0.35
	var skin := func(_i: int, k: int) -> Variant: return Color(0.60, 0.60, 0.59) if k in [1, 2, 3, 4] else col
	var st := [[z0, w * 0.96, 0.34, T - 0.03, 0.95], [z0 + 0.25, w, 0.30, T, 0.95], [z1 - 0.45 if part < 2 else z1, w, 0.30, T, 0.95]]
	if part < 2: st.append_array([[z1 - 0.12, w * 0.98, 0.30, T - 0.05, 0.94], [z1, w * 0.90, 0.36, T - 0.22, 0.92]])
	hull(st, 14, 0.22, skin); var L := z1 - z0; var doors: Array = [[1.75, -2.9, -7.6], [1.75, -3.6], [-1.9, -6.0]][part]
	for x: float in [-1.0, 1.0]:
		var side := func(y0: float, y1: float, a: float, b: float, out: float) -> void:
			var q := [Vector3(x * (w * 1.0 + out), y0, a), Vector3(x * (w + out), y0, b), Vector3(x * (w * 0.955 + out), y1, b), Vector3(x * (w * 0.955 + out), y1, a)]
			if x > 0.0: quad(q[0], q[3], q[2], q[1])
			else: quad(q[0], q[1], q[2], q[3])
		glow = 3.0; use(GLASS); var n := roundi(L / 1.5)
		for k in n: side.call(1.22, 2.52, z0 + 0.35 + (L - 0.55) * k / n + 0.03, z0 + 0.35 + (L - 0.55) * (k + 1) / n - 0.03, 0.012)
		glow = 0.0; use(BLACK); side.call(1.14, 2.62, z0 + 0.20, z1 - 0.12, 0.006)
		if x < 0.0:      # doors on the right hand side
			glow = 3.0; use(GLASS)
			for z: float in doors: side.call(0.48, 2.42, z - 0.56, z - 0.04, 0.024); side.call(0.48, 2.42, z + 0.04, z + 0.56, 0.024)
			glow = 0.0; use(BLACK)
			for z: float in doors: side.call(0.36, 2.56, z - 0.63, z + 0.63, 0.016)
	if part < 2:
		glow = 3.0; use(GLASS); quad(Vector3(-1.08, 1.05, z1 + 0.012), Vector3(-1.04, 2.45, z1 + 0.012), Vector3(1.04, 2.45, z1 + 0.012), Vector3(1.08, 1.05, z1 + 0.012)); glow = 0.0
		use(BLACK); box(Vector3(0, 2.66, z1 - 0.10), Vector3(2.0, 0.36, 0.20)); sign_(Vector3(0, 2.66, z1 + 0.008), 0.72, 0.30)
		for x: float in [-1.0, 1.0]: box(Vector3(x * 1.42, 2.30, z1 + 0.12), Vector3(0.18, 0.40, 0.16)); box(Vector3(x * 1.34, 2.60, z1 + 0.02), Vector3(0.30, 0.06, 0.10))
		glow = 1.0; use(Color(0.8, 0.82, 0.84), 0.1)
		for x: float in [-0.86, 0.86]: box(Vector3(x, 0.72, z1 - 0.02), Vector3(0.40, 0.17, 0.10))
		glow = 0.0
	else: use(BLACK); box(Vector3(0, 1.65, 0.0), Vector3(2.20, 2.45, 1.0))
	if part != 1:
		glow = 3.0; use(GLASS); quad(Vector3(-1.0, 1.55, z0 - 0.012), Vector3(1.0, 1.55, z0 - 0.012), Vector3(0.96, 2.5, z0 + 0.004), Vector3(-0.96, 2.5, z0 + 0.004)); sign_(Vector3(0, 2.74, z0 - 0.02), 0.62, 0.24, 0.0, true); glow = 2.0; use(Color(0.34, 0.012, 0.01), 0.2)
		for x: float in [-1.05, 1.05]: box(Vector3(x, 1.0, z0 - 0.005), Vector3(0.20, 0.46, 0.06))
		glow = 0.0
	for z: float in [[0.0, -5.9], [0.0, -5.9], [-4.3]][part]:
		for x: float in [-1.0, 1.0]:
			use(BLACK); _disc(Vector3(x * (w + 0.026), 0.50, z), x, 0.60, 14); rod(Vector3(x * (w - 0.30), 0.48, z), Vector3(x * (w + 0.034), 0.48, z), 0.48, 0.48, 14, false); _disc(Vector3(x * (w + 0.036), 0.48, z), x, 0.48, 14); use("steel"); _disc(Vector3(x * (w + 0.042), 0.48, z), x, 0.28, 10)
	use("zinc"); box(Vector3(0, T + 0.10, lerpf(z0, z1, 0.35)), Vector3(1.7, 0.24, 2.4))
	if part != 2: box(Vector3(0, T + 0.08, lerpf(z0, z1, 0.72)), Vector3(1.5, 0.18, 1.6))
	if poles:
		use("iron"); var zp := z0 + 5.2
		for x: float in [-0.32, 0.32]: rod(Vector3(x, T + 0.25, zp), Vector3(x, 5.55, zp - 5.6), 0.03, 0.022, 5, false)


func _ferry() -> void:      # small passenger ferry, 20 m
	var hullc := func(_i: int, k: int) -> Variant: return Color(0.05, 0.10, 0.20) if k > 7 else Color(0.66, 0.66, 0.64)
	hull([[10.0, 0.2, 0.1, 1.6, 1.3], [7.0, 1.7, -0.4, 1.4, 1.1], [0.0, 2.3, -0.6, 1.3, 1.0], [-7.5, 2.2, -0.6, 1.3, 1.0], [-9.8, 1.8, -0.2, 1.3, 1.0]], 16, 0.55, hullc)
	use(Color(0.62, 0.62, 0.60)); box(Vector3(0, 3.35, -1.6), Vector3(4.2, 0.14, 13.0)); glow = 3.0; use(GLASS); box(Vector3(0, 2.4, -1.6), Vector3(3.8, 1.7, 12.0)); glow = 0.0; use(Color(0.62, 0.62, 0.60))
	for i in 8:
		for x: float in [-1.93, 1.93]: box(Vector3(x, 2.4, -7.6 + i * 1.7), Vector3(0.06, 1.75, 0.10))
	box(Vector3(0, 4.2, 2.4), Vector3(2.0, 1.6, 1.9)); glow = 3.0; use(GLASS); box(Vector3(0, 4.4, 2.5), Vector3(2.06, 0.7, 2.0)); glow = 0.0


## Railway stock in boxes: half length, half width, height; colours of skirt, stripe and window band; cabs 0 none, 1 in front with a pantograph, 2 both ends.
func _train(L: float, w: float, top: float, c: Array, cabs: int) -> void:
	var y0 := 0.78; var y1 := y0 + (top - y0) * 0.36; var y2 := top * 0.90; var wy := (y1 + y2) * 0.5 + 0.06; var wh := (y2 - y1) * 0.62
	use(BLACK); box(Vector3(0, 0.62, 0), Vector3(w * 1.6, 0.34, 2 * L - 0.5))
	for z: float in [-L * 0.62, L * 0.62]:
		box(Vector3(0, 0.36, z), Vector3(w * 1.25, 0.5, 2.1))
	for z: float in [-L - 0.12, L + 0.12]: box(Vector3(0, 0.66, z), Vector3(0.3, 0.24, 0.36))
	use(c[0]); box(Vector3(0, (y0 + y1) * 0.5, 0), Vector3(2 * w, y1 - y0, 2 * L))
	use(c[1]); box(Vector3(0, y1 - 0.06, 0), Vector3(2 * w + 0.02, 0.14, 2 * L + 0.02))
	use(c[2]); box(Vector3(0, (y1 + y2) * 0.5, 0), Vector3(2 * w - 0.02, y2 - y1, 2 * L - 0.04))
	use("zinc"); box(Vector3(0, (y2 + top) * 0.5 - 0.03, 0), Vector3(2 * w - 0.3, top - y2 + 0.06, 2 * L - 0.1)); box(Vector3(0, y2 + 0.05, 0), Vector3(2 * w, 0.1, 2 * L))
	glow = 3.0; use(GLASS); var n := 3 if cabs == 2 else int(L * 1.25)
	for i in n:
		var z := (i - (n - 1) * 0.5) * (2 * L - 1.2) / n; box(Vector3(0, wy, z), Vector3(2 * w + 0.03, wh, (2 * L - 1.2) / n - 0.32 if cabs != 2 else 0.9))
	for e: float in ([1.0, -1.0] if cabs == 2 else ([1.0] if cabs == 1 else [])):
		for x: float in [-w * 0.46, w * 0.46]: box(Vector3(x, wy + 0.04, e * (L - 0.005)), Vector3(w * 0.8, wh, 0.05))
	glow = 1.0; use(Color(0.8, 0.82, 0.84), 0.1)
	if cabs > 0:
		for x: float in [-w * 0.62, w * 0.62]: box(Vector3(x, y1 - 0.32, L + 0.02), Vector3(0.22, 0.2, 0.08))
	glow = 0.0; use(BLACK); box(Vector3(0, 1.75, -L - 0.2), Vector3(0.9, 1.7, 0.42) if cabs != 2 else Vector3(0.3, 0.2, 0.4))
	if cabs == 2: use("iron"); box(Vector3(0, top + 0.08, -0.6), Vector3(1.1, 0.22, 2.2)); box(Vector3(0.4, top + 0.25, 1.2), Vector3(0.24, 0.5, 0.3))
	if cabs == 1:
		use("iron")
		for x: float in [-0.5, 0.5]: rod(Vector3(x, top, 0.8), Vector3(x, 4.7, -0.5), 0.03, 0.03, 4, false); rod(Vector3(x, 4.7, -0.5), Vector3(x * 0.4, 5.72, 0.5), 0.03, 0.03, 4, false)
		rod(Vector3(-0.7, 5.74, 0.5), Vector3(0.7, 5.74, 0.5), 0.03, 0.03, 4, false)


func _boat() -> void:      # sightseeing boat, 32 m
	var hullc := func(_i: int, k: int) -> Variant: return Color(0.05, 0.10, 0.20) if k > 7 else Color(0.66, 0.66, 0.64)
	hull([[16.5, 0.15, 0.2, 2.1, 1.3], [13.0, 1.7, -0.5, 1.9, 1.15], [8.0, 2.8, -0.8, 1.7, 1.05], [0.0, 3.1, -0.8, 1.6, 1.0], [-12.0, 3.0, -0.8, 1.6, 1.0], [-15.5, 2.5, -0.3, 1.7, 1.0]], 16, 0.55, hullc)
	use(Color(0.62, 0.62, 0.60)); box(Vector3(0, 1.75, -2.5), Vector3(5.2, 0.3, 22.0)); box(Vector3(0, 3.95, -2.5), Vector3(5.6, 0.16, 22.6)); glow = 3.0; use(GLASS); box(Vector3(0, 2.9, -2.5), Vector3(5.0, 1.95, 21.6)); glow = 0.0
	use(Color(0.62, 0.62, 0.60))
	for i in 12:
		for x: float in [-2.53, 2.53]: box(Vector3(x, 2.9, -13.2 + i * 1.95), Vector3(0.07, 2.0, 0.12))
	box(Vector3(0, 5.0, 4.6), Vector3(2.6, 1.9, 2.4)); glow = 3.0; use(GLASS); box(Vector3(0, 5.3, 4.7), Vector3(2.66, 0.8, 2.5)); glow = 0.0
	use("steel")
	for x: float in [-2.7, 2.7]:
		for h: float in [4.5, 4.95]: box(Vector3(x, h, -5.0), Vector3(0.04, 0.04, 17.0))
		for i in 9: box(Vector3(x, 4.5, -13.4 + i * 2.1), Vector3(0.04, 0.95, 0.04))
	use("wood")
	for i in 7: box(Vector3(0, 4.35, -12.5 + i * 2.0), Vector3(4.0, 0.08, 0.5))


func _barge() -> void:      # cargo barge, 72 m
	var body := func(_i: int, k: int) -> Variant: return Color(0.20, 0.045, 0.03) if k > 7 else Color(0.06, 0.065, 0.07)
	hull([[36.0, 1.5, 0.3, 3.0, 1.1], [32.0, 4.4, -0.8, 2.6, 1.05], [26.0, 5.4, -1.2, 2.3, 1.0], [-30.0, 5.4, -1.2, 2.3, 1.0], [-35.0, 4.6, -0.5, 2.5, 1.0]], 16, 0.35, body)
	for i in 5: use(Color(0.16, 0.20, 0.17) if i % 2 else Color(0.22, 0.13, 0.08)); box(Vector3(0, 2.7, 21.0 - i * 10.2), Vector3(8.8, 1.2, 9.4))
	use(Color(0.62, 0.62, 0.60)); box(Vector3(0, 4.2, -29.5), Vector3(8.0, 4.0, 7.0)); box(Vector3(0, 7.2, -28.5), Vector3(5.0, 2.2, 3.4)); glow = 3.0; use(GLASS); box(Vector3(0, 7.5, -28.4), Vector3(5.1, 0.9, 3.5)); box(Vector3(0, 4.6, -29.5), Vector3(8.06, 0.8, 6.0)); glow = 0.0
