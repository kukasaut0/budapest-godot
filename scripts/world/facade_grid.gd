# TAKAVERSE — FacadeGrid: the CPU-side mirror of the facade shader's window/bay grid
# (facade-depth program). ONE seed-parameterised replay of the grid that
# building_facade.gdshader paints per-pixel, consumed by the Tier-1 relief kit (facade_kit.gd)
# so real geometry lands EXACTLY where the shader paints windows/bays/floors.
#
# CONTRACTS (do not drift):
# - Tables mirror building_facade.gdshader BAY_W/FLOOR_H and the per-style window boxes; the
#   shader is the original, this file follows it (same pairing rule as window_light_pool.gd,
#   which mirrors the lit-state hash — see there for the wl_hash salt map).
# - _whash2 mirrors the shader's wl_hash2 (Phase 3 integer stream) bit-exactly. Salt map:
#   0 = style-0 balcony roll, 1 = CBD window archetype, 2 = curtain-wall spandrel height;
#   salts 3/4 = the shader's night-cycler phase/gate (GPU-only — never replayed on the CPU,
#   the pool excludes cyclers via its WL_CORE threshold); salts 5/6/7 = CPU-ONLY placement
#   rolls (AC bay pick / AC floor pick / real-balcony bay pick — facade-grid program; the
#   shader never reads these, so no pairing rule applies).
# - Seeds are the byte-snapped COLOR.a (sseed rule): hash the recovered byte, never raw floats.
# - Wall records come from main.gd's `_window_walls` stream (stride 10, ALL walls since cache
#   v14): [ax, az, bx, bz, u0, vmin, vmax, yscale, pack, seed].
#   UV.x is cumulative ring perimeter, so bay indices replay on the same u0 offsets.
# - Kit coverage: styles 0/7 (constant grid), 1 (old Dhaka, shutter roll = wl_hash salt 5),
#   2 (CBD, archetype = wl_hash2 salt 1), 5 (institutional). Styles 3/4/6 stay shader-painted
#   (curtain wall / tin / industrial have no collar-able window boxes).
class_name FacadeGrid
extends RefCounted

# RHYTHM & SCALE: the eight-entry per-STYLE grid below is GONE. Bay module, storey
# height and window box are now per-BUILDING, read from RhythmTable by the slot the
# building sampled once at build time (scripts/world/building_rhythm.gd). The slot
# travels in the wall record's `pack` bits 16-21 and, for the shader, in UV2.y.
# Read it with slot_of(pack) — never re-derive a module from `style`.
#
# `style` still decides WHAT is painted into the grid (glass branch, shutters,
# corrugation, treatments); rhythm decides the GEOMETRY of the grid. Keeping those
# orthogonal is what stops a metric change from turning into a shader rewrite.

const KIT_STYLES := [true, true, true, false, false, true, false, true]

## Wall-record layout (stride 12, WINDOW STATES WS-D8):
##   0 ax  1 az  2 bx  3 bz  4 u0  5 vmin  6 vmax  7 yscale  8 pack  9 seed  10 nbays
##   11 weather (the building's 0..1 grime — the same value UV2.y's fraction encodes;
##      the state system needs it CPU-side to replay era/upkeep for the pool + audits)
## u0 is the FACE-LOCAL start of the solved bay run (negative by the left corner
## margin), not a cumulative ring perimeter — see RS2-D5.
const REC_STRIDE := 12
const REC_U0 := 4
const REC_PACK := 8
const REC_NBAYS := 10
const REC_WEATHER := 11


## The rhythm slot packed into a wall record's `pack` field (bits 16-21).
static func slot_of(pack: int) -> int:
	return (pack >> 16) & 63


## Storey height of a wall record's ring, in metres.
static func rec_floor_h(pack: int) -> float:
	return RhythmTable.floor_h(slot_of(pack))


## Bay module of a wall record's ring, in metres.
static func rec_bay_w(pack: int) -> float:
	return RhythmTable.bay_w(slot_of(pack))


# --- bit-exact GDScript replicas of the shader's integer hashes (uint32 emulated on int64;
# keep in lockstep with wl_pcg/wl_hash/wl_hash2 in building_facade.gdshader) ---
static func _pcg(v: int) -> int:
	v = (v * 747796405 + 2891336453) & 0xFFFFFFFF
	v = (((v >> ((v >> 28) + 4)) ^ v) * 277803737) & 0xFFFFFFFF
	return ((v >> 22) ^ v) & 0xFFFFFFFF


