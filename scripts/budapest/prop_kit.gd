## Small generic models for the street and roof layers, built in code. Vertex COLOR = colour (alpha 0 = take the
## instance paint colour), UV = (roughness, metallic). Origin on the ground, +z = facing direction.
class_name PropKit
extends RefCounted

const PAINT := "paint"
const GLASS := "glass"
const BLACK := "black"
const MATS := {   # colour, roughness, metallic
	"paint": [Color(1, 1, 1, 0), 0.28, 0.25], "glass": [Color(0.018, 0.024, 0.028), 0.05, 0.0], "black": [Color(0.02, 0.02, 0.022), 0.75, 0.0],
	"iron": [Color(0.035, 0.04, 0.038), 0.48, 0.0], "steel": [Color(0.36, 0.37, 0.38), 0.35, 0.8], "galv": [Color(0.27, 0.28, 0.285), 0.58, 0.35], "wood": [Color(0.17, 0.09, 0.045), 0.65, 0.0],
	"stone": [Color(0.42, 0.39, 0.33), 0.9, 0.0], "bronze": [Color(0.075, 0.085, 0.06), 0.45, 0.6], "brick": [Color(0.27, 0.12, 0.075), 0.92, 0.0],
	"zinc": [Color(0.22, 0.23, 0.235), 0.5, 0.5], "plaster": [Color(0.48, 0.44, 0.36), 0.92, 0.0], "copper": [Color(0.10, 0.17, 0.14), 0.6, 0.2], "tile": [Color(0.24, 0.10, 0.065), 0.85, 0.0]}
var s: SurfaceTool
var c := Color.WHITE
var m := Vector2(0.8, 0.0)
var pic := [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO]      # place on the picture sheet + 1 (0 = plain colour)


var part := Vector2.ZERO      # what moves or blinks at a level crossing (kit.gdshader): (-1, 0) boom, (-2, 0) and (-2, 1) red lamps, (-2, 2) white lamp
const CAB := Color(0.80, 0.42, 0.012)      # all taxis of the city have had one yellow since 2013
var coat := Color(0, 0, 0, 0)      # a fixed colour in place of the paint
func use(k: Variant, rough := 0.6) -> void:
	if coat.a > 0.0 and k is String and k == PAINT: k = coat; rough = 0.28
	if k is Color: c = k; m = Vector2(rough, 0.0)
	else: c = MATS[k][0]; m = Vector2(MATS[k][1], MATS[k][2])


func tri(a: Vector3, b: Vector3, d: Vector3) -> void:
	var n := (d - a).cross(b - a).normalized()
	var i := 0
	for v: Vector3 in [a, b, d]:
		s.set_normal(n); s.set_color(c); s.set_uv(m); s.set_uv2(pic[i] if part == Vector2.ZERO else part); s.add_vertex(v); i += 1


func quad(a: Vector3, b: Vector3, d: Vector3, e: Vector3) -> void:
	tri(a, b, d); tri(a, d, e)


## A picture from data/details.png: corners bottom left, bottom right, top right, top left as the viewer sees them.
## Cells 0-15 are posters (each instance shows different ones), 16+ are signs. lit = glows at night.
func picture(cell: int, q: Array, lit := false, x0 := 0.0, x1 := 1.0) -> void:
	var r := Rect2(cell % 8 * 0.125, cell / 8 * 0.25, 0.125, 0.25) if cell < 16 else Rect2((cell - 16) % 8 * 0.125, 0.5 + (cell - 16) / 8 * 0.125, 0.125, 0.125); r = r.grow(-0.0015)
	var u := func(x: float, y: float) -> Vector2: return Vector2(1.0 + r.position.x + r.size.x * x, (3.0 if lit else 1.0) + r.position.y + r.size.y * y)
	var t := [u.call(x0, 1.0), u.call(x1, 1.0), u.call(x1, 0.0), u.call(x0, 0.0)]; use(Color.WHITE, 0.45)
	pic = [t[0], t[1], t[2]]; tri(q[0], q[1], q[2]); pic = [t[0], t[2], t[3]]; tri(q[0], q[2], q[3]); pic = [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO]


## Upright picture centred at p, facing +z (or -z).
func board(cell: int, p: Vector3, w: float, h: float, back := false, lit := false) -> void:
	var x := Vector3(-w if back else w, 0, 0) * 0.5; var y := Vector3(0, h * 0.5, 0); picture(cell, [p - x - y, p + x - y, p + x + y, p - x + y], lit)


func _ring(p: Vector3, r: float, t: float, n := 14) -> void:      # wheel in the yz plane
	for k in n:
		var a := TAU * k / n; var b := TAU * (k + 1) / n; var A := Vector3(0, sin(a), cos(a)); var B := Vector3(0, sin(b), cos(b)); var h := Vector3(t, 0, 0)
		quad(p + A * r - h, p + B * r - h, p + B * r + h, p + A * r + h); quad(p + A * r + h, p + B * r + h, p + B * (r - 0.045), p + A * (r - 0.045)); quad(p + A * r - h, p + B * r - h, p + B * (r - 0.045), p + A * (r - 0.045))


## Bicycle standing at p, front towards +z.
func bicycle(p: Vector3, col: Variant) -> void:
	use("black"); _ring(p + Vector3(0, 0.34, 0.52), 0.34, 0.018); _ring(p + Vector3(0, 0.34, -0.52), 0.34, 0.018)
	use(col, 0.35)
	var j := [Vector3(0, 0.34, -0.52), Vector3(0, 0.30, -0.08), Vector3(0, 0.82, -0.20), Vector3(0, 0.80, 0.34), Vector3(0, 0.34, 0.52)]
	for e: Array in [[0, 1], [0, 2], [1, 2], [2, 3], [1, 3], [3, 4]]: rod(p + j[e[0]], p + j[e[1]], 0.02, 0.02, 5, false)
	use("black"); box(p + Vector3(0, 0.94, -0.23), Vector3(0.13, 0.05, 0.26)); rod(p + j[2], p + Vector3(0, 0.93, -0.23), 0.014, 0.014, 5, false); rod(p + j[3], p + Vector3(0, 1.0, 0.30), 0.014, 0.014, 5, false); rod(p + Vector3(-0.27, 1.02, 0.24), p + Vector3(0.27, 1.02, 0.24), 0.016, 0.016, 5)
	use("steel"); box(p + Vector3(0.05, 0.30, -0.08), Vector3(0.02, 0.17, 0.17)); box(p + Vector3(0, 0.72, -0.60), Vector3(0.13, 0.02, 0.32))


## Leaf of a gate: hinged at h, reaching w metres along d, bars up to y metres.
func _leaf(h: Vector3, d: Vector3, w: float, y: float) -> void:
	for v: float in [0.14, y - 0.12]: rod(h + Vector3(0, v, 0), h + d * w + Vector3(0, v, 0), 0.022, 0.022, 5)
	var n := int(w / 0.125)
	for i in n + 1: rod(h + d * w * i / n + Vector3(0, 0.08, 0), h + d * w * i / n + Vector3(0, y, 0), 0.011, 0.011, 4, false)


func box(p: Vector3, z: Vector3) -> void:
	var q: Array[Vector3] = []
	for i in 8: q.push_back(p + Vector3((i & 1) - 0.5, ((i >> 1) & 1) - 0.5, ((i >> 2) & 1) - 0.5) * z)
	for f: Array in [[0, 1, 3, 2], [5, 4, 6, 7], [4, 0, 2, 6], [1, 5, 7, 3], [2, 3, 7, 6], [4, 5, 1, 0]]:
		quad(q[f[0]], q[f[1]], q[f[2]], q[f[3]])


func rod(a: Vector3, b: Vector3, r0: float, r1: float, n := 8, cap := true) -> void:
	var d := (b - a).normalized()
	var x := d.cross(Vector3.UP if absf(d.y) < 0.9 else Vector3.RIGHT).normalized(); var y := d.cross(x)
	for i in n:
		var p := x * cos(TAU * i / n) + y * sin(TAU * i / n); var q := x * cos(TAU * (i + 1) / n) + y * sin(TAU * (i + 1) / n)
		quad(a + p * r0, a + q * r0, b + q * r1, b + p * r1)
		if cap: tri(b, b + p * r1, b + q * r1); tri(a, a + q * r0, a + p * r0)


## Cross-sections along z: [z, half width bottom, half width top, y bottom, y top]; one material per span,
## or four: [bottom, right, top, left].
func loft(sec: Array, mats: Array) -> void:
	var ring := func(a: Array) -> Array: return [Vector3(-a[1], a[3], a[0]), Vector3(a[1], a[3], a[0]), Vector3(a[2], a[4], a[0]), Vector3(-a[2], a[4], a[0])]
	for i in sec.size() - 1:
		var A: Array = ring.call(sec[i]); var B: Array = ring.call(sec[i + 1])
		for k in 4:
			use(mats[i][k] if mats[i] is Array else mats[i]); quad(A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k])
	for e: int in [0, sec.size() - 1]:
		var A: Array = ring.call(sec[e]); var q: Variant = mats[mini(e, mats.size() - 1)]
		use(q[1] if q is Array else q); quad(A[0], A[1], A[2], A[3])


## Smooth body through points: radii (across, front to back) at each, closed at both ends.
func tube(p: Array, r: Array, n := 10, side := Vector3.RIGHT) -> void:
	var rings := []; var nor := []
	for i in p.size():
		var d: Vector3 = ((p[mini(i + 1, p.size() - 1)] as Vector3) - (p[maxi(i - 1, 0)] as Vector3)).normalized(); var x := (side - d * side.dot(d)).normalized(); var y := d.cross(x); var q: Vector2 = r[i] if r[i] is Vector2 else Vector2(r[i], r[i]); var a := PackedVector3Array(); var b := PackedVector3Array()
		for k in n: var t := TAU * k / n; a.push_back(p[i] + x * cos(t) * q.x + y * sin(t) * q.y); b.push_back((x * cos(t) / maxf(q.x, 0.01) + y * sin(t) / maxf(q.y, 0.01)).normalized())
		rings.push_back(a); nor.push_back(b)
	var put := func(v: Vector3, w: Vector3) -> void: s.set_normal(w); s.set_color(c); s.set_uv(m); s.set_uv2(Vector2(0, 9)); s.add_vertex(v)
	for i in p.size() - 1:
		for k in n:
			var l := (k + 1) % n
			for e: Array in [[i, k], [i, l], [i + 1, l], [i, k], [i + 1, l], [i + 1, k]]: put.call(rings[e[0]][e[1]], nor[e[0]][e[1]])
	for e: int in [0, p.size() - 1]:
		var w: Vector3 = (((p[0] as Vector3) - (p[1] as Vector3)) if e == 0 else ((p[-1] as Vector3) - (p[-2] as Vector3))).normalized()
		for k in n:
			var tr := [p[e], rings[e][(k + 1) % n], rings[e][k]] if e == 0 else [p[e], rings[e][k], rings[e][(k + 1) % n]]
			for v: Vector3 in tr: put.call(v, w)


## Human figure, k times life size, standing at o. pose: stand, orator, seat, rider, bust
func man(o: Vector3, k: float, pose: String) -> void:
	var P := func(x: float, y: float, z: float) -> Vector3: return o + Vector3(x, y, z) * k
	var R := func(a: float, b: float) -> Vector2: return Vector2(a, b) * k
	var h := 0.0 if pose in ["stand", "orator"] else (-0.42 if pose == "seat" else (-0.80 if pose == "rider" else -1.18))      # height of the hips against a standing man
	tube([P.call(0, 1.50 + h, 0.0), P.call(0, 1.57 + h, 0.01), P.call(0, 1.62 + h, 0.02), P.call(0, 1.70 + h, 0.02), P.call(0, 1.755 + h, 0.01), P.call(0, 1.79 + h, 0.005), P.call(0, 1.805 + h, 0.0)], [R.call(0.068, 0.068), R.call(0.062, 0.067), R.call(0.076, 0.094), R.call(0.086, 0.106), R.call(0.078, 0.096), R.call(0.050, 0.064), R.call(0.012, 0.015)], 12)
	tube([P.call(0, 1.66 + h, 0.115), P.call(0, 1.635 + h, 0.145)], [0.016 * k, 0.020 * k], 5); tube([P.call(0, 1.60 + h, 0.085), P.call(0, 1.54 + h, 0.095)], [R.call(0.05, 0.035), R.call(0.02, 0.015)], 7)      # nose, beard
	if pose == "bust": tube([P.call(0, 1.16 + h, 0), P.call(0, 1.24 + h, 0), P.call(0, 1.36 + h, 0.01), P.call(0, 1.45 + h, 0), P.call(0, 1.52 + h, 0)], [R.call(0.13, 0.10), R.call(0.20, 0.13), R.call(0.25, 0.14), R.call(0.20, 0.11), R.call(0.07, 0.07)], 14); return
	tube([P.call(0, 0.90 + h, 0), P.call(0, 1.08 + h, 0.01), P.call(0, 1.30 + h, 0.02), P.call(0, 1.43 + h, 0), P.call(0, 1.51 + h, 0)], [R.call(0.18, 0.14), R.call(0.165, 0.125), R.call(0.21, 0.145), R.call(0.195, 0.11), R.call(0.07, 0.07)], 14)
	for t: float in [-1.0, 1.0]:      # collar and lapels
		tube([P.call(t * 0.06, 1.50 + h, 0.07), P.call(t * 0.07, 1.30 + h, 0.165), P.call(t * 0.03, 1.08 + h, 0.145)], [R.call(0.035, 0.02), R.call(0.04, 0.02), R.call(0.015, 0.012)], 6)
	var arm := func(t: float, e: Vector3, w: Vector3) -> void: tube([P.call(t * 0.20, 1.42 + h, 0), P.call(e.x * t, e.y + h, e.z), P.call(w.x * t, w.y + h, w.z)], [0.068 * k, 0.055 * k, 0.040 * k], 8); tube([P.call(w.x * t, w.y + h, w.z), P.call(w.x * t, w.y + h - 0.05, w.z + 0.10)], [0.042 * k, 0.022 * k], 6)
	if pose == "seat" or pose == "rider":
		var wide := 0.10 if pose == "seat" else 0.30
		for t: float in [-1.0, 1.0]:
			tube([P.call(t * 0.09, 0.94 + h, 0.02), P.call(t * (wide + 0.03), (0.95 if pose == "seat" else 0.74) + h, 0.42 if pose == "seat" else 0.30), P.call(t * (wide + 0.02), (0.50 if pose == "seat" else 0.32) + h, 0.44 if pose == "seat" else 0.16)], [0.105 * k, 0.078 * k, 0.050 * k], 9)
			tube([P.call(t * (wide + 0.02), (0.46 if pose == "seat" else 0.30) + h, 0.40 if pose == "seat" else 0.12), P.call(t * (wide + 0.03), (0.45 if pose == "seat" else 0.32) + h, 0.62 if pose == "seat" else 0.36)], [0.055 * k, 0.035 * k], 7)
		if pose == "seat":
			arm.call(1.0, Vector3(0.29, 1.14, 0.06), Vector3(0.20, 1.02, 0.34)); arm.call(-1.0, Vector3(0.29, 1.14, 0.06), Vector3(0.16, 1.03, 0.30)); box(P.call(0.0, 1.035 + h, 0.36), Vector3(0.30, 0.03, 0.22) * k)      # open book
			tube([P.call(0, 0.98 + h, 0.30), P.call(0, 0.72 + h, 0.42), P.call(0, 0.46 + h, 0.46)], [R.call(0.20, 0.06), R.call(0.21, 0.06), R.call(0.23, 0.08)], 12)      # robe over the knees
			box(P.call(0, 0.62 + h, -0.05), Vector3(0.62, 0.42, 0.52) * k); box(P.call(0, 1.05 + h, -0.27), Vector3(0.62, 0.90, 0.09) * k)
			for t: float in [-1.0, 1.0]: box(P.call(t * 0.33, 0.98 + h, 0.02), Vector3(0.07, 0.07, 0.52) * k); box(P.call(t * 0.33, 0.70 + h, 0.24), Vector3(0.07, 0.56, 0.07) * k)
		else: arm.call(1.0, Vector3(0.30, 1.16, 0.08), Vector3(0.12, 1.06, 0.38)); arm.call(-1.0, Vector3(0.36, 1.30, 0.20), Vector3(0.42, 1.50, 0.46)); tube([P.call(0, 1.48 + h, -0.10), P.call(0, 1.10 + h, -0.24), P.call(0, 0.66 + h, -0.46)], [R.call(0.17, 0.05), R.call(0.25, 0.06), R.call(0.30, 0.05)], 12)
		return
	for t: float in [-1.0, 1.0]:
		var z := 0.07 if t > 0.0 else -0.03
		tube([P.call(t * 0.085, 0.95, 0), P.call(t * 0.10, 0.50, z + 0.02), P.call(t * 0.11, 0.28, z - 0.01), P.call(t * 0.11, 0.05, z)], [0.10 * k, 0.065 * k, 0.062 * k, 0.045 * k], 9); tube([P.call(t * 0.11, 0.045, z - 0.06), P.call(t * 0.125, 0.045, z + 0.10), P.call(t * 0.13, 0.03, z + 0.20)], [R.call(0.05, 0.045), R.call(0.05, 0.04), R.call(0.03, 0.022)], 7)
	tube([P.call(0, 1.05, -0.01), P.call(0, 0.80, -0.02), P.call(0, 0.45, -0.04)], [R.call(0.18, 0.14), R.call(0.215, 0.165), R.call(0.25, 0.18)], 14)      # skirt of the long coat
	tube([P.call(0, 1.49, -0.08), P.call(0.02, 1.15, -0.17), P.call(0.03, 0.55, -0.20), P.call(0.03, 0.10, -0.24)], [R.call(0.16, 0.05), R.call(0.25, 0.055), R.call(0.27, 0.07), R.call(0.30, 0.075)], 14)      # cloak
	if pose == "orator": arm.call(-1.0, Vector3(0.38, 1.36, 0.16), Vector3(0.46, 1.62, 0.36)); arm.call(1.0, Vector3(0.31, 1.15, -0.02), Vector3(0.22, 0.98, 0.20)); tube([P.call(0.22, 0.86, 0.24), P.call(0.22, 1.10, 0.24)], [0.035 * k, 0.035 * k], 7)
	else: arm.call(-1.0, Vector3(0.32, 1.15, 0.02), Vector3(0.10, 1.16, 0.20)); arm.call(1.0, Vector3(0.31, 1.13, -0.03), Vector3(0.28, 0.88, 0.10)); tube([P.call(0.30, 0.90, 0.16), P.call(0.33, 0.45, 0.10), P.call(0.36, 0.03, 0.06)], [0.022 * k, 0.018 * k, 0.012 * k], 6)      # stick or sword


