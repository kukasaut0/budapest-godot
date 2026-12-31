# TAKAVERSE — architectural massing composer. Recipes are baked into the shared per-chunk mesh;
# no building becomes a runtime Node and facade UV/colour contracts remain unchanged.
class_name MassingComposer
extends RefCounted

const MAX_STEPS := 3
const CONTAINMENT_AREA_EPS := 0.002
# Keep a little headroom below the audit's 3.01 m public limit: area-centroid arithmetic on
# kilometre-scale world coordinates can accumulate a few centimetres of float32 cancellation.
const MAX_TIER_CENTER_DRIFT := 2.9
var stats := {}
var tier_stats := {}


# FORM-D1 — the parapet stops being a V-stretch and becomes real geometry.
#
# Every body ring used to be emitted as `_add_wall_ring(ring, y0, top + pp, y0, top)`: the walls
# ran past the roof slab to the parapet lip while the painted facade V stopped at the slab, so
# the whole facade was stretched by (top+pp-y0)/(top-y0) and the parapet itself was a
# zero-thickness lip you could see straight through from above. That stretch is also why the
# record contract could not describe ANY ring starting part-way up a building (worldY =
# vmin + (V-vmin)*yscale only closes when the ring's bottom world Y equals its vmin), which is
# exactly what F1's cantilever needs.
#
# So: body rings now stop at the slab (yscale == 1, UV.y really is metres), and the parapet is
# emitted above them as real capped geometry with a projecting cornice. Buildings whose
# parapet_height() is already 0 (informal / glass / industrial / villa / bare / construction /
# under 2 floors) are numerically unchanged — top + 0.0 was always == top.
func _cap(host, ring: PackedVector2Array, top: float, prm: Dictionary) -> bool:
	var pp: float = prm["pp"]
	var arch := int(prm["arch"])
	var style := int(prm["style"])
	if BuildingForm.parapet_exempt(arch, style, false):
		host._form_exempt("parapet", arch)
		return false
	var want := BuildingForm.wants_parapet(arch, style, pp, false)
	host._form_bump("parapet", arch, want)
	if not want:
		return false
	var form := BuildingForm.parapet_of(prm)
	host._form_bump("para_" + ["lip", "solid", "step"][int(form["variant"])], int(prm["arch"]), true)
	host._add_parapet(ring, top, pp, prm["col"], int(prm["style"]), int(prm["arch"]),
		float(prm["weather"]), form, int(prm.get("mat_crown", 0)))
	return true


# Ring top for the WALL emitter: the slab when a real parapet will be built above it, the old
# stretched lip otherwise. Keeping both keeps every pp == 0 building bit-identical to v19.
func _wall_top(top: float, prm: Dictionary, capped: bool) -> float:
	return top if capped else top + float(prm["pp"])



# RHYTHM & SCALE: the rhythm slot a ring paints with. The BODY slot is the
# building own sampled metrics; the PODIUM slot repeats its storey height and
# widens only the bay module, which is what makes a retail base read as shop
# modules rather than as rooms (RS2-D2).
static func _rh(prm: Dictionary) -> int:
	return int(prm.get("rh_slot", 0))


static func _rh_pod(prm: Dictionary) -> int:
	return int(prm.get("rh_podium_slot", 0))


# Snap a tier top onto the building floor grid. A setback happens AT a slab,
# never halfway up a room, and RS2-D3 depends on every ring boundary landing on
# an exact multiple of the storey height so the absolute-V floor grid stays
# phase-locked all the way up. Never returns a tier shorter than one storey.
static func _snap_floor(y: float, base: float, fh: float, top: float) -> float:
	if fh <= 0.05:
		return y
	var k := maxf(1.0, roundf((y - base) / fh))
	var snapped := base + k * fh
	if snapped > top - fh * 0.5:
		snapped = maxf(base + fh, top - fh)
	return snapped

func _bump(recipe: String) -> void:
	stats[recipe] = int(stats.get(recipe, 0)) + 1


func _bump_tier(mode: String) -> void:
	tier_stats[mode] = int(tier_stats.get(mode, 0)) + 1