static func _whash(bay: int, flr: int, seed_q: int, salt: int) -> float:
	return float(_pcg(_pcg(_pcg(bay + 1) + flr) + seed_q * 8 + salt)) / 4294967296.0


static func _whash2(bay: int, flr: int, seed_q: int, salt: int) -> float:
	return float(_pcg(_pcg(_pcg(bay + 19) + flr * 3) + seed_q * 8 + salt + 40503)) / 4294967296.0


## CBD window archetype (wl_hash2 salt 1) -> [half_w, half_h, centre_y] in cell fractions.
static func cbd_box(seed_q: int) -> Vector3:
	var arch := int(_whash2(0, 0, seed_q, 1) * 4.0) % 4
	if arch == 0:
		return Vector3(0.47, 0.19, 0.60)
	if arch == 1:
		return Vector3(0.30, 0.24, 0.55)
	if arch == 2:
		return Vector3(0.21, 0.33, 0.52)
	return Vector3(0.42, 0.28, 0.54)


## One window cell the kit should dress. Positions are along-wall metres (u) and world height (y).
class Cell:
	extends RefCounted
	var u: float           # window centre, metres along the wall from its first vertex
	var y: float           # window centre, world height
	var w: float           # full window width (m)
	var h: float           # full window height (m)
	var bay: int
	var flr: int


## Enumerate window cells for one `_window_walls` record's wall span. Mirrors the shader's
## grid maths: bay = floor(UV.x/bw) on the ring perimeter, floor = floor(UV.y/fh). Skips:
## stair-core bays (wl_hash salt 6, styles 0/7), shopfront floor 0 (shops walls), and balcony
## bays (wl_hash2 salt 0, style-0 NON-street walls). Shuttered old-Dhaka windows are NOT
## skipped — the frame structure exists there; only their light is suppressed (pool salt 5).
# style-3 spandrel-proportion roll (wl_hash2 salt 2) — CPU mirror exposed for the W2 facade
# audit's legal-envelope proof (tools/check_facades.gd); same pairing family as cbd_box (salt 1).
static func spandrel_h_roll(seed: float) -> float:
	var sq := int(seed * 255.0 + 0.5)
	return _whash2(0, 0, sq, 2)


static func window_cells(u0: float, wlen: float, vmin: float, vmax: float, yscale: float,
		style: int, shops: bool, street: bool, role: int, seed: float,
		slot: int = 0, nb: int = -1, house := false, panel := false) -> Array:      # house: bit 32, no staircase column and no painted balconies
	var out: Array = []
	if style < 0 or style > 7 or not KIT_STYLES[style]:
		return out
	# RHYTHM & SCALE: metrics come from the building's sampled slot, not from `style`.
	var bw: float = RhythmTable.bay_w(slot)
	var fh: float = RhythmTable.floor_h(slot)
	var box := RhythmTable.win_box(slot)
	var sq := int(seed * 255.0 + 0.5)
	var hwx: float = box.x
	var hwy: float = box.y
	var wcy: float = box.z
	# WINDOW STATES pairing repair (WS-D9): the shader paints its vent-slit stair core
	# at bay = core_bay (mod 6) on EVERY face of styles 0/7 (grid branch), not only the
	# rear — but this mirror and the pool skipped cores on REAR faces only, so collars,
	# AC anchors and pool omnis could land on a windowless painted core column on a
	# street face. The skip now matches the painted truth on all faces. (The rear face
	# ADDITIONALLY blanks whole strips via opening_allowed — same salt-6 roll, unchanged.)
	var core_bay := int(_whash(0, 0, sq, 6) * 6.0) if (style == 0 or style == 7) and not house else -1
	# The bay run is solved per face and closed with corner margins: bays 0..nb-1 are
	# complete by construction, so nothing is ever clipped at a corner.
	var bays: int = nb if nb >= 0 else BuildingRhythm.solve_bays(wlen, bw)
	var b0 := 0
	var b1 := bays - 1
	# FACADE-REPAIR (defect 4) PAIRING RULE with the shader's ground_treat gate: street walls
	# without shopfronts suppress row-0 window cells (door/service ground treatment paints
	# there instead) — collars and pool lights must never land on the suppressed ground row.
	# (All styles reaching this point are kit styles 0/1/2/5/7 — the same set the shader gates.)
	# Budapest: ground floors have windows, doors are real (doors.py), so nothing is left out any more.
	var flr0 := maxi(1 if shops else 0, int(floor(vmin / fh)))
	var flr1 := int(floor((vmax + 0.02) / fh)) - 1
	if vmax >= (floor(vmax / fh) + wcy) * fh:
		flr1 = int(floor(vmax / fh))   # top partial floor still shows its window (shader parity)
	for bay in range(maxi(b0, 0), b1 + 1):
		if core_bay >= 0 and bay % 6 == core_bay:
			continue
		if style == 0 and (not street or panel) and not house and _whash2(bay, 0, sq, 0) < 0.32:
			continue   # painted balcony bay (alley walls) — no window collar there
		for flr in range(flr0, flr1 + 1):
			if not BuildingArchitecture.opening_allowed(role, bay, flr, sq):
				continue
			# NOTE: old-Dhaka SHUTTERED windows (wl_hash salt 5) still get collars — the shader
			# paints the closed louvre inside a full framed window box, so the structure is
			# there; only the LIGHT is suppressed (window_light_pool keeps its salt-5 gate)
			var c := Cell.new()
			c.bay = bay
			c.flr = flr
			c.u = (float(bay) + 0.5) * bw - u0
			if c.u < 0.0 or c.u >= wlen: continue      # Budapest: a rounded corner shares one grid (city_host.gd, bends)
			# affine V->Y (FACADE-GRID CONTRACT, matches the record writer): worldY =
			# vmin + (V - vmin) * yscale — exact on stilt/tower/shell rings too.
			c.y = vmin + ((float(flr) + wcy) * fh - vmin) * yscale
			c.w = hwx * 2.0 * bw
			c.h = hwy * 2.0 * fh
			out.append(c)
	return out