## Four-legged animal: horse, or (lion) a lion.
func beast(o: Vector3, k: float, lion := false) -> void:
	var P := func(x: float, y: float, z: float) -> Vector3: return o + Vector3(x, y * (0.72 if lion else 1.0), z) * k
	tube([P.call(0, 1.20, -0.86), P.call(0, 1.24, -0.62), P.call(0, 1.18, -0.10), P.call(0, 1.20, 0.38), P.call(0, 1.28, 0.66), P.call(0, 1.26, 0.82)], [Vector2(0.10, 0.12) * k, Vector2(0.27, 0.30) * k, Vector2(0.27, 0.30) * k, Vector2(0.26, 0.31) * k, Vector2(0.22, 0.27) * k, Vector2(0.10, 0.14) * k], 14)
	if lion:
		tube([P.call(0, 1.30, 0.55), P.call(0, 1.55, 0.78), P.call(0, 1.66, 0.98)], [0.30 * k, 0.33 * k, 0.24 * k], 12); tube([P.call(0, 1.66, 0.92), P.call(0, 1.62, 1.15), P.call(0, 1.52, 1.32)], [0.19 * k, 0.15 * k, 0.09 * k], 9); tube([P.call(0, 1.25, -0.82), P.call(0.05, 0.9, -1.10), P.call(0.10, 0.5, -1.16), P.call(0.12, 0.35, -1.22)], [0.045 * k, 0.03 * k, 0.03 * k, 0.07 * k], 7)
	else:
		tube([P.call(0, 1.30, 0.62), P.call(0, 1.62, 0.92), P.call(0, 1.90, 1.08), P.call(0, 1.98, 1.12)], [Vector2(0.17, 0.27) * k, Vector2(0.12, 0.20) * k, Vector2(0.09, 0.14) * k, Vector2(0.06, 0.08) * k], 11); tube([P.call(0, 1.95, 1.04), P.call(0, 1.84, 1.28), P.call(0, 1.66, 1.48), P.call(0, 1.60, 1.54)], [Vector2(0.09, 0.12) * k, Vector2(0.085, 0.12) * k, Vector2(0.06, 0.075) * k, Vector2(0.05, 0.05) * k], 9)
		tube([P.call(0, 2.02, 1.02), P.call(0, 1.80, 0.82), P.call(0, 1.48, 0.60)], [Vector2(0.03, 0.05) * k, Vector2(0.04, 0.09) * k, Vector2(0.03, 0.06) * k], 7); tube([P.call(0, 1.34, -0.80), P.call(0, 1.24, -1.05), P.call(0, 0.85, -1.14), P.call(0, 0.50, -1.08)], [0.05 * k, 0.085 * k, 0.10 * k, 0.03 * k], 8)
		for t: float in [-1.0, 1.0]: tube([P.call(t * 0.06, 2.00, 1.06), P.call(t * 0.075, 2.12, 1.09)], [0.03 * k, 0.006 * k], 5)
		tube([P.call(0, 1.50, -0.20), P.call(0, 1.50, 0.18)], [Vector2(0.24, 0.035) * k, Vector2(0.22, 0.035) * k], 8)      # saddle cloth
	for t: float in [-1.0, 1.0]:
		tube([P.call(t * 0.15, 1.15, -0.62), P.call(t * 0.16, 0.68, -0.60), P.call(t * 0.16, 0.56, -0.74), P.call(t * 0.16, 0.12, -0.70), P.call(t * 0.16, 0.0, -0.66)], [0.17 * k, 0.085 * k, 0.065 * k, 0.05 * k, 0.075 * k], 8)
		var up := t > 0.0 and not lion      # one foreleg raised
		tube([P.call(t * 0.14, 1.12, 0.58), P.call(t * 0.15, 0.88 if up else 0.62, 0.92 if up else 0.62), P.call(t * 0.15, 0.55 if up else 0.12, 0.80 if up else 0.62), P.call(t * 0.15, 0.44 if up else 0.0, 0.74 if up else 0.65)], [0.13 * k, 0.07 * k, 0.05 * k, 0.07 * k], 8)


func wreath(p: Vector3, r: float, t: float) -> void:
	var a := []; var q := []
	for i in 17: a.push_back(p + Vector3(sin(TAU * i / 16.0), cos(TAU * i / 16.0), 0) * r); q.push_back(Vector2(t, t))
	tube(a, q, 6, Vector3.BACK)


## Square shaft: [height, half width] from bottom to top.
func loft_up(e: Array) -> void:
	var at := func(j: int, i: int) -> Vector3: return Vector3([-1, 1, 1, -1][j % 4] * e[i][1], e[i][0], [1, 1, -1, -1][j % 4] * e[i][1])
	for i in e.size() - 1:
		for k in 4: quad(at.call(k, i), at.call(k + 1, i), at.call(k + 1, i + 1), at.call(k, i + 1))


func plinth(w: float, h: float, d: float) -> void:      # w, d = the die that carries the name
	use("stone"); box(Vector3(0, 0.10, 0), Vector3(w + 0.8, 0.2, d + 0.8)); box(Vector3(0, 0.29, 0), Vector3(w + 0.36, 0.18, d + 0.36)); box(Vector3(0, 0.44, 0), Vector3(w + 0.14, 0.12, d + 0.14)); box(Vector3(0, (h + 0.5) * 0.5 - 0.1, 0), Vector3(w, h - 0.7, d)); box(Vector3(0, h - 0.19, 0), Vector3(w + 0.12, 0.10, d + 0.12)); box(Vector3(0, h - 0.07, 0), Vector3(w + 0.24, 0.14, d + 0.24))


func statue(kind: String) -> void:
	var mat: Variant = Color(0.50, 0.47, 0.40) if kind.begins_with("sts_") else Color(0.105, 0.130, 0.098)
	match kind.get_slice("_", 1):
		"stand", "orator": plinth(1.05, 2.0, 1.05); use(mat, 0.85 if kind.begins_with("sts_") else 0.42); box(Vector3(0, 2.04, 0), Vector3(0.95, 0.08, 0.95)); man(Vector3(0, 2.08, 0), 1.35, kind.get_slice("_", 1))
		"seat": plinth(1.65, 1.25, 1.8); use(mat, 0.85 if kind.begins_with("sts_") else 0.42); man(Vector3(0, 1.23, -0.12), 1.5, "seat")
		"rider": plinth(1.7, 2.3, 3.4); use(mat, 0.85 if kind.begins_with("sts_") else 0.42); box(Vector3(0, 2.34, 0), Vector3(1.3, 0.08, 3.1)); beast(Vector3(0, 2.38, -0.1), 1.35); man(Vector3(0, 4.22, -0.12), 1.35, "rider")
		"bust": use("stone"); box(Vector3(0, 0.08, 0), Vector3(0.78, 0.16, 0.78)); box(Vector3(0, 0.22, 0), Vector3(0.62, 0.12, 0.62)); box(Vector3(0, 0.80, 0), Vector3(0.50, 1.10, 0.50)); box(Vector3(0, 1.39, 0), Vector3(0.62, 0.09, 0.56)); use(mat, 0.85 if kind.begins_with("sts_") else 0.42); tube([Vector3(0, 1.43, 0), Vector3(0, 1.50, 0), Vector3(0, 1.58, 0)], [0.16, 0.10, 0.14], 10); man(Vector3(0, 1.57, 0), 1.25, "bust")
		"animal": plinth(0.8, 0.95, 1.6); use(mat, 0.85 if kind.begins_with("sts_") else 0.42); beast(Vector3(0, 0.94, -0.05), 0.75, true)
		"eagle":      # Turul: wings spread, sword in its claws
			plinth(1.2, 2.4, 1.2); use("stone"); tube([Vector3(0, 2.4, 0), Vector3(0, 3.0, 0), Vector3(0, 3.4, 0)], [0.55, 0.42, 0.3], 9); use(mat, 0.85 if kind.begins_with("sts_") else 0.42)
			tube([Vector3(0, 3.5, -0.75), Vector3(0, 3.75, -0.2), Vector3(0, 4.15, 0.15), Vector3(0, 4.6, 0.3), Vector3(0, 4.78, 0.36)], [Vector2(0.34, 0.06), Vector2(0.27, 0.27), Vector2(0.33, 0.33), Vector2(0.16, 0.18), Vector2(0.13, 0.14)], 12); tube([Vector3(0, 4.80, 0.32), Vector3(0, 4.84, 0.52), Vector3(0, 4.70, 0.68)], [0.13, 0.08, 0.02], 8); tube([Vector3(-0.95, 3.42, 0.32), Vector3(1.0, 3.42, 0.32)], [Vector2(0.06, 0.02), Vector2(0.02, 0.01)], 6, Vector3.UP)
			for t: float in [-1.0, 1.0]:
				tube([Vector3(t * 0.2, 4.35, 0.1), Vector3(t * 0.95, 4.95, 0.0), Vector3(t * 1.7, 5.35, -0.12)], [0.16, 0.12, 0.05], 8)
				for f in 9: var q := Vector3(t * 0.3, 4.38, 0.05).lerp(Vector3(t * 1.72, 5.34, -0.12), f / 8.0); tube([q, q + Vector3(t * (0.12 + f * 0.05), -0.75 - 0.08 * (4 - absi(f - 4)), -0.12)], [Vector2(0.11, 0.03), Vector2(0.05, 0.015)], 6)