func build(host, pts: PackedVector2Array, prm: Dictionary, districts: DhakaDistricts,
		codes: PackedInt32Array, extras: Dictionary) -> Dictionary:
	var h: float = prm["h"]
	var fh: float = prm["fh"]
	var pp: float = prm["pp"]
	var col: Color = prm["col"]
	var style: int = prm["style"]
	var area: float = prm["area"]
	var weather: float = prm["weather"]
	var arch: int = prm["arch"]
	var mass := BuildingKit.mass_for(arch)
	var style_uv2 := Vector2(float(style), weather)

	if mass == BuildingKit.MASS_LANDMARK:
		var custom := LandmarkShells.build(host, pts, prm, codes, extras)
		if not custom.is_empty():
			_bump("landmark_custom")
			return custom

	if mass == BuildingKit.MASS_SKELETON:
		_bump("construction_skeleton")
		host._add_wall_ring(pts, 0.0, h, 0.0, h, col, codes, 64, weather, _rh(prm))
		host._add_building_roof(pts, h, col, style_uv2)
		host._add_roof_extras(pts, h, col, style, area, prm, extras)
		return _result(false, 0.0, false, [[pts, 0.0, h]])
	if mass == BuildingKit.MASS_BARE_TOP:
		_bump("occupied_unfinished_top")
		host._add_wall_ring(pts, 0.0, h - fh, 0.0, h - fh, col, codes, 0, weather, _rh(prm))
		host._add_wall_ring(pts, h - fh, h, h - fh, h, col, codes, 64, weather, _rh(prm))
		host._add_building_roof(pts, h, col, style_uv2)
		host._add_roof_extras(pts, h, col, style, area, prm, extras)
		return _result(false, 0.0, false, [[pts, 0.0, h - fh]])
	if mass == BuildingKit.MASS_INFORMAL_CLUSTER:
		_bump("informal_cluster")
		return _emit_informal_cluster(host, pts, prm, codes, extras)
	if mass == BuildingKit.MASS_COURTYARD:
		_bump("institutional_courtyard")
		return _emit_courtyard(host, pts, prm, codes, extras)
	if mass == BuildingKit.MASS_VILLA:
		_bump("articulated_villa")
		return _emit_villa(host, pts, prm, codes, extras)
	if mass == BuildingKit.MASS_INDUSTRIAL_SHED:
		_bump("industrial_shed")
		host._add_wall_ring(pts, 0.0, h, 0.0, h, col, codes, 0, weather, _rh(prm))
		host._add_building_roof(pts, h, col, style_uv2)
		_emit_roof_monitors(host, pts, h, col, style_uv2, prm)
		host._add_roof_extras(pts, h, col, style, area, prm, extras)
		return _result(false, 0.0, false, [[pts, 0.0, h]])
	if mass == BuildingKit.MASS_SHOPHOUSE:
		_bump("attached_shophouse")
		return _emit_shophouse(host, pts, prm, codes, extras)

	# Podium/tower families: office slabs, curtain-wall towers, affluent apartments, mixed corners
	# and non-custom landmarks. Low office slabs stay a composed prism with mechanical crown.
	var tower := PackedVector2Array()
	var podium_h := 0.0
	var hint: Dictionary = prm["hint"]
	if hint.get("m", "") == "setback":
		podium_h = float(hint["pf"]) * fh if hint.has("pf") else float(hint.get("ph", 3.0 * fh))
		tower = host._tower_inset(pts, float(hint.get("inset", 4.0)), area)
	elif mass == BuildingKit.MASS_PODIUM_APARTMENT:
		podium_h = fh * (1.0 if arch == BuildingKit.ARCH_MIXED_CORNER else 2.0)
		tower = host._tower_inset(pts, 1.4 + float(prm["r10"]) * 1.6, area)
	elif mass == BuildingKit.MASS_STEPPED or (mass == BuildingKit.MASS_TOWER
			and float(prm["floors"]) >= BuildingKit.TOWER_MIN_FLOORS
			and area >= BuildingKit.TOWER_MIN_AREA and pts.size() <= BuildingKit.TOWER_MAX_VERTS):
		podium_h = float(2 + int(float(prm["r11"]) * 2.999)) * fh
		tower = host._tower_inset(pts, 2.0 + float(prm["r10"]) * 2.0, area)

	if tower.size() >= 3 and podium_h < h - fh:
		host._add_wall_ring(pts, 0.0, podium_h, 0.0, podium_h, col, codes, 0, weather, _rh_pod(prm))
		host._add_building_roof(pts, podium_h, col, style_uv2)
		var tower_codes := _codes_for_ring(pts, prm["roles"], tower, prm, false)
		var stepped := mass == BuildingKit.MASS_STEPPED \
			or BuildingKit.wants_stepped(prm, districts.district_dna(prm["d"]))
		var stepped_result := {}
		var tower_capped := false
		if stepped:
			_bump("stepped_tower")
			stepped_result = _emit_stepped(host, tower, podium_h, h, pp, col, style, weather, prm, extras, tower_codes)
		else:
			_bump("podium_tower")
			tower_capped = _emit_tower(host, tower, podium_h, h, pp, col, style, weather, prm, extras, tower_codes)
		# tower ring: with a real parapet (FORM-D1) the walls stop at the slab and yscale is 1;
		# without one the old stretched lip stands and y1 carries the affine slope explicitly.
		var record_rings: Array = [[pts, 0.0, podium_h]]
		if stepped:
			record_rings.append_array(stepped_result["records"])
		else:
			record_rings.append([tower, podium_h, h, _wall_top(h, prm, tower_capped), tower_capped])
		var tower_result := _result(true, podium_h, false, record_rings)
		if stepped:
			# The podium is tier zero for the containment contract. The first tower tier is an
			# aligned inset; only later tiers may deliberately corner-set or quarter-turn.
			var tier_stack: Array = [{"ring": pts, "y0": 0.0, "y1": podium_h,
				"mode": "podium", "yaw_step_deg": 0.0}]
			tier_stack.append_array(stepped_result["tiers"])
			tower_result["tier_stack"] = tier_stack
		return tower_result

	if mass == BuildingKit.MASS_STILT:
		_bump("stilt_apartment")
		var stilt_cap := _cap(host, pts, h, prm)
		host._add_wall_ring(pts, fh, _wall_top(h, prm, stilt_cap), fh, h, col, codes, 0, weather, _rh(prm))
		host._add_building_soffit(pts, fh, col, Vector2(64.0, weather))
		var ccol := Color(col.r * 0.70, col.g * 0.70, col.b * 0.72)
		# columns at every vertex PLUS interval columns along each edge (<= 5.5 m bays): vertex-only
		# support left long straight edges reading as a floating slab (base-contact contract —
		# the plinth's visible seat is the column line, so the column line must cover the edge)
		for vi in pts.size():
			var a := pts[vi]
			var b := pts[(vi + 1) % pts.size()]
			host._add_building_column(a.x, a.y, 0.0, fh, 0.19, ccol, Vector2(64.0, weather))
			var elen := a.distance_to(b)
			var bays := int(floor(elen / 5.5))
			for bi in range(1, bays + 1):
				var t := float(bi) / float(bays + 1)
				var q := a.lerp(b, t)
				host._add_building_column(q.x, q.y, 0.0, fh, 0.17, ccol, Vector2(64.0, weather))
		host._add_building_roof(pts, h, col, style_uv2)
		host._add_roof_extras(pts, h, col, style, area, prm, extras)
		return _result(false, 0.0, true, [[pts, fh, h, _wall_top(h, prm, stilt_cap), stilt_cap]])

	_bump("composed_prism")
	var prism_cap := _cap(host, pts, h, prm)
	host._add_wall_ring(pts, 0.0, _wall_top(h, prm, prism_cap), 0.0, h, col, codes, 0, weather, _rh(prm))
	host._add_building_roof(pts, h, col, style_uv2)
	host._add_roof_extras(pts, h, col, style, area, prm, extras)
	return _result(false, 0.0, false, [[pts, 0.0, h, _wall_top(h, prm, prism_cap), prism_cap]])


