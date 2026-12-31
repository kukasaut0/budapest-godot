# TAKAVERSE — BuildingForm: the FORM program's architectural-form policy + geometry helpers.
#
# The city read as textured boxes because every massing was a single extruded prism whose wall
# ended in a zero-thickness lip and whose only "depth" was shader paint. This module owns the
# BUILD-TIME decisions that break that read: which buildings wear a real capped parapet with a
# projecting cornice, which street faces cantilever over the plot line, how deep, and (later
# phases) box bays, verandah class, mumty and arcade. It is policy + pure geometry only — it
# creates no nodes, allocates no meshes and adds no draw calls; main.gd bakes everything it
# returns into the already-merged per-chunk facade mesh.
#
# CONTRACTS
# - Deterministic: every decision is a pure function of the cached per-building params (the
#   pts[0]-seeded hash streams + district/era/DNA), so all 50 multiplayer clients build the same
#   city. No TIME, no camera, no RNG.
# - CCW: every ring this module returns preserves the caller's winding. main.gd normalises
#   footprints to CCW before anything else, so `_mitre_ring` with a POSITIVE offset moves
#   vertices OUTWARD and a negative offset moves them inward.
# - The FacadeGrid affine record contract (COMPAT.md §0) requires a recorded ring's bottom world
#   Y to equal its vmin. FORM-D1 makes that true for every body ring by moving the parapet's
#   V-compression off the wall and into real geometry — see the note on parapet_of() below.
class_name BuildingForm
extends RefCounted

# --- FORM hash streams (fposmod(|c.x*A + c.y*B|,1000)/1000, same family as main._building_params).
# Registry check (COMPAT.md §2): 13/7 7/131 29/17 3/43 53/23 11/67 37/101 61/19 97/31 73/59
# 41/109 89/47 23/113 127/71 151/97 61/173 179/53 199/67 103/57 83/149 are TAKEN. FORM claims
# fresh decorrelated pairs on primes not yet paired with each other:
#   269/181 rf_form  (parapet variant + cornice depth)
#   271/191 rf_cant  (cantilever gate)
#   277/193 rf_bay   (F2 box bays)
#   281/197 rf_roof  (F4 mumty / arcade)
# STREAM-REUSE RULE (COMPAT.md §2, learned the hard way): a roll that GATES a subset must never
# double as a SAMPLING quantile for that subset — the gate conditions the quantile range and
# skews the subset's marginal. Each FORM feature therefore gates on one stream and samples its
# magnitude from a different one.

# --- parapet / cornice geometry ---
const PARAPET_THICK := 0.17       # inward face inset: the parapet reads solid from a god-cam
const CORNICE_MIN := 0.30         # brief: projecting cornice slab 0.3-0.5 m proud
const CORNICE_MAX := 0.50
const CORNICE_SPLAY := 0.26       # height of the splayed corbel under the cornice lip
const CORNICE_CAP := 0.10         # flat cap depth above the splay (the drip-shadow lip)
const PARAPET_MIN := 0.34         # below this a parapet is not worth 4 quads

# Parapet classes. These are SILHOUETTE classes: what the roofline cuts against the sky from
# 300 m, which is where the box read lives. Fine detail (the steel railing on the low-lip class)
# rides a MultiMesh stream with its own visibility range, per the proven cost model.
const PARA_LOW_LIP := 0           # poor/older stock: a raw low kerb, slim cornice, steel railing
const PARA_SOLID := 1             # the classic Dhaka RCC roofline: full parapet + bold cornice
const PARA_STEPPED := 2           # affluent/2008+: cornice plus a recessed upper step

# --- cantilever (F1b) ---
const CANT_MIN := 0.34            # a projection under this is not worth the geometry
const CANT_MAX := 0.90
const CANT_CLEAR := 3.30          # brief: >= 3.2 m headroom under the soffit. 3.30 also clears
                                  # the flat signboard band top (2.875 + 0.31/2 = 3.03) and the
                                  # awning (2.62) with margin -- see FORM-D5.
const CANT_ROAD_MARGIN := 0.40    # never overhang tarmac: keep this clear of the road edge


