# TAKAVERSE — compact architectural semantics shared by the build, facade shader mirrors and
# near-field kits. This is policy/data only: it creates no nodes and adds no draw calls.
class_name BuildingArchitecture
extends RefCounted

enum EdgeRole {
	PRIMARY,
	SECONDARY,
	PARTY,
	REAR_SERVICE,
	COURTYARD,
}

# Facade UV2.x layout. The original low seven bits are preserved verbatim; role/archetype live
# above them and remain exact in float32. Bit 15 is reserved for bespoke landmark shells.
const ROLE_SHIFT := 7
const ROLE_MASK := 7
const ARCH_SHIFT := 10
const ARCH_MASK := 31
const CUSTOM_SHELL_BIT := 32768

const ROLE_NAMES := ["primary", "secondary", "party", "rear_service", "courtyard"]


# MATERIAL MIX (MM-D3): bits 16-19 carry the building's material FAMILY, resolved once
# on the CPU by BuildingMaterial. The decoded integer therefore reaches 1,048,575, where
# a float32 ULP is 0.0625 — an 8x margin against the +-0.5 that `int(round(v_style.x))`
# in the shader tolerates, and 16x the +-1-ULP varying wobble that once fizzed whole
# walls. UV2.x is uncompressed 2xfloat32 (main.gd _make_mesh passes no ARRAY_FLAG), so
# integers stay exact to 2^24.
const FAMILY_SHIFT := 16
const FAMILY_MASK := 15

# BASE-BAND (BB-D1): bits 20-21 carry the shop commercial CONTEXT (land-value band 0-3),
# so building_facade.gdshader resolves the SAME shop type per 2.7 m module that the CPU
# dressing streams do. Max decoded UV2.x integer is now 4,194,303 — a float32 ULP of 0.5,
# exactly what `int(round(v_style.x))` tolerates, and UV2.x is uncompressed so integers
# stay exact to 2^24 (4x margin). This is the last channel in UV2.x.
const SHOP_CTX_SHIFT := 20
const SHOP_CTX_MASK := 3


static func facade_code(style: int, shops: bool, street: bool, posters: bool,
		role: int, archetype: int, custom_shell := false, family := 0, shop_ctx := 0) -> int:
	var code := style & 7
	if shops:
		code |= 8
	if street:
		code |= 16
	if posters:
		code |= 32
	code |= (role & ROLE_MASK) << ROLE_SHIFT
	code |= (archetype & ARCH_MASK) << ARCH_SHIFT
	if custom_shell:
		code |= CUSTOM_SHELL_BIT
	code |= (family & FAMILY_MASK) << FAMILY_SHIFT
	code |= (shop_ctx & SHOP_CTX_MASK) << SHOP_CTX_SHIFT
	return code


static func family_from_code(code: int) -> int:
	return (code >> FAMILY_SHIFT) & FAMILY_MASK


static func role_from_code(code: int) -> int:
	return (code >> ROLE_SHIFT) & ROLE_MASK


static func archetype_from_code(code: int) -> int:
	return (code >> ARCH_SHIFT) & ARCH_MASK


static func role_name(role: int) -> String:
	return ROLE_NAMES[role] if role >= 0 and role < ROLE_NAMES.size() else "unknown"


# Primary/secondary walls retain the full programme. Party walls are deliberately blank; rear
# walls get sparse utility openings; courtyard walls retain most residential openings. This exact
# integer rule is mirrored in building_facade.gdshader and FacadeGrid — no new hash salt is used.
static func opening_allowed(role: int, bay: int, flr: int, seed_q: int) -> bool:
	var key := absi(bay * 5 + flr * 3 + seed_q)
	match role:
		EdgeRole.PARTY:
			return false
		EdgeRole.REAR_SERVICE:
			return key % 3 == 0
		EdgeRole.COURTYARD:
			return key % 4 != 0
	return true