# record_rings entry: [ring, vmin, vmax] or [ring, vmin, vmax, y1] where y1 is the ring's TOP
# WORLD Y when it extends past vmax (the parapet V-compression trick). The record writer derives
# the exact affine V->Y slope from it: worldY = vmin + (V - vmin) * yscale. Rings that omit y1
# have y1 == vmax (no stretch). FACADE-GRID CONTRACT: get this right or every CPU mirror
# (window pool omnis, facade kit, alignment audit) drifts on stilt/tower/shell rings.
func _result(has_tower: bool, podium_h: float, stilt: bool, rings: Array) -> Dictionary:
	return {"has_tower": has_tower, "podium_h": podium_h, "is_stilt": stilt,
		"custom_shell": false, "record_rings": rings}


func _codes_for_ring(source: PackedVector2Array, roles: PackedByteArray, ring: PackedVector2Array,
		prm: Dictionary, internal := false) -> PackedInt32Array:
	var rr := BuildingArchitecture.remap_roles(source, roles, ring, internal)
	var codes := PackedInt32Array()
	codes.resize(ring.size())
	for i in ring.size():
		codes[i] = BuildingArchitecture.facade_code(int(prm["style"]), false, false, false,
			rr[i], int(prm["arch"]), false, int(prm.get("mat_fam", 0)), int(prm.get("ctx", 2)))
	return codes


