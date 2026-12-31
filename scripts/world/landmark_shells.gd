# TAKAVERSE — bespoke procedural landmark shells. A successful build here bypasses the generic
# massing/facade route while still writing into the same merged chunk mesh.
class_name LandmarkShells
extends RefCounted


static func build(host, pts: PackedVector2Array, prm: Dictionary, codes: PackedInt32Array,
		extras: Dictionary) -> Dictionary:
	var shell := String((prm.get("hint", {}) as Dictionary).get("shell", ""))
	match shell:
		"baitul_mukarram":
			return _baitul_mukarram(host, pts, prm, codes, extras)
		"grand_mosque":
			return _grand_mosque(host, pts, prm, codes, extras)
		"star_mosque":
			return _star_mosque(host, pts, prm, codes, extras)
		"market":
			return _market_block(host, pts, prm, codes, extras)
		"palace":
			return _palace(host, pts, prm, codes, extras)
		"mansion":
			return _mansion(host, pts, prm, codes, extras)
	return {}


# --- identity-layer analog shells (inspired-by kits, not replicas) --------------------------
# All emit through the host's merged-mesh wall/roof/dome emitters with the same facade-code
# contract; windows on hall/floor rings light via the normal chain automatically.


static func _shellify(codes: PackedInt32Array) -> PackedInt32Array:
	var out := codes.duplicate()
	for i in out.size():
		out[i] |= BuildingArchitecture.CUSTOM_SHELL_BIT
	return out


static func _ring_codes(source: PackedVector2Array, prm: Dictionary, ring: PackedVector2Array,
		style: int, custom := true) -> PackedInt32Array:
	var roles: PackedByteArray = BuildingArchitecture.remap_roles(source, prm["roles"], ring)
	var out := PackedInt32Array()
	out.resize(ring.size())
	for i in ring.size():
		out[i] = BuildingArchitecture.facade_code(style, false, false, false, roles[i],
			BuildingKit.ARCH_LANDMARK, custom, int(prm.get("mat_fam", 0)))
	return out


# Grand district mosque: low arcade perimeter, tall prayer hall, big dome, twin minarets.
static func _grand_mosque(host, pts: PackedVector2Array, prm: Dictionary,
		codes: PackedInt32Array, extras: Dictionary) -> Dictionary:
	var h := float(prm["h"])
	var col: Color = prm["col"]
	var weather := float(prm["weather"])
	var style := int(prm["style"])
	var uv2 := Vector2(float(style), weather)
	host._add_wall_ring(pts, 0.0, 2.6, 0.0, 2.6, col, _shellify(codes), 0, weather, int(prm.get("rh_slot", 0)))
	host._add_building_roof(pts, 2.6, col, uv2)
	var hall: PackedVector2Array = host._tower_inset(pts, 2.1, float(prm["area"]))
	if hall.size() < 3:
		hall = pts
	host._add_wall_ring(hall, 0.0, h, 0.0, h, col, _ring_codes(pts, prm, hall, style), 0, weather, int(prm.get("rh_slot", 0)))
	host._add_building_roof(hall, h, col, uv2)
	var ob: Dictionary = host._obb_of(hall)
	var c: Vector2 = ob["c"]
	if not Geometry2D.is_point_in_polygon(c, hall):
		c = hall[0]
	var r := clampf(minf(float(ob["w"]), float(ob["dep"])) * 0.32, 2.0, 4.6)
	host._add_mosque_dome(c, r, h + 0.15, col, style, weather)
	var mh: float = h + clampf(h * 1.05, 7.0, 14.0)
	for corner in [[float(ob["u1"]) - 1.1, float(ob["v1"]) - 1.1],
			[float(ob["u0"]) + 1.1, float(ob["v1"]) - 1.1]]:
		var mp: Vector2 = (ob["d"] as Vector2) * float(corner[0]) + (ob["p"] as Vector2) * float(corner[1])
		if Geometry2D.is_point_in_polygon(mp, hall):
			host._add_minaret(mp.x, mp.y, mh, col, style, weather)
	return {"has_tower": true, "podium_h": 2.6, "is_stilt": false, "custom_shell": true,
		"record_rings": [[hall, 0.0, h]]}


