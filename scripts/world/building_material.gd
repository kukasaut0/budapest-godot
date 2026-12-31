# TAKAVERSE — MATERIAL MIX ENFORCEMENT: the material-family assigner.
#
# This is the POLICY half. The DATA half — family definitions, per-district-context
# weights and era bias — is generated into `material_table.gd` by
# tools/rhythm/gen_material_table.py, which emits the byte-identical shader include
# in the same pass.
#
# WHY THIS IS ON THE CPU (DECISIONS.md MM-D0, failure 3). The family used to be
# rolled in the fragment shader from `hash11` — a sin-hash, so not reproducible on
# the CPU, so no audit could ever report a realised family histogram. Worse, a
# fragment shader knows nothing about the neighbouring building, which makes the
# brief's street-run rule impossible at any tuning. Both problems dissolve once the
# family is resolved ONCE per building on the CPU and shipped to the shader as an
# index — the same shape RHYTHM & SCALE established for the metric slot.
#
# THE STREET-RUN RULE. Buildings are assigned in the order they are emitted, which
# is spatially coherent (chunk by chunk). Each building consults an incremental
# index of already-assigned neighbours that front the SAME street stretch; if the
# candidate family would extend a same-family run past the cap, it is banned and
# the roll re-lands on another legal family. The assigner ENFORCES; the audit
# separately verifies the emergent property (no over-long run anywhere), which is a
# stronger check than replaying the procedure would be.
class_name BuildingMaterial
extends RefCounted

# Run caps. Rockstar's rule of thumb for a block that reads as separate owners is
# that you never see more than a couple of identical frontages in a row. The CBD
# gets one more because corporate stock genuinely does repeat.
const RUN_CAP_CBD := 3
const RUN_CAP_DEFAULT := 2
# A basti is genuinely a sea of one material — that IS the district. Capping tin at two
# frontages there would not read as 'decades of separate owners', it would read as a slum
# that someone had tastefully diversified. The rule the brief is really asking for is a
# rule about ORDINARY city fabric, so the informal context keeps a much looser cap: enough
# to stop a literal clone run, not enough to falsify the place. (MM-D4)
const RUN_CAP_INFORMAL := 7

# A FIXED cap is unsatisfiable wherever the fabric is denser than cap x families: with a
# cap of 2 and the 6 families legal in Gulshan, a 22 m neighbourhood is bounded at 12
# buildings, and Gulshan has clusters bigger than that. The rule's intent is a SHARE of
# what you can see -- 'no more than about a third of this view is the same material' -- so
# the cap grows with local density and can never become impossible. Satisfiable by
# construction: with F families each held under 1/F of the view, the shares still sum
# under 1. (MM-D5)
const MIX_SHARE_DEFAULT := 0.34
const MIX_SHARE_INFORMAL := 0.62


## How many neighbours may share your family, given how many you can see at all.
static func allowed_same(total_neighbours: int, cap: int, share: float) -> int:
	return maxi(cap, int(ceil(float(total_neighbours) * share)))


static func share_for(ctx: int) -> float:
	return MIX_SHARE_INFORMAL if ctx == CTX_INFORMAL else MIX_SHARE_DEFAULT
const CTX_CBD := 2
const CTX_INFORMAL := 4

# Two buildings count as neighbours on the same frontage when they share a street
# stretch key and sit within this distance.
#
# This was 46 m and that was too coarse to be satisfiable. A `street_unit` key covers a
# whole road STRETCH, so one group can hold 57 buildings over a 13 x 37 m patch of both
# kerbs and back plots; a 46 m radius then captures ~20 of them, and a cap of 2 across the
# 8 families legal in that context bounds the neighbourhood at 16. The rule was
# geometrically impossible, and the assigner spent most of its time in the fallback.
#
# 22 m is about three Dhaka plot widths (median frontage is 5-12 m), which is what the
# brief's rule is actually about: how many identical frontages you can see in a row from
# one place on the pavement. (MM-D5)
const NEIGHBOUR_R := 22.0
const NEIGHBOUR_R2 := NEIGHBOUR_R * NEIGHBOUR_R
const CELL := 24.0

# How hard glass is held back off the arterials. Curtain wall is a main-road
# product everywhere in Dhaka: it needs the frontage, the plot and the money.
const GLASS_ARTERIAL_ONLY := true
const GLASS_MIN_AREA := 260.0
const GLASS_MIN_FLOORS := 6.0

var _cells := {}          # Vector2i -> Array of [x, z, family, street_key]
var _placed := 0