func _emit_tower(host, tower: PackedVector2Array, podium_h: float, h: float, pp: float,
		col: Color, style: int, weather: float, prm: Dictionary, extras: Dictionary,
		tcodes: PackedInt32Array) -> bool:
	var capped := _cap(host, tower, h, prm)
	host._add_wall_ring(tower, podium_h, _wall_top(h, prm, capped), podium_h, h, col, tcodes, 0, weather, _rh(prm))
	host._add_building_roof(tower, h, col, Vector2(float(style), weather))
	host._add_roof_extras(tower, h, col, style, host._area(tower), prm, extras)
	return capped


static func footprint_center(ring: PackedVector2Array) -> Vector2:
	var cross_sum := 0.0
	var weighted := Vector2.ZERO
	for i in ring.size():
		var a := ring[i]
		var b := ring[(i + 1) % ring.size()]
		var cross := a.x * b.y - b.x * a.y
		cross_sum += cross
		weighted += (a + b) * cross
	if absf(cross_sum) > 0.000001:
		return weighted / (3.0 * cross_sum)
	var mean := Vector2.ZERO
	for q in ring:
		mean += q
	return mean / float(maxi(ring.size(), 1))


static func footprint_overhang_area(outer: PackedVector2Array, inner: PackedVector2Array) -> float:
	var inner_area := absf(_polygon_area(inner))
	var covered := 0.0
	for clipped in Geometry2D.intersect_polygons(inner, outer):
		covered += absf(_polygon_area(clipped))
	return maxf(0.0, inner_area - covered)


static func footprint_contains(outer: PackedVector2Array, inner: PackedVector2Array,
		area_epsilon := CONTAINMENT_AREA_EPS) -> bool:
	if outer.size() < 3 or inner.size() < 3:
		return false
	# Area intersection catches a child edge crossing a concave notch even when every child
	# vertex happens to lie inside. The tiny scale-relative allowance is only clipper noise.
	var inner_area := absf(_polygon_area(inner))
	return footprint_overhang_area(outer, inner) <= maxf(area_epsilon, inner_area * 0.000001)


static func _polygon_area(ring: PackedVector2Array) -> float:
	var area := 0.0
	for i in ring.size():
		var a := ring[i]
		var b := ring[(i + 1) % ring.size()]
		area += a.x * b.y - b.x * a.y
	return area * 0.5


func _rotate_tier(ring: PackedVector2Array, pivot: Vector2, radians: float) -> PackedVector2Array:
	var rotated := PackedVector2Array()
	for q in ring:
		rotated.push_back(pivot + (q - pivot).rotated(radians))
	return rotated


func _translate_tier(ring: PackedVector2Array, offset: Vector2) -> PackedVector2Array:
	var shifted := PackedVector2Array()
	for q in ring:
		shifted.push_back(q + offset)
	return shifted


func _corner_set_tier(parent: PackedVector2Array, aligned: PackedVector2Array,
		direction: Vector2, requested_shift: float) -> PackedVector2Array:
	var parent_center := footprint_center(parent)
	var low := 0.0
	var high := requested_shift
	for _iteration in 14:
		var distance := (low + high) * 0.5
		var candidate := _translate_tier(aligned, direction * distance)
		var drift := parent_center.distance_to(footprint_center(candidate))
		if drift <= MAX_TIER_CENTER_DRIFT and footprint_contains(parent, candidate):
			low = distance
		else:
			high = distance
	return _translate_tier(aligned, direction * low)