func make(kind: String) -> Mesh:
	s = SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES)
	match kind:
		"car_far", "hatch_far", "van_far": _car(kind.trim_suffix("_far"))
		"taxi_far": coat = CAB; _car("car"); coat = Color(0, 0, 0, 0)
		"bench":
			use("wood")
			for i in 3: box(Vector3(0, 0.45, -0.17 + i * 0.16), Vector3(1.8, 0.045, 0.13))
			for i in 2: box(Vector3(0, 0.64 + i * 0.17, -0.27 - i * 0.035), Vector3(1.8, 0.12, 0.04))
			use("iron")
			for x: float in [-0.7, 0.7]: box(Vector3(x, 0.22, 0), Vector3(0.06, 0.44, 0.42)); box(Vector3(x, 0.62, -0.29), Vector3(0.05, 0.5, 0.05))
		"bin":
			use("iron"); rod(Vector3(0, 0.32, 0), Vector3(0, 0.88, 0), 0.17, 0.20, 12); rod(Vector3(0, 0.0, -0.24), Vector3(0, 1.12, -0.24), 0.035, 0.035, 8); box(Vector3(0, 0.80, -0.21), Vector3(0.10, 0.05, 0.08)); box(Vector3(0, 0.42, -0.19), Vector3(0.10, 0.05, 0.10))      # hangs on a post
			use("steel"); rod(Vector3(0, 0.88, 0), Vector3(0, 0.91, 0), 0.215, 0.20, 12); use("black"); rod(Vector3(0, 0.90, 0), Vector3(0, 0.915, 0), 0.14, 0.14, 12)
		"bike":
			use("steel")
			for x: float in [-0.9, 0.0, 0.9]:
				for z: float in [-0.35, 0.35]: rod(Vector3(x, 0, z), Vector3(x, 0.8, z), 0.025, 0.025, 6)
				rod(Vector3(x, 0.8, -0.35), Vector3(x, 0.8, 0.35), 0.025, 0.025, 6)
			bicycle(Vector3(-0.78, 0, 0.05), PAINT); bicycle(Vector3(0.14, 0, -0.08), Color(0.05, 0.05, 0.055))
		"shelter":
			use("glass"); box(Vector3(0, 1.25, -0.65), Vector3(3.8, 1.9, 0.03)); box(Vector3(-1.9, 1.25, 0), Vector3(0.03, 1.9, 1.2))
			use("iron"); box(Vector3(0, 2.42, 0), Vector3(4.2, 0.12, 1.6))
			for x: float in [-1.9, 0.0, 1.9]: box(Vector3(x, 1.2, -0.65), Vector3(0.07, 2.4, 0.07))
			use("wood"); box(Vector3(0.2, 0.46, -0.4), Vector3(2.4, 0.05, 0.35))
			use(Color(0.62, 0.60, 0.55)); box(Vector3(1.9, 1.25, 0), Vector3(0.12, 1.8, 1.15))
			for x: float in [1.965, 1.835]: var f := 0.5 if x > 1.9 else -0.5; picture(2 if x > 1.9 else 5, [Vector3(x, 0.42, f), Vector3(x, 0.42, -f), Vector3(x, 2.08, -f), Vector3(x, 2.08, f)], true)
		"fountain":
			use("stone"); rod(Vector3(0, -0.2, 0), Vector3(0, 0.55, 0), 2.0, 2.0, 20, false); rod(Vector3(0, 0.55, 0), Vector3(0, 0.56, 0), 2.0, 1.7, 20, false)
			rod(Vector3.ZERO, Vector3(0, 1.5, 0), 0.35, 0.2, 10); rod(Vector3(0, 1.4, 0), Vector3(0, 1.6, 0), 0.3, 0.8, 14)
			use("glass"); rod(Vector3(0, 0.4, 0), Vector3(0, 0.42, 0), 1.75, 1.75, 20)
		"bollard": use("iron"); rod(Vector3.ZERO, Vector3(0, 0.85, 0), 0.075, 0.06, 8); rod(Vector3(0, 0.85, 0), Vector3(0, 0.98, 0), 0.085, 0.03, 8)
		"statue", "st_stand", "st_orator", "st_rider", "st_seat", "st_bust", "st_eagle", "st_animal", "sts_stand", "sts_orator", "sts_rider", "sts_seat", "sts_bust", "sts_eagle", "sts_animal": statue("st_stand" if kind == "statue" else kind)
		"signal":
			use("zinc"); rod(Vector3.ZERO, Vector3(0, 3.1, 0), 0.06, 0.05, 7); use("black"); box(Vector3(0, 2.7, 0.14), Vector3(0.30, 0.86, 0.22))
			for i in 3: use([Color(0.55, 0.03, 0.02), Color(0.30, 0.19, 0.02), Color(0.02, 0.16, 0.06)][i]); rod(Vector3(0, 2.97 - i * 0.27, 0.25), Vector3(0, 2.97 - i * 0.27, 0.27), 0.09, 0.09, 8)
		"chimney":
			use("brick"); box(Vector3(0, 0.9, 0), Vector3(1.15, 2.4, 0.6)); use("plaster"); box(Vector3(0, 2.13, 0), Vector3(1.3, 0.14, 0.75))
			use("tile")
			for x: float in [-0.33, 0.0, 0.33]: rod(Vector3(x, 2.2, 0), Vector3(x, 2.5, 0), 0.12, 0.10, 6)
		"chimney_flue":      # an old chimney with the steel pipes of gas boilers
			use("brick"); box(Vector3(0, 0.9, 0), Vector3(1.15, 2.4, 0.6)); use("plaster"); box(Vector3(0, 2.13, 0), Vector3(1.3, 0.14, 0.75))
			use(Color(0.50, 0.51, 0.52))
			for q: Vector3 in [Vector3(-0.42, 1.35, 0.05), Vector3(-0.14, 1.75, -0.08), Vector3(0.14, 1.35, 0.08), Vector3(0.40, 1.6, -0.04)]: rod(Vector3(q.x, 2.2, q.z), Vector3(q.x, 2.2 + q.y, q.z), 0.075, 0.075, 7); rod(Vector3(q.x, 2.24 + q.y, q.z), Vector3(q.x, 2.36 + q.y, q.z), 0.14, 0.02, 7)
		"chimney_flue_far": use("brick"); box(Vector3(0, 0.95, 0), Vector3(1.15, 2.5, 0.6)); use(Color(0.50, 0.51, 0.52)); box(Vector3(-0.15, 2.95, 0), Vector3(0.16, 1.6, 0.16)); box(Vector3(0.3, 2.85, 0), Vector3(0.14, 1.4, 0.14))
		"chimney_far": use("brick"); box(Vector3(0, 0.95, 0), Vector3(1.15, 2.5, 0.6))
		"dormer_far":
			use("plaster"); quad(Vector3(-0.68, 0.0, 0.15), Vector3(-0.68, 1.55, 0.15), Vector3(0.68, 1.55, 0.15), Vector3(0.68, 0.0, 0.15)); use("glass"); quad(Vector3(-0.43, 0.3, 0.18), Vector3(-0.43, 1.35, 0.18), Vector3(0.43, 1.35, 0.18), Vector3(0.43, 0.3, 0.18))
			use(PAINT)      # the colour of the roof it stands on (bake_city.gd)
			for x: float in [-0.88, 0.88]: quad(Vector3(0, 2.15, 0.35), Vector3(x, 1.47, 0.35), Vector3(x, 1.47, -2.3), Vector3(0, 2.15, -2.3))
		"dormer":
			use("plaster"); box(Vector3(0, 0.75, -0.9), Vector3(1.35, 1.6, 2.1)); tri(Vector3(-0.72, 1.55, 0.155), Vector3(0.72, 1.55, 0.155), Vector3(0, 2.1, 0.155))
			use("glass"); box(Vector3(0, 0.82, 0.16), Vector3(0.86, 1.05, 0.03))
			use(Color(0.72, 0.70, 0.65)); box(Vector3(0, 0.82, 0.18), Vector3(0.06, 1.05, 0.03)); box(Vector3(0, 1.0, 0.18), Vector3(0.86, 0.05, 0.03))
			use(PAINT)      # the colour of the roof it stands on (bake_city.gd)
			for x: float in [-0.88, 0.88]: quad(Vector3(0, 2.15, 0.35), Vector3(x, 1.47, 0.35), Vector3(x, 1.47, -2.3), Vector3(0, 2.15, -2.3))
		"rooflight":      # band of light over a hall, 8 m along z
			use("zinc"); box(Vector3(0, 0.16, 0), Vector3(2.3, 0.42, 8.2)); use(Color(0.66, 0.73, 0.74))
			for x: float in [-1.0, 1.0]: quad(Vector3(0, 0.98, -4.0), Vector3(0, 0.98, 4.0), Vector3(x, 0.38, 4.0), Vector3(x, 0.38, -4.0))
			for z: float in [-4.0, 4.0]: tri(Vector3(-1.0, 0.38, z), Vector3(1.0, 0.38, z), Vector3(0, 0.98, z))
			use(Color(0.80, 0.81, 0.80)); box(Vector3(0, 0.98, 0), Vector3(0.12, 0.07, 8.1))
			for i in 7:
				for x: float in [-0.5, 0.5]: var z := -3.0 + i; quad(Vector3(x - 0.5, 0.40 if x < 0.0 else 1.0, z - 0.04), Vector3(x - 0.5, 0.40 if x < 0.0 else 1.0, z + 0.04), Vector3(x + 0.5, 1.0 if x < 0.0 else 0.40, z + 0.04), Vector3(x + 0.5, 1.0 if x < 0.0 else 0.40, z - 0.04))
		"roofdome":
			use("zinc"); box(Vector3(0, 0.12, 0), Vector3(1.45, 0.36, 1.45)); use(Color(0.70, 0.76, 0.77)); rod(Vector3(0, 0.30, 0), Vector3(0, 0.48, 0), 0.90, 0.72, 8); rod(Vector3(0, 0.48, 0), Vector3(0, 0.60, 0), 0.72, 0.10, 8)
		"hvac":      # air handling unit, 4.8 m along z
			use("galv")
			for z: float in [-1.9, 0.0, 1.9]: box(Vector3(0, 0.1, z), Vector3(2.0, 0.3, 0.14))
			use(Color(0.69, 0.71, 0.71)); box(Vector3(0, 1.15, 0), Vector3(2.1, 1.8, 4.8)); use(Color(0.58, 0.60, 0.61)); box(Vector3(0, 0.75, 3.1), Vector3(0.9, 0.7, 1.4)); box(Vector3(0, 0.35, 3.8), Vector3(0.9, 0.9, 0.7))
			use("black")
			for x: float in [-1.06, 1.06]:
				for z: float in [-1.7, -0.3]: box(Vector3(x, 1.2, z), Vector3(0.02, 1.2, 1.1))
			for z: float in [-1.45, 0.15]: rod(Vector3(0, 2.05, z), Vector3(0, 2.18, z), 0.72, 0.72, 12)
			use("zinc")
			for z: float in [-1.45, 0.15]: rod(Vector3(0, 2.05, z), Vector3(0, 2.14, z), 0.80, 0.80, 12)
		"fan":
			use("zinc"); box(Vector3(0, 0.14, 0), Vector3(0.8, 0.36, 0.8)); rod(Vector3(0, 0.32, 0), Vector3(0, 0.62, 0), 0.24, 0.24, 8); rod(Vector3(0, 0.62, 0), Vector3(0, 0.86, 0), 0.48, 0.34, 8)
		"stack":      # air shafts of kitchens and baths
			use("plaster"); box(Vector3(0, 0.42, 0), Vector3(0.75, 0.95, 1.5)); use("stone"); box(Vector3(0, 0.95, 0), Vector3(0.95, 0.09, 1.7)); use("zinc")
			for z: float in [-0.45, 0.45]: rod(Vector3(0, 0.98, z), Vector3(0, 1.22, z), 0.13, 0.13, 6); rod(Vector3(0, 1.22, z), Vector3(0, 1.30, z), 0.24, 0.10, 6)
		"aerial":
			use("galv"); rod(Vector3(0, -0.1, 0), Vector3(0, 3.6, 0), 0.035, 0.03, 5); rod(Vector3(-0.1, 3.3, -0.7), Vector3(-0.1, 3.3, 0.7), 0.018, 0.018, 4); rod(Vector3(-0.3, 2.6, 0), Vector3(1.0, 2.6, 0), 0.018, 0.018, 4)
			for i in 6: rod(Vector3(-0.42, 3.3, -0.65 + i * 0.26), Vector3(0.22, 3.3, -0.65 + i * 0.26), 0.01, 0.01, 3)
			for i in 5: rod(Vector3(-0.2 + i * 0.28, 2.6, -0.3), Vector3(-0.2 + i * 0.28, 2.6, 0.3), 0.01, 0.01, 3)
		"vent":
			use("zinc"); box(Vector3(0, 0.55, 0), Vector3(1.7, 0.9, 1.1)); use("black"); box(Vector3(0, 0.6, 0.56), Vector3(1.4, 0.6, 0.02)); use("galv"); rod(Vector3(0, 1.0, 0), Vector3(0, 1.1, 0), 0.4, 0.4, 12)
		"lift":
			use("plaster"); box(Vector3(0, 1.3, 0), Vector3(3.4, 2.8, 4.2)); use("zinc"); box(Vector3(0, 2.76, 0), Vector3(3.7, 0.12, 4.5)); use("black"); box(Vector3(0.6, 1.0, 2.11), Vector3(0.9, 2.0, 0.04))
		"turret":      # origin at the eaves; the drum starts a little below them
			use("plaster"); rod(Vector3(0, -1.3, 0), Vector3(0, -0.6, 0), 1.7, 2.3, 12); rod(Vector3(0, -0.6, 0), Vector3(0, 3.1, 0), 2.15, 2.15, 12); rod(Vector3(0, 0.0, 0), Vector3(0, 0.22, 0), 2.38, 2.38, 12); rod(Vector3(0, 2.9, 0), Vector3(0, 3.25, 0), 2.25, 2.55, 12)
			for i in 7:
				var a := (i - 3) * TAU / 12.0; var f := Vector3(sin(a), 0, cos(a)); var r := Vector3(f.z, 0, -f.x); var q := f * 2.13 + Vector3(0, 0.65, 0)
				use("glass"); quad(q - r * 0.36, q - r * 0.36 + Vector3(0, 1.75, 0), q + r * 0.36 + Vector3(0, 1.75, 0), q + r * 0.36)
			use("copper")
			var pr := [[3.25, 2.5], [3.9, 2.35], [4.8, 1.9], [5.6, 1.15], [6.1, 0.62], [6.5, 0.5], [7.2, 0.28], [8.6, 0.04]]
			for i in pr.size() - 1: rod(Vector3(0, pr[i][0], 0), Vector3(0, pr[i + 1][0], 0), pr[i][1], pr[i + 1][1], 12, false)
			use("iron"); rod(Vector3(0, 8.5, 0), Vector3(0, 9.7, 0), 0.05, 0.02, 5)
		"cafe":
			use("steel"); rod(Vector3(0, 0.0, 0), Vector3(0, 0.72, 0), 0.035, 0.035, 6); rod(Vector3(0, 0.72, 0), Vector3(0, 0.75, 0), 0.38, 0.38, 12)
			for a: float in [0.0, PI]:
				var f := Vector3(cos(a), 0, 0); use("wood"); box(f * 0.72 + Vector3(0, 0.45, 0), Vector3(0.40, 0.04, 0.42)); box(f * 0.92 + Vector3(0, 0.70, 0), Vector3(0.04, 0.42, 0.42)); use("iron")
				for x: float in [0.55, 0.9]:
					for z: float in [-0.18, 0.18]: box(f * x + Vector3(0, 0.22, z), Vector3(0.03, 0.44, 0.03))
			use("iron"); rod(Vector3(0, 0, 0.62), Vector3(0, 0.07, 0.62), 0.26, 0.26, 8); rod(Vector3(0, 0, 0.62), Vector3(0, 2.45, 0.62), 0.025, 0.025, 6)
			use("paint"); m = Vector2(0.9, 0.0); rod(Vector3(0, 2.12, 0.62), Vector3(0, 2.6, 0.62), 1.3, 0.03, 8, false)
		"column":
			use("stone"); rod(Vector3.ZERO, Vector3(0, 0.35, 0), 0.72, 0.68, 16)
			for i in 6:      # six posters round the drum, three facets each
				for k in 3:
					var a := TAU * (i + k / 3.0) / 6.0; var b := a + TAU / 18.0; var A := Vector3(sin(a), 0, cos(a)) * 0.63; var B := Vector3(sin(b), 0, cos(b)) * 0.63
					picture([0, 11, 5, 14, 2, 9][i], [A + Vector3(0, 0.85, 0), B + Vector3(0, 0.85, 0), B + Vector3(0, 2.25, 0), A + Vector3(0, 2.25, 0)], false, k / 3.0, (k + 1) / 3.0)
			use(Color(0.30, 0.28, 0.23), 0.9); rod(Vector3(0, 0.35, 0), Vector3(0, 0.85, 0), 0.63, 0.63, 18, false); rod(Vector3(0, 2.25, 0), Vector3(0, 2.75, 0), 0.63, 0.63, 18, false)
			use(Color(0.03, 0.09, 0.055)); rod(Vector3(0, 2.75, 0), Vector3(0, 2.95, 0), 0.68, 0.78, 16); rod(Vector3(0, 2.95, 0), Vector3(0, 3.35, 0), 0.74, 0.25, 16, false); rod(Vector3(0, 3.35, 0), Vector3(0, 3.65, 0), 0.25, 0.03, 10, false)
		"xm_star", "xm_rope10", "xm_rope14", "xm_rope19", "xm_hut", "xm_tree", "xm_ice1", "xm_ice3", "xm_board", "xm_crown": _christmas(kind)
		"blooms": return _blooms(true)      # half a metre of a flower bed, bloom.gdshader
		"blooms_far": return _blooms(false)
		"stake":      # a young tree held by three posts and a band
			use(Color(0.235, 0.165, 0.10), 0.9)
			var tops: Array[Vector3] = []
			for i in 3: var f := Vector3(cos(i * TAU / 3.0), 0, sin(i * TAU / 3.0)) * 0.42; rod(f - Vector3(0, 0.1, 0), f + Vector3(0, 1.75, 0), 0.036, 0.034, 6); tops.push_back(f + Vector3(0, 1.62, 0))
			for i in 3: rod(tops[i], tops[(i + 1) % 3], 0.028, 0.028, 4)
			use(Color(0.05, 0.05, 0.05), 0.8)
			for i in 3: rod(tops[i], Vector3(tops[i].x * 0.18, 1.58, tops[i].z * 0.18), 0.012, 0.012, 4)
		"grate":
			use("iron")
			for i in 4:
				var x := Vector3(cos(i * PI / 2), 0, sin(i * PI / 2)); var z := Vector3(-x.z, 0, x.x); var q := Vector3(0, 0.03, 0); quad(q + x * 0.75 - z * 0.75, q + x * 0.75 + z * 0.75, q + x * 0.66 + z * 0.66, q + x * 0.66 - z * 0.66)
			use(Color(0.075, 0.055, 0.04), 0.95); quad(Vector3(-0.66, 0.02, -0.66), Vector3(-0.66, 0.02, 0.66), Vector3(0.66, 0.02, 0.66), Vector3(0.66, 0.02, -0.66))
		"ticket":
			use(Color(0.05, 0.10, 0.16), 0.45); box(Vector3(0, 0.8, 0), Vector3(0.36, 1.6, 0.28)); use("black"); box(Vector3(0, 0.03, 0), Vector3(0.44, 0.06, 0.36)); use("steel"); box(Vector3(0, 1.63, 0), Vector3(0.42, 0.05, 0.34)); rod(Vector3(0, 1.6, -0.08), Vector3(0, 2.35, -0.08), 0.025, 0.025, 6)
			board(28, Vector3(0, 1.22, 0.145), 0.30, 0.42); board(19, Vector3(0, 2.2, -0.04), 0.34, 0.34); board(19, Vector3(0, 2.2, -0.12), 0.34, 0.34, true)
		"postbox":
			use("iron"); rod(Vector3.ZERO, Vector3(0, 0.8, 0), 0.04, 0.04, 6); use(Color(0.40, 0.012, 0.015), 0.35); box(Vector3(0, 1.12, 0), Vector3(0.42, 0.68, 0.32)); rod(Vector3(-0.21, 1.46, 0), Vector3(0.21, 1.46, 0), 0.16, 0.16, 10); board(24, Vector3(0, 1.12, 0.165), 0.40, 0.62)
		"phone":
			use("zinc"); box(Vector3(0, 1.15, -0.3), Vector3(0.9, 2.3, 0.06)); box(Vector3(0, 2.3, 0), Vector3(0.95, 0.10, 0.8)); use("glass"); box(Vector3(-0.44, 1.35, -0.02), Vector3(0.02, 1.5, 0.55)); box(Vector3(0.44, 1.35, -0.02), Vector3(0.02, 1.5, 0.55))
			use("steel"); box(Vector3(0, 1.3, -0.2), Vector3(0.32, 0.52, 0.16)); use("black"); box(Vector3(-0.12, 1.34, -0.1), Vector3(0.05, 0.24, 0.05)); box(Vector3(0.06, 1.28, -0.115), Vector3(0.12, 0.16, 0.01))
		"recycle":
			for i in 3:
				var x := (i - 1) * 1.25; use([Color(0.03, 0.12, 0.05), Color(0.03, 0.08, 0.22), Color(0.50, 0.36, 0.02)][i], 0.55); box(Vector3(x, 0.66, 0), Vector3(1.12, 1.1, 0.95)); use("black"); box(Vector3(x, 0.07, 0), Vector3(1.0, 0.14, 0.8)); box(Vector3(x, 0.98, 0.48), Vector3(0.42, 0.16, 0.02)); use("zinc"); rod(Vector3(x - 0.58, 1.2, 0), Vector3(x + 0.58, 1.2, 0), 0.47, 0.47, 10)
		"water":
			use(Color(0.03, 0.10, 0.16), 0.4); rod(Vector3.ZERO, Vector3(0, 0.12, 0), 0.24, 0.2, 10); rod(Vector3(0, 0.12, 0), Vector3(0, 0.95, 0), 0.11, 0.09, 10); rod(Vector3(0, 0.95, 0), Vector3(0, 1.08, 0), 0.10, 0.02, 10); use("steel"); rod(Vector3(0, 0.78, 0.08), Vector3(0, 0.74, 0.22), 0.02, 0.018, 6); use("iron"); box(Vector3(0, 0.015, 0.32), Vector3(0.36, 0.03, 0.30))
		"clock":
			use("iron"); rod(Vector3.ZERO, Vector3(0, 0.5, 0), 0.14, 0.10, 8); rod(Vector3(0, 0.5, 0), Vector3(0, 3.5, 0), 0.06, 0.05, 8); rod(Vector3(0, 3.85, -0.11), Vector3(0, 3.85, 0.11), 0.42, 0.42, 20); board(25, Vector3(0, 3.85, 0.125), 0.78, 0.78, false, true); board(25, Vector3(0, 3.85, -0.125), 0.78, 0.78, true, true)
		"locker":
			use(Color(0.30, 0.32, 0.33), 0.5); box(Vector3(0, 1.05, 0), Vector3(2.6, 2.1, 0.55)); use("black"); box(Vector3(0, 2.16, 0.1), Vector3(2.75, 0.08, 0.85)); board(27, Vector3(-0.65, 1.07, 0.285), 1.27, 2.0); board(27, Vector3(0.65, 1.07, 0.285), 1.27, 2.0)
		"charger":
			use(Color(0.50, 0.52, 0.51), 0.4); box(Vector3(0, 0.75, 0), Vector3(0.34, 1.5, 0.24)); board(30, Vector3(0, 1.22, 0.125), 0.28, 0.28); use("black"); box(Vector3(0, 0.85, 0.13), Vector3(0.14, 0.14, 0.05)); rod(Vector3(0.05, 0.82, 0.15), Vector3(0.15, 0.25, 0.18), 0.016, 0.016, 5)
		"busstop", "busstopb", "tramstop":      # after a photograph: sign, name of the stop, no smoking, timetable in a blue frame, on every second pole a green bin
			var k := 21 if kind == "tramstop" else 20; use("zinc"); rod(Vector3.ZERO, Vector3(0, 2.98, 0), 0.032, 0.032, 7); box(Vector3(0, 2.66, 0.045), Vector3(0.50, 0.58, 0.03)); board(k, Vector3(0, 2.66, 0.063), 0.48, 0.56); board(k, Vector3(0, 2.66, 0.027), 0.48, 0.56, true)
			use(Color(0.70, 0.70, 0.68), 0.5); box(Vector3(0, 2.27, 0.045), Vector3(0.50, 0.15, 0.02)); box(Vector3(0, 2.10, 0.045), Vector3(0.50, 0.14, 0.02)); use(Color(0.03, 0.03, 0.035), 0.5); box(Vector3(-0.21, 2.27, 0.056), Vector3(0.07, 0.15, 0.004)); box(Vector3(0.05, 2.27, 0.056), Vector3(0.26, 0.03, 0.004)); use(Color(0.50, 0.05, 0.04), 0.5); box(Vector3(-0.17, 2.10, 0.056), Vector3(0.09, 0.09, 0.004)); box(Vector3(0.06, 2.11, 0.056), Vector3(0.24, 0.02, 0.004))
			use(Color(0.05, 0.16, 0.45), 0.5); box(Vector3(0, 1.50, 0.045), Vector3(0.46, 0.40, 0.03)); board(29, Vector3(0, 1.49, 0.062), 0.42, 0.34)
			if kind == "busstopb":
				var green := Color(0.10, 0.42, 0.045); use(green, 0.45); box(Vector3(0, 0.80, 0.18), Vector3(0.34, 0.44, 0.25)); box(Vector3(0, 0.55, 0.18), Vector3(0.29, 0.08, 0.21)); box(Vector3(0, 1.07, 0.18), Vector3(0.38, 0.12, 0.29)); box(Vector3(0, 1.155, 0.18), Vector3(0.32, 0.05, 0.23)); use("black"); box(Vector3(0, 1.08, 0.326), Vector3(0.25, 0.06, 0.006)); box(Vector3(0, 0.84, 0.306), Vector3(0.13, 0.15, 0.004))
		"cabinet":
			use(Color(0.34, 0.35, 0.33), 0.6); box(Vector3(0, 0.66, 0), Vector3(1.1, 1.16, 0.38)); use("stone"); box(Vector3(0, 0.05, 0), Vector3(1.16, 0.10, 0.44)); use(Color(0.25, 0.26, 0.245), 0.6); box(Vector3(0, 1.27, 0), Vector3(1.18, 0.06, 0.46)); use("black"); box(Vector3(0, 0.66, 0.192), Vector3(0.012, 1.1, 0.004)); box(Vector3(0.08, 0.72, 0.197), Vector3(0.03, 0.12, 0.02))
		"flagpole":
			use("galv"); rod(Vector3.ZERO, Vector3(0, 8.0, 0), 0.06, 0.035, 8); rod(Vector3(0, 8.0, 0), Vector3(0, 8.12, 0), 0.07, 0.05, 8)
			for i in 3:
				use([Color(0.42, 0.012, 0.02), Color(0.75, 0.75, 0.73), Color(0.02, 0.15, 0.05)][i], 0.9)
				for k in 5: var z := [0.0, 0.0976, 0.0427, -0.0789, -0.0773, 0.045]; var y := 7.75 - i * 0.42; quad(Vector3(0.05 + k * 0.38, y - 0.42 - k * 0.03, z[k]), Vector3(0.43 + k * 0.38, y - 0.45 - k * 0.03, z[k + 1]), Vector3(0.43 + k * 0.38, y - 0.03 - k * 0.03, z[k + 1]), Vector3(0.05 + k * 0.38, y - k * 0.03, z[k]))
		"info":
			use("iron"); box(Vector3(-0.52, 1.05, 0), Vector3(0.07, 2.1, 0.07)); box(Vector3(0.52, 1.05, 0), Vector3(0.07, 2.1, 0.07)); box(Vector3(0, 1.45, 0), Vector3(0.98, 1.16, 0.05)); board(23, Vector3(0, 1.45, 0.03), 0.92, 1.08); board(23, Vector3(0, 1.45, -0.03), 0.92, 1.08, true)
		"planter":
			use("stone"); rod(Vector3.ZERO, Vector3(0, 0.55, 0), 0.40, 0.52, 14, false); rod(Vector3(0, 0.55, 0), Vector3(0, 0.56, 0), 0.52, 0.44, 14, false); use(Color(0.05, 0.035, 0.025), 0.95); rod(Vector3(0, 0.46, 0), Vector3(0, 0.50, 0), 0.45, 0.45, 12)
			for i in 26: var a := i * 2.4; var r := 0.40 * sqrt((i + 0.5) / 26.0); var h := 0.62 + 0.16 * fposmod(i * 0.618, 1.0); use(Color(0.05, 0.13, 0.03) if i % 3 else [Color(0.55, 0.04, 0.05), Color(0.60, 0.42, 0.05), Color(0.50, 0.10, 0.25)][i / 3 % 3], 0.9); rod(Vector3(cos(a) * r, 0.5, sin(a) * r), Vector3(cos(a) * r * 1.15, h, sin(a) * r * 1.15), 0.03, 0.085, 5)
		"grave_a", "grave_b", "grave_c", "grave_d":      # front towards +z
			use("stone" if kind != "grave_c" else Color(0.045, 0.045, 0.05), 0.5); box(Vector3(0, 0.09, 0.95), Vector3(0.95, 0.26, 1.9))
			match kind:
				"grave_a": box(Vector3(0, 0.55, -0.08), Vector3(0.75, 1.1, 0.16))
				"grave_b": box(Vector3(0, 0.25, -0.08), Vector3(0.6, 0.5, 0.3)); box(Vector3(0, 0.95, -0.08), Vector3(0.13, 1.1, 0.12)); box(Vector3(0, 1.15, -0.08), Vector3(0.6, 0.13, 0.12))
				"grave_c": box(Vector3(0, 0.45, -0.08), Vector3(1.0, 0.9, 0.14)); box(Vector3(0, 0.26, 1.0), Vector3(0.8, 0.10, 1.6))
				"grave_d": box(Vector3(0, 0.7, -0.08), Vector3(0.5, 1.4, 0.2)); use(Color(0.05, 0.13, 0.03), 0.9); box(Vector3(0, 0.27, 0.95), Vector3(0.7, 0.16, 1.6))
		"block": use(Color(0.33, 0.32, 0.30), 0.95); box(Vector3(0, 0.25, 0), Vector3(0.95, 0.5, 0.45))
		"citylight":
			use("zinc"); box(Vector3(0, 1.42, 0), Vector3(1.32, 2.0, 0.18)); box(Vector3(0, 0.22, 0), Vector3(0.5, 0.44, 0.14)); board(3, Vector3(0, 1.44, 0.095), 1.16, 1.76, false, true); board(8, Vector3(0, 1.44, -0.095), 1.16, 1.76, true, true)
		"billboard":
			use("iron")
			for x: float in [-1.8, 1.8]: rod(Vector3(x, 0, -0.08), Vector3(x, 3.9, -0.08), 0.07, 0.07, 6)
			use("zinc"); box(Vector3(0, 2.7, 0), Vector3(5.04, 2.5, 0.08))
			for i in 4: board([1, 6, 11, 12][i], Vector3(-1.86 + i * 1.24, 2.7, 0.05), 1.18, 2.34)
		"bikeshare":
			use("zinc"); box(Vector3(0, 0.03, 0.45), Vector3(4.6, 0.06, 0.22))
			for i in 6:
				var x := -1.95 + i * 0.78; use("zinc"); box(Vector3(x, 0.42, 0.62), Vector3(0.12, 0.78, 0.14))
				if i != 3: bicycle(Vector3(x, 0, -0.10), Color(0.10, 0.36, 0.03))
		"yield", "stop", "zebra", "zebrab":
			use("zinc"); rod(Vector3.ZERO, Vector3(0, 2.95, 0), 0.03, 0.03, 7); board({"yield": 16, "stop": 17, "zebra": 18, "zebrab": 18}[kind], Vector3(0, 2.6, 0.04), 0.66, 0.66)
			use(Color(0.36, 0.37, 0.37), 0.5)      # bare metal back in the outline of the sign
			if kind == "zebra": box(Vector3(0, 2.6, 0.02), Vector3(0.63, 0.63, 0.02))
			elif kind == "zebrab": use(Color(0.50, 0.74, 0.02), 0.45); box(Vector3(0, 2.6, 0.02), Vector3(0.90, 0.90, 0.02))      # fluorescent board, after street photographs of the estates (Kaszásdűlő, east Zugló); which crossings have one is a guess, see details.py
			elif kind == "stop": rod(Vector3(0, 2.6, 0.015), Vector3(0, 2.6, 0.032), 0.30, 0.30, 8)
			else: tri(Vector3(-0.29, 2.87, 0.03), Vector3(0.29, 2.87, 0.03), Vector3(0, 2.35, 0.03))
		"hydrant":
			use(Color(0.42, 0.015, 0.012), 0.4); rod(Vector3.ZERO, Vector3(0, 0.08, 0), 0.17, 0.17, 10); rod(Vector3(0, 0.08, 0), Vector3(0, 0.82, 0), 0.10, 0.10, 10); rod(Vector3(0, 0.82, 0), Vector3(0, 0.98, 0), 0.13, 0.05, 10); use("steel"); rod(Vector3(-0.2, 0.66, 0), Vector3(0.2, 0.66, 0), 0.05, 0.05, 8); rod(Vector3(0, 0.55, 0), Vector3(0, 0.55, 0.19), 0.06, 0.06, 8)
		"lid":
			use(Color(0.055, 0.055, 0.058), 0.82)
			for k in 12: var a := TAU * k / 12.0; var b := TAU * (k + 1) / 12.0; tri(Vector3.ZERO, Vector3(cos(a) * 0.24, 0, sin(a) * 0.16), Vector3(cos(b) * 0.24, 0, sin(b) * 0.16))
			use(Color(0.16, 0.16, 0.165), 0.8)
			for k in 12: var a := TAU * k / 12.0; var b := TAU * (k + 1) / 12.0; quad(Vector3(cos(a) * 0.24, 0.004, sin(a) * 0.16), Vector3(cos(b) * 0.24, 0.004, sin(b) * 0.16), Vector3(cos(b) * 0.205, 0.004, sin(b) * 0.128), Vector3(cos(a) * 0.205, 0.004, sin(a) * 0.128))
		"metro":
			use("zinc"); rod(Vector3.ZERO, Vector3(0, 3.6, 0), 0.05, 0.045, 8); rod(Vector3(0, 3.25, -0.05), Vector3(0, 3.25, 0.05), 0.40, 0.40, 20); board(22, Vector3(0, 3.25, 0.065), 0.82, 0.82, false, true); board(22, Vector3(0, 3.25, -0.065), 0.82, 0.82, true, true)
		"metrosign":      # yellow lamp box of the old Underground on its post
			use(Color(0.48, 0.21, 0.018), 0.45); rod(Vector3.ZERO, Vector3(0, 2.75, 0), 0.05, 0.04, 8); rod(Vector3.ZERO, Vector3(0, 0.35, 0), 0.09, 0.07, 8); box(Vector3(0, 3.06, 0), Vector3(1.02, 0.62, 0.22)); board(31, Vector3(0, 3.06, 0.115), 0.96, 0.56, false, true); board(31, Vector3(0, 3.06, -0.115), 0.96, 0.56, true, true)
		"metrolift":      # glass lift down to the station
			use("glass"); box(Vector3(0, 1.55, 0), Vector3(1.9, 2.7, 2.1)); use("zinc")
			for x: float in [-0.97, 0.97]:
				for z: float in [-1.07, 1.07]: box(Vector3(x, 1.55, z), Vector3(0.10, 3.1, 0.10))
			for y: float in [0.10, 2.35, 3.0]: box(Vector3(0, y, 0), Vector3(2.02, 0.12, 2.22))
			box(Vector3(0, 3.12, 0), Vector3(2.3, 0.10, 2.5)); box(Vector3(0, 1.2, 1.08), Vector3(0.05, 2.2, 0.04)); board(22, Vector3(0, 2.68, 1.13), 0.42, 0.42, false, true); board(22, Vector3(0, 2.68, -1.13), 0.42, 0.42, true, true)
		"metrostair":      # parapet on three sides; the steps are a picture lying on the pavement
			picture(26, [Vector3(-1.0, 0.03, -1.6), Vector3(1.0, 0.03, -1.6), Vector3(1.0, 0.03, 1.7), Vector3(-1.0, 0.03, 1.7)])
			use("stone"); box(Vector3(-1.12, 0.3, 0), Vector3(0.24, 0.6, 3.5)); box(Vector3(1.12, 0.3, 0), Vector3(0.24, 0.6, 3.5)); box(Vector3(0, 0.3, -1.68), Vector3(2.48, 0.6, 0.24)); use("iron")
			for x: float in [-1.12, 1.12]:
				box(Vector3(x, 1.08, 0), Vector3(0.05, 0.05, 3.4))
				for i in 9: box(Vector3(x, 0.84, -1.65 + i * 0.41), Vector3(0.025, 0.48, 0.025))
			box(Vector3(0, 1.08, -1.68), Vector3(2.28, 0.05, 0.05))
			for i in 5: box(Vector3(-0.9 + i * 0.45, 0.84, -1.68), Vector3(0.025, 0.48, 0.025))
		"pigeon":
			use(Color(0.13, 0.14, 0.16), 0.7); rod(Vector3(0, 0.11, -0.10), Vector3(0, 0.13, 0.02), 0.028, 0.06, 7, false); rod(Vector3(0, 0.13, 0.02), Vector3(0, 0.17, 0.09), 0.06, 0.028, 7, false); rod(Vector3(0, 0.17, 0.09), Vector3(0, 0.215, 0.10), 0.028, 0.026, 6); box(Vector3(0, 0.10, -0.15), Vector3(0.05, 0.012, 0.11)); use(Color(0.04, 0.07, 0.06), 0.3); rod(Vector3(0, 0.165, 0.085), Vector3(0, 0.185, 0.095), 0.031, 0.029, 6, false)
			use(Color(0.35, 0.10, 0.07)); rod(Vector3(-0.02, 0, 0.0), Vector3(-0.02, 0.09, 0.0), 0.006, 0.006, 4, false); rod(Vector3(0.02, 0, 0.0), Vector3(0.02, 0.09, 0.0), 0.006, 0.006, 4, false); use("black"); rod(Vector3(0, 0.205, 0.12), Vector3(0, 0.198, 0.15), 0.008, 0.003, 4, false)
		"totem":      # advertising column of a shop or petrol station; no real brands, the colour differs from one to the next
			use(CONCRETE, 0.9); box(Vector3(0, 0.08, 0), Vector3(1.9, 0.36, 0.9)); use("steel")
			for x: float in [-0.72, 0.72]: box(Vector3(x, 3.1, 0), Vector3(0.12, 6.0, 0.16))
			use("paint"); box(Vector3(0, 5.3, 0), Vector3(1.6, 1.6, 0.34)); use(Color(0.62, 0.62, 0.60), 0.4); box(Vector3(0, 3.05, 0), Vector3(1.5, 2.7, 0.28)); use("black")
			for i in 4: box(Vector3(-0.35, 4.05 - i * 0.62, 0), Vector3(0.55, 0.16, 0.30)); box(Vector3(0.38, 4.05 - i * 0.62, 0), Vector3(0.48, 0.30, 0.30))
		"speedcam":      # fixed speed camera: mast with the camera, radar and flash looking along the street
			use(CONCRETE, 0.9); box(Vector3(0, 0.05, 0), Vector3(0.6, 0.3, 0.6)); use(Color(0.42, 0.43, 0.43), 0.45); rod(Vector3(0, 0, 0), Vector3(0, 4.6, 0), 0.09, 0.07, 9); box(Vector3(0, 1.2, -0.22), Vector3(0.42, 0.85, 0.28)); rod(Vector3(0, 4.3, 0), Vector3(0.55, 4.3, 0), 0.04, 0.04, 6)
			use(Color(0.60, 0.60, 0.58), 0.4); box(Vector3(0.02, 4.55, 0.05), Vector3(0.30, 0.34, 0.52)); box(Vector3(0.55, 4.42, 0.03), Vector3(0.26, 0.24, 0.34)); use("glass"); rod(Vector3(0.02, 4.55, 0.31), Vector3(0.02, 4.55, 0.33), 0.09, 0.09, 12); box(Vector3(0.55, 4.42, 0.205), Vector3(0.20, 0.17, 0.02))
		"speeddisp":      # shows drivers how fast they are
			use("zinc"); rod(Vector3(0, -0.2, 0), Vector3(0, 3.4, 0), 0.045, 0.045, 7); use("black"); box(Vector3(0, 2.85, 0.07), Vector3(0.72, 0.86, 0.09)); use(Color(0.55, 0.36, 0.02), 0.4)
			for x: float in [-0.16, 0.16]:
				for y: float in [2.70, 2.86, 3.02]: box(Vector3(x, y, 0.12), Vector3(0.18, 0.035, 0.012))
				box(Vector3(x + 0.09, 2.86, 0.12), Vector3(0.035, 0.34, 0.012))
			use(CONCRETE, 0.5); box(Vector3(0, 3.55, -0.05), Vector3(0.5, 0.03, 0.4))
		"gritbin":      # box of grit for icy roads
			use(Color(0.52, 0.36, 0.02), 0.55); var lid := [Vector3(-0.52, 0.86, -0.36), Vector3(0.52, 0.86, -0.36), Vector3(0.52, 0.66, 0.38), Vector3(-0.52, 0.66, 0.38)]; box(Vector3(0, 0.34, 0), Vector3(0.96, 0.66, 0.66)); quad(lid[0], lid[1], lid[2], lid[3])
			for x: float in [-0.48, 0.48]: tri(Vector3(x, 0.66, 0.33), Vector3(x, 0.66, -0.33), Vector3(x, 0.85, -0.33))
			quad(Vector3(-0.48, 0.66, -0.33), Vector3(0.48, 0.66, -0.33), Vector3(0.48, 0.86, -0.33), Vector3(-0.48, 0.86, -0.33))
		"stall1", "stall2":      # market stall: table with crates under a sloping awning, open to the front
			use("steel")
			for x: float in [-1.3, 1.3]: rod(Vector3(x, 0, -0.95), Vector3(x, 2.5, -0.95), 0.022, 0.022, 5); rod(Vector3(x, 0, 0.75), Vector3(x, 2.15, 0.75), 0.022, 0.022, 5)
			var stripes: Array = [Color(0.10, 0.27, 0.13), Color(0.72, 0.70, 0.62)] if kind == "stall1" else [Color(0.42, 0.07, 0.05), Color(0.72, 0.70, 0.62)]
			for k in 8:
				use(stripes[k % 2], 0.8); var x0 := -1.45 + k * 0.3625; var x1 := x0 + 0.3625
				quad(Vector3(x0, 2.52, -1.05), Vector3(x1, 2.52, -1.05), Vector3(x1, 2.08, 1.15), Vector3(x0, 2.08, 1.15)); quad(Vector3(x0, 2.08, 1.15), Vector3(x1, 2.08, 1.15), Vector3(x1, 1.86, 1.17), Vector3(x0, 1.86, 1.17))
			use(Color(0.34, 0.24, 0.15), 0.8); box(Vector3(0, 0.80, 0.25), Vector3(2.5, 0.05, 1.0))
			for x: float in [-1.15, 1.15]: box(Vector3(x, 0.40, 0.25), Vector3(0.06, 0.78, 0.9))
			var goods := [Color(0.55, 0.09, 0.05), Color(0.62, 0.34, 0.05), Color(0.16, 0.30, 0.07), Color(0.62, 0.50, 0.10), Color(0.30, 0.10, 0.16), Color(0.40, 0.42, 0.14)]
			for k in 6:
				var q := Vector3(-1.02 + k * 0.41, 0.0, 0.28); use(Color(0.46, 0.35, 0.22), 0.8); box(q + Vector3(0, 0.88, 0), Vector3(0.38, 0.12, 0.60)); use(goods[(k * 5 + (3 if kind == "stall2" else 0)) % 6], 0.6); box(q + Vector3(0, 0.955, 0), Vector3(0.33, 0.05, 0.55))
			use(Color(0.05, 0.13, 0.08), 0.8); box(Vector3(0, 0.42, 0.74), Vector3(2.45, 0.70, 0.02))
		"trolleys":      # bay for shopping trolleys, open to the front
			use("steel")
			for x: float in [-1.7, 0.0, 1.7]: rod(Vector3(x, 0, -0.95), Vector3(x, 2.2, -0.95), 0.035, 0.035, 6); rod(Vector3(x, 0, 0.95), Vector3(x, 2.3, 0.95), 0.035, 0.035, 6)
			use(Color(0.30, 0.36, 0.38), 0.15); box(Vector3(0, 2.28, 0), Vector3(3.7, 0.04, 2.2)); use("steel")
			for k in 7:
				var x := -1.45 + k * 0.32
				for z: float in [-0.42, 0.42]: box(Vector3(x, 0.72, z - 0.24), Vector3(0.03, 0.42, 0.02)); box(Vector3(x + 0.1, 0.52, z), Vector3(0.34, 0.02, 0.44)); box(Vector3(x, 0.92, z), Vector3(0.03, 0.03, 0.50)); box(Vector3(x, 0.72, z + 0.24), Vector3(0.03, 0.42, 0.02)); box(Vector3(x + 0.1, 0.22, z), Vector3(0.32, 0.03, 0.40))
		"repairst":      # post with tools and a pump for bicycles
			use(Color(0.50, 0.17, 0.02), 0.45); box(Vector3(0, 0.72, 0), Vector3(0.22, 1.44, 0.16)); box(Vector3(0, 1.32, 0.22), Vector3(0.07, 0.07, 0.34)); use("galv"); rod(Vector3(0.24, 0.02, 0), Vector3(0.24, 0.72, 0), 0.03, 0.03, 7); rod(Vector3(0.14, 0.76, 0), Vector3(0.34, 0.76, 0), 0.014, 0.014, 5); use(CONCRETE, 0.9); box(Vector3(0.05, 0.0, 0), Vector3(0.7, 0.08, 0.45))
		"cyclegate":      # two hoops standing out of line, so that cyclists have to get off
			for e: Array in [[-0.62, -0.75], [0.62, 0.75]]:
				use("steel")
				for x: float in [-0.75, 0.75]: rod(Vector3(e[0] + x, 0, e[1]), Vector3(e[0] + x, 1.05, e[1]), 0.026, 0.026, 7)
				for y: float in [0.55, 1.05]: rod(Vector3(e[0] - 0.75, y, e[1]), Vector3(e[0] + 0.75, y, e[1]), 0.026, 0.026, 7)
				use(Color(0.50, 0.03, 0.025), 0.4); rod(Vector3(e[0] - 0.25, 1.05, e[1]), Vector3(e[0] + 0.25, 1.05, e[1]), 0.028, 0.028, 7)
		"firepit":      # ring of stones with ashes
			for i in 11: var a := i * TAU / 11.0; use("stone"); box(Vector3(cos(a) * 0.62, 0.10, sin(a) * 0.62), Vector3(0.28, 0.24 + 0.05 * (i % 3), 0.26))
			use(Color(0.05, 0.047, 0.044), 0.95); rod(Vector3(0, 0.0, 0), Vector3(0, 0.05, 0), 0.52, 0.50, 11)
		"fuelpump":      # pump on its island; cars stand on both sides
			use(CONCRETE, 0.85); box(Vector3(0, 0.07, 0), Vector3(3.6, 0.18, 1.1)); use("paint"); box(Vector3(0, 1.86, 0), Vector3(1.05, 0.34, 0.56)); use(Color(0.60, 0.60, 0.58), 0.4); box(Vector3(0, 0.92, 0), Vector3(1.0, 1.56, 0.50)); use("black")
			for z: float in [-0.265, 0.265]: box(Vector3(0, 1.40, z), Vector3(0.62, 0.30, 0.02)); for x: float in [-0.38, -0.13, 0.13, 0.38]: box(Vector3(x, 0.98, z * 1.12), Vector3(0.09, 0.34, 0.08)); rod(Vector3(x, 0.90, z * 1.2), Vector3(x * 1.1, 0.34, z * 1.45), 0.016, 0.016, 4)
			use(Color(0.50, 0.03, 0.025), 0.5)
			for x: float in [-1.6, 1.6]: rod(Vector3(x, 0.1, -0.4), Vector3(x, 0.95, -0.4), 0.05, 0.05, 7); rod(Vector3(x, 0.1, 0.4), Vector3(x, 0.95, 0.4), 0.05, 0.05, 7); rod(Vector3(x, 0.95, -0.4), Vector3(x, 0.95, 0.4), 0.05, 0.05, 7)
		"gantry":      # 4 m of the lattice beam of a portal over several tracks, along z
			use(Color(0.30, 0.32, 0.31), 0.6)
			for x: float in [-0.2, 0.2]:
				for y: float in [0.0, 0.5]: rod(Vector3(x, y, -2.0), Vector3(x, y, 2.0), 0.03, 0.03, 4)
				for k in 5: rod(Vector3(x, 0.5 * (k % 2), -2.0 + 0.8 * k), Vector3(x, 0.5 * (1 - k % 2), -1.2 + 0.8 * k), 0.014, 0.014, 3)
			for k in 3: rod(Vector3(-0.2, 0.5, -1.6 + 1.6 * k), Vector3(0.2, 0.5, -1.6 + 1.6 * k), 0.014, 0.014, 3); rod(Vector3(-0.2, 0.0, -1.6 + 1.6 * k), Vector3(0.2, 0.0, -1.6 + 1.6 * k), 0.014, 0.014, 3)
		"ganthang":      # what holds the wire of one track below the beam
			use(Color(0.30, 0.32, 0.31), 0.6); rod(Vector3(0, 7.55, 0.9), Vector3(0, 6.3, 0.9), 0.03, 0.03, 5); rod(Vector3(0, 6.45, 0.55), Vector3(0, 5.95, 0), 0.016, 0.016, 4); rod(Vector3(0, 7.3, 0.55), Vector3(0, 7.35, 0), 0.016, 0.016, 4)
			use(Color(0.12, 0.045, 0.025), 0.3); rod(Vector3(0, 6.45, 0.88), Vector3(0, 6.45, 0.55), 0.06, 0.06, 6); rod(Vector3(0, 7.3, 0.88), Vector3(0, 7.3, 0.55), 0.06, 0.06, 6)
		"catmast":      # contact line of the railway: lattice mast of steel, arm with insulators, wire 5.95 m above the rails 2.9 m away
			use(CONCRETE, 0.9); box(Vector3(0, 0.1, 0), Vector3(0.75, 0.6, 0.75)); use(Color(0.30, 0.32, 0.31), 0.6); var at := func(i: int, y: float) -> Vector3: var h := lerpf(0.21, 0.11, y / 8.2); return Vector3(h if i % 4 in [0, 1] else -h, y, h if i % 4 in [0, 3] else -h)
			for i in 4:
				rod(at.call(i, 0.3), at.call(i, 8.2), 0.032, 0.026, 4)
				for k in 8: rod(at.call(i + k % 2, 0.4 + k * 0.97), at.call(i + 1 - k % 2, 0.4 + (k + 1) * 0.97), 0.013, 0.013, 3)
			rod(Vector3(0, 6.35, 0.1), Vector3(0, 7.35, 2.7), 0.03, 0.03, 6); rod(Vector3(0, 7.5, 0.1), Vector3(0, 7.35, 2.7), 0.02, 0.02, 4); rod(Vector3(0, 6.6, 0.75), Vector3(0, 6.15, 2.95), 0.02, 0.02, 4); rod(Vector3(0, 7.35, 2.7), Vector3(0, 5.95, 2.9), 0.008, 0.008, 3)
			use(Color(0.12, 0.045, 0.025), 0.3); rod(Vector3(0, 6.42, 0.28), Vector3(0, 6.58, 0.70), 0.075, 0.075, 7); rod(Vector3(0, 7.49, 0.28), Vector3(0, 7.465, 0.72), 0.075, 0.075, 7)
		"tpole":
			use("iron"); rod(Vector3.ZERO, Vector3(0, 7.0, 0), 0.11, 0.08, 8); rod(Vector3(0, 6.2, 0), Vector3(0, 5.95, 3.1), 0.035, 0.03, 6); rod(Vector3(0, 6.9, 0), Vector3(0, 6.0, 2.9), 0.015, 0.015, 4)
		"spanpole":      # carries the wires of the trolleybuses, trolley.py
			use("iron"); rod(Vector3.ZERO, Vector3(0, 0.9, 0), 0.14, 0.14, 8); rod(Vector3(0, 0.9, 0), Vector3(0, 7.5, 0), 0.10, 0.07, 8); rod(Vector3(0, 7.3, 0), Vector3(0, 7.3, 0.16), 0.02, 0.02, 4)
		"pylon1", "pylon2", "pylon3", "pylon1_far", "pylon2_far", "pylon3_far": _pylon(int(kind[5]), kind.ends_with("_far"))
		"pole", "trpole":      # 22 kV on a concrete pole; places of the wires as in DIMS of skyline.py
			use(CONCRETE, 0.9); rod(Vector3(0, -0.4, 0), Vector3(0, 10.2, 0), 0.19, 0.11, 8); use(GALV, 0.55); box(Vector3(0, 9.6, 0), Vector3(1.8, 0.09, 0.09)); rod(Vector3(-0.6, 9.6, 0), Vector3(0, 9.0, 0), 0.02, 0.02, 4); rod(Vector3(0.6, 9.6, 0), Vector3(0, 9.0, 0), 0.02, 0.02, 4)
			use(GLAZE, 0.3)
			for p: Vector3 in [Vector3(-0.8, 9.64, 0), Vector3(0.8, 9.64, 0), Vector3(0, 10.2, 0)]: rod(p, p + Vector3(0, 0.36, 0), 0.075, 0.05, 6)
			if kind == "trpole":
				use(Color(0.24, 0.27, 0.25), 0.5); box(Vector3(0, 5.6, 0.62), Vector3(1.15, 1.15, 0.8)); box(Vector3(0, 1.5, 0.3), Vector3(0.7, 1.0, 0.35)); use(GALV, 0.55); box(Vector3(0, 4.95, 0.4), Vector3(1.3, 0.1, 1.3)); rod(Vector3(0, 2.0, 0.24), Vector3(0, 5.0, 0.24), 0.04, 0.04, 5)
				for i in 8: box(Vector3(-0.49 + 0.14 * i, 5.55, 1.08), Vector3(0.03, 0.95, 0.14))
				use(GLAZE, 0.3)
				for x: float in [-0.35, 0.0, 0.35]: rod(Vector3(x, 6.17, 0.62), Vector3(x, 6.5, 0.62), 0.06, 0.04, 6)
		"polelat":      # 22 kV on a lattice pole of rusty steel on a concrete foot
			use(CONCRETE, 0.9); box(Vector3(0, 0.1, 0), Vector3(0.95, 0.7, 0.95)); use(Color(0.25, 0.135, 0.085), 0.8)
			var leg := func(i: int, y: float) -> Vector3: var r := lerpf(0.30, 0.10, y / 10.2); return Vector3(r * (1.0 if i == 0 or i == 3 else -1.0), y, r * (1.0 if i < 2 else -1.0))
			for i in 4:
				rod(leg.call(i, 0.3), leg.call(i, 10.2), 0.032, 0.026, 4)
				for n in 11: rod(leg.call(i if n % 2 else (i + 1) % 4, 0.45 + 0.88 * n), leg.call((i + 1) % 4 if n % 2 else i, 0.45 + 0.88 * (n + 1)), 0.021, 0.021, 3, false)
			box(Vector3(0, 9.6, 0), Vector3(1.8, 0.10, 0.12)); use(GLAZE, 0.3)
			for p: Vector3 in [Vector3(-0.8, 9.64, 0), Vector3(0.8, 9.64, 0), Vector3(0, 10.2, 0)]: rod(p, p + Vector3(0, 0.36, 0), 0.075, 0.05, 6)
		"lvpole", "lvwood", "lvsteel":      # 400 V and telephone; concrete, wood or steel tube as mapped
			if kind == "lvwood": use(Color(0.150, 0.108, 0.076), 0.95)
			elif kind == "lvsteel": use(GALV, 0.55)
			else: use(Color(0.285, 0.275, 0.250), 0.95)
			if kind == "lvpole":      # the common Hungarian kind: two limbs with rungs between them
				for d: float in [-1.0, 1.0]: rod(Vector3(0, -0.4, 0.125 * d), Vector3(0, 8.5, 0.055 * d), 0.085, 0.058, 4)
				for i in 9: box(Vector3(0, 0.55 + 0.93 * i, 0), Vector3(0.07, 0.20, 0.25 - 0.015 * i))
			else: rod(Vector3(0, -0.4, 0), Vector3(0, 8.5, 0), 0.15 * (0.62 if kind == "lvsteel" else 0.85), 0.09 * (0.62 if kind == "lvsteel" else 0.85), 8)
			use(GLAZE, 0.3)      # insulators where the four bare wires hang (lamps.py)
			for i in 4: box(Vector3(0, 8.17 - 0.24 * i, 0.13 * (1.0 if i % 2 else -1.0)), Vector3(0.05, 0.09, 0.05))
			use(GALV, 0.55); rod(Vector3(-0.12, 8.1, 0), Vector3(0.12, 8.1, 0), 0.025, 0.025, 5)
		"portal":      # where a line comes down in a substation
			use(GALV, 0.55)
			for x: float in [-4.6, 4.6]: rod(Vector3(x - 0.7, -0.3, 0), Vector3(x, 11.8, 0), 0.12, 0.1, 6); rod(Vector3(x + 0.7, -0.3, 0), Vector3(x, 11.8, 0), 0.12, 0.1, 6)
			for y: float in [11.4, 12.0]: rod(Vector3(-4.8, y, 0), Vector3(4.8, y, 0), 0.06, 0.06, 5)
			for i in 12: rod(Vector3(-4.8 + 0.8 * i, 11.4 if i % 2 else 12.0, 0), Vector3(-4.0 + 0.8 * i, 12.0 if i % 2 else 11.4, 0), 0.035, 0.035, 4)
			use(GLAZE, 0.3)
			for x: float in [-3.2, 0.0, 3.2]: rod(Vector3(x, 11.4, 0), Vector3(x, 10.6, 0), 0.08, 0.08, 6)
		"xcross", "xsaltire":      # level crossing, railside.py: cross of two boards, white with red ends; two red lamps and a white one
			use(Color(0.55, 0.55, 0.53), 0.6); rod(Vector3(0, -0.2, 0), Vector3(0, 3.35, 0), 0.05, 0.045, 7)
			for a: float in [0.56, -0.56]:
				var x := Vector3(cos(a), sin(a), 0); var u := Vector3(-sin(a), cos(a), 0) * 0.075; var o := Vector3(0, 3.0, 0.065 if a > 0.0 else 0.075)
				for e: Array in [[-0.6, -0.36, Color(0.45, 0.03, 0.025)], [-0.36, 0.36, Color(0.66, 0.66, 0.64)], [0.36, 0.6, Color(0.45, 0.03, 0.025)]]:
					use(e[2], 0.5); quad(o + x * e[0] - u, o + x * e[1] - u, o + x * e[1] + u, o + x * e[0] + u); use(Color(0.30, 0.31, 0.31)); quad(o + x * e[1] - u - Vector3(0, 0, 0.01), o + x * e[0] - u - Vector3(0, 0, 0.01), o + x * e[0] + u - Vector3(0, 0, 0.01), o + x * e[1] + u - Vector3(0, 0, 0.01))
			if kind == "xcross":
				use(Color(0.66, 0.66, 0.64), 0.5); box(Vector3(0, 2.2, 0.06), Vector3(0.66, 0.78, 0.03)); use("black"); box(Vector3(0, 2.2, 0.085), Vector3(0.58, 0.70, 0.03))
				for e: Array in [[-0.15, 2.34, Color(0.30, 0.02, 0.015)], [0.15, 2.34, Color(0.30, 0.02, 0.015)], [0.0, 2.03, Color(0.42, 0.42, 0.40)]]:
					part = Vector2(-2, 0.0 if e[0] < 0.0 else (1.0 if e[0] > 0.0 else 2.0)); use(e[2], 0.25); rod(Vector3(e[0], e[1], 0.10), Vector3(e[0], e[1], 0.115), 0.095, 0.095, 12); part = Vector2.ZERO; use("black"); quad(Vector3(e[0] - 0.11, e[1] + 0.11, 0.10), Vector3(e[0] + 0.11, e[1] + 0.11, 0.10), Vector3(e[0] + 0.11, e[1] + 0.13, 0.27), Vector3(e[0] - 0.11, e[1] + 0.13, 0.27))
				use(Color(0.33, 0.34, 0.34)); box(Vector3(0, 0.55, -0.16), Vector3(0.30, 0.55, 0.20))
		"xarm":      # barrier standing open; the boom reaches across to the left of someone who comes towards it
			use(Color(0.40, 0.41, 0.41), 0.6); box(Vector3(0, 0.52, 0), Vector3(0.40, 1.04, 0.42)); use(CONCRETE, 0.9); box(Vector3(0, 0.02, 0), Vector3(0.62, 0.10, 0.62)); use("iron"); box(Vector3(0.22, 0.60, 0.26), Vector3(0.26, 0.34, 0.10))
			part = Vector2(-1, 0)
			for i in 9: use(Color(0.50, 0.03, 0.025) if i % 2 == 0 else Color(0.66, 0.66, 0.64), 0.5); var o := Vector3(0.04 * i * 0.5, 0.92 + i * 0.52, 0.27); box(o + Vector3(0, 0.26, 0), Vector3(0.10 - i * 0.005, 0.52, 0.05))
			part = Vector2.ZERO
		"railsig":      # main or distant signal: board with green, yellow and red, ladder behind
			use(CONCRETE, 0.9); box(Vector3(0, 0.05, 0), Vector3(0.55, 0.35, 0.55)); use(Color(0.38, 0.39, 0.39), 0.6); rod(Vector3(0, 0.2, 0), Vector3(0, 4.9, 0), 0.07, 0.06, 8); use("black"); box(Vector3(0, 4.05, 0.09), Vector3(0.46, 1.36, 0.05))
			for i in 3: use([Color(0.02, 0.16, 0.06), Color(0.34, 0.22, 0.02), Color(0.34, 0.02, 0.015)][i], 0.25); var y := 4.42 - i * 0.35; rod(Vector3(0, y, 0.115), Vector3(0, y, 0.13), 0.085, 0.085, 10); use("black"); quad(Vector3(-0.1, y + 0.09, 0.11), Vector3(0.1, y + 0.09, 0.11), Vector3(0.1, y + 0.12, 0.30), Vector3(-0.1, y + 0.12, 0.30))
			for i in 4: use(Color(0.50, 0.03, 0.025) if i % 2 == 0 else Color(0.66, 0.66, 0.64), 0.5); box(Vector3(0, 1.25 + i * 0.32, 0.085), Vector3(0.16, 0.32, 0.02))
			use("galv")
			for x: float in [-0.16, 0.16]: rod(Vector3(x, 0.2, -0.34), Vector3(x, 4.6, -0.14), 0.014, 0.014, 4, false)
			for i in 14: var f := i / 14.0; rod(Vector3(-0.16, 0.45 + 4.0 * f, -0.33 + 0.18 * f), Vector3(0.16, 0.45 + 4.0 * f, -0.33 + 0.18 * f), 0.010, 0.010, 4, false)
		"raildwarf":
			use(CONCRETE, 0.9); box(Vector3(0, 0.03, 0), Vector3(0.36, 0.14, 0.34)); use("black"); box(Vector3(0, 0.35, 0), Vector3(0.30, 0.50, 0.20)); use(Color(0.34, 0.02, 0.015), 0.25); rod(Vector3(0, 0.28, 0.10), Vector3(0, 0.28, 0.115), 0.055, 0.055, 9); use(Color(0.42, 0.42, 0.40), 0.25); rod(Vector3(0, 0.44, 0.10), Vector3(0, 0.44, 0.115), 0.055, 0.055, 9)
		"buffer":      # end of a track: two bent rails with a beam, whose face looks along the track
			use("iron")
			for x: float in [-0.75, 0.75]: box(Vector3(x, 0.55, 0), Vector3(0.09, 1.15, 0.14)); rod(Vector3(x, 0.18, -1.6), Vector3(x, 1.0, -0.05), 0.05, 0.05, 5); rod(Vector3(x, 0.18, 1.0), Vector3(x, 0.75, 0.05), 0.045, 0.045, 5)
			for i in 6: use(Color(0.50, 0.03, 0.025) if i % 2 == 0 else Color(0.62, 0.62, 0.60), 0.6); box(Vector3(-1.0 + 0.4 * i, 1.02, 0.10), Vector3(0.40, 0.30, 0.14))
		"gate1", "gate1c":      # extras.py: garden gate of 1.2 m; the way leads along z
			use("iron")
			for x: float in [-0.60, 0.60]: box(Vector3(x, 0.72, 0), Vector3(0.07, 1.64, 0.07))
			_leaf(Vector3(-0.56, 0, 0), Vector3(1, 0, 0) if kind == "gate1c" else Vector3(0.26, 0, -0.966), 1.10, 1.42)
		"gate2", "gate2c":      # for cars, two leaves
			use("iron")
			for x: float in [-1.92, 1.92]: box(Vector3(x, 0.80, 0), Vector3(0.12, 1.84, 0.12))
			for x: float in [-1.0, 1.0]: _leaf(Vector3(x * 1.86, 0, 0), Vector3(-x, 0, 0) if kind == "gate2c" else Vector3(-x * 0.17, 0, -0.985), 1.80, 1.52)
		"boom", "boomup":      # barrier across a drive; the post stands to the right, the boom reaches over the way
			use(Color(0.50, 0.40, 0.04), 0.5); box(Vector3(0, 0.50, 0), Vector3(0.30, 1.04, 0.34)); use(CONCRETE, 0.9); box(Vector3(0, 0.0, 0), Vector3(0.55, 0.12, 0.55))
			for i in 8:
				use(Color(0.50, 0.03, 0.025) if i % 2 == 0 else Color(0.66, 0.66, 0.64), 0.5); var o := Vector3(0.05 + i * 0.05, 1.12 + i * 0.47, 0.2) if kind == "boomup" else Vector3(0.28 + i * 0.47, 0.92, 0.2); box(o, Vector3(0.09, 0.48, 0.05) if kind == "boomup" else Vector3(0.47, 0.09, 0.05))
		"picnic":
			use("wood"); box(Vector3(0, 0.74, 0), Vector3(1.8, 0.05, 0.74))
			for z: float in [-0.68, 0.68]: box(Vector3(0, 0.44, z), Vector3(1.8, 0.05, 0.27))
			for x: float in [-0.62, 0.62]: box(Vector3(x, 0.40, 0), Vector3(0.08, 0.07, 1.5)); rod(Vector3(x, 0, -0.62), Vector3(x, 0.72, -0.2), 0.05, 0.05, 5); rod(Vector3(x, 0, 0.62), Vector3(x, 0.72, 0.2), 0.05, 0.05, 5)
		"mirror":      # round mirror at a blind corner, with a red and white rim
			use("zinc"); rod(Vector3(0, -0.2, 0), Vector3(0, 2.6, 0), 0.035, 0.035, 7); use(Color(0.52, 0.10, 0.02), 0.5); rod(Vector3(0, 2.45, 0.05), Vector3(0, 2.43, 0.10), 0.42, 0.40, 20); use(Color(0.20, 0.26, 0.30), 0.04); m.y = 0.9; rod(Vector3(0, 2.45, 0.09), Vector3(0, 2.43, 0.125), 0.36, 0.33, 20)
		"waycross":      # wayside cross on a stone foot
			use("stone"); box(Vector3(0, 0.12, 0), Vector3(1.2, 0.44, 1.2)); box(Vector3(0, 0.80, 0), Vector3(0.62, 1.0, 0.56)); box(Vector3(0, 1.34, 0), Vector3(0.78, 0.10, 0.72)); box(Vector3(0, 2.45, 0), Vector3(0.20, 2.2, 0.16)); box(Vector3(0, 2.98, 0), Vector3(1.12, 0.20, 0.16)); use("bronze"); box(Vector3(0, 2.62, 0.11), Vector3(0.12, 0.62, 0.06)); box(Vector3(0, 2.92, 0.11), Vector3(0.62, 0.07, 0.05))
		"memstone":      # a rough block with a bronze plate
			use("stone", 0.95); var q := [Vector3(-0.62, -0.2, 0.34), Vector3(0.58, -0.2, 0.38), Vector3(0.50, -0.2, -0.36), Vector3(-0.56, -0.2, -0.32), Vector3(-0.50, 1.02, 0.20), Vector3(0.40, 1.22, 0.16), Vector3(0.34, 1.10, -0.22), Vector3(-0.42, 0.94, -0.20)]
			for e: Array in [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]: quad(q[e[0]], q[e[1]], q[e[2]], q[e[3]])
			use("bronze"); quad(Vector3(-0.30, 0.45, 0.315), Vector3(0.28, 0.45, 0.325), Vector3(0.27, 0.86, 0.265), Vector3(-0.29, 0.86, 0.255))
		"stele":
			use("stone"); box(Vector3(0, 0.06, 0), Vector3(1.5, 0.32, 1.0)); box(Vector3(0, 1.22, 0), Vector3(0.90, 2.0, 0.30)); box(Vector3(0, 2.25, 0), Vector3(0.98, 0.07, 0.36)); use("bronze"); box(Vector3(0, 1.45, 0.155), Vector3(0.56, 0.62, 0.02)); use(Color(0.05, 0.11, 0.035), 0.9); wreath(Vector3(0, 0.42, 0.34), 0.20, 0.05)
		"warmem":      # memorial of a war: steps, a broad pier with names, a wreath with a ribbon
			use("stone"); box(Vector3(0, 0.0, 0), Vector3(3.2, 0.34, 2.2)); box(Vector3(0, 0.26, 0), Vector3(2.5, 0.2, 1.5)); box(Vector3(0, 1.72, 0), Vector3(1.5, 2.75, 0.62)); box(Vector3(0, 3.14, 0), Vector3(1.66, 0.12, 0.78)); box(Vector3(-1.0, 0.92, 0), Vector3(0.5, 1.15, 0.5)); box(Vector3(1.0, 0.92, 0), Vector3(0.5, 1.15, 0.5))
			use(Color(0.06, 0.06, 0.062), 0.35); box(Vector3(0, 1.55, 0.315), Vector3(1.1, 1.3, 0.02)); use("bronze"); rod(Vector3(0, 2.68, 0.30), Vector3(0, 2.68, 0.35), 0.26, 0.24, 16); use(Color(0.05, 0.11, 0.035), 0.9); wreath(Vector3(0, 0.66, 0.60), 0.24, 0.065)
			for i in 3: use([Color(0.42, 0.02, 0.02), Color(0.7, 0.7, 0.68), Color(0.03, 0.17, 0.06)][i], 0.7); box(Vector3(-0.05 + i * 0.05, 0.52, 0.68), Vector3(0.05, 0.34, 0.012))
		"obelisk":
			use("stone"); box(Vector3(0, 0.02, 0), Vector3(2.2, 0.36, 2.2)); box(Vector3(0, 0.32, 0), Vector3(1.6, 0.26, 1.6)); box(Vector3(0, 0.95, 0), Vector3(1.05, 1.0, 1.05)); box(Vector3(0, 1.50, 0), Vector3(1.2, 0.1, 1.2))
			loft_up([[1.55, 0.42], [4.2, 0.28], [4.6, 0.0]]); use("bronze"); box(Vector3(0, 0.98, 0.53), Vector3(0.7, 0.5, 0.02))
		"kopjafa":      # carved wooden post of the Székely
			use(Color(0.13, 0.075, 0.040), 0.85); box(Vector3(0, 0.45, 0), Vector3(0.24, 1.3, 0.24)); box(Vector3(0, 1.14, 0), Vector3(0.30, 0.07, 0.30))
			tube([Vector3(0, 1.16, 0), Vector3(0, 1.24, 0), Vector3(0, 1.38, 0), Vector3(0, 1.50, 0)], [0.07, 0.15, 0.13, 0.06], 8); box(Vector3(0, 1.60, 0), Vector3(0.22, 0.20, 0.22)); tube([Vector3(0, 1.70, 0), Vector3(0, 1.80, 0), Vector3(0, 1.94, 0), Vector3(0, 2.02, 0)], [0.10, 0.06, 0.13, 0.07], 8)
			box(Vector3(0, 2.12, 0), Vector3(0.20, 0.18, 0.20)); tube([Vector3(0, 2.20, 0), Vector3(0, 2.30, 0), Vector3(0, 2.44, 0), Vector3(0, 2.58, 0)], [0.06, 0.12, 0.09, 0.012], 8)
			use(Color(0.24, 0.15, 0.08), 0.85); for y: float in [0.35, 0.62, 0.89]: box(Vector3(0, y, 0.122), Vector3(0.13, 0.13, 0.012))
		"flagmem":      # memorial with the national flag
			use("stone"); box(Vector3(0, 0.02, 0), Vector3(2.6, 0.36, 2.6)); box(Vector3(0, 0.32, 0), Vector3(1.8, 0.26, 1.8)); box(Vector3(0, 1.0, 0), Vector3(1.1, 1.15, 1.1)); box(Vector3(0, 1.62, 0), Vector3(1.25, 0.1, 1.25)); use("bronze"); box(Vector3(0, 1.0, 0.555), Vector3(0.7, 0.6, 0.02))
			use("zinc"); rod(Vector3(0, 1.6, 0), Vector3(0, 9.0, 0), 0.06, 0.035, 8); use(Color(0.45, 0.32, 0.08), 0.3); rod(Vector3(0, 9.0, 0), Vector3(0, 9.12, 0), 0.07, 0.03, 8)
			for i in 3:
				use([Color(0.42, 0.02, 0.02), Color(0.7, 0.7, 0.68), Color(0.03, 0.17, 0.06)][i], 0.75)
				for k in 6:
					var x0 := 0.05 + k * 0.30; var z0 := sin(k * 1.1) * 0.09 * k / 5.0; var z1 := sin((k + 1) * 1.1) * 0.09 * (k + 1) / 5.0; var y0 := 8.75 - i * 0.40 - k * 0.03; var v := [Vector3(x0, y0 - 0.40, z0), Vector3(x0 + 0.30, y0 - 0.43, z1), Vector3(x0 + 0.30, y0 - 0.03, z1), Vector3(x0, y0, z0)]
					quad(v[0], v[1], v[2], v[3]); quad(v[3], v[2], v[1], v[0])
		"sculp_a":      # abstract steel: two crossing bent bands
			use("stone"); box(Vector3(0, 0.12, 0), Vector3(1.3, 0.5, 1.3)); use("steel", 0.35); var p1 := []; var p2 := []; var r1 := []
			for i in 13: var t := i / 12.0; p1.push_back(Vector3(sin(t * 5.2) * 0.55, 0.35 + t * 2.3, cos(t * 5.2) * 0.40)); p2.push_back(Vector3(-sin(t * 4.4) * 0.45, 0.35 + t * 1.8, -cos(t * 4.4) * 0.5)); r1.push_back(Vector2(0.17 - 0.09 * t, 0.045))
			tube(p1, r1, 8); tube(p2, r1, 8)
		"sculp_b":      # abstract stone: a pierced, rounded slab
			use("stone"); box(Vector3(0, 0.10, 0), Vector3(1.4, 0.46, 1.0)); use(Color(0.55, 0.52, 0.45), 0.85); tube([Vector3(-0.30, 0.3, 0), Vector3(-0.44, 0.8, 0.04), Vector3(-0.36, 1.35, 0.02), Vector3(0.0, 1.75, 0), Vector3(0.36, 1.42, -0.04), Vector3(0.44, 0.9, 0), Vector3(0.22, 0.3, 0.02)], [Vector2(0.24, 0.20), Vector2(0.20, 0.17), Vector2(0.19, 0.16), Vector2(0.25, 0.20), Vector2(0.21, 0.16), Vector2(0.17, 0.15), Vector2(0.26, 0.20)], 12, Vector3.FORWARD)
		"sculp_c":      # standing woman in a long dress, stone
			use("stone"); box(Vector3(0, 0.18, 0), Vector3(0.95, 0.72, 0.95)); use(Color(0.55, 0.52, 0.45), 0.85)
			tube([Vector3(0, 0.52, 0), Vector3(0, 0.9, 0), Vector3(0.02, 1.35, 0.01), Vector3(0.02, 1.62, 0), Vector3(0, 1.88, 0.01), Vector3(0, 2.05, 0), Vector3(0, 2.12, 0)], [Vector2(0.27, 0.23), Vector2(0.21, 0.18), Vector2(0.20, 0.16), Vector2(0.135, 0.11), Vector2(0.18, 0.125), Vector2(0.14, 0.09), Vector2(0.055, 0.055)], 14)
			tube([Vector3(0, 2.08, 0), Vector3(0, 2.20, 0.01), Vector3(0, 2.30, 0.015), Vector3(0, 2.39, 0.0), Vector3(0, 2.44, -0.01)], [0.05, Vector2(0.065, 0.075), Vector2(0.08, 0.095), Vector2(0.065, 0.08), 0.02], 12); tube([Vector3(0, 2.33, -0.07), Vector3(0, 2.28, -0.12)], [0.055, 0.045], 8)
			tube([Vector3(-0.17, 1.99, 0), Vector3(-0.25, 1.70, 0.05), Vector3(-0.08, 1.62, 0.17)], [0.055, 0.045, 0.032], 8); tube([Vector3(0.17, 1.99, 0), Vector3(0.27, 1.68, -0.01), Vector3(0.24, 1.38, 0.08)], [0.055, 0.045, 0.032], 8)
		"stolper": use(Color(0.36, 0.25, 0.07), 0.35); box(Vector3(0, 0.0, 0), Vector3(0.10, 0.035, 0.10))      # brass cobble in the pavement
		"szekely":      # Székely gate: carved wood, a door for people and one for carts under a shingled roof
			use(Color(0.15, 0.085, 0.045), 0.85); for x: float in [-1.9, -0.75, 1.9]: box(Vector3(x, 1.5, 0), Vector3(0.26, 3.4, 0.26))
			box(Vector3(0, 3.1, 0), Vector3(4.3, 0.24, 0.24)); box(Vector3(-1.32, 2.15, 0), Vector3(1.0, 0.16, 0.16)); box(Vector3(-1.32, 2.62, 0), Vector3(1.0, 0.8, 0.06)); box(Vector3(0, 3.42, 0), Vector3(4.2, 0.42, 0.30))
			for x: float in [-0.45, 1.6]: tube([Vector3(x, 2.35, 0), Vector3(x + (0.22 if x < 0.0 else -0.22), 2.78, 0), Vector3(x + (0.62 if x < 0.0 else -0.62), 3.0, 0)], [0.09, 0.08, 0.05], 6)
			use(Color(0.085, 0.06, 0.045), 0.9); for z: float in [-1.0, 1.0]: quad(Vector3(-2.35 * z, 3.60, 0.62 * z), Vector3(2.35 * z, 3.60, 0.62 * z), Vector3(2.35 * z, 4.10, 0), Vector3(-2.35 * z, 4.10, 0)); quad(Vector3(2.35 * z, 3.57, 0.62 * z), Vector3(-2.35 * z, 3.57, 0.62 * z), Vector3(-2.35 * z, 4.05, 0), Vector3(2.35 * z, 4.05, 0))
			use(Color(0.24, 0.15, 0.08), 0.85); for i in 5: box(Vector3(-1.72 + i * 0.2, 2.62, 0.036), Vector3(0.12, 0.6, 0.012))
		"shoes1", "shoes2":      # a pair of iron shoes of the forties: men's, women's
			use(Color(0.10, 0.055, 0.032), 0.75); var heel := 0.012 if kind == "shoes1" else 0.05
			for t: float in [-1.0, 1.0]:
				var x := t * 0.075; var z := 0.05 * t; box(Vector3(x, 0.012, z), Vector3(0.085, 0.024, 0.27)); box(Vector3(x, 0.03 + heel * 0.3, z - 0.095), Vector3(0.075, 0.03 + heel, 0.07))
				tube([Vector3(x, 0.03, z + 0.14), Vector3(x, 0.045, z + 0.10), Vector3(x, 0.06, z + 0.03), Vector3(x, 0.085, z - 0.03), Vector3(x, 0.10, z - 0.06)], [Vector2(0.015, 0.012), Vector2(0.042, 0.024), Vector2(0.043, 0.036), Vector2(0.040, 0.050), Vector2(0.040, 0.055)], 8)
				use(Color(0.012, 0.010, 0.009), 0.9); rod(Vector3(x, 0.128, z - 0.075), Vector3(x, 0.132, z - 0.075), 0.034, 0.034, 8); use(Color(0.10, 0.055, 0.032), 0.75)
		"boulder":
			use("stone", 0.95); tube([Vector3(0, -0.25, 0), Vector3(0.03, 0.05, 0.02), Vector3(0.08, 0.35, -0.03), Vector3(0.02, 0.58, 0.02), Vector3(0.05, 0.70, 0)], [Vector2(0.62, 0.50), Vector2(0.72, 0.56), Vector2(0.60, 0.50), Vector2(0.34, 0.26), Vector2(0.10, 0.08)], 7)
		"memcross":      # tall plain cross
			use("stone"); box(Vector3(0, 0.04, 0), Vector3(1.4, 0.36, 1.4)); box(Vector3(0, 0.36, 0), Vector3(0.8, 0.3, 0.8)); use(Color(0.13, 0.075, 0.040), 0.85); box(Vector3(0, 1.95, 0), Vector3(0.20, 3.0, 0.16)); box(Vector3(0, 2.65, 0), Vector3(1.35, 0.20, 0.15))
		"avl_w", "avl_b", "avl_y", "avl_r":      # lamps of an airfield, drawn larger from afar at night (kit.gdshader)
			use(Color(0.55, 0.40, 0.03) if kind != "avl_b" else Color(0.05, 0.08, 0.30), 0.6); rod(Vector3(0, -0.05, 0), Vector3(0, 0.16, 0), 0.10, 0.07, 8); use({"avl_w": Color(1.0, 0.93, 0.78), "avl_b": Color(0.05, 0.18, 1.0), "avl_y": Color(1.0, 0.62, 0.05), "avl_r": Color(1.0, 0.06, 0.03)}[kind]); m = Vector2(0.3, 2.0); box(Vector3(0, 0.22, 0), Vector3(0.13, 0.12, 0.13)); m = Vector2.ZERO
		"liftout", "liftout2":      # glass lift in the open; the taller one serves a second level
			var lh := 7.2 if kind == "liftout2" else 3.1
			use("glass"); box(Vector3(0, lh * 0.5, 0), Vector3(1.9, lh - 0.4, 2.1)); use("zinc")
			for x: float in [-0.97, 0.97]:
				for z: float in [-1.07, 1.07]: box(Vector3(x, lh * 0.5, z), Vector3(0.10, lh, 0.10))
			for y: float in ([0.10, 2.35, 3.0] if kind == "liftout" else [0.10, 2.35, 3.6, 5.9, 7.1]): box(Vector3(0, y, 0), Vector3(2.02, 0.12, 2.22))
			box(Vector3(0, lh + 0.02, 0), Vector3(2.3, 0.10, 2.5)); box(Vector3(0, 1.2, 1.08), Vector3(0.05, 2.2, 0.04)); use(Color(0.05, 0.05, 0.06)); box(Vector3(0.75, 1.1, 1.10), Vector3(0.10, 0.22, 0.03))
		"cave":      # a dark mouth under low, weathered rocks that sink into the slope behind, with an iron gate
			use(Color(0.010, 0.010, 0.009), 1.0); box(Vector3(0, 0.42, -0.45), Vector3(1.15, 1.15, 0.6))
			for q: Array in [[-0.98, 0.15, -0.35, 0.62, 0.95, 0.9], [1.02, 0.10, -0.35, 0.58, 0.85, 1.0], [-0.55, 0.98, -0.62, 0.62, 0.42, 0.9], [0.30, 1.08, -0.70, 0.78, 0.46, 0.8], [-1.75, -0.10, -0.75, 0.70, 0.60, 1.05], [1.80, -0.12, -0.70, 0.75, 0.55, 0.85], [0.95, 0.82, -0.95, 0.72, 0.45, 1.1], [-0.35, 1.20, -1.35, 1.05, 0.45, 0.95], [-1.35, 0.55, -1.25, 0.80, 0.50, 0.8], [0.85, -0.28, 0.45, 0.32, 0.22, 1.0], [-1.25, -0.30, 0.35, 0.38, 0.24, 0.85]]:
				var t: float = q[5]; use(Color(0.235 * t, 0.215 * t, 0.175 * t), 0.97); var o := Vector3(q[0], q[1], q[2]); var r: float = q[3]; var h: float = q[4]
				tube([o + Vector3(0, -h, 0), o + Vector3(0.08, -h * 0.35, 0.05), o + Vector3(-0.05, h * 0.35, 0.03), o + Vector3(0.10, h * 0.80, -0.08), o + Vector3(0.05, h, -0.10)], [Vector2(r * 0.95, r * 0.80), Vector2(r, r * 0.82), Vector2(r * 0.86, r * 0.74), Vector2(r * 0.55, r * 0.50), Vector2(0.06, 0.06)], 6)
			use("iron"); for i in 7: box(Vector3(-0.48 + i * 0.16, 0.35, -0.12), Vector3(0.028, 1.0, 0.028))
			for y: float in [0.0, 0.78]: box(Vector3(0, y, -0.12), Vector3(1.05, 0.035, 0.035))
		"zerokm":      # the zero kilometre stone at the Chain Bridge: a standing ring of limestone
			use("stone"); box(Vector3(0, 0.12, 0), Vector3(1.9, 0.5, 1.5)); use(Color(0.55, 0.52, 0.45), 0.85); var pz := []; var rz := []
			for i in 21: var t := TAU * i / 20.0; pz.push_back(Vector3(sin(t) * 0.72, 1.75 - cos(t) * 1.30, 0)); rz.push_back(Vector2(0.30, 0.34))
			tube(pz, rz, 12, Vector3.BACK)
		"bstone": use("stone"); box(Vector3(0, 0.28, 0), Vector3(0.30, 0.76, 0.24)); box(Vector3(0, 0.68, 0), Vector3(0.20, 0.06, 0.16))
		"ventshaft":      # concrete shaft with louvres on all sides
			use(CONCRETE, 0.9); box(Vector3(0, 0.45, 0), Vector3(2.2, 1.1, 2.2)); box(Vector3(0, 2.05, 0), Vector3(2.4, 0.16, 2.4)); use("black"); box(Vector3(0, 1.45, 0), Vector3(1.95, 1.0, 1.95)); use("zinc")
			for i in 6: box(Vector3(0, 1.06 + i * 0.16, 0), Vector3(2.12, 0.05, 2.12))
		"hide":      # raised hide of hunters
			use("wood")
			for e: Array in [[-0.9, -0.9], [0.9, -0.9], [-0.9, 0.9], [0.9, 0.9]]: rod(Vector3(e[0], -0.2, e[1]), Vector3(e[0] * 0.7, 3.4, e[1] * 0.7), 0.07, 0.06, 6)
			box(Vector3(0, 2.6, 0), Vector3(1.5, 0.08, 1.5)); box(Vector3(0, 3.0, -0.70), Vector3(1.5, 0.8, 0.05)); box(Vector3(-0.70, 3.0, 0), Vector3(0.05, 0.8, 1.4)); box(Vector3(0.70, 3.0, 0), Vector3(0.05, 0.8, 1.4)); box(Vector3(0, 4.3, 0), Vector3(1.9, 0.07, 1.9))
			for e: Array in [[-0.68, -0.68], [0.68, -0.68], [-0.68, 0.68], [0.68, 0.68]]: rod(Vector3(e[0], 3.3, e[1]), Vector3(e[0], 4.3, e[1]), 0.045, 0.045, 5)
			for x: float in [-0.25, 0.25]: rod(Vector3(x, 0, 1.9), Vector3(x, 2.65, 0.75), 0.04, 0.04, 5)
			for i in 7: rod(Vector3(-0.25, 0.35 + i * 0.34, 1.75 - i * 0.148), Vector3(0.25, 0.35 + i * 0.34, 1.75 - i * 0.148), 0.025, 0.025, 4)
		"pavilion":      # open wooden shelter with a hipped roof
			use("wood")
			for e: Array in [[-1.6, -1.6], [1.6, -1.6], [-1.6, 1.6], [1.6, 1.6]]: box(Vector3(e[0], 1.15, e[1]), Vector3(0.14, 2.5, 0.14))
			box(Vector3(0, 2.32, -1.6), Vector3(3.3, 0.14, 0.12)); box(Vector3(0, 2.32, 1.6), Vector3(3.3, 0.14, 0.12)); box(Vector3(-1.6, 2.32, 0), Vector3(0.12, 0.14, 3.3)); box(Vector3(1.6, 2.32, 0), Vector3(0.12, 0.14, 3.3)); box(Vector3(0, 0.45, -1.35), Vector3(2.9, 0.06, 0.36))
			var r := [Vector3(-2.1, 2.32, 2.1), Vector3(2.1, 2.32, 2.1), Vector3(2.1, 2.32, -2.1), Vector3(-2.1, 2.32, -2.1)]
			for i in 4: use(Color(0.20, 0.075, 0.045), 0.85); tri(r[i], r[(i + 1) % 4], Vector3(0, 3.6, 0)); use("wood"); tri(r[(i + 1) % 4], r[i], Vector3(0, 3.54, 0))
		"signpost": use("zinc"); rod(Vector3(0, -0.2, 0), Vector3(0, 2.82, 0), 0.03, 0.03, 7)      # post with street names, plates.py
		"kmstone": use(Color(0.60, 0.60, 0.57), 0.85); box(Vector3(0, 0.30, 0), Vector3(0.30, 0.80, 0.18)); use(Color(0.05, 0.05, 0.05), 0.8); box(Vector3(0, 0.56, 0.092), Vector3(0.20, 0.12, 0.005))
		"mast":      # steel mast with an arm over the carriageway, lamps.py
			use("galv"); rod(Vector3.ZERO, Vector3(0, 1.2, 0), 0.10, 0.10, 8); rod(Vector3(0, 1.2, 0), Vector3(0, 8.4, 0), 0.075, 0.045, 8); rod(Vector3(0, 8.4, 0), Vector3(0, 8.75, 0.7), 0.04, 0.035, 6); rod(Vector3(0, 8.75, 0.7), Vector3(0, 8.82, 1.4), 0.035, 0.03, 6)
			use(Color(0.30, 0.31, 0.31)); box(Vector3(0, 8.82, 1.7), Vector3(0.26, 0.10, 0.70)); use(LENS, 0.3); box(Vector3(0, 8.75, 1.72), Vector3(0.20, 0.05, 0.52))
		"armlamp":      # plain grey post with a short arm
			use(Color(0.33, 0.33, 0.31), 0.8); rod(Vector3.ZERO, Vector3(0, 7.2, 0), 0.10, 0.06, 7); use("galv"); rod(Vector3(0, 6.9, 0), Vector3(0, 7.2, 0.85), 0.025, 0.025, 5)
			use(Color(0.36, 0.37, 0.36)); box(Vector3(0, 7.22, 1.1), Vector3(0.24, 0.12, 0.56)); use(LENS, 0.3); box(Vector3(0, 7.14, 1.12), Vector3(0.18, 0.06, 0.42))
		"polelamp":      # the arm alone, on a power pole
			use("galv"); rod(Vector3(0, 6.75, 0.08), Vector3(0, 7.2, 1.0), 0.028, 0.025, 5); rod(Vector3(-0.13, 6.75, 0), Vector3(0.13, 6.75, 0), 0.13, 0.13, 7)
			use(Color(0.36, 0.37, 0.36)); box(Vector3(0, 7.22, 1.25), Vector3(0.24, 0.12, 0.56)); use(LENS, 0.3); box(Vector3(0, 7.14, 1.27), Vector3(0.18, 0.06, 0.42))
		"wirelamp":      # hangs from a wire across a narrow street; its own origin is the light
			use(Color(0.33, 0.34, 0.34)); rod(Vector3(0, 0.36, 0), Vector3(0, 0.16, 0), 0.03, 0.03, 5); rod(Vector3(0, 0.18, 0), Vector3(0, 0.02, 0), 0.08, 0.27, 10); use(LENS, 0.3); rod(Vector3(0, 0.03, 0), Vector3(0, -0.07, 0), 0.20, 0.10, 10)
		"parklamp":      # low post with a round lantern
			use("iron"); rod(Vector3.ZERO, Vector3(0, 0.5, 0), 0.075, 0.065, 8); rod(Vector3(0, 0.5, 0), Vector3(0, 3.5, 0), 0.05, 0.04, 8); rod(Vector3(0, 3.96, 0), Vector3(0, 4.04, 0), 0.30, 0.10, 10); use(LENS, 0.3); rod(Vector3(0, 3.5, 0), Vector3(0, 3.96, 0), 0.10, 0.19, 10)
		"lamp":      # cast-iron post
			use(LENS, 0.3); rod(Vector3(0, 4.35, 0), Vector3(0, 4.85, 0), 0.15, 0.24, 8)
			use("iron"); rod(Vector3.ZERO, Vector3(0, 0.75, 0), 0.17, 0.12, 8); rod(Vector3(0, 0.75, 0), Vector3(0, 4.3, 0), 0.065, 0.05, 8); rod(Vector3(0, 0.75, 0), Vector3(0, 0.83, 0), 0.14, 0.14, 8)
			rod(Vector3(0, 4.2, 0), Vector3(0, 4.32, 0), 0.06, 0.19, 8); rod(Vector3(0, 4.86, 0), Vector3(0, 5.12, 0), 0.29, 0.03, 8)
	s.index(); s.optimize_indices_for_cache(); return s.commit()


