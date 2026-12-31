## Trams, buses, trolleybuses, HÉV, metro and trains as seen from nearby, after photographs and published dimensions; traffic.gd shows them within NEAR metres.
## Farther off the same vehicles without the small parts (a kind with ~ behind it): same length, height and colours. Front towards +z, y = 0 on the rails or the road.
extends VehicleKit

const RUBBER := Color(0.012, 0.012, 0.013); const LINE := Color(0.02, 0.02, 0.022); const DARK := Color(0.035, 0.036, 0.04); const PLATE := Color(0.36, 0.37, 0.38); const LIGHT := Color(0.8, 0.82, 0.84); const REAR := Color(0.34, 0.012, 0.01); const AMBER := Color(0.75, 0.22, 0.01)
var pro := []      # half of the cross-section, from the lower edge to the middle of the roof: [height, half width]
var rows := []      # colours of the body from below: [upper edge, material]
var nose := []      # the front from below: [height, z, how boxy in plan]
var zf := 0.0      # where the front begins to curve
var way := 1.0      # -1 while the tail end is drawn
var plain := false      # the version for far away
var arches := []      # wheel arches of a bus: z of the axles
const ARCH := 0.565; const HUB := 0.485


func half_(y: float) -> float:
	for i in pro.size() - 1:
		if y <= pro[i + 1][0]: return lerpf(pro[i][1], pro[i + 1][1], clampf((y - pro[i][0]) / maxf(pro[i + 1][0] - pro[i][0], 0.0001), 0.0, 1.0))
	return pro[-1][1]
func lean(y: float) -> Vector2:      # direction in which the side looks at this height
	var a := half_(y - 0.05); var b := half_(y + 0.05); return Vector2(0.1, a - b).normalized()
func tone(y: float) -> Variant:
	for r: Array in rows: if y < r[0]: return r[1]
	return rows[-1][1]
func _cuts(y0: float, y1: float, bands: bool) -> Array:
	var ys := [y0, y1]
	for q: Array in pro + (rows if bands else []): if q[0] > y0 + 0.004 and q[0] < y1 - 0.004: ys.push_back(q[0])
	ys.sort(); return ys
## a strip along the side x (-1 right, 1 left); without a material in the colours of the body
func band(x: float, y0: float, y1: float, z0: float, z1: float, out := 0.0, mat: Variant = null) -> void:
	if y1 - y0 < 0.002 or absf(z1 - z0) < 0.002 or plain and mat != null and minf(y1 - y0, absf(z1 - z0)) < 0.06: return
	var ys := _cuts(y0, y1, mat == null)
	if mat != null: use(mat)
	for i in ys.size() - 1:
		var a: float = ys[i]; var b: float = ys[i + 1]; var na := lean(a); var nb := lean(b); var A := Vector3(x * na.x, na.y, 0); var B := Vector3(x * nb.x, nb.y, 0); var p := Vector2(half_(a) + na.x * out, a + na.y * out); var q := Vector2(half_(b) + nb.x * out, b + nb.y * out)
		if mat == null: use(tone((a + b) * 0.5))
		var P := [Vector3(x * p.x, p.y, z0), Vector3(x * p.x, p.y, z1), Vector3(x * q.x, q.y, z1), Vector3(x * q.x, q.y, z0)]
		for k: int in [0, 1, 2, 0, 2, 3]: _v(P[k], A if k < 2 else B)
func low_(x: float, y0: float, y1: float, z0: float, z1: float) -> void:      # the lower part of the side, cut out over the wheels
	if plain: band(x, y0, y1, z0, z1); return
	var hit := arches.filter(func(a: float) -> bool: return a + ARCH > z0 + 0.001 and a - ARCH < z1 - 0.001)
	if hit.is_empty(): band(x, y0, y1, z0, z1); return
	var zs := [z0, z1]
	for a: float in hit:
		for k in 17: var z := a - ARCH * cos(PI * k / 16.0); if z > z0 + 0.002 and z < z1 - 0.002: zs.push_back(z)
	zs.sort()
	for i in zs.size() - 1:
		var up := [y0, y0]
		for e in 2:
			for a: float in hit: var d: float = absf(zs[i + e] - a); if d < ARCH - 0.0005: up[e] = maxf(up[e], HUB + sqrt(ARCH * ARCH - d * d))
		var hi := maxf(up[0], up[1]); band(x, hi, y1, zs[i], zs[i + 1])
		if absf(up[0] - up[1]) > 0.002:      # the wedge under the round edge
			var lo: float = minf(up[0], up[1]); var k := 1 if up[0] > up[1] else 0; var zl: float = zs[i + k]; var zh: float = zs[i + 1 - k]; var n := Vector3(x, 0, 0); use(tone(hi - 0.01)); _v(Vector3(x * half_(lo), lo, zl), n); _v(Vector3(x * half_(hi), hi, zl), n); _v(Vector3(x * half_(hi), hi, zh), n)
		if hi > y0 + 0.01:
			use(RUBBER); var a := Vector3(x * (half_(up[0]) + 0.012), up[0], zs[i]); var b := Vector3(x * (half_(up[1]) + 0.012), up[1], zs[i + 1]); var g := Vector3(-x * 0.30, 0, 0); quad(a, b, b + g, a + g)
func tyre(z: float, w: float) -> void:
	if plain:
		for x: float in [-1.0, 1.0]: use(TYRE); _disc(Vector3(x * (w - 0.01), HUB, z), x, HUB + 0.05, 10); use("zinc"); _disc(Vector3(x * (w + 0.004), HUB, z), x, HUB * 0.55, 8)
		return
	for x: float in [-1.0, 1.0]:
		use(DARK); box(Vector3(x * (w - 0.42), 0.72, z), Vector3(0.40, 0.90, 1.16)); use(TYRE); rod(Vector3(x * (w - 0.33), HUB, z), Vector3(x * (w - 0.035), HUB, z), HUB, HUB, 20, false); _disc(Vector3(x * (w - 0.036), HUB, z), x, HUB, 20)
		use("zinc"); _disc(Vector3(x * (w - 0.030), HUB, z), x, HUB * 0.62, 18); use(DARK); _disc(Vector3(x * (w - 0.026), HUB, z), x, HUB * 0.545, 18); use("zinc"); _disc(Vector3(x * (w - 0.022), HUB, z), x, HUB * 0.50, 18); use(DARK)
		for k in 8: var a := TAU * k / 8.0; _disc(Vector3(x * (w - 0.018), HUB + sin(a) * 0.175, z + cos(a) * 0.175), x, 0.032, 6)
		use("steel"); rod(Vector3(x * (w - 0.03), HUB, z), Vector3(x * (w + 0.005), HUB, z), 0.085, 0.07, 10)
func sign_(p: Vector3, w: float, h: float, lean := 0.0, back := false) -> void:
	super(p + Vector3(0, 0, (0.07 if p.z > 0.0 else -0.07) if plain else 0.0), w, h, lean, back)
func rim(x: float, y0: float, y1: float, z0: float, z1: float, t: float, out: float, mat: Variant) -> void:      # a frame
	if plain: return
	band(x, y0, y0 + t, z0, z1, out, mat); band(x, y1 - t, y1, z0, z1, out, mat); band(x, y0 + t, y1 - t, z0, z0 + t, out, mat); band(x, y0 + t, y1 - t, z1 - t, z1, out, mat)
func pane(x: float, y0: float, y1: float, z0: float, z1: float, out: float) -> void: glow = 3.0; band(x, y0, y1, z0, z1, out, GLASS); glow = 0.0


## One side from z1 at the front back to z0. what = words: a letter and metres (* = an equal share of what is left): p plain, w window, W window with a tilting upper part, d door of two leaves, e of one, f folding
## door of four, c window of the cab, l grille. o: sill, head, foot and door = lower and upper edge of the doors, leaf (colour), dark (a black band holds the windows), low (glass of the doors down to here)
func side(x: float, z1: float, z0: float, what: String, o: Dictionary) -> void:
	var W := what.split(" ", false); var sum := 0.0; var n := 0; var B: float = pro[0][0]; var a: float = o.sill; var b: float = o.head; var G: float = o.get("gut", 9.0); var top: float = minf(G, pro[-1][0])
	for w in W:
		if w.ends_with("*"): n += 1
		else: sum += w.substr(1).to_float()
	var z := z1; var part_ := (z1 - z0 - sum) / maxi(n, 1); var dark: Variant = o.get("dark"); var y0: float = o.get("foot", B + 0.12); var y1: float = o.get("door", b); var leaf: Variant = o.get("leaf", tone(1.0))
	for w in W:
		var g := part_ if w.ends_with("*") else w.substr(1).to_float(); var e := z - g; var k := w[0]
		if plain:
			low_(x, B, a if k in "wWc" else y0 if k in "def" else top, e, z); if k in "wWcdef": band(x, b if k in "wWc" else y1, top, e, z)
			if k in "wWc": band(x, a, b, e, z, 0.0, dark if dark != null else tone((a + b) * 0.5)); pane(x, a + 0.04, b - 0.04, e + 0.09, z - 0.09, 0.012)
			elif k in "def": band(x, y0, y1, e, z, 0.0, leaf); pane(x, o.get("low", y0 + 0.24), y1 - 0.08, e + 0.14, (e + z) * 0.5 - 0.06, 0.012); pane(x, o.get("low", y0 + 0.24), y1 - 0.08, (e + z) * 0.5 + 0.06, z - 0.14, 0.012)
			if dark != null and k in "wWcdef": band(x, b if k in "wWc" else y1, o.get("up", b + 0.10), e, z, 0.006, dark)
			z = e; continue
		if k in "pwWcl":
			low_(x, B, a if k != "p" else top, e, z); if k != "p": band(x, b, top, e, z)
			if dark != null and k != "l": band(x, a - 0.10 if k != "c" else o.get("cab", a) - 0.08, o.get("up", b + 0.10), e, z, 0.004, dark)
		if k in "wW":
			if dark == null: band(x, a, b, e, z); rim(x, a, b, e + 0.04, z - 0.04, 0.05, 0.006, RUBBER); pane(x, a + 0.04, b - 0.04, e + 0.08, z - 0.08, 0.003)
			else: pane(x, a, b, e + 0.03, z - 0.03, 0.009)
			if k == "W": band(x, b - 0.42, b - 0.375, e + 0.07, z - 0.07, 0.014, RUBBER); band(x, b - 0.40, b - 0.05, (e + z) * 0.5 - 0.02, (e + z) * 0.5 + 0.02, 0.013, RUBBER)
		elif k == "c": band(x, a, b, e, z); pane(x, o.get("cab", a), b, e + 0.06, z - 0.05, 0.012); rim(x, o.get("cab", a) - 0.04, b + 0.03, e + 0.02, z - 0.01, 0.05, 0.010, RUBBER)
		elif k == "l":
			band(x, a, b, e, z)
			for i in 9: band(x, lerpf(a, b, (i + 0.15) / 9.0), lerpf(a, b, (i + 0.65) / 9.0), e + 0.08, z - 0.08, 0.006, LINE)
		elif k in "def":
			band(x, B, y0, e, z); band(x, y1, top, e, z); band(x, y0, y1, e, z, -0.045, RUBBER)
			if dark != null: band(x, y1, o.get("up", b + 0.10), e, z, 0.004, dark)
			var m: int = {"d": 2, "e": 1, "f": 4}[k]; var lw := (g - 0.06) / m; var low: float = o.get("low", y0 + 0.24)
			for i in m:
				var q := e + 0.03 + i * lw; var h := 0.055 if m < 4 else 0.04
				rim(x, y0 + 0.015, y1 - 0.015, q + 0.008, q + lw - 0.008, h, -0.022, leaf); band(x, y0 + 0.07, low, q + 0.05, q + lw - 0.05, -0.024, leaf); pane(x, low, y1 - 0.06, q + h, q + lw - h, -0.030)
				if m == 2: band(x, 1.0, 1.62, q + lw - 0.10 if i == 0 else q + 0.08, q + lw - 0.08 if i == 0 else q + 0.10, 0.006, "zinc")      # handrails
			band(x, y0 - 0.03, y0 + 0.012, e, z, 0.012, "zinc"); band(x, 1.22, 1.34, e - 0.10, e - 0.05, 0.012, Color(0.02, 0.20, 0.05)); band(x, y1 + 0.03, y1 + 0.07, (e + z) * 0.5 - 0.05, (e + z) * 0.5 + 0.05, 0.02, REAR)
		if o.get("joint", true): band(x, B + 0.02, a - 0.12, e - 0.005, e + 0.005, 0.003, LINE)      # seams of the panels
		z = e