## Shopfront module boundaries (metres along wall) — the shader paints shutters/interiors on
## 2.7 m modules (building_facade.gdshader floor(UV.x/2.7)); framing strips land BETWEEN them.
const SHOP_MODULE := 2.7

static func shop_lines(u0: float, wlen: float) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	var s0 := int(ceil((u0 + 0.35) / SHOP_MODULE))
	var s1 := int(floor((u0 + wlen - 0.35) / SHOP_MODULE))
	for s in range(s0, s1 + 1):
		out.push_back(float(s) * SHOP_MODULE - u0)
	return out


## Interior bay-line offsets (metres along wall) — the RCC column/pilaster rhythm.
static func bay_lines(u0: float, wlen: float, style: int, slot: int = 0) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	var bw: float = RhythmTable.bay_w(slot)
	var b0 := int(ceil((u0 + 0.6) / bw))
	var b1 := int(floor((u0 + wlen - 0.6) / bw))
	for b in range(b0, b1 + 1):
		out.push_back(float(b) * bw - u0)
	return out


## Floor slab-line world heights (skips the ground line; parapet cap handles the top).
static func floor_lines(vmin: float, vmax: float, yscale: float, style: int,
		slot: int = 0) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	var fh: float = RhythmTable.floor_h(slot)
	var f := maxi(1, int(ceil(vmin / fh)))
	while float(f) * fh < vmax - 0.5:
		out.push_back(vmin + (float(f) * fh - vmin) * yscale)
		f += 1
	return out


# =============================================================================
# FACADE-GRID CONTRACT ACCESSORS (facade-grid program) — the ONE source every
# facade-anchored placement must use. No stream or kit piece computes its own
# bay/floor position. wl_hash2 salts 5/6/7 are CPU-ONLY placement rolls
# (AC slot pick / AC floor pick / balcony bay pick) — the shader never reads
# them, no pairing needed; documented here so future salts stay collision-free.
# =============================================================================

## DEPRECATED shape kept only so old call sites fail loudly rather than silently:
## a storey height is a property of a BUILDING now, not of a style. Pass the slot.
static func floor_h(style: int, slot: int = 0) -> float:
	return RhythmTable.floor_h(slot)


static func bay_width(style: int, slot: int = 0) -> float:
	return RhythmTable.bay_w(slot)


## World-Y of structural floor line `flr` on a ring (affine V->Y).
static func floor_line_y(flr: int, style: int, vmin: float, yscale: float,
		slot: int = 0) -> float:
	return vmin + (float(flr) * RhythmTable.floor_h(slot) - vmin) * yscale