func _designed_next_tier(host, parent: PackedVector2Array, inset: float,
		prm: Dictionary, step_index: int) -> Dictionary:
	var aligned: PackedVector2Array = host._tower_inset(parent, inset, host._area(parent))
	if aligned.size() < 3 or not footprint_contains(parent, aligned):
		return {}
	var selector := fposmod(float(prm["rk"]) * 1.6180339 + float(prm["r10"]) * 0.47
		+ float(prm["r11"]) * 0.29 + float(step_index) * 0.381966, 1.0)
	# Quarter turns are the only yaw variation. They are accepted only after the exact rotated
	# polygon passes the same containment test as an aligned tier.
	if selector >= 0.72:
		var turn_sign := -1.0 if fposmod(selector * 13.0 + float(prm["rk"]), 1.0) < 0.5 else 1.0
		var turned := _rotate_tier(aligned, footprint_center(aligned), turn_sign * PI * 0.5)
		if footprint_center(parent).distance_to(footprint_center(turned)) <= MAX_TIER_CENTER_DRIFT \
				and footprint_contains(parent, turned):
			_bump_tier("quarter_turn")
			return {"ring": turned, "mode": "quarter_turn", "yaw_step_deg": turn_sign * 90.0}
	# A corner-set tier keeps the parent's yaw and moves toward one deterministic corner. The
	# binary search stops at the first containment/3 m drift limit, so it cannot slide off-center.
	if selector >= 0.30:
		var frame := _frame(parent)
		var corner_roll := int(floor(fposmod(float(prm["rk"]) * 7.13
			+ float(prm["r11"]) * 3.17 + float(step_index) * 0.73, 1.0) * 4.0))
		var su := -1.0 if (corner_roll & 1) == 0 else 1.0
		var sv := -1.0 if (corner_roll & 2) == 0 else 1.0
		var direction := ((frame["d"] as Vector2) * su + (frame["p"] as Vector2) * sv).normalized()
		var corner := _corner_set_tier(parent, aligned, direction, minf(2.6, inset * 0.9))
		if footprint_center(corner).distance_to(footprint_center(aligned)) > 0.15:
			_bump_tier("corner_set")
			return {"ring": corner, "mode": "corner_set", "yaw_step_deg": 0.0}
	_bump_tier("aligned")
	return {"ring": aligned, "mode": "aligned", "yaw_step_deg": 0.0}


func _emit_stepped(host, base_tower: PackedVector2Array, podium_h: float, h: float, pp: float,
		col: Color, style: int, weather: float, prm: Dictionary, extras: Dictionary,
		base_codes: PackedInt32Array) -> Dictionary:
	var steps: int = mini(2 + (1 if float(prm["r11"]) > 0.5 else 0), MAX_STEPS)
	var style_uv2 := Vector2(float(style), weather)
	var ring := base_tower
	var codes := base_codes
	var y0 := podium_h
	var tier_stack: Array = []
	var records: Array = []
	var mode := "aligned"
	var yaw_step_deg := 0.0
	_bump_tier(mode)
	for s in range(steps):
		var last := s == steps - 1
		var next_result := {}
		if not last:
			next_result = _designed_next_tier(host, ring,
				1.8 + float(prm["r10"]) * 1.35, prm, s)
		var next: PackedVector2Array = next_result.get("ring", PackedVector2Array())
		var crown := last or next.size() < 3
		# FORM-D1: the crown tier's parapet is real geometry above the slab, so the crown ring
		# stops at h and its yscale is 1 like every other tier. Uncapped stock keeps the old lip.
		var crown_cap := _cap(host, ring, h, prm) if crown else false
		# RS2-D3: a setback lands ON a floor slab. The even division below can put a
		# tier top anywhere inside a storey, which under a per-building storey height
		# would paint a sliced window row at every setback line in the city, so the
		# tier top is snapped onto the building own floor grid.
		var y1: float = _wall_top(h, prm, crown_cap) if crown \
			else _snap_floor(podium_h + (h - podium_h) * float(s + 1) / float(steps),
				podium_h, float(prm["fh"]), h)
		tier_stack.append({"ring": ring, "y0": y0, "y1": y1,
			"mode": mode, "yaw_step_deg": yaw_step_deg})
		if crown:
			records.append([ring, y0, h, y1, crown_cap])
		else:
			records.append([ring, y0, y1])
		host._add_wall_ring(ring, y0, y1, y0, h if crown else y1, col, codes, 0, weather, _rh(prm))
		host._add_building_roof(ring, minf(y1, h), col, style_uv2)
		if crown:
			host._add_roof_extras(ring, h, col, style, host._area(ring), prm, extras)
			return {"tiers": tier_stack, "records": records}
		codes = _codes_for_ring(base_tower, BuildingArchitecture.remap_roles(prm["pts"], prm["roles"], base_tower),
			next, prm, false)
		ring = next
		mode = String(next_result["mode"])
		yaw_step_deg = float(next_result["yaw_step_deg"])
		y0 = y1
	return {"tiers": tier_stack, "records": records}