func roof(z1: float, z0: float, g: float, mat: Variant) -> void:
	for x: float in [-1.0, 1.0]: band(x, g, pro[-1][0], z0, z1, 0.0, mat)


## The front, smooth and curved in plan and in profile
func _spine(y: float) -> Vector2:      # z and boxiness at this height, a smooth curve through `nose`
	var n := nose.size()
	for i in n - 1:
		if y <= nose[i + 1][0] or i == n - 2:
			var t := clampf((y - nose[i][0]) / (nose[i + 1][0] - nose[i][0]), 0.0, 1.0); var a: float = nose[maxi(i - 1, 0)][1]; var d: float = nose[mini(i + 2, n - 1)][1]; var b: float = nose[i][1]; var e: float = nose[i + 1][1]; var h: float = nose[i + 1][0] - nose[i][0]
			var m0 := (e - a) / maxf(nose[i + 1][0] - nose[maxi(i - 1, 0)][0], 0.01); var m1 := (d - b) / maxf(nose[mini(i + 2, n - 1)][0] - nose[i][0], 0.01); var u := t * t; var v := u * t
			return Vector2((2 * v - 3 * u + 1) * b + (v - 2 * u + t) * h * m0 + (3 * u - 2 * v) * e + (v - u) * h * m1, lerpf(nose[i][2], nose[i + 1][2], t))
	return Vector2(nose[0][1], nose[0][2])
func at(x: float, y: float) -> Vector3:      # point of the front, x in metres from the middle
	var q := _spine(y); var w := maxf(half_(y), 0.001); var u := minf(absf(x) / w, 1.0); return Vector3(clampf(x, -w, w), y, way * (zf + (q.x - zf) * pow(maxf(1.0 - pow(u, q.y), 0.0), 1.0 / q.y)))
func out_(x: float, y: float) -> Vector3:      # direction in which the front looks there
	var d := 0.02; var w := half_(y) - 0.03; var k := clampf(x, -w, w); var a := at(k + d, y) - at(k - d, y); var b := at(k, y + d) - at(k, y - d); var n := a.cross(b).normalized(); return n if n.z * way > 0.0 else -n
func front(top: float, over: Variant) -> void:      # the body itself; over = colour above `top`
	var S := [0.0, 0.45, 0.80, 0.96, 1.0] if plain else [0.0, 0.14, 0.28, 0.42, 0.55, 0.67, 0.77, 0.855, 0.92, 0.965, 0.99, 1.0]; var ys := []
	for y: float in _cuts(pro[0][0], pro[-1][0], true):
		if not ys.is_empty():
			var a: float = ys[-1]; var n := ceili((y - a) / (0.45 if plain else 0.17))
			for i in range(1, n): ys.push_back(lerpf(a, y, float(i) / n))
		ys.push_back(y)
	for x: float in [-1.0, 1.0]:
		var P := []; var N := []
		for y: float in ys:
			var p := PackedVector3Array(); var w := half_(y)
			for u: float in S: p.push_back(at(x * u * w, y))
			P.push_back(p)
		for i in P.size():
			var r := PackedVector3Array()
			for k in S.size():
				if k == S.size() - 1: var l := lean(ys[i]); r.push_back(Vector3(x * l.x, l.y, 0)); continue
				var a: Vector3 = P[i][k + 1] - (P[i][k - 1] if k > 0 else P[i][1] * Vector3(-1, 1, 1)); var b: Vector3 = P[mini(i + 1, P.size() - 1)][k] - P[maxi(i - 1, 0)][k]; var n := a.cross(b).normalized(); r.push_back(n if n.z * way > 0.0 else -n)
			N.push_back(r)
		for i in P.size() - 1:
			use(tone((ys[i] + ys[i + 1]) * 0.5) if ys[i] < top - 0.01 else over)
			for k in S.size() - 1:
				for h: Array in [[i, k], [i + 1, k], [i + 1, k + 1], [i, k], [i + 1, k + 1], [i, k + 1]]: _v(P[h[0]][h[1]], N[h[0]][h[1]])
	use(DARK); var yb: float = pro[0][0]      # floor
	for x: float in [-1.0, 1.0]:
		for k in S.size() - 1: _v(Vector3(0, yb, way * zf), Vector3.DOWN); _v(at(x * S[k] * half_(yb), yb), Vector3.DOWN); _v(at(x * S[k + 1] * half_(yb), yb), Vector3.DOWN)
## something flat on the front: rows of [height, x from, x to] from below; it follows the curve
func film(R: Array, out: float, mat: Variant, light := 0.0) -> void:
	var F := [R[0]]; var cell := 0.30 if plain else 0.13; out = out * 4.0 + 0.02 if plain else out
	if plain:
		var wide_ := 0.0
		for r: Array in R: wide_ = maxf(wide_, r[2] - r[1])
		if R[-1][0] - R[0][0] < 0.09 or wide_ < 0.09: return
	for i in range(1, R.size()):
		var n := maxi(ceili(absf(R[i][0] - R[i - 1][0]) / cell), 1)
		for k in range(1, n + 1): var t := float(k) / n; F.push_back([lerpf(R[i - 1][0], R[i][0], t), lerpf(R[i - 1][1], R[i][1], t), lerpf(R[i - 1][2], R[i][2], t)])
	var wide := 0.0
	for r: Array in F: wide = maxf(wide, r[2] - r[1])
	var m_ := clampi(ceili(wide / cell), 1, 16); glow = light; use(mat); var P := []; var N := []
	for r: Array in F:
		var p := PackedVector3Array(); var q := PackedVector3Array()
		for k in m_ + 1: var x := lerpf(r[1], r[2], float(k) / m_); var n := out_(x, r[0]); p.push_back(at(x, r[0]) + n * out); q.push_back(n)
		P.push_back(p); N.push_back(q)
	for i in P.size() - 1:
		for k in m_:
			for h: Array in [[i, k], [i + 1, k], [i + 1, k + 1], [i, k], [i + 1, k + 1], [i, k + 1]]: _v(P[h[0]][h[1]], N[h[0]][h[1]])
	glow = 0.0
func both(R: Array, out: float, mat: Variant, light := 0.0) -> void:
	film(R, out, mat, light); film(R.map(func(r: Array) -> Array: return [r[0], -r[2], -r[1]]), out, mat, light)
func bulb(x: float, y: float, r: float, mat: Variant, light := 0.0, ring: Variant = RUBBER) -> void:      # a round lamp in its ring, on both sides (x > 0) or in the middle
	if plain and (light == 0.0 or r < 0.05): return
	for e: float in ([1.0, -1.0] if x > 0.01 else [1.0]):
		var n := out_(x * e, y); var p := at(x * e, y) + n * (0.07 if plain else 0.0); var a := n.cross(Vector3.UP).normalized(); var b := a.cross(n)
		for q: Array in ([[r, 0.018, mat, light]] if plain else [[r * 1.28, 0.012, ring, 0.0], [r, 0.018, mat, light]]):
			use(q[2], 0.15); glow = q[3]
			var m_ := 6 if plain else 14
			for k in m_: var s0 := TAU * k / m_; var s1 := TAU * (k + 1) / m_; _v(p + n * (q[1] + 0.012), n); _v(p + n * q[1] + (a * cos(s0) + b * sin(s0)) * q[0], n); _v(p + n * q[1] + (a * cos(s1) + b * sin(s1)) * q[0], n)
			glow = 0.0
func wiper(x0: float, y0: float, x1: float, y1: float) -> void:
	if plain: return
	use(BLACK); var p := at(x0, y0) + out_(x0, y0) * 0.05; var q := at(x1, y1) + out_(x1, y1) * 0.045; rod(p, q, 0.012, 0.008, 4, false); var a := at(x1 - (x1 - x0) * 0.55, y1 - (y1 - y0) * 0.55) + out_(x1, y1) * 0.03; rod(a, at(x1 + (x1 - x0) * 0.25, y1 + (y1 - y0) * 0.25) + out_(x1, y1) * 0.03, 0.014, 0.012, 4, false)
func mirror(x: float, y: float, z: float, h: float, drop := 0.0) -> void:      # both sides; the arm starts at the body
	if plain: return
	for e: float in [-1.0, 1.0]: var p := Vector3(e * x, y - drop, way * z); use(BLACK); rod(Vector3(e * (half_(y) - 0.02), y + h * 0.3, way * (z - 0.25)), p + Vector3(0, h * 0.35, 0), 0.02, 0.018, 5, false); box(p, Vector3(0.19, h, 0.10)); use("steel"); box(p - Vector3(0, 0, way * 0.05), Vector3(0.15, h - 0.05, 0.012))


func bellows(z1: float, z0: float, k := 0.94) -> void:      # folds between two cars
	if plain:
		for x: float in [-1.0, 1.0]: band(x, pro[0][0], pro[-1][0], z0, z1, -0.08, DARK)
		return
	var n := maxi(int(absf(z1 - z0) / 0.075), 3)
	for i in n:
		var a := lerpf(z1, z0, float(i) / n); var b := lerpf(z1, z0, float(i + 1) / n); var h := (a + b) * 0.5; use(Color(0.03, 0.031, 0.034))
		for x: float in [-1.0, 1.0]:
			for j in pro.size() - 1:
				var p: Array = pro[j]; var q: Array = pro[j + 1]
				for t: Array in [[a, 1.0, h, 0.90], [h, 0.90, b, 1.0]]:
					var P := [Vector3(x * p[1] * k * t[1], p[0] * lerpf(1.0, 0.995, 1.0 - t[1]), t[0]), Vector3(x * p[1] * k * t[3], p[0], t[2]), Vector3(x * q[1] * k * t[3], q[0] - 0.05, t[2]), Vector3(x * q[1] * k * t[1], q[0] - 0.05, t[0])]; var nn: Vector3 = (P[1] - P[0]).cross(P[3] - P[0]).normalized()
					if nn.x * x < 0.0: nn = -nn
					for g: int in [0, 1, 2, 0, 2, 3]: _v(P[g], nn)