const WARM := Color(1.0, 0.60, 0.24, 0.0); const COOL := Color(0.80, 0.90, 1.0, 0.0); const FIR := Color(0.017, 0.036, 0.018)
## One lamp of a chain: a triangle that xmas.gdshader turns to the camera.
func _bulb(p: Vector3, col: Color, r := 0.018, phase := 0.0) -> void:
	for q: Vector2 in [Vector2(-1.74, -1.0), Vector2(1.74, -1.0), Vector2(0.0, 2.0)]: s.set_normal(Vector3.UP); s.set_color(col); s.set_uv(q); s.set_uv2(Vector2(r, phase)); s.add_vertex(p)
func _glow(col: Color, much: float) -> void: use(col, 0.8); m.y = much
## Christmas: a star on a lamp post, ropes of light of 10, 14 and 19 m along x, a market hut that opens towards +z, a tree of 10 m
func _christmas(kind: String) -> void:
	var g := RandomNumberGenerator.new(); g.seed = 24
	if kind == "xm_star":
		for i in 6:
			var a := i * TAU / 6.0 + PI / 6.0; var d := Vector3(cos(a), sin(a), 0); use(Color(0.55, 0.55, 0.55), 0.5); rod(d * 0.05, d * 0.68, 0.010, 0.010, 3, false)
			for k in 6: _bulb(d * (0.12 + k * 0.112), COOL if k == 5 else WARM, 0.020, g.randf())
			for sd: float in [-0.75, 0.75]:
				var e := Vector3(cos(a + sd), sin(a + sd), 0); rod(d * 0.36, d * 0.36 + e * 0.24, 0.008, 0.008, 3, false)
				for k in 2: _bulb(d * 0.36 + e * (0.12 + 0.12 * k), COOL, 0.018, g.randf())
	elif kind.begins_with("xm_rope"):
		var L := float(kind.trim_prefix("xm_rope")); var at := func(x: float) -> Vector3: return Vector3(x, -0.045 * L * (1.0 - pow(2.0 * x / L, 2.0)), 0); use(Color(0.02, 0.02, 0.02))
		for i in 12: rod(at.call(L * (i / 12.0 - 0.5)), at.call(L * ((i + 1) / 12.0 - 0.5)), 0.007, 0.007, 3, false)
		var n := int(L / 0.42)
		for i in range(1, n):
			var p: Vector3 = at.call(L * (float(i) / n - 0.5)); var long: float = [0.45, 0.95, 0.65, 1.25, 0.8][i % 5]; use(Color(0.6, 0.6, 0.6)); rod(p, p - Vector3(0, long, 0), 0.003, 0.003, 3, false)
			for k in int(long / 0.15) + 1: _bulb(p - Vector3(0, k * 0.15, 0), WARM if i % 5 != 3 else COOL, 0.016, g.randf())
	elif kind == "xm_crown":      # strings of light along the limbs of a tree of 10 m
		for i in 9:
			var a := i * TAU / 9.0 + g.randf_range(-0.2, 0.2); var top := g.randf_range(6.6, 9.0); var wide := g.randf_range(1.9, 3.0)
			for k in 20: var u := k / 19.0; var r := wide * (1.0 - pow(1.0 - u, 1.7)) * (1.0 - 0.25 * u * u); var b := a + 0.35 * sin(u * 5.0 + i); _bulb(Vector3(cos(b) * r + g.randf_range(-0.08, 0.08), lerpf(2.7, top, u) + g.randf_range(-0.08, 0.08), sin(b) * r), WARM, 0.02, g.randf())
	elif kind.begins_with("xm_ice"):      # m.y below 0: ice, xmas.gdshader
		var h := 0.5 if kind == "xm_ice1" else 1.5; use(Color(0.50, 0.58, 0.62), 0.16); m.y = -1.0; quad(Vector3(-h, 0, -h), Vector3(h, 0, -h), Vector3(h, 0, h), Vector3(-h, 0, h))
	elif kind == "xm_board":      # boards round a rink, 2.4 m
		use(Color(0.13, 0.13, 0.13), 0.8); m.y = -2.0; box(Vector3(0, -0.3, 0), Vector3(2.4, 0.62, 0.05)); use(Color(0.62, 0.63, 0.64), 0.4); m.y = -2.0; box(Vector3(0, 0.62, 0), Vector3(2.4, 0.84, 0.05)); use(Color(0.52, 0.36, 0.04), 0.5); m.y = -2.0; box(Vector3(0, 0.11, 0), Vector3(2.4, 0.2, 0.06)); use(Color(0.30, 0.03, 0.03), 0.4); m.y = -2.0; box(Vector3(0, 1.06, 0), Vector3(2.4, 0.05, 0.09))
	elif kind == "xm_hut":
		var wood := Color(0.150, 0.088, 0.050); use(wood, 0.93); box(Vector3(0, 0.05, 0), Vector3(3.0, 0.1, 2.1)); box(Vector3(0, 0.52, 0.98), Vector3(3.0, 0.95, 0.06))
		for sx: float in [-1.0, 1.0]: box(Vector3(sx * 1.47, 1.1, 0), Vector3(0.06, 2.2, 2.0)); quad(Vector3(sx * 1.47, 2.2, -1.0), Vector3(sx * 1.47, 2.2, 1.0), Vector3(sx * 1.47, 2.75, 0.03), Vector3(sx * 1.47, 2.75, -0.03))
		box(Vector3(0, 1.1, -0.98), Vector3(3.0, 2.2, 0.06)); box(Vector3(0, 2.13, 0.98), Vector3(3.0, 0.16, 0.06)); use(wood * 1.35, 0.8); box(Vector3(0, 1.01, 1.08), Vector3(3.1, 0.05, 0.42))
		_glow(Color(0.30, 0.150, 0.062), 0.30); quad(Vector3(-1.42, 0.2, -0.93), Vector3(1.42, 0.2, -0.93), Vector3(1.42, 2.15, -0.93), Vector3(-1.42, 2.15, -0.93))
		for sx: float in [-1.0, 1.0]: quad(Vector3(sx * 1.43, 0.2, -0.93), Vector3(sx * 1.43, 0.2, 0.93), Vector3(sx * 1.43, 2.15, 0.93), Vector3(sx * 1.43, 2.15, -0.93))
		for row in 2:      # goods on the shelf and on the counter
			for i in 20: var h := g.randf_range(0.05, 0.20); _glow(Color.from_hsv([0.0, 0.02, 0.06, 0.08, 0.10, 0.12, 0.30, 0.58][g.randi() % 8], g.randf_range(0.30, 0.75), g.randf_range(0.08, 0.34)), 0.16); box(Vector3(-1.33 + i * 0.14, (1.035 if row == 0 else 1.45) + h * 0.5, (0.95 if row == 0 else -0.80) + g.randf_range(-0.04, 0.04)), Vector3(g.randf_range(0.06, 0.13), h, g.randf_range(0.08, 0.18)))
		use(wood * 0.8, 0.93); box(Vector3(0, 1.43, -0.80), Vector3(2.8, 0.03, 0.26)); use(Color(0.075, 0.045, 0.030), 0.9)
		for sz: float in [-1.0, 1.0]:
			quad(Vector3(-1.62, 2.80, 0), Vector3(1.62, 2.80, 0), Vector3(1.62, 2.10, sz * 1.38), Vector3(-1.62, 2.10, sz * 1.38)); quad(Vector3(-1.62, 2.74, 0), Vector3(1.62, 2.74, 0), Vector3(1.62, 2.04, sz * 1.38), Vector3(-1.62, 2.04, sz * 1.38))
			quad(Vector3(-1.62, 2.10, sz * 1.38), Vector3(1.62, 2.10, sz * 1.38), Vector3(1.62, 2.04, sz * 1.38), Vector3(-1.62, 2.04, sz * 1.38))
		use(FIR, 0.95)
		for i in 8: var a := i / 8.0; var b := (i + 1) / 8.0; rod(Vector3(-1.6 + 3.2 * a, 2.05 - 0.06 * absf(sin(a * TAU * 2.0)), 1.40), Vector3(-1.6 + 3.2 * b, 2.05 - 0.06 * absf(sin(b * TAU * 2.0)), 1.40), 0.055, 0.055, 5, false)
		for i in 17: _bulb(Vector3(-1.6 + 0.2 * i, 2.03 - 0.05 * (i % 2), 1.46), WARM, 0.020, g.randf())
		for i in 7: for sx: float in [-1.0, 1.0]: _bulb(Vector3(sx * 1.62, lerpf(2.10, 2.80, i / 6.0), 1.38 * (1.0 - i / 6.0)), WARM, 0.018, g.randf())
	else:
		use(Color(0.10, 0.07, 0.045), 0.9); rod(Vector3(0, -0.1, 0), Vector3(0, 1.2, 0), 0.16, 0.14, 8, false)
		for i in 21:      # ragged skirts one above the other, xmas.gdshader cuts the needles out of them
			var y := 0.70 + i * 0.43; var r := 2.40 * pow(1.0 - i / 22.4, 0.9) * (1.0 if i % 2 else 0.86); var top := Vector3(0, y + 1.25, 0); var n := 18
			for k in n:
				var a := TAU * k / n + i * 0.37; var b := TAU * (k + 1) / n + i * 0.37; var ra := r * (1.0 if k % 2 else 0.74); var rb := r * (0.74 if k % 2 else 1.0); use(FIR * (1.2 if k % 2 else 0.8), 0.97)
				tri(top, Vector3(cos(b) * rb, y - (0.16 if k % 2 else -0.10), sin(b) * rb), Vector3(cos(a) * ra, y - (-0.10 if k % 2 else 0.16), sin(a) * ra))
		for i in 420: var t := (i + 0.5) / 420.0; var y := 0.8 + 9.0 * t; var r := (2.32 * pow(1.0 - t * 0.965, 0.95)) * g.randf_range(0.86, 1.0); var a := i * 2.39996; _bulb(Vector3(cos(a) * r, y, sin(a) * r), WARM if i % 7 else COOL, 0.024, g.randf())
		for i in 60: var t := (i + 0.5) / 60.0; var a := i * 2.39996 + 1.0; var r := 2.30 * pow(1.0 - t * 0.965, 0.95); var p := Vector3(cos(a) * r, 0.8 + 8.6 * t, sin(a) * r); use(Color(0.42, 0.025, 0.02) if i % 2 else Color(0.55, 0.36, 0.08), 0.25); rod(p + Vector3(0, 0.09, 0), p, 0.02, 0.09, 6, false); rod(p, p - Vector3(0, 0.09, 0), 0.09, 0.02, 6, false)
		_glow(Color(1.0, 0.72, 0.30), 5.0)
		for i in 5: var a := i * TAU / 5.0 + PI / 2.0; for z: float in [-0.07, 0.07]: tri(Vector3(cos(a) * 0.45, 10.0 + sin(a) * 0.45, 0), Vector3(cos(a + 0.63) * 0.18, 10.0 + sin(a + 0.63) * 0.18, z), Vector3(cos(a - 0.63) * 0.18, 10.0 + sin(a - 0.63) * 0.18, z)); tri(Vector3(0, 10, z), Vector3(cos(a + 0.63) * 0.18, 10.0 + sin(a + 0.63) * 0.18, z), Vector3(cos(a - 0.63) * 0.18, 10.0 + sin(a - 0.63) * 0.18, z))