func reset() -> void:
	_cells.clear()
	_placed = 0


func placed() -> int:
	return _placed


## The street stretch a building fronts, as a stable integer key. Buildings with
## no fronting road get a key derived from their own cell, so they only ever
## constrain immediate spatial neighbours rather than the whole block.
static func street_key(front_nr: Dictionary, cx: float, cz: float) -> int:
	if not front_nr.is_empty():
		var su := CityIdentity.street_unit(front_nr)
		if su >= 0.0:
			return int(su * 100000.0) | 0x40000000
	return (int(floor(cx / CELL)) * 73856093) ^ (int(floor(cz / CELL)) * 19349663)


## Families already worn by neighbours on this frontage, as family -> count.
func _neighbour_families(cx: float, cz: float, skey: int) -> Dictionary:
	var out := {}
	var kx := int(floor(cx / CELL))
	var kz := int(floor(cz / CELL))
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			var bucket: Array = _cells.get(Vector2i(kx + dx, kz + dz), [])
			for rec in bucket:
				if int(rec[3]) != skey:
					continue
				var ddx: float = float(rec[0]) - cx
				var ddz: float = float(rec[1]) - cz
				if ddx * ddx + ddz * ddz > NEIGHBOUR_R2:
					continue
				var f := int(rec[2])
				out[f] = int(out.get(f, 0)) + 1
	return out


## Is this family physically possible for this building? These are the brief's
## "no impossible combinations" clauses, and they are hard gates rather than
## weights because no amount of tuning should ever produce a tin curtain wall.
static func _plausible(fam: int, style: int, floors: float, area: float,
		arterial: bool, lv: float, derelict := false) -> bool:
	match fam:
		MaterialTable.FAM_GLASS_CURTAIN:
			# The curtain-wall GEOMETRY is driven by style 3 (the shader's style-3 branch
			# paints mullions and spandrels over the whole facade regardless of family), so
			# the glass FAMILY has to agree with it exactly or a building would wear a
			# plaster material under curtain-wall geometry. Style 3 is itself now gated on
			# arterial frontage + plot + programme in districts.gd, which is where the
			# "CBD arterials and scattered new towers only" rule actually lives.
			return style == DhakaDistricts.STYLE_GLASS and not derelict
		MaterialTable.FAM_TIN_SHEET, MaterialTable.FAM_ADOBE_KANCHA:
			# tin and mud carry themselves and a roof, never six storeys of floors
			return floors <= 3.0
		MaterialTable.FAM_METAL_RIBBED:
			return style == DhakaDistricts.STYLE_INDUSTRIAL or floors <= 4.0
		MaterialTable.FAM_STONE_CLAD:
			# full stone cladding is a premium job; elsewhere stone appears only as
			# the plinth zone, which is a different decision (see zone_families)
			return lv >= 0.55 and floors >= 3.0 and not derelict
		MaterialTable.FAM_TILE_CLAD:
			return floors >= 2.0
	return true