func pod(z: float, l: float, w: float, y: float, h: float, mat: Variant, slits := true) -> void:      # apparatus on the roof with slanting sides
	var a := w * 0.5; var b := a - h * 0.45; var d := l * 0.5; var e := d - h * 0.45; var P := [Vector3(-a, y, z - d), Vector3(a, y, z - d), Vector3(a, y, z + d), Vector3(-a, y, z + d), Vector3(-b, y + h, z - e), Vector3(b, y + h, z - e), Vector3(b, y + h, z + e), Vector3(-b, y + h, z + e)]; use(mat)
	for q: Array in [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]: quad(P[q[0]], P[q[1]], P[q[2]], P[q[3]])
	if slits and not plain:
		use(LINE)
		for x: float in [-1.0, 1.0]:
			for i in 3: var u := lerpf(a, b, 0.25 + i * 0.22) + 0.004; box(Vector3(x * u, y + h * (0.25 + i * 0.22), z), Vector3(0.012, h * 0.10, l * 0.66))
func panto(z: float, y: float, dir := 1.0, wire := 5.72) -> void:      # single arm
	use("iron"); var d := z - dir * 0.95; var j := Vector3(0, lerpf(y, wire, 0.52), z + dir * 0.75)
	if plain:
		var h := Vector3(0, wire, z - dir * 0.30); rod(Vector3(0, y, d), j, 0.05, 0.04, 3, false); rod(j, h, 0.04, 0.03, 3, false); box(h, Vector3(1.5, 0.05, 0.30)); return
	for x: float in [-0.42, 0.42]: rod(Vector3(x, y + 0.16, z - 1.0), Vector3(x, y + 0.16, z + 1.0), 0.028, 0.028, 5, false)
	for q in [Vector3(-0.42, y, z - 0.9), Vector3(0.42, y, z - 0.9), Vector3(-0.42, y, z + 0.9), Vector3(0.42, y, z + 0.9)]: use(Color(0.18, 0.06, 0.04)); rod(q, q + Vector3(0, 0.15, 0), 0.055, 0.045, 6, false)
	use("iron"); rod(Vector3(-0.42, y + 0.16, d), Vector3(0.42, y + 0.16, d), 0.03, 0.03, 5, false); rod(Vector3(0, y + 0.2, d), j, 0.05, 0.04, 6, false); rod(Vector3(0.12, y + 0.16, d + dir * 0.3), j - Vector3(0, 0.1, 0), 0.015, 0.015, 4, false)
	var t := Vector3(0, wire - 0.05, z - dir * 0.30)
	for x: float in [-1.0, 1.0]: rod(j + Vector3(x * 0.10, 0, 0), t + Vector3(x * 0.42, 0, 0), 0.024, 0.018, 5, false); rod(t + Vector3(x * 0.55, 0.04, 0.16), t + Vector3(x * 0.86, -0.17, 0.16), 0.014, 0.012, 4, false); rod(t + Vector3(x * 0.55, 0.04, -0.16), t + Vector3(x * 0.86, -0.17, -0.16), 0.014, 0.012, 4, false)
	for q: float in [-0.16, 0.16]: rod(t + Vector3(-0.56, 0.04, q), t + Vector3(0.56, 0.04, q), 0.018, 0.018, 4, false)
	rod(t + Vector3(-0.42, 0, 0), t + Vector3(0.42, 0, 0), 0.02, 0.02, 4, false)
func bogie(z: float, r: float, base_: float, w: float, gauge := 0.76) -> void:
	use(DARK); box(Vector3(0, r + 0.05, z), Vector3(gauge * 1.2, 0.26, base_ + 0.5))
	if plain:
		for x: float in [-1.0, 1.0]:
			for d: float in [-0.5, 0.5]: _disc(Vector3(x * (gauge + 0.05), r, z + d * base_), x, r, 8)
		return
	for x: float in [-1.0, 1.0]:
		box(Vector3(x * w, r + 0.06, z), Vector3(0.10, 0.17, base_ + r * 1.5)); use(Color(0.06, 0.06, 0.065))
		for d: float in [-0.5, 0.5]:
			use("steel"); rod(Vector3(x * (gauge - 0.06), r, z + d * base_), Vector3(x * (gauge + 0.05), r, z + d * base_), r, r, 14); use(DARK); _disc(Vector3(x * (gauge + 0.056), r, z + d * base_), x, r * 0.80, 14); use("steel"); _disc(Vector3(x * (gauge + 0.062), r, z + d * base_), x, r * 0.30, 8)
			use(DARK); box(Vector3(x * w, r, z + d * base_), Vector3(0.13, 0.22, 0.22))
		rod(Vector3(x * w, r - 0.06, z), Vector3(x * w, r + 0.22, z), 0.07, 0.07, 6, false)
func under(z1: float, z0: float, y0: float, w: float) -> void: use(DARK); box(Vector3(0, (y0 + pro[0][0]) * 0.5 + 0.06, (z0 + z1) * 0.5), Vector3(2.0 * w, pro[0][0] - y0 + 0.12, z1 - z0))


const HONEY := Color(0.74, 0.40, 0.010); const TANGO := Color(0.70, 0.235, 0.014); const IVORY := Color(0.66, 0.62, 0.52); const STONE := Color(0.40, 0.41, 0.41); const INK := Color(0.010, 0.011, 0.013)
func vehicle(kind: String) -> Mesh:
	plain = kind.ends_with("~"); kind = kind.trim_suffix("~")
	s = SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); glow = 0.0; limb = 0.0; way = 1.0; arches = []
	var ready := model(kind) if not plain and kind not in ["boat", "barge"] else null      # boats are whole in VehicleKit
	if ready != null:      # body from Blender; bogie, pantograph, mirrors and sign from here
		s.append_from(ready, 0, Transform3D.IDENTITY)
		match kind:
			"tram_end", "tram_mid":
				pro = [[0.17, 1.12], [3.40, 0.0]]; under(3.55 if kind == "tram_end" else 4.4, -4.4, 0.10, 0.85); bogie(-2.2, 0.30, 1.75, 0.98)
				if kind == "tram_mid": panto(1.9, 3.42)
				else: pro = [[0.17, 1.12], [0.30, 1.165], [1.15, 1.20], [2.40, 1.19], [2.78, 1.15], [3.40, 0.0]]; mirror(1.36, 2.45, 3.95, 0.46); sign_(Vector3(0, 2.97, 4.05), 0.92, 0.30, 0.42)
			"caf_end", "caf_mid":
				pro = [[0.16, 1.12], [3.40, 0.0]]; under(2.35 if kind == "caf_end" else 3.3, -3.3, 0.09, 0.85)
				if kind == "caf_mid": bogie(0.0, 0.30, 1.75, 0.98); panto(-0.2, 3.62)
				else: bogie(-1.2, 0.30, 1.75, 0.98); sign_(Vector3(0, 2.84, 3.06), 0.92, 0.30, 0.50)
			"tatra":
				pro = [[0.60, 1.17], [3.10, 0.0]]; under(2.0, -2.0, 0.30, 0.95); bogie(3.36, 0.35, 1.90, 0.98); bogie(-3.36, 0.35, 1.90, 0.98); panto(3.0, 3.12)
				for e: float in [1.0, -1.0]: way = e; pro = [[0.60, 1.17], [2.28, 1.24], [3.10, 0.0]]; mirror(1.42, 2.28, 6.75, 0.34); sign_(Vector3(0, 2.76, 6.93 * e), 0.86, 0.26, 0.0, e < 0.0)
			"ganz_end", "ganz_mid":
				var end := kind == "ganz_end"
				pro = [[0.42, 1.06], [2.10, 1.09], [3.15, 0.0]]; under(3.45 if end else 4.2, -4.3 if end else -4.2, 0.24, 0.80); bogie(1.6 if end else -4.2, 0.33, 1.80, 0.95)
				if not end: bogie(4.2, 0.33, 1.80, 0.95); panto(-2.2, 3.16)
				else: mirror(1.27, 2.10, 4.05, 0.34); use(INK); box(Vector3(0, 3.28, 3.62), Vector3(0.56, 0.44, 0.22)); sign_(Vector3(0, 3.28, 3.735), 0.46, 0.34); sign_(Vector3(0, 2.27, 4.22), 0.80, 0.22, 0.30)
			"tw_end":
				pro = [[0.52, 1.08], [2.35, 1.19], [3.29, 0.0]]; under(6.0, -4.75, 0.30, 0.90); bogie(4.15, 0.37, 1.80, 0.98); bogie(-4.95, 0.37, 1.80, 0.98); panto(-0.9, 3.28)
				sign_(Vector3(0, 2.80, 6.69), 0.95, 0.24, 0.16); mirror(1.42, 2.35, 6.35, 0.40)
			"hev_end", "hev_mid":
				pro = [[0.72, 1.24], [2.40, 1.29], [3.55, 0.0]]; chassis(8.55, 0.74, 1.24, [[0.0, 3.4, 0.36], [-2.9, 1.6, 0.30], [3.0, 1.4, 0.30]], 5.85, 0.45, 2.3)
				if kind == "hev_end": panto(-3.8, 3.56); sign_(Vector3(0, 2.965, 8.33), 0.70, 0.13, 0.25); mirror(1.42, 2.40, 8.0, 0.40)
			"m2_end", "m2_mid":
				pro = [[0.80, 1.28], [3.55, 0.0]]; chassis(9.8, 0.84, 1.25, [[0.0, 5.0, 0.40], [3.6, 1.4, 0.32]], 6.6, 0.42, 2.2)
				if kind == "m2_end": sign_(Vector3(0, 2.92, 9.50), 0.95, 0.24, 0.45)
			"m3_end", "m3_mid":
				pro = [[0.82, 1.29], [3.60, 0.0]]; chassis(9.5, 0.84, 1.25, [[0.0, 4.4, 0.42], [3.3, 1.4, 0.34], [-3.4, 1.2, 0.34]], 6.3, 0.43, 2.1)
				if kind == "m3_end": sign_(Vector3(0, 2.82, 9.41), 0.90, 0.22, 0.15)
			"emu_end", "emu_mid":
				pro = [[0.52, 1.36], [3.95, 0.0]]; under(6.55 if kind == "emu_end" else 9.0, -9.0, 0.30, 1.20); bogie(-9.0, 0.40, 2.7, 1.05)
				if kind == "emu_mid": panto(5.9, 4.0, 1.0, 5.74)
				else: bogie(5.2, 0.43, 2.7, 1.05); sign_(Vector3(0, 3.20, 7.75), 0.95, 0.22, 1.05)
			"engine":
				chassis(9.0, 0.96, 1.30, [[0.0, 3.2, 0.52]], 4.9, 0.59, 2.9); panto(5.6, 3.92, 1.0, 5.74); use(Color(0.34, 0.022, 0.018))
				for z: float in [-5.8, -4.6]: rod(Vector3(-0.5, 4.0, z), Vector3(0.5, 4.0, z), 0.03, 0.03, 5, false); rod(Vector3(0, 4.0, z), Vector3(0, 4.35, z + 0.4), 0.03, 0.03, 5, false)
				for e: float in [1.0, -1.0]: buffers(e, 9.0)
			"wagon":
				chassis(13.0, 0.94, 1.25, [[0.0, 4.6, 0.48], [4.4, 1.6, 0.36], [-4.2, 2.0, 0.40]], 9.6, 0.46, 2.5)
				for e: float in [1.0, -1.0]: buffers(e, 13.0)
			"loco":
				pro = [[0.55, 1.10], [3.04, 0.0]]; under(2.0, -2.0, 0.24, 0.95); bogie(2.9, 0.38, 1.7, 0.80, 0.42); bogie(-2.9, 0.38, 1.7, 0.80, 0.42)
				for e: float in [1.0, -1.0]: use(DARK); box(Vector3(0, 0.62, e * 5.14), Vector3(0.30, 0.22, 0.34)); box(Vector3(0, 0.34, e * 4.88), Vector3(1.7, 0.30, 0.08))
			"coach":
				pro = [[0.62, 1.02], [2.94, 0.0]]; under(5.0, -5.0, 0.44, 0.85); bogie(3.4, 0.36, 1.4, 0.72, 0.42); bogie(-3.4, 0.36, 1.4, 0.72, 0.42)
				for e: float in [1.0, -1.0]: use(DARK); box(Vector3(0, 0.62, e * 5.48), Vector3(0.24, 0.18, 0.40))
			"cog":
				pro = [[0.62, 1.22], [3.45, 0.0]]; under(5.85, -6.55, 0.30, 0.95); bogie(3.9, 0.39, 2.0, 1.0); bogie(-4.1, 0.39, 2.0, 1.0); panto(2.6, 3.46)
				sign_(Vector3(0, 2.90, 6.36), 0.80, 0.20, 0.3); use(DARK); box(Vector3(0, 0.66, 6.67), Vector3(0.36, 0.26, 0.40)); mirror(1.42, 2.40, 6.2, 0.34)
			_:      # buses and trolleybuses: signs only, on the front section and on the back of the last one
				var k := kind.get_slice(".", 0)
				if not k.ends_with("_b"): sign_(Vector3(0, 2.72, 2.53), 0.95, 0.27, 0.13)
				if not k.ends_with("_a"): sign_(Vector3(0, 2.68, -7.46 if k.ends_with("_b") else -9.16), 0.62, 0.24, 0.0, true)
		s.index(); s.optimize_indices_for_cache(); var out := s.commit(); var panes := model(kind + "+glass")
		if panes != null: out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, panes.surface_get_arrays(0))
		return out
	match kind:
		"tram_end", "tram_mid": _combino(kind == "tram_end")
		"caf_end", "caf_mid": _caf(kind == "caf_end")
		"ganz_end", "ganz_mid": _ganz(kind == "ganz_end")
		"tatra": _tatra()
		"tw_end": _tw()
		"bus": _coach(0, "citaro")
		"bus.man": _coach(0, "man")
		"bus_a": _coach(1, "volvo")
		"bus_b": _coach(2, "volvo")
		"bus_a.con": _coach(1, "conecto")
		"bus_b.con": _coach(2, "conecto")
		"trolley": _coach(0, "solaris", true)
		"trolley_a": _coach(1, "solaris")
		"trolley_b": _coach(2, "solaris", true)
		"hev_end", "hev_mid": _hev(kind == "hev_end")
		"m2_end", "m2_mid": _m2(kind == "m2_end")
		"m3_end", "m3_mid": _m3(kind == "m3_end")
		"emu_end", "emu_mid": _emu(kind == "emu_end")
		"engine": _v43()
		"wagon": _coach_car()
		"loco": _mk45()
		"coach": _child()
		"cog": _cog()
		_: return null
	s.index(); s.optimize_indices_for_cache(); return s.commit()