## UV.x: 0 leaf, 1 petal, over 1.5 the heart of a flower; UV.y: height. From afar one flat hat, its middle in the colour of the flowers.
func _blooms(near: bool) -> Mesh:
	var t := SurfaceTool.new(); t.begin(Mesh.PRIMITIVE_TRIANGLES); var g := RandomNumberGenerator.new(); g.seed = 11
	var v := func(p: Vector3, part: float) -> void: t.set_normal(Vector3(p.x, 0.4, p.z).normalized()); t.set_uv(Vector2(part, clampf(p.y / 0.27, 0.0, 1.0))); t.add_vertex(p)
	if not near:
		for i in 6:
			v.call(Vector3(0, 0.22, 0), 1.45)
			for k: int in [i, i + 1]: v.call(Vector3(cos(k * TAU / 6.0) * 0.30, 0.10, sin(k * TAU / 6.0) * 0.30), 0.0)
		return t.commit()
	for i in 14:      # leaves, from the soil outwards
		var a := i * 2.4; var o := Vector3(cos(a), 0, sin(a)); var w := Vector3(-o.z, 0, o.x) * 0.036; var b := o * (0.02 + 0.014 * i); var m := b + o * 0.07 + Vector3(0, 0.10 + 0.05 * g.randf(), 0); var e := b + o * 0.15 + Vector3(0, 0.09, 0)
		for p: Vector3 in [b, m + w, e, b, e, m - w]: v.call(p, 0.0)
	for i in 15:
		var a := i * 2.4 + 0.6; var q := Vector3(cos(a), 0, sin(a)) * 0.25 * sqrt((i + 0.4) / 15.0); q.y = g.randf_range(0.13, 0.25); var r := g.randf_range(0.026, 0.044); var tip := Vector3(q.x, 0, q.z) * 0.12
		for k in 5:
			var c := a + k * TAU / 5.0; v.call(q, 1.7)
			for d: float in [-0.52, 0.52]: v.call(q + Vector3(cos(c + d) * r, 0.018, sin(c + d) * r) - Vector3(0, tip.dot(Vector3(cos(c + d), 0, sin(c + d))), 0), 1.0)
	return t.commit()