## Archetypes that wear a real capped parapet + cornice. Flat-roofed masonry only: villas are
## gabled, glass towers keep their own crown rule, tin/industrial sheds have no RCC parapet,
## construction shells are unfinished by definition and landmarks carry bespoke crowns.
## DESIGNED EXEMPTIONS — archetypes that must never wear an RCC parapet, so the coverage
## mandate's "no eligible archetype at zero" rule can exclude them from its denominator instead
## of scoring them as failures. Glass towers keep the existing crown rule; villas are gabled;
## tin and sheds have no RCC roofline; a construction shell has not been cast yet; landmarks and
## analog shells carry bespoke crowns.
static func parapet_exempt(arch: int, style: int, custom_shell: bool) -> bool:
	if custom_shell:
		return true
	if style == DhakaDistricts.STYLE_INFORMAL or style == DhakaDistricts.STYLE_GLASS \
			or style == DhakaDistricts.STYLE_INDUSTRIAL or style == DhakaDistricts.STYLE_VILLA:
		return true
	return arch == BuildingKit.ARCH_ACTIVE_CONSTRUCTION or arch == BuildingKit.ARCH_LANDMARK \
		or arch == BuildingKit.ARCH_INDUSTRIAL_SHED or arch == BuildingKit.ARCH_VILLA \
		or arch == BuildingKit.ARCH_INFORMAL_CLUSTER or arch == BuildingKit.ARCH_CURTAIN_OFFICE


static func wants_parapet(arch: int, style: int, pp: float, custom_shell: bool) -> bool:
	if parapet_exempt(arch, style, custom_shell):
		return false
	# districts.parapet_height() already returns 0 for the styles above and for anything under
	# two storeys; PARAPET_MIN drops the remaining hairline lips that are not worth four quads.
	return pp >= PARAPET_MIN


## Parapet variant + cornice depth for one building. `rf` is the FORM gate stream (269/181),
## `rk` the existing roof-crown stream reused only as a magnitude sample (never as its own gate).
static func parapet_of(prm: Dictionary) -> Dictionary:
	var lv := float(prm.get("lv", 0.45))
	var era := int(prm.get("era", -1))
	var rf := float(prm.get("rf", 0.5))
	var rk := float(prm.get("rk", 0.5))
	# Real Dhaka: poorer/older stock tops out in a plain raw lip or an improvised railing;
	# maintained mid stock is the classic solid parapet with a bold projecting cornice; the
	# affluent 2008+ generation mixes solid panels with open bays.
	var variant := PARA_SOLID
	if era == 0 or era == 1 or lv < 0.34:
		variant = PARA_LOW_LIP if rf < 0.52 else PARA_SOLID
	elif era == 3 and lv >= 0.55:
		variant = PARA_STEPPED if rf < 0.58 else PARA_SOLID
	else:
		variant = PARA_STEPPED if rf < 0.22 else (PARA_LOW_LIP if rf > 0.88 else PARA_SOLID)
	# Cornice depth: the older/heavier the stock, the bolder the corbel (pre-liberation and
	# walk-up-era RCC in Dhaka carries a genuinely deep chajja-style band at the roofline).
	var depth := CORNICE_MIN + (CORNICE_MAX - CORNICE_MIN) * rk
	if era == 0 or era == 1:
		depth = minf(CORNICE_MAX, depth + 0.06)
	elif era == 3:
		depth = maxf(CORNICE_MIN, depth - 0.08)
	# The low-lip class is a raw kerb, not a designed cornice: a slim drip lip on a short wall.
	var height_mul := 1.0
	if variant == PARA_LOW_LIP:
		height_mul = 0.62
		depth *= 0.55
	return {"variant": variant, "cornice": depth, "height_mul": height_mul}