func _emit_shophouse(host, pts: PackedVector2Array, prm: Dictionary, codes: PackedInt32Array,
		extras: Dictionary) -> Dictionary:
	var h: float = prm["h"]
	var fh: float = prm["fh"]
	var col: Color = prm["col"]
	var weather: float = prm["weather"]
	var style: int = prm["style"]
	var upper := PackedVector2Array()
	if float(prm["floors"]) >= 3.0 and float(prm["r10"]) < 0.62:
		upper = host._tower_inset(pts, 0.45 + float(prm["r11"]) * 0.55, float(prm["area"]))
	if upper.size() >= 3:
		var body_h := h - fh
		host._add_wall_ring(pts, 0.0, body_h, 0.0, body_h, col, codes, 0, weather, _rh(prm))
		host._add_building_roof(pts, body_h, col, Vector2(float(style), weather))
		var ucodes := _codes_for_ring(pts, prm["roles"], upper, prm, false)
		var up_cap := _cap(host, upper, h, prm)
		host._add_wall_ring(upper, body_h, _wall_top(h, prm, up_cap), body_h, h, col, ucodes, 0, weather, _rh(prm))
		host._add_building_roof(upper, h, col, Vector2(float(style), weather))
		host._add_roof_extras(upper, h, col, style, host._area(upper), prm, extras)
		return _result(false, 0.0, false,
			[[pts, 0.0, body_h], [upper, body_h, h, _wall_top(h, prm, up_cap), up_cap]])
	var sh_cap := _cap(host, pts, h, prm)
	host._add_wall_ring(pts, 0.0, _wall_top(h, prm, sh_cap), 0.0, h, col, codes, 0, weather, _rh(prm))
	host._add_building_roof(pts, h, col, Vector2(float(style), weather))
	host._add_roof_extras(pts, h, col, style, float(prm["area"]), prm, extras)
	return _result(false, 0.0, false, [[pts, 0.0, h, _wall_top(h, prm, sh_cap), sh_cap]])


func _emit_villa(host, pts: PackedVector2Array, prm: Dictionary, codes: PackedInt32Array,
		extras: Dictionary) -> Dictionary:
	var h: float = prm["h"]
	var fh: float = prm["fh"]
	var col: Color = prm["col"]
	var weather: float = prm["weather"]
	var style: int = prm["style"]
	var roof_ring := pts
	var record_rings := [[pts, 0.0, h]]
	if h > fh * 1.6:
		var upper: PackedVector2Array = host._tower_inset(pts, 0.8 + float(prm["r10"]) * 0.65, float(prm["area"]))
		if upper.size() >= 3:
			host._add_wall_ring(pts, 0.0, fh, 0.0, fh, col, codes, 0, weather, _rh(prm))
			host._add_building_roof(pts, fh, col, Vector2(float(style), weather))
			var ucodes := _codes_for_ring(pts, prm["roles"], upper, prm, false)
			host._add_wall_ring(upper, fh, h, fh, h, col, ucodes, 0, weather, _rh(prm))
			roof_ring = upper
			record_rings = [[pts, 0.0, fh], [upper, fh, h]]
		else:
			host._add_wall_ring(pts, 0.0, h, 0.0, h, col, codes, 0, weather, _rh(prm))
	else:
		host._add_wall_ring(pts, 0.0, h, 0.0, h, col, codes, 0, weather, _rh(prm))
	if not host._add_gable_roof(roof_ring, h, 1.2 + float(prm["rk"]) * 0.9, col,
			Vector2(float(style), weather)):
		host._add_building_roof(roof_ring, h, col, Vector2(float(style), weather))
	host._add_roof_extras(roof_ring, h, col, style, host._area(roof_ring), prm, extras)
	return _result(false, 0.0, false, record_rings)