const LENS := Color(0.62, 0.61, 0.56); const CONCRETE := Color(0.36, 0.35, 0.32); const GALV := Color(0.27, 0.29, 0.30); const GLAZE := Color(0.11, 0.05, 0.035)
## A lattice pylon 30 m tall: 1 = three wires on two levels, 2 = one wide arm (220 and 400 kV), 3 = two circuits on three levels. far: fewer, thicker bars.
func _pylon(kind: int, far: bool) -> void:
	var foot := 2.6 if kind == 2 else 2.0; var tip := 27.5 if kind == 2 else (29.0 if kind == 1 else 30.0); var ys: Array = [0.0, 6.5, 12.0, 17.0, 22.0, 25.5, tip] if far else [0.0, 3.6, 6.8, 9.6, 12.0, 14.0, 15.8, 17.5, 19.2, 20.4, 21.9, 23.6, 25.2, tip]
	var half := func(y: float) -> float: return lerpf(foot, 0.62, pow(clampf(y / 16.0, 0, 1), 0.8)) if y < 16.0 else lerpf(0.62, 0.06, clampf((y - 24.0) / (tip - 24.0), 0, 1))
	var at := func(i: int, y: float) -> Vector3: var h: float = half.call(y); return Vector3(h * [1, 1, -1, -1][i], y, h * [1, -1, -1, 1][i])
	var th := 0.13 if far else 0.06; var n := 3 if far else 4; use(CONCRETE, 0.9)
	for i in 4: var p: Vector3 = at.call(i, 0.0); box(Vector3(p.x, 0.0, p.z), Vector3(0.8, 0.9, 0.8))
	use(GALV, 0.55)
	for j in ys.size() - 1:
		for i in 4:
			var a: Vector3 = at.call(i, ys[j]); var b: Vector3 = at.call(i, ys[j + 1]); var a2: Vector3 = at.call((i + 1) % 4, ys[j]); var b2: Vector3 = at.call((i + 1) % 4, ys[j + 1])
			rod(a, b, th, th, n, false); rod(a if (i + j) % 2 else a2, b2 if (i + j) % 2 else b, th * 0.6, th * 0.6, 3, false)
			if not far: rod(a2 if (i + j) % 2 else a, b if (i + j) % 2 else b2, th * 0.6, th * 0.6, 3, false)
	var arms: Array = [[-3.6, 20.0], [3.0, 24.5], [3.6, 20.0]] if kind == 1 else ([[-8.5, 22.2], [8.5, 22.2]] if kind == 2 else [[-3.6, 17.5], [3.6, 17.5], [-5.0, 21.5], [5.0, 21.5], [-3.6, 25.5], [3.6, 25.5]])
	var hang: Array = arms + ([[0.0, 22.2]] if kind == 2 else [])
	for q: Array in arms:
		var h: float = half.call(q[1]); var sx := signf(q[0]); var end := Vector3(q[0], q[1], 0)
		for sz: float in [-1.0, 1.0]:
			rod(Vector3(sx * h, q[1], sz * h), end, th * 0.8, th * 0.7, 3, false); rod(Vector3(sx * h, q[1] + 1.5, sz * h * 0.8), end, th * 0.7, th * 0.6, 3, false)
			if not far:
				for f: float in [0.25, 0.5, 0.75]: rod(Vector3(sx * h, q[1], sz * h).lerp(end, f), Vector3(sx * h, q[1] + 1.5, sz * h * 0.8).lerp(end, f - 0.12), 0.03, 0.03, 3, false)
	use(GLAZE, 0.3)
	for q: Array in hang: rod(Vector3(q[0], q[1], 0), Vector3(q[0], q[1] - (2.2 if kind == 2 else 1.6), 0), 0.10 if far else 0.075, 0.10 if far else 0.075, 3 if far else 6, false)