func _combino(end: bool) -> void:      # Siemens Combino Supra NF12B, lines 4 and 6: six cars, 54 m
	pro = [[0.17, 1.12], [0.30, 1.165], [1.15, 1.20], [2.40, 1.19], [2.78, 1.15], [3.02, 1.07], [3.20, 0.92], [3.32, 0.68], [3.38, 0.36], [3.40, 0.0]]
	rows = [[2.74, HONEY], [2.88, Color(0.14, 0.17, 0.26)], [3.10, HONEY], [9.0, STONE]]
	var o := {sill = 1.02, head = 2.62, foot = 0.30, door = 2.62, low = 0.62, cab = 0.98}; var L := 4.40; var z1 := 3.55 if end else L
	for x: float in [-1.0, 1.0]: side(x, z1, -L, "c0.95 d1.30 p0.12 W* p0.10 d1.30 p0.10 w0.95 p0.12" if end else "p0.15 W* W* p0.10 d1.30 p0.10 W* p0.15", o)
	roof(z1, -L, 3.10, STONE); under(z1, -L, 0.10, 0.85); bellows(-L, -L - 0.36)
	bogie(-L + 2.2, 0.30, 1.75, 0.98); pod(-0.7, 3.4, 1.55, 3.36, 0.30, PLATE)
	if not end: panto(1.9, 3.42); return
	zf = z1; nose = [[0.17, L + 0.10, 3.4], [0.60, L + 0.24, 3.4], [0.95, L + 0.24, 3.4], [1.45, L + 0.12, 3.6], [2.2, L - 0.12, 3.6], [2.95, L - 0.42, 3.6], [3.25, L - 0.60, 3.2], [3.40, L - 0.85, 3.0]]
	front(3.10, INK); film([[1.40, -0.86, 0.86], [1.50, -0.965, 0.965], [2.6, -0.985, 0.985], [3.0, -0.93, 0.93], [3.24, -0.72, 0.72]], 0.006, INK); film([[1.46, -0.80, 0.80], [1.54, -0.915, 0.915], [2.6, -0.93, 0.93], [2.70, -0.92, 0.92]], 0.012, GLASS, 3.0)
	film([[0.68, -1.16, 1.16], [0.86, -1.16, 1.16]], 0.030, RUBBER); film([[0.665, -1.15, 1.15], [0.68, -1.16, 1.16]], 0.022, LINE); film([[0.86, -0.006, 0.006], [1.40, -0.006, 0.006]], 0.008, LINE)
	both([[0.20, 0.965, 0.975], [0.66, 0.985, 0.995]], 0.008, LINE); both([[0.88, 0.985, 0.995], [1.42, 0.985, 0.995]], 0.008, LINE)
	bulb(0.83, 1.17, 0.095, LIGHT, 1.0, "steel"); bulb(0.83, 0.97, 0.075, REAR, 0.0); bulb(0.90, 1.31, 0.035, AMBER); wiper(-0.18, 1.45, -0.72, 2.15); mirror(1.36, 2.45, 3.95, 0.46)
	sign_(at(0, 2.97) + Vector3(0, 0, 0.05), 0.92, 0.30, 0.42)


func _caf(end: bool) -> void:      # CAF Urbos 3, lines 1, 3, 14, 17, 19 …: five or nine cars, 34 and 56 m
	pro = [[0.16, 1.12], [0.32, 1.17], [1.0, 1.20], [2.45, 1.195], [2.80, 1.155], [3.05, 1.05], [3.22, 0.86], [3.32, 0.60], [3.38, 0.28], [3.40, 0.0]]
	rows = [[2.80, HONEY], [2.815, LINE], [3.20, HONEY], [9.0, STONE]]
	var o := {sill = 1.05, head = 2.60, foot = 0.28, door = 2.62, low = 0.42, dark = INK, leaf = INK, cab = 0.92}; var L := 3.30; var z1 := L - 0.95 if end else L
	for x: float in [-1.0, 1.0]:
		side(x, z1, -L, "c1.05 p0.10 e0.80 p0.05 w* w* p0.10" if end else "p0.05 w* d1.30 w* p0.05", o)
		band(x, 2.70, 2.80, -L, z1, 0.004, INK)
		for q: Array in ([[-L + 0.25, -L + 1.75]] if end else [[-L + 0.25, -L + 1.65], [L - 1.65, L - 0.25]]): rim(x, 0.36, 0.84, q[0], q[1], 0.012, 0.004, LINE)
	roof(z1, -L, 3.20, STONE); under(z1, -L, 0.09, 0.85); bellows(-L, -L - 0.34); pod(-0.5, 3.0, 1.5, 3.36, 0.28, PLATE)
	if not end: bogie(0.0, 0.30, 1.75, 0.98); panto(-0.2, 3.62); return
	zf = z1; nose = [[0.16, L - 0.02, 2.6], [0.45, L + 0.18, 2.6], [0.85, L + 0.30, 2.6], [1.35, L + 0.24, 2.7], [2.1, L + 0.02, 2.8], [2.8, L - 0.30, 2.8], [3.2, L - 0.58, 2.8], [3.40, L - 0.88, 2.8]]
	bogie(-1.2, 0.30, 1.75, 0.98); front(9.0, HONEY); film([[0.44, -0.22, 0.22], [0.50, -0.50, 0.50], [0.62, -0.72, 0.72], [0.82, -0.88, 0.88], [1.1, -0.95, 0.95], [1.9, -0.95, 0.95], [2.6, -0.93, 0.93], [3.0, -0.85, 0.85], [3.2, -0.72, 0.72], [3.33, -0.50, 0.50]], 0.006, INK)
	film([[1.27, -0.62, 0.62], [1.36, -0.84, 0.84], [1.6, -0.89, 0.89], [2.52, -0.875, 0.875], [2.62, -0.84, 0.84]], 0.012, GLASS, 3.0)
	bulb(0.74, 1.12, 0.055, LIGHT, 1.0, "steel"); bulb(0.58, 1.12, 0.045, LIGHT, 0.0, "steel"); bulb(0.72, 0.94, 0.055, REAR, 0.0, "steel"); bulb(0.56, 0.93, 0.055, AMBER, 0.0, "steel"); bulb(0.44, 0.60, 0.028, AMBER)
	both([[0.40, 0.955, 0.965], [1.0, 1.03, 1.04]], 0.006, LINE); wiper(0.35, 1.30, 0.72, 1.95); wiper(0.28, 1.30, 0.66, 1.98); sign_(at(0, 2.84) + Vector3(0, 0, 0.06), 0.92, 0.30, 0.50)
	for x: float in [-1.0, 1.0]: use(INK); box(Vector3(x * 1.27, 2.62, z1 + 0.05), Vector3(0.14, 0.17, 0.20))      # cameras in place of mirrors


func _ganz(end: bool) -> void:      # Ganz KCSV7 of 1967-78, rebuilt: lines 2, 47, 49 …, three cars, 27 m
	pro = [[0.42, 1.06], [0.55, 1.095], [1.42, 1.10], [2.45, 1.085], [2.72, 1.05], [2.92, 0.94], [3.06, 0.74], [3.13, 0.42], [3.15, 0.0]]
	rows = [[0.86, TANGO], [0.90, PLATE], [1.40, TANGO], [1.46, Color(0.16, 0.018, 0.014)], [2.90, IVORY], [9.0, IVORY]]
	var o := {sill = 1.50, head = 2.46, foot = 0.50, door = 2.44, low = 1.36, leaf = TANGO, cab = 1.40}; var L := 4.30 if end else 4.20; var z1 := 3.45 if end else L
	for x: float in [-1.0, 1.0]: side(x, z1, -L, "c0.80 f1.25 p0.10 W* W* f1.25 p0.12 W1.10 p0.15" if end else "p0.15 W1.25 W* f1.25 p0.10 W* W* p0.15", o)
	roof(z1, -L, 2.90, IVORY); under(z1, -L, 0.24, 0.80); bellows(-L, -L - 0.38, 0.92); bogie(1.6 if end else -L, 0.33, 1.80, 0.95)
	if not end: bogie(L, 0.33, 1.80, 0.95); pod(1.4, 4.4, 1.55, 3.10, 0.34, STONE); panto(-2.2, 3.16); return
	pod(0.3, 6.0, 1.62, 3.08, 0.36, Color(0.52, 0.53, 0.53)); zf = z1
	nose = [[0.42, L - 0.02, 3.6], [0.55, L + 0.06, 3.8], [0.9, L + 0.09, 4.0], [1.42, L + 0.07, 4.0], [1.9, L - 0.02, 4.0], [2.55, L - 0.24, 3.8], [2.9, L - 0.42, 3.4], [3.15, L - 0.80, 3.0]]
	front(9.0, IVORY); film([[1.44, -0.72, 0.72], [1.50, -0.80, 0.80], [2.38, -0.79, 0.79], [2.46, -0.72, 0.72]], 0.008, RUBBER); film([[1.50, -0.68, 0.68], [1.55, -0.745, 0.745], [2.34, -0.735, 0.735], [2.41, -0.68, 0.68]], 0.014, GLASS, 3.0)
	film([[0.44, -0.80, 0.80], [0.66, -0.84, 0.84]], 0.035, IVORY); film([[0.86, -1.02, 1.02], [0.90, -1.02, 1.02]], 0.012, "zinc")
	bulb(0.001, 1.00, 0.085, LIGHT, 1.0, "steel"); bulb(0.72, 1.28, 0.05, AMBER, 0.0, "steel"); bulb(0.001, 0.76, 0.04, REAR); wiper(0.42, 2.44, 0.05, 1.86); mirror(1.27, 2.10, 4.05, 0.34)
	use(INK); box(Vector3(0, 3.28, 3.62), Vector3(0.56, 0.44, 0.22)); sign_(Vector3(0, 3.28, 3.735), 0.46, 0.34); sign_(at(0, 2.27) + Vector3(0, 0, 0.05), 0.80, 0.22, 0.30)
	use(DARK); rod(Vector3(0, 0.52, L - 0.4), Vector3(0, 0.52, L + 0.42), 0.055, 0.055, 6); box(Vector3(0, 0.52, L + 0.44), Vector3(0.26, 0.17, 0.10))