# Heritage ornamented mosque: prayer hall + main dome + flanking small domes + one minaret.
static func _star_mosque(host, pts: PackedVector2Array, prm: Dictionary,
		codes: PackedInt32Array, extras: Dictionary) -> Dictionary:
	var h := float(prm["h"])
	var col: Color = prm["col"]
	var weather := float(prm["weather"])
	var style := int(prm["style"])
	var uv2 := Vector2(float(style), weather)
	host._add_wall_ring(pts, 0.0, h, 0.0, h, col, _shellify(codes), 0, weather, int(prm.get("rh_slot", 0)))
	host._add_building_roof(pts, h, col, uv2)
	var ob: Dictionary = host._obb_of(pts)
	var c: Vector2 = ob["c"]
	if not Geometry2D.is_point_in_polygon(c, pts):
		c = pts[0]
	var r := clampf(minf(float(ob["w"]), float(ob["dep"])) * 0.28, 1.4, 3.2)
	host._add_mosque_dome(c, r, h + 0.12, col, style, weather)
	# flanking small domes along the long axis (the multi-dome heritage silhouette)
	for s in [-1.0, 1.0]:
		var sc: Vector2 = c + (ob["d"] as Vector2) * s * clampf(float(ob["w"]) * 0.27, r + 0.8, 6.0)
		if Geometry2D.is_point_in_polygon(sc, pts):
			host._add_mosque_dome(sc, r * 0.55, h + 0.12, col, style, weather)
	var mp: Vector2 = (ob["d"] as Vector2) * (float(ob["u1"]) - 0.9) \
		+ (ob["p"] as Vector2) * (float(ob["v0"]) + 0.9)
	if Geometry2D.is_point_in_polygon(mp, pts):
		host._add_minaret(mp.x, mp.y, h + clampf(h * 0.9, 4.5, 9.0), col, style, weather)
	return {"has_tower": false, "podium_h": 0.0, "is_stilt": false, "custom_shell": true,
		"record_rings": [[pts, 0.0, h]]}


# Market complex: two tall commercial floors, full-perimeter shopfronts on street edges,
# arcade canopy band, service roofscape. Walls stay NON-shell so the normal commercial facade
# (shutters, signage band, lit interiors) renders — the analog is the massing + programme.
static func _market_block(host, pts: PackedVector2Array, prm: Dictionary,
		codes: PackedInt32Array, extras: Dictionary) -> Dictionary:
	var col: Color = prm["col"]
	var weather := float(prm["weather"])
	var style := int(prm["style"])
	var uv2 := Vector2(float(style), weather)
	var fh := 4.8
	var h := fh * 2.0
	var mcodes := codes.duplicate()
	for i in mcodes.size():
		var role := BuildingArchitecture.role_from_code(mcodes[i])
		var street := (mcodes[i] & 16) != 0
		mcodes[i] = BuildingArchitecture.facade_code(style, street, street, false, role,
			BuildingKit.ARCH_MOTIJHEEL_SLAB)
	host._add_wall_ring(pts, 0.0, h, 0.0, h, col, mcodes, 0, weather, int(prm.get("rh_slot", 0)))
	host._add_building_roof(pts, h, col, uv2)
	host._add_roof_extras(pts, h, col, style, float(prm["area"]), prm, extras)
	var ob: Dictionary = host._obb_of(pts)
	# roof monitors give the wholesale-shed silhouette on big footprints
	if float(prm["area"]) >= 420.0:
		var cnt := clampi(int(float(ob["dep"]) / 9.0), 2, 5)
		for i in cnt:
			var v := lerpf(float(ob["v0"]) + float(ob["dep"]) * 0.2,
				float(ob["v1"]) - float(ob["dep"]) * 0.2, float(i) / float(maxi(cnt - 1, 1)))
			var bc: Vector2 = (ob["d"] as Vector2) * ((float(ob["u0"]) + float(ob["u1"])) * 0.5) \
				+ (ob["p"] as Vector2) * v
			if Geometry2D.is_point_in_polygon(bc, pts):
				host._add_roof_box(bc, maxf(1.4, float(ob["w"]) * 0.3), 0.6, h, 0.8, col, uv2,
					true, (ob["d"] as Vector2).angle())
	return {"has_tower": false, "podium_h": 0.0, "is_stilt": false, "custom_shell": true,
		"record_rings": [[pts, 0.0, h]]}