func _car(kind: String) -> void:
	var cabin: Array = [GLASS, GLASS, PAINT, GLASS]; var w := 0.87
	if kind == "van":
		loft([[2.45, w, 0.8, 0.35, 0.8], [2.35, 0.92, 0.86, 0.25, 1.05], [-2.4, 0.95, 0.93, 0.25, 1.15], [-2.45, 0.9, 0.9, 0.35, 1.1]], [PAINT, PAINT, PAINT])
		loft([[1.95, 0.88, 0.80, 1.05, 1.06], [1.25, 0.92, 0.80, 1.06, 1.95], [0.3, 0.93, 0.84, 1.08, 2.02], [-2.3, 0.93, 0.86, 1.14, 2.02], [-2.42, 0.91, 0.84, 1.12, 1.9]], [GLASS, cabin, PAINT, PAINT])
	elif kind == "car":
		loft([[2.2, 0.72, 0.68, 0.32, 0.62], [2.05, w, 0.80, 0.24, 0.74], [0.95, 0.89, 0.86, 0.2, 0.92], [-1.5, 0.89, 0.87, 0.2, 0.96], [-2.1, 0.86, 0.80, 0.26, 0.93], [-2.22, 0.76, 0.72, 0.36, 0.84]], [PAINT, PAINT, PAINT, PAINT, PAINT])
		loft([[1.05, 0.80, 0.76, 0.90, 0.91], [0.2, 0.84, 0.62, 0.92, 1.40], [-0.75, 0.85, 0.63, 0.94, 1.43], [-1.65, 0.80, 0.70, 0.94, 0.96]], [GLASS, cabin, GLASS])
	else:
		loft([[1.95, 0.72, 0.68, 0.32, 0.64], [1.8, 0.86, 0.80, 0.24, 0.78], [0.95, 0.88, 0.85, 0.2, 0.97], [-1.75, 0.88, 0.87, 0.2, 1.02], [-1.9, 0.80, 0.78, 0.34, 0.95]], [PAINT, PAINT, PAINT, PAINT])
		loft([[1.05, 0.80, 0.76, 0.95, 0.96], [0.25, 0.84, 0.64, 0.97, 1.48], [-1.25, 0.86, 0.66, 1.0, 1.50], [-1.82, 0.80, 0.74, 1.0, 1.04]], [GLASS, cabin, [PAINT, GLASS, GLASS, GLASS]])
	for z: float in [1.36 if kind != "van" else 1.6, -1.3 if kind != "van" else -1.55]:
		use(BLACK); box(Vector3(0, 0.3, z), Vector3(1.8, 0.6, 0.6))