static func sill_y(c: Cell) -> float:
	return c.y - c.h * 0.5


static func head_y(c: Cell) -> float:
	return c.y + c.h * 0.5


## Balcony stacks for a street wall: window cells of deterministically selected bays,
## floors >= 1, optionally skipping the top `skip_top` floors (bare frames). The bay roll is
## wl_hash2 salt 7 — every returned cell HAS a painted window above its balcony by
## construction (stair-core, opening-role and shopfront rules all inherited from
## window_cells). Slab top belongs at floor_line_y(cell.flr, ...).
static func balcony_cells(u0: float, wlen: float, vmin: float, vmax: float, yscale: float,
		style: int, shops: bool, role: int, seed: float, odds: float, skip_top: int,
		slot: int = 0, nb: int = -1) -> Array:
	var out: Array = []
	var cells := window_cells(u0, wlen, vmin, vmax, yscale, style, shops, true, role, seed, slot, nb)
	if cells.is_empty():
		return out
	var sq := int(seed * 255.0 + 0.5)
	var fh: float = RhythmTable.floor_h(slot)
	var top_flr := int(floor((vmax + 0.02) / fh)) - 1 - skip_top
	for c in cells:
		var cell: Cell = c
		if cell.flr < 1 or cell.flr > top_flr:
			continue
		if _whash2(cell.bay, 0, sq, 7) < odds:
			out.append(cell)
	return out


## AC-unit slots: at most one unit per selected bay, hung under that bay's window on a rolled
## floor. Rolls: salt 5 = bay pick, salt 6 = floor pick. Returns window cells (the unit hangs
## under sill_y(cell)).
static func ac_cells(u0: float, wlen: float, vmin: float, vmax: float, yscale: float,
		style: int, shops: bool, street: bool, role: int, seed: float, odds: float,
		slot: int = 0, nb: int = -1) -> Array:
	var out: Array = []
	var cells := window_cells(u0, wlen, vmin, vmax, yscale, style, shops, street, role, seed, slot, nb)
	if cells.is_empty():
		return out
	var sq := int(seed * 255.0 + 0.5)
	# group cells per bay, keep floors >= 1
	var by_bay := {}
	for c in cells:
		var cell: Cell = c
		if cell.flr < 1:
			continue
		if not by_bay.has(cell.bay):
			by_bay[cell.bay] = []
		(by_bay[cell.bay] as Array).append(cell)
	for bay in by_bay:
		if _whash2(int(bay), 0, sq, 5) >= odds:
			continue
		var stack: Array = by_bay[bay]
		out.append(stack[int(_whash2(int(bay), 1, sq, 6) * float(stack.size())) % stack.size()])
	return out


# =============================================================================
# WINDOW STATE SYSTEM APIs (WS-D6) — the ONLY legal source for laundry/sash
# stream anchors. Cells are resolved through household_units.gd, so geometry can
# only land on a legal, unit-owned window cell; a span is contiguous bays of ONE
# unit on one floor by construction. Caps are the CALLER's (per building, across
# faces — WindowStateTable.LA_CAP_BUILDING / SASH_CAP_BUILDING).
# =============================================================================

## Decode the state of every distinct unit touched by this wall's cells.
## Returns { Vector2i(ubay, uflr): Dictionary(decode_unit) }.
static func _wall_units(cells: Array, occ: int, style: int, band: int, sq: int,
		upkeep: float, nb: int) -> Dictionary:
	var units := {}
	for c in cells:
		var cell: Cell = c
		var uk := HouseholdUnits.unit_of(occ, style, cell.bay, cell.flr, nb, sq)
		if uk.z == 0:
			continue
		var key := Vector2i(uk.x, uk.y)
		if not units.has(key):
			var span := HouseholdUnits.span_of(occ, style, cell.bay, cell.flr, nb, sq)
			units[key] = HouseholdUnits.decode_unit(occ, style, band, sq, upkeep,
				uk.x, uk.y, span.x, span.y)
	return units