func _tatra() -> void:      # Tatra T5C5K2, 14.7 m, a cab at both ends
	pro = [[0.60, 1.17], [0.72, 1.205], [1.36, 1.25], [2.60, 1.235], [2.86, 1.20], [3.00, 1.08], [3.07, 0.80], [3.10, 0.0]]
	rows = [[1.34, HONEY], [1.39, Color(0.03, 0.02, 0.015)], [2.98, IVORY], [9.0, STONE]]
	var o := {sill = 1.52, head = 2.52, foot = 0.62, door = 2.50, low = 0.98, leaf = IVORY, cab = 1.46}; var L := 7.18; var z1 := 6.45
	for x: float in [-1.0, 1.0]:
		var w := "c0.78 f1.30 p0.08 W1.42 W1.42 p0.10 f1.30 p0.10 W1.42 W1.42 p0.08 f1.30 p* "; side(x, z1, -z1, w + "c0.78" if x < 0.0 else "c0.78 p0.12 " + w.replace("c0.78 ", "").replace(" p* ", "") + " c0.78", o)
		for z: float in [3.36, -3.36]: band(x, 0.58, 0.80, z - 1.25, z + 1.25, 0.004, DARK)      # cut out over the bogies
		for z: float in [1.0, -1.2, -4.4]: band(x, 0.98, 1.02, z, z + 0.42, 0.006, LINE); band(x, 1.06, 1.10, z, z + 0.42, 0.006, LINE); band(x, 1.14, 1.18, z, z + 0.42, 0.006, LINE)
	roof(z1, -z1, 2.98, STONE); under(2.0, -2.0, 0.30, 0.95); bogie(3.36, 0.35, 1.90, 0.98); bogie(-3.36, 0.35, 1.90, 0.98)
	for x: float in [-0.72, 0.72]: use("zinc"); box(Vector3(x, 3.16, 0), Vector3(0.05, 0.05, 11.0)); for k in 9: box(Vector3(x, 3.10, -5.2 + k * 1.3), Vector3(0.04, 0.10, 0.04))
	pod(-3.6, 2.2, 1.1, 3.08, 0.24, PLATE); pod(-0.2, 1.8, 1.1, 3.08, 0.20, PLATE); panto(3.0, 3.12)
	zf = z1; nose = [[0.60, L - 0.04, 5.0], [0.80, L + 0.10, 5.5], [1.28, L + 0.12, 5.5], [1.40, L + 0.06, 5.5], [2.52, L - 0.28, 5.0], [2.62, L - 0.27, 5.0], [2.95, L - 0.30, 4.5], [3.10, L - 0.55, 4.0]]
	for e: float in [1.0, -1.0]:
		way = e; front(9.0, IVORY); film([[1.44, -1.02, 1.02], [1.50, -1.05, 1.05], [2.94, -1.02, 1.02]], 0.010, INK); film([[1.51, -0.99, 0.99], [2.47, -0.97, 0.97]], 0.016, GLASS, 3.0)
		bulb(0.74, 0.98, 0.095, LIGHT, 1.0 if e > 0.0 else 0.0, "steel"); both([[1.17, 0.58, 0.90], [1.26, 0.58, 0.90]], 0.012, AMBER if e > 0.0 else REAR, 0.0 if e > 0.0 else 2.0); film([[0.60, -1.12, 1.12], [0.74, -1.12, 1.12]], 0.03, RUBBER)
		wiper(-0.62, 1.50, -0.20, 2.1); wiper(0.36, 1.50, 0.72, 2.1); mirror(1.42, 2.28, 6.75, 0.34); sign_(at(0, 2.76) + Vector3(0, 0, 0.03 * e), 0.86, 0.26, 0.0, e < 0.0); use(DARK); rod(Vector3(0, 0.50, e * (L - 0.5)), Vector3(0, 0.50, e * (L + 0.36)), 0.06, 0.06, 6); box(Vector3(0, 0.50, e * (L + 0.38)), Vector3(0.30, 0.20, 0.12))


func _tw() -> void:      # TW 6000 of 1974-93 from Hanover, 28 m: half of it, up to the middle of the short centre section
	pro = [[0.52, 1.08], [0.66, 1.13], [1.55, 1.20], [2.80, 1.185], [3.02, 1.12], [3.16, 0.98], [3.25, 0.70], [3.29, 0.0]]
	rows = [[9.0, TANGO.lerp(HONEY, 0.45)]]; var col: Color = rows[0][1]
	var o := {sill = 1.62, head = 2.78, foot = 0.56, door = 2.72, low = 1.30, leaf = col, cab = 1.50}; var L := 6.75; var z1 := 6.0
	for x: float in [-1.0, 1.0]: side(x, z1, -4.75, "c0.80 e0.85 p0.08 W1.30 d1.35 W1.25 W1.25 d1.35 W* p0.12", o); side(x, -5.10, -6.94, "p0.10 W* p0.02", o)
	roof(z1, -4.75, 3.16, col); roof(-5.10, -6.94, 3.16, col); bellows(-4.75, -5.10, 0.95); under(z1, -4.75, 0.30, 0.90)
	bogie(4.15, 0.37, 1.80, 0.98); bogie(-4.95, 0.37, 1.80, 0.98); pod(1.4, 2.8, 1.25, 3.26, 0.22, col.lerp(PLATE, 0.3)); pod(-2.9, 1.7, 1.25, 3.26, 0.20, PLATE); panto(-0.9, 3.28)
	zf = z1; nose = [[0.52, L - 0.02, 4.0], [0.70, L + 0.05, 4.4], [1.45, L + 0.08, 4.6], [2.2, L - 0.02, 4.6], [2.95, L - 0.16, 4.4], [3.15, L - 0.30, 4.0], [3.29, L - 0.70, 3.4]]
	front(9.0, col); film([[1.54, -0.74, 0.74], [1.62, -0.84, 0.84], [2.98, -0.82, 0.82], [3.06, -0.72, 0.72]], 0.008, RUBBER); film([[1.58, -0.70, 0.70], [1.66, -0.79, 0.79], [2.94, -0.77, 0.77], [3.02, -0.68, 0.68]], 0.014, GLASS, 3.0)
	both([[0.98, 0.52, 0.84], [1.01, 0.48, 0.88], [1.23, 0.48, 0.88], [1.26, 0.52, 0.84]], 0.010, RUBBER); bulb(0.76, 1.12, 0.090, LIGHT, 1.0, "steel"); bulb(0.56, 1.18, 0.034, REAR); bulb(0.56, 1.06, 0.034, REAR); both([[0.53, 0.40, 1.0], [0.70, 0.40, 1.0]], 0.012, Color(0.12, 0.13, 0.12))
	sign_(at(0, 2.80) + Vector3(0, 0, 0.05), 0.95, 0.24, 0.16); wiper(0.12, 1.52, -0.42, 2.0); wiper(0.02, 1.52, -0.52, 2.0); mirror(1.42, 2.35, 6.35, 0.40)
	use(Color(0.16, 0.17, 0.165)); box(Vector3(0, 0.40, L - 0.35), Vector3(1.9, 0.34, 0.10)); use(Color(0.15, 0.15, 0.15)); box(Vector3(0, 0.78, L + 0.26), Vector3(0.50, 0.46, 0.44)); use(DARK); box(Vector3(0, 0.50, L + 0.20), Vector3(0.30, 0.20, 0.40))