func _emit_courtyard(host, pts: PackedVector2Array, prm: Dictionary, codes: PackedInt32Array,
		extras: Dictionary) -> Dictionary:
	var wings := _courtyard_wings(pts)
	var ch: float = prm["h"]
	if wings.size() < 3 or float(prm["area"]) < 360.0:
		var court_cap := _cap(host, pts, ch, prm)
		host._add_wall_ring(pts, 0.0, _wall_top(ch, prm, court_cap), 0.0, ch,
			prm["col"], codes, 0, float(prm["weather"]), _rh(prm))
		host._add_building_roof(pts, ch, prm["col"],
			Vector2(float(prm["style"]), float(prm["weather"])))
		host._add_roof_extras(pts, ch, prm["col"], int(prm["style"]),
			float(prm["area"]), prm, extras)
		return _result(false, 0.0, false,
			[[pts, 0.0, ch, _wall_top(ch, prm, court_cap), court_cap]])
	var rings := []
	for wi in wings.size():
		var wing: PackedVector2Array = wings[wi]
		var wcode := _codes_for_ring(pts, prm["roles"], wing, prm, true)
		# each wing is its own flat-roofed block, so each wears its own capped parapet
		var wing_cap := _cap(host, wing, ch, prm)
		host._add_wall_ring(wing, 0.0, _wall_top(ch, prm, wing_cap), 0.0, ch,
			prm["col"], wcode, 0, float(prm["weather"]), _rh(prm))
		host._add_building_roof(wing, ch, prm["col"],
			Vector2(float(prm["style"]), float(prm["weather"])))
		rings.append([wing, 0.0, ch, _wall_top(ch, prm, wing_cap), wing_cap])
	host._add_roof_extras(wings[0], float(prm["h"]), prm["col"], int(prm["style"]),
		host._area(wings[0]), prm, extras)
	return _result(false, 0.0, false, rings)


func _emit_informal_cluster(host, pts: PackedVector2Array, prm: Dictionary,
		codes: PackedInt32Array, extras: Dictionary) -> Dictionary:
	var cells := _cluster_cells(pts, float(prm["area"]))
	if cells.size() < 2:
		host._add_wall_ring(pts, 0.0, float(prm["h"]), 0.0, float(prm["h"]), prm["col"], codes, 0,
			float(prm["weather"]), _rh(prm))
		host._add_building_roof(pts, float(prm["h"]), prm["col"],
			Vector2(float(prm["style"]), float(prm["weather"])))
		host._add_roof_extras(pts, float(prm["h"]), prm["col"], int(prm["style"]),
			float(prm["area"]), prm, extras)
		return _result(false, 0.0, false, [[pts, 0.0, float(prm["h"])]])
	var rings := []
	for ci in cells.size():
		var cell: PackedVector2Array = cells[ci]
		var ch := float(prm["h"]) * (0.72 + 0.34 * fposmod(float(ci) * 0.37 + float(prm["rk"]), 1.0))
		var ccodes := _codes_for_ring(pts, prm["roles"], cell, prm, true)
		host._add_wall_ring(cell, 0.0, ch, 0.0, ch, prm["col"], ccodes, 0, float(prm["weather"]), _rh(prm))
		host._add_building_roof(cell, ch, prm["col"], Vector2(float(prm["style"]), float(prm["weather"])))
		rings.append([cell, 0.0, ch])
		if ci == 0:
			host._add_roof_extras(cell, ch, prm["col"], int(prm["style"]), host._area(cell), prm, extras)
	return _result(false, 0.0, false, rings)