## Street-face cantilever eligibility for one BUILDING (per-edge gating happens in main.gd).
## Real Dhaka: nearly every older RCC walk-up and speculative apartment oversails its plot line
## on brackets above the ground storey; villas, curtain-wall/office towers, institutional blocks,
## tin, sheds, construction shells, landmarks and mosques never do.
## DESIGNED cantilever exemptions (brief): villas, curtain/office/institutional, informal tin,
## sheds, construction, landmarks and mosques never oversail the plot line. Excluded from the
## coverage denominator rather than scored as misses.
static func cantilever_exempt(prm: Dictionary) -> bool:
	if bool(prm.get("mosque", false)) or bool(prm.get("construction", false)):
		return true
	if not (prm.get("hint", {}) as Dictionary).is_empty():
		return true
	var style := int(prm.get("style", 0))
	if style == DhakaDistricts.STYLE_INFORMAL or style == DhakaDistricts.STYLE_GLASS \
			or style == DhakaDistricts.STYLE_INDUSTRIAL or style == DhakaDistricts.STYLE_VILLA:
		return true
	var arch := int(prm.get("arch", -1))
	return arch != BuildingKit.ARCH_NARROW_WALKUP and arch != BuildingKit.ARCH_MIDRISE_BALCONY \
		and arch != BuildingKit.ARCH_MIXED_CORNER and arch != BuildingKit.ARCH_UNFINISHED_TOP \
		and arch != BuildingKit.ARCH_OLD_SHOPHOUSE and arch != BuildingKit.ARCH_DHANMONDI_STILT


static func wants_cantilever(prm: Dictionary) -> bool:
	if float(prm.get("floors", 0.0)) < 3.0:
		return false
	# Era/wealth shape the RATE, the gate stream decides. Older + poorer stock oversails more
	# (that is exactly why Dhaka's older streets close overhead); 2008+ affluent stock is built
	# to the setback line. Target band 55-75% of eligible street faces (the brief's mandate).
	var era := int(prm.get("era", -1))
	var lv := float(prm.get("lv", 0.45))
	var odds := 0.74 - 0.26 * lv
	match era:
		0, 1: odds = 0.86 - 0.18 * lv
		2: odds = 0.80 - 0.24 * lv
		3: odds = 0.52 - 0.30 * lv
	if int(prm.get("arch", -1)) == BuildingKit.ARCH_UNFINISHED_TOP:
		odds *= 0.85   # an unfinished top is mid-build; some floors have not been cast yet
	return float(prm.get("rf_c", 1.0)) < odds


## Per-edge projection depth, clamped to the real setback so a cantilever never reaches tarmac.
## `dist_edge` is the wall midpoint's distance to the fronting road's edge (0 when unknown).
## Returns 0.0 when this edge must not cantilever.
static func cantilever_depth(prm: Dictionary, dist_edge: float, slab_y: float, wlen: float) -> float:
	if slab_y < CANT_CLEAR or wlen < 3.2:
		return 0.0
	var lv := float(prm.get("lv", 0.45))
	var rk := float(prm.get("rk", 0.5))
	# poorer/denser stock grabs more floor area over the street; affluent plots project politely
	var want := 0.52 + 0.34 * (1.0 - lv) * rk + 0.12 * rk
	want = clampf(want, CANT_MIN, CANT_MAX)
	if dist_edge > 0.0:
		want = minf(want, dist_edge - CANT_ROAD_MARGIN)
	return want if want >= CANT_MIN else 0.0


# --- F2: projecting box bays ---
const BAY_MIN_D := 0.50
const BAY_MAX_D := 0.70


## Designed box-bay exemptions. A bay window is a MID-RISE APARTMENT element in Dhaka: it needs a
## regular bay grid to sit in and enough height for the box to read. Shophouses, tin, sheds,
## villas (which have verandahs instead), curtain walls, institutions and unfinished shells are out.
static func bay_exempt(prm: Dictionary) -> bool:
	if bool(prm.get("mosque", false)) or bool(prm.get("construction", false)) \
			or bool(prm.get("bare", false)):
		return true
	if not (prm.get("hint", {}) as Dictionary).is_empty():
		return true
	var style := int(prm.get("style", 0))
	if style != DhakaDistricts.STYLE_RCC and style != DhakaDistricts.STYLE_CBD:
		return true
	# ARCH_NARROW_WALKUP is exempt BY CONSTRUCTION, not by taste: select_archetype only falls
	# through to it when floors < 4 or area < 80, which is exactly the complement of the
	# mid-rise test a bay box needs. Leaving it in the denominator scored a structural
	# impossibility as a coverage miss (the first FORM coverage-gate failure, caught by the gate).
	var arch := int(prm.get("arch", -1))
	return arch != BuildingKit.ARCH_MIDRISE_BALCONY and arch != BuildingKit.ARCH_AFFLUENT_PODIUM \
		and arch != BuildingKit.ARCH_MIXED_CORNER and arch != BuildingKit.ARCH_DHANMONDI_STILT