const AZURE := Color(0.022, 0.215, 0.62); const CRIMSON := Color(0.37, 0.009, 0.016)
## Buses: part 0 whole (12 m), 1 front, 2 rear of an articulated one (18 m). The origin is the front axle; of the rear part the joint.
func _coach(part_: int, face: String, poles := false) -> void:
	var col := CRIMSON if face == "solaris" else AZURE
	pro = [[0.29, 1.23], [0.42, 1.265], [1.10, 1.275], [2.50, 1.25], [2.84, 1.225], [2.98, 1.14], [3.05, 0.98], [3.09, 0.60], [3.10, 0.0]]; rows = [[2.90, col], [9.0, col]]
	var z1: float = 2.20 if part_ < 2 else -0.36; var z0: float = [-9.02, -7.30, -7.32][part_]; arches = [[0.0, -5.9], [0.0, -5.9], [-4.3]][part_]
	var o := {sill = 1.22, head = 2.44, foot = 0.33, door = 2.46, low = 0.46, dark = INK, leaf = INK, up = 2.84, cab = 0.98}
	side(-1.0, z1, z0, ["p0.08 d1.25 w1.40 w1.62 d1.25 w1.70 W1.70 d1.25 w*", "p0.08 d1.25 W1.40 w1.62 d1.25 W* w*", "p0.10 w0.72 d1.25 W1.60 w1.55 d1.22 p*"][part_], o)
	side(1.0, z1, z0, ["c1.25 w* W* w* w* W* w* p0.30", "c1.25 w* W* w* w* W* p0.05", "p0.10 w* W* w* l0.9"][part_], o)
	roof(z1, z0, 2.90, col)
	for z: float in arches: tyre(z, 1.265)
	use(DARK); box(Vector3(0, 0.34, (z0 + z1) * 0.5), Vector3(1.6, 0.16, z1 - z0))
	if part_ == 2: bellows(0.36, -0.36, 0.97)
	if part_ < 2:
		zf = z1; nose = [[0.29, 2.56, 3.6], [0.45, 2.66, 3.8], [0.95, 2.68, 4.0], [1.25, 2.65, 4.2], [2.0, 2.58, 4.4], [2.75, 2.48, 4.4], [2.98, 2.36, 4.0], [3.10, 2.20, 3.4]]; way = 1.0; front(9.0, col); wiper(-0.10, 1.08, -0.78, 1.20); wiper(0.95, 1.08, 0.20, 1.20)
		film([[0.44, -0.27, 0.27], [0.55, -0.27, 0.27]], 0.014, Color(0.70, 0.70, 0.68)); bulb(0.86, 0.46, 0.045, LIGHT, 0.0)
		match face:
			"citaro":
				film([[1.02, -0.62, 0.62], [1.12, -1.02, 1.02], [1.30, -1.15, 1.15], [2.90, -1.09, 1.09], [2.96, -1.02, 1.02]], 0.006, INK); film([[1.14, -0.66, 0.66], [1.22, -1.00, 1.00], [1.34, -1.10, 1.10], [2.50, -1.07, 1.07]], 0.012, GLASS, 3.0)
				both([[0.60, 0.70, 1.02], [0.66, 0.62, 1.10], [0.78, 0.72, 1.16], [0.86, 0.98, 1.17]], 0.010, "steel"); bulb(0.86, 0.71, 0.062, LIGHT, 1.0); bulb(1.02, 0.75, 0.050, LIGHT, 1.0); film([[0.62, -0.50, 0.50], [0.63, -0.60, 0.60]], 0.008, LINE); mirror(1.48, 2.05, 2.62, 0.42)
			"conecto":
				film([[1.04, -1.12, 1.12], [1.16, -1.16, 1.16], [2.92, -1.09, 1.09], [2.98, -1.02, 1.02]], 0.006, INK); film([[1.18, -1.10, 1.10], [2.48, -1.06, 1.06]], 0.012, GLASS, 3.0)
				both([[0.62, 0.86, 1.00], [0.68, 0.80, 1.12], [0.84, 0.88, 1.17], [0.98, 0.98, 1.16]], 0.010, LIGHT); bulb(1.00, 0.88, 0.055, LIGHT, 1.0); bulb(0.98, 0.73, 0.055, LIGHT, 1.0); film([[0.70, -0.46, 0.46], [0.86, -0.60, 0.60], [0.87, -0.60, 0.60]], 0.006, col.darkened(0.25)); mirror(1.46, 2.10, 2.72, 0.50)
			"man":
				film([[1.00, -0.90, 0.90], [1.10, -1.12, 1.12], [2.92, -1.09, 1.09], [2.98, -1.0, 1.0]], 0.006, INK); film([[1.10, -0.96, 0.96], [1.20, -1.08, 1.08], [2.50, -1.06, 1.06]], 0.012, GLASS, 3.0)
				both([[0.66, 0.86, 1.10], [0.74, 0.74, 1.17], [0.86, 0.84, 1.17]], 0.010, INK); bulb(0.92, 0.76, 0.055, LIGHT, 1.0); bulb(1.07, 0.78, 0.045, LIGHT, 1.0); film([[0.62, -0.62, 0.62], [0.70, -0.68, 0.68]], 0.010, INK); mirror(1.46, 2.12, 2.72, 0.50)
			"volvo":
				film([[1.02, -0.96, 0.96], [1.14, -1.14, 1.14], [2.92, -1.09, 1.09], [2.98, -1.0, 1.0]], 0.006, INK); film([[1.12, -0.94, 0.94], [1.22, -1.09, 1.09], [2.50, -1.06, 1.06]], 0.012, GLASS, 3.0)
				both([[0.60, 1.04, 1.12], [0.70, 0.80, 1.17], [0.90, 0.98, 1.17], [0.96, 1.10, 1.17]], 0.010, INK); bulb(0.98, 0.74, 0.052, LIGHT, 1.0); bulb(1.09, 0.84, 0.045, LIGHT, 1.0); film([[0.66, -0.50, 0.50], [0.68, -0.56, 0.56], [0.88, -0.66, 0.66], [0.90, -0.62, 0.62]], 0.010, "steel"); film([[0.69, -0.51, 0.51], [0.86, -0.61, 0.61]], 0.016, INK); mirror(1.50, 2.32, 2.80, 0.62, 0.05)
			_:      # Solaris: the windscreen reaches lower on the right-hand side
				film([[0.86, -1.13, -0.42], [0.98, -1.16, 0.10], [1.16, -1.16, 1.12], [1.24, -1.15, 1.15], [2.92, -1.09, 1.09], [2.98, -1.0, 1.0]], 0.006, INK); film([[0.92, -1.08, -0.46], [1.04, -1.10, 0.10], [1.22, -1.10, 1.06], [2.50, -1.06, 1.06]], 0.012, GLASS, 3.0)
				bulb(1.02, 0.66, 0.060, LIGHT, 1.0, "steel"); bulb(0.86, 0.64, 0.060, LIGHT, 1.0, "steel"); bulb(0.72, 0.62, 0.045, AMBER, 0.0, "steel"); film([[0.42, -1.18, 1.18], [0.43, -1.18, 1.18]], 0.006, LINE); mirror(1.46, 2.10, 2.72, 0.46)
		sign_(at(0, 2.72) + Vector3(0, 0, 0.035), 0.95, 0.27, 0.13)
	if part_ != 1:
		var E: float = -z0; way = -1.0; zf = E; nose = [[0.29, E + 0.20, 4.0], [0.5, E + 0.28, 4.4], [1.4, E + 0.27, 4.8], [2.3, E + 0.20, 4.8], [2.9, E + 0.08, 4.4], [3.10, E + 0.0, 3.6]]; front(9.0, col)
		film([[1.62, -0.98, 0.98], [2.86, -0.96, 0.96]], 0.006, INK); film([[1.68, -0.92, 0.92], [2.50, -0.92, 0.92]], 0.012, GLASS, 3.0); sign_(at(0.0, 2.68) + Vector3(0, 0, -0.03), 0.62, 0.24, 0.0, true); film([[0.44, -0.27, 0.27], [0.55, -0.27, 0.27]], 0.014, Color(0.70, 0.70, 0.68))
		for i in 7: film([[0.80 + i * 0.09, -0.62, 0.62], [0.845 + i * 0.09, -0.62, 0.62]], 0.008, LINE)
		film([[0.70, -0.95, 0.95], [0.71, -0.95, 0.95]], 0.007, LINE); both([[0.72, 1.02, 1.15], [1.42, 1.04, 1.16]], 0.010, REAR, 2.0); both([[0.98, 1.03, 1.15], [1.10, 1.03, 1.15]], 0.014, AMBER); way = 1.0
	match face:      # roof
		"volvo":
			if part_ == 1: pod(1.10, 2.0, 2.05, 3.06, 0.40, col); pod(-1.6, 3.2, 2.0, 3.06, 0.34, col); pod(-5.2, 2.4, 1.7, 3.06, 0.26, col)
			else: pod(-3.2, 3.6, 1.9, 3.06, 0.32, col); pod(-6.2, 1.2, 1.6, 3.06, 0.22, col)
		"man":
			pod(-2.6, 7.2, 1.95, 3.06, 0.42, col); pod(1.1, 1.1, 1.6, 3.06, 0.24, col)      # gas bottles
		"solaris":
			if part_ < 2: pod(-1.1, 5.6, 2.1, 3.02, 0.46, col)      # batteries and drive under one long housing
			if part_ == 0: pod(-7.0, 2.8, 1.9, 3.02, 0.32, col)
			if part_ == 1: pod(-5.6, 2.6, 2.0, 3.02, 0.34, col)
			if part_ == 2: pod(-5.6, 2.6, 1.9, 3.02, 0.32, col)
		_:
			var p: float = [-1.6, -2.4, -3.4][part_]; pod(p, 2.7, 1.75, 3.06, 0.26, Color(0.58, 0.60, 0.61) if face == "citaro" else col); pod(p - 3.6 if part_ < 2 else p - 2.6, 1.0, 1.4, 3.06, 0.18, col)
	if poles:
		var zp: float = z0 + 4.4; use(DARK); box(Vector3(0, 3.40, zp), Vector3(1.0, 0.16, 0.7))
		for x: float in [-0.30, 0.30]: use(DARK); rod(Vector3(x, 3.44, zp), Vector3(x, 5.52, zp - 5.55), 0.032, 0.022, 6, false); box(Vector3(x, 5.55, zp - 5.60), Vector3(0.05, 0.08, 0.18)); use("steel"); rod(Vector3(x, 3.50, zp + 0.35), Vector3(x, 3.62, zp - 0.45), 0.045, 0.045, 6)


const FERN := Color(0.012, 0.190, 0.115); const CHALKY := Color(0.62, 0.61, 0.55); const NAVY := Color(0.012, 0.055, 0.26); const SILVER := Color(0.52, 0.54, 0.55); const GOLD := Color(0.78, 0.46, 0.012)
func buffers(e: float, z: float, y := 1.05) -> void:
	for x: float in [-0.87, 0.87]: use(DARK); rod(Vector3(x, y, e * (z - 0.12)), Vector3(x, y, e * (z + 0.38)), 0.09, 0.08, 8, false); rod(Vector3(x, y, e * (z + 0.38)), Vector3(x, y, e * (z + 0.42)), 0.21, 0.20, 12)
	use(DARK); box(Vector3(0, y - 0.02, e * (z + 0.12)), Vector3(0.14, 0.16, 0.36)); box(Vector3(0, y - 0.32, e * (z + 0.05)), Vector3(0.10, 0.44, 0.08))
func chassis(L: float, y0: float, w: float, boxes: Array, at_: float, r := 0.46, base_ := 2.4) -> void:      # what hangs under a high floor, and two bogies
	for q: Array in boxes: use(q[3] if q.size() > 3 else DARK); box(Vector3(0, y0 - q[2] * 0.5, q[0]), Vector3(w * 1.8, q[2], q[1]))
	use(DARK); box(Vector3(0, y0 - 0.02, 0), Vector3(w * 1.75, 0.12, 2.0 * L - 0.4)); bogie(at_, r, base_, 1.02); bogie(-at_, r, base_, 1.02)


func _hev(end: bool) -> void:      # Ganz-MÁVAG MX and MXA: lines H5 to H9, three cars of 18 m
	pro = [[0.72, 1.24], [0.86, 1.29], [1.70, 1.30], [2.90, 1.285], [3.15, 1.25], [3.32, 1.14], [3.45, 0.90], [3.52, 0.50], [3.55, 0.0]]
	rows = [[1.12, FERN], [1.70, CHALKY], [9.0, FERN]]; var o := {sill = 1.86, head = 2.76, foot = 0.86, door = 2.82, low = 1.72, leaf = FERN, cab = 1.86}; var L := 8.55; var z1 := 7.75 if end else L - 0.02; var z0 := -L + 0.02
	for x: float in [-1.0, 1.0]: side(x, z1, z0, "c0.95 p0.55 d1.30 p0.25 W0.92 W0.92 W0.92 p* d1.30 p0.25 W0.92 W0.92 W0.92 p* d1.30 p0.30 W0.92 p0.25" if end else "p0.30 W0.92 W0.92 p0.25 d1.30 p* W0.92 W0.92 W0.92 p* d1.30 p* W0.92 W0.92 W0.92 p* d1.30 p0.25 W0.92 p0.25", o)
	roof(z1, z0, 3.32, FERN.darkened(0.35)); chassis(L, 0.74, 1.24, [[0.0, 3.4, 0.36], [-2.9, 1.6, 0.30], [3.0, 1.4, 0.30]], 5.85, 0.45, 2.3); bellows(-L, -L - 0.22, 0.72)
	for z: float in [-5.4, -2.2, 1.6, 5.2]: pod(z, 1.5, 1.1, 3.50, 0.22, FERN.darkened(0.25))
	use(DARK); for x: float in [-0.80, 0.80]: box(Vector3(x, 3.50, 0), Vector3(0.06, 0.06, 13.0))
	if not end: return
	panto(-3.8, 3.56); zf = z1; nose = [[0.72, L - 0.06, 6.0], [0.90, L + 0.02, 6.5], [1.70, L + 0.02, 6.5], [2.0, L - 0.03, 6.5], [2.75, L - 0.22, 6.0], [3.15, L - 0.32, 5.5], [3.40, L - 0.42, 4.5], [3.55, L - 0.75, 4.0]]
	front(9.0, FERN); film([[1.84, -1.06, 1.06], [1.90, -1.10, 1.10], [2.72, -1.08, 1.08], [2.78, -1.04, 1.04]], 0.008, RUBBER); film([[1.90, -0.56, 0.56], [2.72, -0.56, 0.56]], 0.014, GLASS, 3.0); both([[1.90, 0.61, 1.06], [2.72, 0.61, 1.04]], 0.014, GLASS, 3.0)
	bulb(1.00, 1.42, 0.085, LIGHT, 1.0, "steel"); bulb(0.74, 1.42, 0.085, REAR.lerp(LIGHT, 0.35), 0.0, "steel"); film([[1.44, -0.40, 0.40], [1.50, -0.16, 0.16], [1.53, -0.10, 0.10]], 0.012, "iron"); film([[2.90, -0.44, 0.44], [3.03, -0.44, 0.44]], 0.010, RUBBER); sign_(at(0, 2.965) + Vector3(0, 0, 0.04), 0.70, 0.13, 0.25)
	wiper(0.10, 1.92, 0.46, 2.35); wiper(0.98, 1.92, 0.70, 2.35); mirror(1.42, 2.40, 8.0, 0.40); use(DARK); box(Vector3(0, 0.80, L + 0.22), Vector3(0.48, 0.52, 0.42)); box(Vector3(0, 0.52, L - 0.3), Vector3(1.9, 0.26, 0.10)); pod(7.0, 0.9, 1.0, 3.50, 0.24, FERN.darkened(0.25))