## The laundry RUNS of one wall: for each unit whose laundry roll fired, the present
## window cells of its rolled 2-5 bay span on one floor, grouped into contiguous
## segments of >= LA_SPAN_MIN cells. Returned as Array of Array[Cell] so the caller
## can only ever emit a WHOLE run — a per-building cap must skip a run outright,
## never truncate one into the solo-cell confetti WS-D5 bans.
static func laundry_runs(u0: float, wlen: float, vmin: float, vmax: float, yscale: float,
		style: int, shops: bool, street: bool, role: int, seed: float, arch: int,
		weather: float, slot: int = 0, nb: int = -1) -> Array:
	var out: Array = []
	var occ := WindowStateTable.occ_of(arch)
	if occ == WindowStateTable.OCC_NONE or occ == WindowStateTable.OCC_OFFICE:
		return out
	var cells := window_cells(u0, wlen, vmin, vmax, yscale, style, shops, street, role, seed, slot, nb)
	if cells.is_empty():
		return out
	var sq := int(seed * 255.0 + 0.5)
	var band := WindowStateTable.era_band(HouseholdUnits.era_of(sq, weather))
	var upkeep := HouseholdUnits.upkeep_of(sq, weather)
	var rnb: int = nb if nb >= 0 else BuildingRhythm.solve_bays(wlen, RhythmTable.bay_w(slot))
	var units := _wall_units(cells, occ, style, band, sq, upkeep, rnb)
	var per_run := {}   # "ubay|uflr|flr" -> Array[Cell] (insertion order is deterministic)
	for c in cells:
		var cell: Cell = c
		if cell.flr > WindowStateTable.LA_MAX_FLR:
			continue
		var uk := HouseholdUnits.unit_of(occ, style, cell.bay, cell.flr, rnb, sq)
		if uk.z == 0:
			continue
		var u: Dictionary = units.get(Vector2i(uk.x, uk.y), {})
		if u.is_empty() or int(u["la_len"]) < WindowStateTable.LA_SPAN_MIN:
			continue
		var lo := int(u["la_lo"])
		if cell.bay < lo or cell.bay >= lo + int(u["la_len"]):
			continue
		# villa units span all floors — the laundry hangs on ONE floor of the span
		if occ == WindowStateTable.OCC_VILLA and cell.flr != 0:
			continue
		var rk := "%d|%d|%d" % [uk.x, uk.y, cell.flr]
		if not per_run.has(rk):
			per_run[rk] = []
		(per_run[rk] as Array).append(cell)
	for rk in per_run:
		var run: Array = per_run[rk]
		run.sort_custom(func(x, y): return (x as Cell).bay < (y as Cell).bay)
		# split on gaps (a suppressed cell breaks the line); keep segments >= MIN
		var seg: Array = []
		for j in run.size():
			var cell: Cell = run[j]
			if seg.is_empty() or cell.bay == (seg[seg.size() - 1] as Cell).bay + 1:
				seg.append(cell)
			else:
				if seg.size() >= WindowStateTable.LA_SPAN_MIN:
					out.append(seg)
				seg = [cell]
		if seg.size() >= WindowStateTable.LA_SPAN_MIN:
			out.append(seg)
	return out


## The single open-sash cell of each unit whose sash roll fired (5-15% of units).
static func sash_cells(u0: float, wlen: float, vmin: float, vmax: float, yscale: float,
		style: int, shops: bool, street: bool, role: int, seed: float, arch: int,
		weather: float, slot: int = 0, nb: int = -1) -> Array:
	var out: Array = []
	var occ := WindowStateTable.occ_of(arch)
	if occ == WindowStateTable.OCC_NONE or occ == WindowStateTable.OCC_OFFICE:
		return out
	var cells := window_cells(u0, wlen, vmin, vmax, yscale, style, shops, street, role, seed, slot, nb)
	if cells.is_empty():
		return out
	var sq := int(seed * 255.0 + 0.5)
	var band := WindowStateTable.era_band(HouseholdUnits.era_of(sq, weather))
	var upkeep := HouseholdUnits.upkeep_of(sq, weather)
	var rnb: int = nb if nb >= 0 else BuildingRhythm.solve_bays(wlen, RhythmTable.bay_w(slot))
	var units := _wall_units(cells, occ, style, band, sq, upkeep, rnb)
	for c in cells:
		var cell: Cell = c
		var uk := HouseholdUnits.unit_of(occ, style, cell.bay, cell.flr, rnb, sq)
		if uk.z == 0:
			continue
		var u: Dictionary = units.get(Vector2i(uk.x, uk.y), {})
		if u.is_empty():
			continue
		if cell.bay == int(u["sash_bay"]) and cell.flr == int(u["sash_flr"]):
			out.append(cell)
	return out