static func wants_bay(prm: Dictionary) -> bool:
	if float(prm.get("floors", 0.0)) < 4.0 or float(prm.get("area", 0.0)) < 95.0:
		return false
	# The projecting bay is the speculative-apartment signature (era 2-3) and reads richest where
	# there is money for a shaped facade; older walk-ups express depth through verandahs instead.
	var era := int(prm.get("era", -1))
	var lv := float(prm.get("lv", 0.45))
	var odds := 0.62 + 0.24 * lv
	match era:
		0, 1: odds = 0.34 + 0.20 * lv
		2: odds = 0.66 + 0.22 * lv
		3: odds = 0.74 + 0.22 * lv
	return float(prm.get("rf_b", 1.0)) < odds


## Depth + how far up the box runs. Returns [depth, from_fraction] where from_fraction is the
## share of the wall's height at which the box starts (0.5 = upper half, 0.0 = full height above
## the ground storey).
static func bay_shape(prm: Dictionary) -> Array:
	var rk := float(prm.get("rk", 0.5))
	var rf := float(prm.get("rf", 0.5))
	var d := BAY_MIN_D + (BAY_MAX_D - BAY_MIN_D) * rk
	return [d, 0.0 if rf < 0.62 else 0.42]


## Mitred offset of a closed CCW ring. `offs[k]` is the OUTWARD offset applied to edge k
## (pts[k] -> pts[k+1]); 0 leaves that edge in place. Each vertex is moved to the intersection
## of its two adjacent offset edge-lines, so a run of offset edges stays a continuous surface and
## the transition to a non-offset edge is a clean square return.
##
## Degenerate cases are clamped rather than allowed to spike: near-parallel adjacent edges fall
## back to the simple normal offset, and any vertex displaced further than MITRE_CLAMP x the
## larger of its two offsets is pulled back onto that circle (an acute Dhaka plot corner would
## otherwise throw a metre-long spike across the street).
const MITRE_CLAMP := 3.0

static func mitre_ring(pts: PackedVector2Array, offs: PackedFloat32Array) -> PackedVector2Array:
	var n := pts.size()
	var out := PackedVector2Array()
	out.resize(n)
	for k in n:
		var kp := (k - 1 + n) % n
		var a := pts[kp]
		var b := pts[k]
		var c := pts[(k + 1) % n]
		var e0 := b - a
		var e1 := c - b
		var l0 := e0.length()
		var l1 := e1.length()
		var d0 := offs[kp]
		var d1 := offs[k]
		if l0 < 0.0005 or l1 < 0.0005:
			out[k] = b + (Vector2(e1.y, -e1.x).normalized() * d1 if l1 >= 0.0005
				else Vector2(e0.y, -e0.x).normalized() * d0)
			continue
		var u0 := e0 / l0
		var u1 := e1 / l1
		# CCW ring: (e.y, -e.x) is the OUTWARD normal (main.gd _add_wall_ring uses the same form)
		var n0 := Vector2(u0.y, -u0.x)
		var n1 := Vector2(u1.y, -u1.x)
		var p0 := b + n0 * d0
		var p1 := b + n1 * d1
		var cross := u0.x * u1.y - u0.y * u1.x
		if absf(cross) < 0.0015:
			out[k] = p1 if absf(d1) >= absf(d0) else p0   # collinear: no mitre to compute
			continue
		# intersect line(p0, u0) with line(p1, u1)
		var w := p1 - p0
		var t := (w.x * u1.y - w.y * u1.x) / cross
		var q := p0 + u0 * t
		var limit := MITRE_CLAMP * maxf(absf(d0), absf(d1))
		if limit > 0.0 and q.distance_to(b) > limit:
			q = b + (q - b).normalized() * limit
		out[k] = q
	return out