func _m2(end: bool) -> void:      # Alstom Metropolis, lines M2 and M4: 20 m
	var snow := Color(0.66, 0.67, 0.66); pro = [[0.80, 1.28], [0.95, 1.33], [1.70, 1.37], [2.75, 1.345], [3.10, 1.27], [3.32, 1.08], [3.46, 0.72], [3.53, 0.30], [3.55, 0.0]]; rows = [[1.02, Color(0.10, 0.10, 0.105)], [3.30, snow], [9.0, STONE]]
	var o := {sill = 1.72, head = 2.74, foot = 0.98, door = 2.90, low = 1.22, dark = INK, leaf = Color(0.045, 0.047, 0.05), cab = 1.62}; var L := 9.8; var z1 := 8.75 if end else L - 0.05; var z0 := -L + 0.05
	for x: float in [-1.0, 1.0]: side(x, z1, z0, "c1.10 e0.70 p0.15 d1.40 w* w* d1.40 w* w* d1.40 w* w* d1.40 w*" if end else "w* d1.40 w* w* d1.40 w* w* d1.40 w* w* d1.40 w*", o)
	roof(z1, z0, 3.10, STONE); chassis(L, 0.84, 1.25, [[0.0, 5.0, 0.40], [3.6, 1.4, 0.32]], 6.6, 0.42, 2.2); bellows(-L, -L - 0.42, 0.86); pod(-4.0, 3.6, 1.6, 3.50, 0.14, PLATE); pod(3.6, 3.6, 1.6, 3.50, 0.14, PLATE)
	if not end: return
	zf = z1; nose = [[0.80, L - 0.02, 3.2], [1.05, L + 0.12, 3.4], [1.60, L + 0.10, 3.6], [2.3, L - 0.10, 3.6], [2.95, L - 0.38, 3.4], [3.35, L - 0.66, 3.0], [3.55, L - 1.0, 2.8]]
	front(9.0, snow); film([[1.62, -0.84, 0.84], [1.72, -0.92, 0.92], [3.06, -1.02, 1.02], [3.20, -0.96, 0.96]], 0.008, INK); film([[1.86, -0.86, 0.86], [2.76, -0.94, 0.94]], 0.014, GLASS, 3.0); film([[1.14, -0.60, 0.60], [1.20, -0.66, 0.66], [1.42, -0.66, 0.66], [1.48, -0.60, 0.60]], 0.010, INK); film([[0.82, -1.10, 1.10], [0.96, -1.14, 1.14]], 0.010, Color(0.10, 0.10, 0.105))
	bulb(0.50, 1.31, 0.075, LIGHT, 1.0, "steel"); bulb(0.26, 1.31, 0.055, REAR, 0.0, "steel"); sign_(at(0, 2.92) + Vector3(0, 0, 0.05), 0.95, 0.24, 0.45); wiper(0.1, 1.66, 0.55, 2.2); use(DARK); box(Vector3(0, 0.62, L - 0.05), Vector3(0.34, 0.26, 0.50))


func _m3(end: bool) -> void:      # Metrowagonmash 81-717/714.2K, rebuilt: line M3, 19 m
	var blue := Color(0.016, 0.085, 0.34); pro = [[0.82, 1.29], [0.95, 1.335], [1.70, 1.36], [2.80, 1.345], [3.12, 1.27], [3.38, 1.02], [3.53, 0.62], [3.60, 0.0]]; rows = [[1.62, blue], [1.70, CHALKY], [3.12, Color(0.60, 0.62, 0.63)], [9.0, STONE]]
	var o := {sill = 1.80, head = 2.72, foot = 0.96, door = 2.86, low = 1.74, leaf = Color(0.60, 0.62, 0.63), cab = 1.80}; var L := 9.5; var z1 := 8.95 if end else L - 0.05; var z0 := -L + 0.05
	for x: float in [-1.0, 1.0]: side(x, z1, z0, "c0.90 e0.65 p0.25 d1.30 p0.12 W* W* p0.12 d1.30 p0.12 W* W* p0.12 d1.30 p0.12 W* W* p0.12 d1.30 p0.12 W1.3 p0.12" if end else "p0.12 W1.3 p0.12 d1.30 p0.12 W* W* p0.12 d1.30 p0.12 W* W* p0.12 d1.30 p0.12 W* W* p0.12 d1.30 p0.12 W1.3 p0.12", o)
	roof(z1, z0, 3.12, STONE); chassis(L, 0.84, 1.25, [[0.0, 4.4, 0.42], [3.3, 1.4, 0.34], [-3.4, 1.2, 0.34]], 6.3, 0.43, 2.1); bellows(-L, -L - 0.30, 0.70)
	for z: float in [-6.5, -2.2, 2.2, 6.5]: pod(z, 1.3, 1.2, 3.52, 0.14, PLATE)
	if not end: return
	zf = z1; nose = [[0.82, L - 0.04, 5.0], [1.0, L + 0.06, 5.5], [1.66, L + 0.05, 5.5], [2.3, L - 0.05, 5.0], [2.95, L - 0.16, 4.6], [3.35, L - 0.30, 4.0], [3.60, L - 0.62, 3.4]]
	front(9.0, blue); film([[1.62, -1.10, 1.10], [1.70, -1.18, 1.18], [2.95, -1.12, 1.12], [3.10, -0.98, 0.98]], 0.008, INK); film([[1.76, -1.08, 1.08], [2.66, -1.05, 1.05]], 0.014, GLASS, 3.0); film([[1.62, -0.42, -0.40], [2.95, -0.42, -0.40]], 0.018, LINE); film([[1.62, 0.40, 0.42], [2.95, 0.40, 0.42]], 0.018, LINE)
	both([[1.16, 0.62, 1.06], [1.40, 0.62, 1.06]], 0.010, RUBBER); bulb(0.95, 1.28, 0.080, LIGHT, 1.0, "steel"); bulb(0.74, 1.28, 0.070, REAR, 0.0, "steel"); sign_(at(0, 2.82) + Vector3(0, 0, 0.05), 0.90, 0.22, 0.15); wiper(0.95, 1.74, 0.55, 2.2); use(DARK); box(Vector3(0, 0.66, L - 0.02), Vector3(0.36, 0.28, 0.52))


func _emu(end: bool) -> void:      # Stadler FLIRT of the suburban lines
	pro = [[0.52, 1.36], [0.70, 1.43], [1.60, 1.44], [2.90, 1.42], [3.30, 1.36], [3.62, 1.20], [3.84, 0.90], [3.93, 0.45], [3.95, 0.0]]; var snow := Color(0.64, 0.65, 0.64); var slate := Color(0.085, 0.115, 0.14); var white := [[0.86, slate], [3.42, snow], [9.0, STONE]]; rows = white
	var o := {sill = 1.62, head = 2.76, foot = 0.62, door = 2.82, low = 0.94, dark = NAVY.lerp(INK, 0.5), leaf = GOLD, cab = 1.70, up = 2.92}; var L := 9.2 if end else 9.0; var z1 := 6.55 if end else L; var zb := z1 - (1.50 if end else 0.0)
	for x: float in [-1.0, 1.0]:
		if end: side(x, z1, z1 - 1.15, "c*", o.merged({dark = INK, up = 2.84}, true)); band(x, 0.52, 3.62, zb, z1 - 1.15)
		rows = [[0.86, slate], [1.12, snow], [3.02, NAVY], [3.42, snow], [9.0, STONE]]; side(x, zb, -9.0, "p0.12 w* d1.36 w* w* w* w* d1.36 w* w*" if end else "w* w* d1.36 w* w* w* w* d1.36 w* w*", o); rows = white
	roof(z1, -9.0, 3.62, STONE); under(z1, -9.0, 0.30, 1.20); bellows(-9.0, -9.52, 0.92); bogie(-9.0, 0.40, 2.7, 1.05)
	if end: bogie(5.2, 0.43, 2.7, 1.05)
	pod(-4.5, 5.6, 1.9, 3.86, 0.34, PLATE); pod(2.4, 4.2, 1.9, 3.86, 0.34, PLATE)
	if not end: panto(5.9, 4.0, 1.0, 5.74); return
	zf = z1; nose = [[0.52, L - 0.05, 2.7], [0.80, L + 0.20, 2.7], [1.20, L + 0.22, 2.7], [1.75, L - 0.08, 2.7], [2.5, L - 0.85, 2.7], [3.2, L - 1.55, 2.8], [3.65, L - 2.0, 2.8], [3.95, L - 2.5, 2.6]]
	front(3.62, STONE); film([[0.52, -0.96, 0.96], [0.90, -1.06, 1.06], [1.60, -1.10, 1.10], [2.5, -1.14, 1.14], [3.30, -1.04, 1.04], [3.62, -0.86, 0.86]], 0.006, slate); film([[1.58, -0.80, 0.80], [1.70, -0.88, 0.88], [2.4, -1.00, 1.00], [2.98, -1.00, 1.00]], 0.012, GLASS, 3.0); film([[3.06, -0.72, 0.72], [3.36, -0.66, 0.66]], 0.012, INK)
	both([[1.10, 0.74, 1.02], [1.20, 0.66, 1.16], [1.36, 0.74, 1.20], [1.44, 0.96, 1.20]], 0.012, INK); bulb(0.88, 1.26, 0.075, LIGHT, 1.0, "steel"); bulb(1.05, 1.32, 0.050, REAR); film([[0.60, -0.34, 0.34], [0.92, -0.34, 0.34]], 0.012, LINE); sign_(at(0, 3.20) + Vector3(0, 0, 0.10), 0.95, 0.22, 1.05); wiper(-0.10, 1.66, 0.55, 2.2)
	use(DARK); box(Vector3(0, 0.76, L + 0.22), Vector3(0.40, 0.30, 0.44)); both([[0.54, 0.40, 1.24], [0.72, 0.40, 1.30]], 0.010, DARK)