func _frame(pts: PackedVector2Array) -> Dictionary:
	var best := 0
	var best_l := -1.0
	for i in pts.size():
		var l := pts[i].distance_squared_to(pts[(i + 1) % pts.size()])
		if l > best_l:
			best_l = l
			best = i
	var d := (pts[(best + 1) % pts.size()] - pts[best]).normalized()
	var p := Vector2(-d.y, d.x)
	var u0 := INF
	var u1 := -INF
	var v0 := INF
	var v1 := -INF
	for q in pts:
		u0 = minf(u0, q.dot(d)); u1 = maxf(u1, q.dot(d))
		v0 = minf(v0, q.dot(p)); v1 = maxf(v1, q.dot(p))
	return {"d": d, "p": p, "u0": u0, "u1": u1, "v0": v0, "v1": v1}


func _rect(d: Vector2, p: Vector2, u: float, v: float, hu: float, hv: float) -> PackedVector2Array:
	var c := d * u + p * v
	return PackedVector2Array([c - d * hu - p * hv, c + d * hu - p * hv,
		c + d * hu + p * hv, c - d * hu + p * hv])


func _inside(poly: PackedVector2Array, outer: PackedVector2Array) -> bool:
	for p in poly:
		if not Geometry2D.is_point_in_polygon(p, outer):
			return false
	return true


func _courtyard_wings(pts: PackedVector2Array) -> Array:
	var f := _frame(pts)
	var w := float(f["u1"]) - float(f["u0"])
	var dep := float(f["v1"]) - float(f["v0"])
	if w < 13.0 or dep < 12.0:
		return []
	var t := clampf(minf(w, dep) * 0.20, 2.8, 5.2)
	var um := (float(f["u0"]) + float(f["u1"])) * 0.5
	var vm := (float(f["v0"]) + float(f["v1"])) * 0.5
	var d: Vector2 = f["d"]
	var p: Vector2 = f["p"]
	var wings := [
		_rect(d, p, um, float(f["v1"]) - t * 0.5 - 0.2, w * 0.5 - 0.35, t * 0.5),
		_rect(d, p, float(f["u0"]) + t * 0.5 + 0.2, vm - t * 0.22, t * 0.5, dep * 0.5 - t * 0.58),
		_rect(d, p, float(f["u1"]) - t * 0.5 - 0.2, vm - t * 0.22, t * 0.5, dep * 0.5 - t * 0.58),
	]
	for wing in wings:
		if not _inside(wing, pts):
			return []
	return wings


func _cluster_cells(pts: PackedVector2Array, area: float) -> Array:
	if area < 42.0:
		return []
	var f := _frame(pts)
	var w := float(f["u1"]) - float(f["u0"])
	var dep := float(f["v1"]) - float(f["v0"])
	var cols := clampi(int(w / 5.5), 1, 3)
	var rows := clampi(int(dep / 5.0), 1, 3)
	if cols * rows < 2:
		return []
	var gap := 0.32
	var cw := w / float(cols)
	var ch := dep / float(rows)
	var cells := []
	for iz in rows:
		for ix in cols:
			var u := float(f["u0"]) + (float(ix) + 0.5) * cw
			var v := float(f["v0"]) + (float(iz) + 0.5) * ch
			var cell := _rect(f["d"], f["p"], u, v, cw * 0.5 - gap, ch * 0.5 - gap)
			if _inside(cell, pts):
				cells.append(cell)
	return cells


func _emit_roof_monitors(host, pts: PackedVector2Array, h: float, col: Color, uv2: Vector2,
		prm: Dictionary) -> void:
	if float(prm["area"]) < 180.0:
		return
	var f := _frame(pts)
	var d: Vector2 = f["d"]
	var p: Vector2 = f["p"]
	var w := float(f["u1"]) - float(f["u0"])
	var dep := float(f["v1"]) - float(f["v0"])
	var count := clampi(int(dep / 8.0), 2, 5)
	var u := (float(f["u0"]) + float(f["u1"])) * 0.5
	for i in count:
		var v := lerpf(float(f["v0"]) + dep * 0.22, float(f["v1"]) - dep * 0.22,
			float(i) / float(maxi(count - 1, 1)))
		var c := d * u + p * v
		host._add_roof_box(c, maxf(1.2, w * 0.32), 0.55, h, 0.72, col, uv2, true, d.angle())