# Classify one real footprint after road-facing candidates have been found. The result is compact,
# deterministic, and does not require a citywide neighbour graph. Dense attached archetypes use
# perpendicular side edges as party walls; the opposite parallel edge becomes rear/service;
# re-entrant edges and institutional inner faces become courtyard walls.
static func classify_edges(pts: PackedVector2Array, street_mask: PackedByteArray, roads: Array,
		flip: float, prm: Dictionary) -> PackedByteArray:
	var n := pts.size()
	var roles := PackedByteArray()
	roles.resize(n)
	roles.fill(EdgeRole.REAR_SERVICE)
	if n == 0:
		return roles

	var primary := -1
	var primary_dist := INF
	for k in n:
		if not street_mask.is_empty() and street_mask[k] == 1:
			var dist := float((roads[k] as Dictionary).get("dist_edge", INF))
			if dist < primary_dist:
				primary_dist = dist
				primary = k
	if primary < 0:
		var best_len := -1.0
		for k in n:
			var l := pts[k].distance_squared_to(pts[(k + 1) % n])
			if l > best_len:
				best_len = l
				primary = k
	roles[primary] = EdgeRole.PRIMARY
	for k in n:
		if k != primary and not street_mask.is_empty() and street_mask[k] == 1:
			roles[k] = EdgeRole.SECONDARY

	var pe := pts[(primary + 1) % n] - pts[primary]
	var pd := pe.normalized()
	var pout := Vector2(pe.y, -pe.x).normalized() * flip
	var density := float(prm.get("density", 0.62))
	var arch := int(prm.get("arch", 0))
	var attached := arch == BuildingKit.ARCH_OLD_SHOPHOUSE \
		or arch == BuildingKit.ARCH_NARROW_WALKUP or arch == BuildingKit.ARCH_INFORMAL_CLUSTER
	var institutional := arch == BuildingKit.ARCH_INSTITUTIONAL_COURTYARD

	for k in n:
		if roles[k] == EdgeRole.PRIMARY or roles[k] == EdgeRole.SECONDARY:
			continue
		var a := pts[k]
		var e := pts[(k + 1) % n] - a
		if e.length_squared() < 0.01:
			roles[k] = EdgeRole.PARTY
			continue
		var ed := e.normalized()
		var out := Vector2(e.y, -e.x).normalized() * flip
		var mid := a + e * 0.5
		# A re-entrant wall often faces into another arm of an L/U footprint. Treat it as a
		# courtyard even though the source polygon does not carry explicit semantic tags.
		if Geometry2D.is_point_in_polygon(mid + out * 0.45, pts):
			roles[k] = EdgeRole.COURTYARD
			continue
		var parallel := absf(ed.dot(pd))
		var facing := out.dot(pout)
		if parallel > 0.48 and facing < -0.25:
			roles[k] = EdgeRole.REAR_SERVICE
		elif institutional and density < 0.72:
			roles[k] = EdgeRole.COURTYARD
		elif attached or (density >= 0.70 and parallel < 0.72):
			roles[k] = EdgeRole.PARTY
		else:
			roles[k] = EdgeRole.REAR_SERVICE
	return roles


# Transfer semantic roles from a source footprint to an inset/generated ring. Tower setbacks map
# by nearest parallel source edge; explicitly internal rings may become courtyard walls when they
# sit well away from the source boundary.
static func remap_roles(source: PackedVector2Array, source_roles: PackedByteArray,
		ring: PackedVector2Array, internal := false) -> PackedByteArray:
	var out := PackedByteArray()
	out.resize(ring.size())
	for k in ring.size():
		var a := ring[k]
		var b := ring[(k + 1) % ring.size()]
		var mid := (a + b) * 0.5
		var ed := (b - a).normalized()
		var best := INF
		var best_role := EdgeRole.COURTYARD if internal else EdgeRole.REAR_SERVICE
		var best_dist := INF
		for j in source.size():
			var sa := source[j]
			var sb := source[(j + 1) % source.size()]
			var sd := (sb - sa).normalized()
			var dist := _dist_point_segment(mid, sa, sb)
			var score := dist + (1.0 - absf(ed.dot(sd))) * 16.0
			if score < best:
				best = score
				best_dist = dist
				best_role = int(source_roles[j])
		out[k] = EdgeRole.COURTYARD if internal and best_dist > 2.2 else best_role
	return out


static func _dist_point_segment(p: Vector2, a: Vector2, b: Vector2) -> float:
	var ab := b - a
	var l2 := ab.length_squared()
	if l2 < 0.000001:
		return p.distance_to(a)
	return p.distance_to(a + ab * clampf((p - a).dot(ab) / l2, 0.0, 1.0))