## The family this building wears. Deterministic given the emission order: `r` is
## the building's own decorrelated stream, and the neighbour index only ever
## contains buildings already emitted.
##
## `ctx` is MaterialTable.ctx_for_style(district style); `era` the identity-layer
## stratum (-1 becomes the speculative default so uncalibrated districts still get
## a sane mix).
func assign(ctx: int, era: int, style: int, floors: float, area: float,
		arterial: bool, lv: float, cx: float, cz: float, skey: int, r: float,
		construction := false) -> int:
	# Derelict stock has lost whatever finish it had. A handful of plots reach style 3 by a
	# route the district gate does not see (landmark/analog hints), so the exclusion is
	# repeated here where the material is actually decided rather than trusted upstream.
	var is_derelict := era == CityIdentity.ERA_DERELICT
	var e := era if era >= 0 else CityIdentity.ERA_SPEC
	# An active construction site is a raw frame — there is no finished cladding on it yet.
	# The era-4 weight bias made this overwhelmingly likely but not certain, and "likely"
	# is not good enough for something the eye reads as a category error. The `construction`
	# flag is also set independently of era, so the bias could miss it entirely.
	if construction:
		var cfam := MaterialTable.FAM_BRICK_EXPOSED if r > 0.72 else MaterialTable.FAM_CONCRETE_RAW
		_remember(cx, cz, cfam, skey)
		return cfam
	var cap := RUN_CAP_DEFAULT
	if ctx == CTX_CBD:
		cap = RUN_CAP_CBD
	elif ctx == CTX_INFORMAL:
		cap = RUN_CAP_INFORMAL
	var nb := _neighbour_families(cx, cz, skey)
	var seen := 0
	for fk in nb:
		seen += int(nb[fk])
	# Buildings are assigned in EMISSION order, so this only ever sees the neighbours placed
	# BEFORE it. The share term absorbs that blind spot: as a neighbourhood fills up the
	# allowance rises with it, so a late arrival is judged against the same density the
	# audit will judge it against.
	# ...and one stricter than the audit will be, because `seen` only counts what is already
	# placed: a neighbourhood keeps filling after this building commits, so the final share
	# is judged against a larger denominator than the one available here. Erring one tighter
	# is always compliant. (This is only safe because the fallback below now picks the
	# LEAST-represented family; when it returned a fixed one, tightening made runs longer.)
	var allowed := maxi(1, allowed_same(seen, cap, share_for(ctx)) - 1)

	# A style-3 building IS a curtain wall; there is nothing to roll for.
	if style == DhakaDistricts.STYLE_GLASS and not is_derelict:
		_remember(cx, cz, MaterialTable.FAM_GLASS_CURTAIN, skey)
		return MaterialTable.FAM_GLASS_CURTAIN

	# Walk the weighted table from the building's own roll, then keep walking if the
	# pick is implausible or would over-run the frontage. Walking (rather than
	# re-rolling) keeps the marginal close to the table: every candidate is still
	# visited in weight order from a uniformly distributed start.
	var chosen := -1
	for attempt in MaterialTable.FAMILY_COUNT:
		var rr := fposmod(r + float(attempt) * 0.6180339887, 1.0)
		var fam := MaterialTable.pick(ctx, e, rr)
		if not MaterialTable.legal(ctx, e, fam):
			continue
		if not _plausible(fam, style, floors, area, arterial, lv, is_derelict):
			continue
		if int(nb.get(fam, 0)) >= allowed:
			continue        # this frontage has had enough of that material
		chosen = fam
		break
	if chosen < 0:
		# Every weighted family was implausible or capped. Falling back to a FIXED family
		# here was a self-defeating bug: the fallback was painted plaster, which is also the
		# heaviest-weighted family, so every building the cap pushed off plaster landed back
		# on plaster and the realised runs got LONGER as the cap got tighter (1,027 -> 2,284
		# violations when the threshold was tightened). The fallback now picks the legal,
		# plausible family this frontage has seen LEAST, which is the one choice that can
		# only ever shorten a run. (MM-D5)
		var best := -1
		var best_n := 1 << 30
		for fam2 in MaterialTable.FAMILY_COUNT:
			if not MaterialTable.legal(ctx, e, fam2):
				continue
			if not _plausible(fam2, style, floors, area, arterial, lv, is_derelict):
				continue
			var n2 := int(nb.get(fam2, 0))
			if n2 < best_n:
				best_n = n2
				best = fam2
		chosen = best if best >= 0 else MaterialTable.FAM_PLASTER_PAINTED

	_remember(cx, cz, chosen, skey)
	return chosen


func _remember(cx: float, cz: float, fam: int, skey: int) -> void:
	var key := Vector2i(int(floor(cx / CELL)), int(floor(cz / CELL)))
	if not _cells.has(key):
		_cells[key] = []
	(_cells[key] as Array).append([cx, cz, fam, skey])
	_placed += 1


## The base/body/crown family triple for a building (the brief's zone truth).
## The body is the assigned family; the base is that family's plinth partner; the
## crown is a painted parapet band that follows the body unless the body is a
## material that was never carried up over a parapet.
static func zone_families(body: int, era: int, lv: float) -> Vector3i:
	var base := int(MaterialTable.FAM_PLINTH[clampi(body, 0, MaterialTable.FAMILY_COUNT - 1)])
	if base < 0:
		base = body            # tin and adobe sit straight on the ground
	elif lv < 0.30 and era != CityIdentity.ERA_MODERN:
		# a poor plot does not pay for a stone plinth; it gets a painted cement skirt
		base = MaterialTable.FAM_CONCRETE_RAW
	var crown := body
	match body:
		MaterialTable.FAM_GLASS_CURTAIN:
			crown = MaterialTable.FAM_STONE_CLAD
		MaterialTable.FAM_BRICK_EXPOSED, MaterialTable.FAM_TILE_CLAD:
			# brick and tile stop at the roofline; the parapet above is rendered
			# and painted, which is exactly how these buildings are finished
			crown = MaterialTable.FAM_PLASTER_PAINTED
	return Vector3i(base, body, crown)