func _v43() -> void:      # electric engine V43 (class 431/432), 15.7 m long over the buffers; here as long as the plain model
	pro = [[0.92, 1.40], [1.06, 1.46], [2.0, 1.48], [3.05, 1.46], [3.35, 1.36], [3.62, 1.12], [3.82, 0.72], [3.92, 0.0]]; var blue := Color(0.045, 0.155, 0.31); var grey := Color(0.24, 0.25, 0.26); var yolk := Color(0.80, 0.43, 0.035); rows = [[1.06, Color(0.10, 0.10, 0.105)], [1.72, grey], [1.78, CHALKY], [9.0, blue]]
	var o := {sill = 2.02, head = 2.86, foot = 1.02, door = 2.92, low = 2.05, leaf = blue, cab = 2.02}; var L := 9.0; var z1 := 8.1
	for x: float in [-1.0, 1.0]:
		side(x, z1, -z1, "c0.80 e0.72 p0.45 l1.30 l1.30 p0.20 l1.30 l1.30 p0.20 l1.30 l1.30 p* e0.72 c0.80", o)
		for i in 4: band(x, 3.02, 3.22, -5.4 + i * 3.1, -4.2 + i * 3.1, 0.006, GLASS)
	roof(z1, -z1, 3.42, Color(0.16, 0.17, 0.17)); chassis(L, 0.96, 1.30, [[0.0, 3.2, 0.52]], 4.9, 0.59, 2.9); pod(0.0, 8.0, 1.7, 3.88, 0.16, PLATE); panto(5.6, 3.92, 1.0, 5.74); use(Color(0.34, 0.022, 0.018))
	for z: float in [-5.8, -4.6]: rod(Vector3(-0.5, 4.0, z), Vector3(0.5, 4.0, z), 0.03, 0.03, 5, false); rod(Vector3(0, 4.0, z), Vector3(0, 4.35, z + 0.4), 0.03, 0.03, 5, false)
	zf = z1; nose = [[0.92, L - 0.04, 4.6], [1.10, L + 0.06, 5.0], [1.90, L + 0.08, 5.0], [2.10, L + 0.02, 5.0], [2.85, L - 0.26, 4.6], [3.30, L - 0.42, 4.0], [3.70, L - 0.70, 3.4], [3.92, L - 1.1, 3.0]]
	for e: float in [1.0, -1.0]:
		way = e; front(9.0, blue); film([[1.80, -1.27, 1.27], [2.4, -1.27, 1.27], [3.10, -1.18, 1.18], [3.30, -1.02, 1.02]], 0.007, yolk); film([[1.52, -0.42, 0.42], [1.70, -0.42, 0.42]], 0.012, LINE); both([[2.02, 0.05, 1.14], [2.10, 0.04, 1.20], [2.80, 0.04, 1.14], [2.88, 0.06, 1.08]], 0.011, RUBBER); both([[2.08, 0.10, 1.12], [2.80, 0.10, 1.08]], 0.014, GLASS, 3.0); bulb(0.98, 1.46, 0.095, LIGHT, 1.0 if e > 0.0 else 0.0, "steel"); bulb(0.72, 1.44, 0.060, REAR, 0.0 if e > 0.0 else 2.0, "steel"); bulb(0.001, 3.12, 0.095, LIGHT, 1.0 if e > 0.0 else 0.0, "steel"); wiper(0.60, 2.06, 0.30, 2.55); wiper(-0.60, 2.06, -0.90, 2.55); buffers(e, L)


func _coach_car() -> void:      # coach of an express train, 26.4 m
	pro = [[0.90, 1.36], [1.05, 1.41], [2.0, 1.42], [3.10, 1.40], [3.45, 1.28], [3.72, 1.04], [3.92, 0.66], [4.02, 0.0]]; var blue := Color(0.045, 0.165, 0.36); rows = [[1.74, blue], [3.45, Color(0.60, 0.62, 0.63)], [9.0, STONE]]
	var o := {sill = 1.96, head = 2.96, foot = 0.98, door = 3.0, low = 2.0, leaf = blue}; var L := 13.0
	for x: float in [-1.0, 1.0]: side(x, L, -L, "p0.30 e0.95 p0.5 w0.7 W* W* W* W* W* W* W* W* W* W* w0.7 p0.5 e0.95 p0.30", o)
	roof(L, -L, 3.45, STONE); chassis(L, 0.94, 1.25, [[0.0, 4.6, 0.48], [4.4, 1.6, 0.36], [-4.2, 2.0, 0.40]], 9.6, 0.46, 2.5); use(DARK)
	for e: float in [-1.0, 1.0]:
		use(blue); box(Vector3(0, 2.36, e * (L - 0.02)), Vector3(2.72, 2.70, 0.05)); use(RUBBER); box(Vector3(0, 2.05, e * (L + 0.12)), Vector3(1.30, 2.10, 0.26)); buffers(e, L)
	for z: float in [-9.0, -4.5, 0.0, 4.5, 9.0]: pod(z, 0.7, 0.5, 4.0, 0.12, PLATE)


func _mk45() -> void:      # diesel engine Mk45 of the Children's Railway, narrow gauge
	var red := Color(0.50, 0.030, 0.026); pro = [[0.55, 1.10], [0.70, 1.20], [1.6, 1.22], [2.45, 1.20], [2.72, 1.10], [2.92, 0.80], [3.02, 0.36], [3.04, 0.0]]; var blue := Color(0.02, 0.17, 0.46); rows = [[0.74, Color(0.16, 0.17, 0.18)], [1.34, red], [1.50, blue], [9.0, CHALKY]]
	var o := {sill = 1.72, head = 2.36, foot = 0.66, door = 2.42, low = 1.72, leaf = CHALKY, cab = 1.72}; var L := 5.0; var z1 := 4.35
	for x: float in [-1.0, 1.0]: side(x, z1, -z1, "c0.80 e0.70 p0.15 l1.05 l1.05 p0.10 l1.05 l1.05 p* e0.70 c0.80", o)
	roof(z1, -z1, 2.72, STONE); under(2.0, -2.0, 0.24, 0.95); bogie(2.9, 0.38, 1.7, 0.80, 0.42); bogie(-2.9, 0.38, 1.7, 0.80, 0.42); pod(0.0, 2.6, 1.2, 3.0, 0.20, PLATE); use(DARK); rod(Vector3(0.4, 3.0, 1.9), Vector3(0.4, 3.36, 1.9), 0.09, 0.09, 8)
	zf = z1; nose = [[0.55, L - 0.05, 4.2], [0.8, L + 0.04, 4.6], [1.6, L + 0.04, 4.6], [2.4, L - 0.16, 4.2], [2.8, L - 0.34, 3.6], [3.04, L - 0.70, 3.0]]
	for e: float in [1.0, -1.0]: way = e; front(9.0, CHALKY); both([[1.70, 0.04, 0.92], [2.36, 0.04, 0.88]], 0.008, RUBBER); both([[1.75, 0.08, 0.87], [2.31, 0.08, 0.83]], 0.014, GLASS, 3.0); bulb(0.80, 1.10, 0.080, LIGHT, 1.0 if e > 0.0 else 0.0, "steel"); bulb(0.60, 1.10, 0.050, REAR, 0.0 if e > 0.0 else 2.0, "steel"); bulb(0.001, 2.58, 0.075, LIGHT, 0.0, "steel"); use(DARK); box(Vector3(0, 0.62, e * (L + 0.14)), Vector3(0.30, 0.22, 0.34)); box(Vector3(0, 0.34, e * (L - 0.12)), Vector3(1.7, 0.30, 0.08))


func _child() -> void:      # closed coach of the Children's Railway
	var red := Color(0.50, 0.030, 0.026); pro = [[0.62, 1.02], [0.74, 1.08], [1.6, 1.10], [2.40, 1.09], [2.62, 1.0], [2.82, 0.70], [2.94, 0.0]]; rows = [[1.34, red], [1.44, Color(0.02, 0.17, 0.46)], [2.52, CHALKY], [9.0, STONE]]
	var o := {sill = 1.50, head = 2.34, foot = 0.66, door = 2.38, low = 1.50, leaf = red}; var L := 5.3
	for x: float in [-1.0, 1.0]: side(x, L, -L, "p0.15 e0.75 p0.12 W* W* W* W* W* W* p0.12 e0.75 p0.15", o)
	roof(L, -L, 2.62, STONE); under(L - 0.3, -L + 0.3, 0.44, 0.85); bogie(3.4, 0.36, 1.4, 0.72, 0.42); bogie(-3.4, 0.36, 1.4, 0.72, 0.42)
	for e: float in [-1.0, 1.0]: use(red); box(Vector3(0, 1.62, e * (L - 0.02)), Vector3(2.0, 1.90, 0.05)); use(RUBBER); box(Vector3(0, 1.60, e * (L + 0.06)), Vector3(0.80, 1.80, 0.12)); use(DARK); box(Vector3(0, 0.62, e * (L + 0.18)), Vector3(0.24, 0.18, 0.40))


func _cog() -> void:      # SGP car of the cogwheel railway, line 60
	var red := Color(0.55, 0.026, 0.022); pro = [[0.62, 1.22], [0.78, 1.28], [1.6, 1.30], [2.75, 1.27], [3.05, 1.18], [3.25, 0.94], [3.40, 0.50], [3.45, 0.0]]; rows = [[1.48, red], [1.62, CHALKY], [2.86, red], [9.0, Color(0.55, 0.55, 0.53)]]
	var o := {sill = 1.76, head = 2.70, foot = 0.70, door = 2.72, low = 1.10, leaf = red, cab = 1.70}; var L := 6.55; var z1 := 5.85
	for x: float in [-1.0, 1.0]: side(x, z1, -L, "c0.85 p0.20 d1.25 p0.10 W* W* W* p0.10 d1.25 p0.10 W* W* p0.12", o)
	roof(z1, -L, 3.05, Color(0.55, 0.55, 0.53)); under(z1, -L, 0.30, 0.95); bogie(3.9, 0.39, 2.0, 1.0); bogie(-4.1, 0.39, 2.0, 1.0); bellows(-L, -L - 0.24, 0.72); pod(-1.2, 3.0, 1.3, 3.42, 0.26, PLATE); panto(2.6, 3.46)
	zf = z1; nose = [[0.62, L - 0.05, 4.2], [0.82, L + 0.06, 4.6], [1.62, L + 0.06, 4.6], [2.6, L - 0.16, 4.4], [3.1, L - 0.32, 3.8], [3.45, L - 0.75, 3.2]]
	front(9.0, red); film([[1.68, -1.02, 1.02], [1.76, -1.08, 1.08], [2.66, -1.04, 1.04], [2.74, -0.98, 0.98]], 0.008, RUBBER); both([[1.76, 0.03, 1.02], [2.66, 0.03, 0.98]], 0.014, GLASS, 3.0); bulb(0.86, 1.16, 0.090, LIGHT, 1.0, "steel"); bulb(0.62, 1.16, 0.055, REAR, 0.0, "steel"); sign_(at(0, 2.90) + Vector3(0, 0, 0.05), 0.80, 0.20, 0.3); wiper(0.6, 1.74, 0.30, 2.25); use(DARK); box(Vector3(0, 0.66, L + 0.12), Vector3(0.36, 0.26, 0.40)); mirror(1.42, 2.40, 6.2, 0.34)