# Riverfront palace analog: raised plinth, two grand floors, central cupola dome + corner
# pavilions — the pink-palace silhouette without copying the protected design.
static func _palace(host, pts: PackedVector2Array, prm: Dictionary,
		codes: PackedInt32Array, extras: Dictionary) -> Dictionary:
	var h := float(prm["h"])
	var col: Color = prm["col"]
	var weather := float(prm["weather"])
	var style := int(prm["style"])
	var uv2 := Vector2(float(style), weather)
	host._add_wall_ring(pts, 0.0, 1.3, 0.0, 1.3, col.darkened(0.18), _shellify(codes), 0, weather, int(prm.get("rh_slot", 0)))
	host._add_building_roof(pts, 1.3, col.darkened(0.18), uv2)
	var body: PackedVector2Array = host._tower_inset(pts, 0.9, float(prm["area"]))
	if body.size() < 3:
		body = pts
	host._add_wall_ring(body, 1.3, h, 1.3, h, col, _ring_codes(pts, prm, body, style), 0, weather, int(prm.get("rh_slot", 0)))
	host._add_building_roof(body, h, col, uv2)
	var ob: Dictionary = host._obb_of(body)
	var c: Vector2 = ob["c"]
	if Geometry2D.is_point_in_polygon(c, body):
		host._add_mosque_dome(c, clampf(minf(float(ob["w"]), float(ob["dep"])) * 0.2, 1.2, 2.6),
			h + 0.1, col, style, weather)
	for corner in [[float(ob["u0"]) + 1.2, float(ob["v0"]) + 1.2],
			[float(ob["u1"]) - 1.2, float(ob["v0"]) + 1.2],
			[float(ob["u0"]) + 1.2, float(ob["v1"]) - 1.2],
			[float(ob["u1"]) - 1.2, float(ob["v1"]) - 1.2]]:
		var pc: Vector2 = (ob["d"] as Vector2) * float(corner[0]) + (ob["p"] as Vector2) * float(corner[1])
		if Geometry2D.is_point_in_polygon(pc, body):
			host._add_roof_box(pc, 1.0, 1.0, h, 1.5, col, uv2, true, (ob["d"] as Vector2).angle())
	return {"has_tower": false, "podium_h": 1.3, "is_stilt": false, "custom_shell": true,
		"record_rings": [[body, 1.3, h]]}


# Decayed zamindari mansion analog: two aged floors, deep parapet, roof pavilion.
static func _mansion(host, pts: PackedVector2Array, prm: Dictionary,
		codes: PackedInt32Array, extras: Dictionary) -> Dictionary:
	var h := float(prm["h"])
	var col: Color = prm["col"]
	var weather := float(prm["weather"])
	var style := int(prm["style"])
	var uv2 := Vector2(float(style), weather)
	host._add_wall_ring(pts, 0.0, h + 0.9, 0.0, h, col, _shellify(codes), 0, weather, int(prm.get("rh_slot", 0)))
	host._add_building_roof(pts, h, col, uv2)
	var ob: Dictionary = host._obb_of(pts)
	var c: Vector2 = ob["c"]
	if Geometry2D.is_point_in_polygon(c, pts):
		host._add_roof_box(c, clampf(float(ob["w"]) * 0.18, 1.2, 2.6),
			clampf(float(ob["dep"]) * 0.18, 1.2, 2.6), h, 2.0, col, uv2, false,
			(ob["d"] as Vector2).angle())
	host._add_roof_extras(pts, h, col, style, float(prm["area"]), prm, extras)
	return {"has_tower": false, "podium_h": 0.0, "is_stilt": false, "custom_shell": true,
		"record_rings": [[pts, 0.0, h, h + 0.9]]}


static func _baitul_mukarram(host, pts: PackedVector2Array, prm: Dictionary,
		codes: PackedInt32Array, extras: Dictionary) -> Dictionary:
	var h := float(prm["h"])
	var col: Color = prm["col"]
	var weather := float(prm["weather"])
	var style := int(prm["style"])
	var ph := float((prm["hint"] as Dictionary).get("ph", 4.5))
	var shell_codes := codes.duplicate()
	for i in shell_codes.size():
		shell_codes[i] |= BuildingArchitecture.CUSTOM_SHELL_BIT
	# Low perimeter arcade/courtyard base, followed by the characteristic monumental white cube.
	host._add_wall_ring(pts, 0.0, ph, 0.0, ph, col, shell_codes, 0, weather, int(prm.get("rh_slot", 0)))
	host._add_building_roof(pts, ph, col, Vector2(float(style), weather))
	var cube: PackedVector2Array = host._tower_inset(pts, float((prm["hint"] as Dictionary).get("inset", 7.0)),
		float(prm["area"]))
	if cube.size() < 3:
		cube = pts
	var roles: PackedByteArray = BuildingArchitecture.remap_roles(pts, prm["roles"], cube)
	var ccodes := PackedInt32Array()
	ccodes.resize(cube.size())
	for i in cube.size():
		ccodes[i] = BuildingArchitecture.facade_code(style, false, false, false, roles[i],
			BuildingKit.ARCH_LANDMARK, true)
	host._add_wall_ring(cube, ph, h + 1.15, ph, h, col, ccodes, 0, weather, int(prm.get("rh_slot", 0)))
	host._add_building_roof(cube, h, col, Vector2(float(style), weather))
	# (cube ring record below carries y1 = h + 1.15 — the affine V->Y contract)
	# A broad raised prayer-hall crown breaks the generic flat parapet and remains legible at the
	# 160 m acceptance camera without a hand-authored asset.
	var cen := Vector2.ZERO
	for p in cube:
		cen += p
	cen /= float(cube.size())
	host._add_roof_box(cen, 3.8, 3.8, h, 2.2, col, Vector2(float(style), weather), true)
	return {"has_tower": true, "podium_h": ph, "is_stilt": false,
		"custom_shell": true, "record_rings": [[pts, 0.0, ph], [cube, ph, h, h + 1.15]]}
