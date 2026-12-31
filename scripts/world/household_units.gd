# TAKAVERSE — WINDOW STATE SYSTEM: the household unit map + per-unit state decode.
#
# This is the CPU half of the occupancy tier WS-D0 found missing: between the building
# (WinDNA/MatDNA/Bio) and the window (lit rolls, interiors) there was no flat, no office
# suite, no vacancy. A UNIT is a pure function of what the shader already has per fragment
# — (style, archetype, bay, floor, n_bays, seed byte) — so the GPU derives the identical
# map with zero new vertex data. THE SHADER'S ws_* BLOCK IN building_facade.gdshader IS
# THE BIT-EXACT TWIN OF THIS FILE (the wl_pcg pairing family): every DISCRETE decision
# here compares an INTEGER hash residue against the INTEGER thresholds in
# WindowStateTable, so the two sides can never disagree at a float boundary (WS-D3).
#
# CONSUMERS: building_facade.gdshader (paints states), window_light_pool.gd (skips
# state-dark cells, tints omnis curtain-modified, replays the WS-D4 wake remap),
# FacadeGrid.laundry_cells/sash_cells (build-time streams), main.gd (window manifest),
# tools/check_window_states.gd (the per-building audit).
#
# UNIT MAP (WS-D1):
#   WALK-UP styles 0/7: the painted stair core repeats at bay = core_bay (mod 6)
#     (wl_hash salt 6 — the existing roll). Each 6-bay period splits at the core into
#     a LEFT flat (local bays 1-2) and a RIGHT flat (local 3-5): one unit per floor per
#     stair side. The core cell itself (local 0) belongs to no unit.
#   WALK-UP other styles (mixed corners): two units per floor, split mid-face.
#   TOWER: K = 2 + (whash2u(0,0,seed,14) % 3) units per floor, contiguous bay spans.
#   OFFICE / INSTITUTIONAL: the whole floor. HERITAGE: the whole floor (narrow plots).
#   VILLA: the whole building (ubay = 0, uflr = 0).
#   NONE (informal/industrial/construction/landmark): no units, no states.
#
# wl_hash2 salts claimed here (WS-D3): 8 era, 14 tower K, 15 dominant state,
# 16 colourway, 17 cover base, 18 sash, 19 laundry, 20 cover jitter, 21 taped,
# 22 night wake rank, 23 blind openness.
class_name HouseholdUnits
extends RefCounted

const NO_UNIT := Vector3i(-1, -1, 0)


# --- bit-exact GDScript replicas of the shader's integer hashes (uint32 on int64;
# keep in lockstep with wl_pcg/wl_hash/ws_h2u in building_facade.gdshader) ---
static func _pcg(v: int) -> int:
	v = (v * 747796405 + 2891336453) & 0xFFFFFFFF
	v = (((v >> ((v >> 28) + 4)) ^ v) * 277803737) & 0xFFFFFFFF
	return ((v >> 22) ^ v) & 0xFFFFFFFF


## Full uint32 residue of the wl_hash2 chain — the integer the state system rolls on.
static func h2u(bay: int, flr: int, seed_q: int, salt: int) -> int:
	return _pcg(_pcg(_pcg(bay + 19) + flr * 3) + seed_q * 8 + salt + 40503)


static func h2f(bay: int, flr: int, seed_q: int, salt: int) -> float:
	return float(h2u(bay, flr, seed_q, salt)) / 4294967296.0


static func _whash(bay: int, flr: int, seed_q: int, salt: int) -> float:
	return float(_pcg(_pcg(_pcg(bay + 1) + flr) + seed_q * 8 + salt)) / 4294967296.0


## The style-0/7 stair-core bay (wl_hash salt 6 — shared with the painted core, the
## rear-face blank strip, FacadeGrid and the pool). -1 for styles without one.
static func core_bay(style: int, seed_q: int) -> int:
	if style != 0 and style != 7:
		return -1
	return int(_whash(0, 0, seed_q, 6) * 6.0)


## WinDNA.era, moved onto the auditable hash (WS-D3): wl_hash2 salt 8, weather-biased.
## MIRROR of decode_dna's era line in building_facade.gdshader.
static func era_of(seed_q: int, weather: float) -> float:
	return clampf(h2f(0, 0, seed_q, 8) - 0.45 * weather, 0.0, 1.0)


## Bio.upkeep replay (salts 9/10 — MIRROR of decode_bio in the shader). The state
## system reads only upkeep (the BOARDED gate); paint_age/exposure stay shader-side.
static func upkeep_of(seed_q: int, weather: float) -> float:
	var h1 := h2f(0, 0, seed_q, 9)
	var h2 := h2f(0, 0, seed_q, 10)
	var paint_age := clampf(0.22 + weather * 0.55 \
		+ (h1 - 0.42) * 0.85 * (1.0 - 0.55 * weather), 0.0, 1.0)
	return clampf((1.0 - paint_age) * 0.78 + (h2 - 0.5) * 0.22 + 0.08, 0.0, 1.0)


# ---------------------------------------------------------------------------
# Unit resolution. unit_of returns (ubay, uflr, 1) or NO_UNIT; span_of returns
# the unit's contiguous bay range on this face as (lo, len).
# ---------------------------------------------------------------------------

static func unit_of(occ: int, style: int, bay: int, flr: int, n_bays: int,
		seed_q: int) -> Vector3i:
	if occ == WindowStateTable.OCC_NONE or n_bays <= 0 or bay < 0 or bay >= n_bays:
		return NO_UNIT
	match occ:
		WindowStateTable.OCC_WALKUP:
			if style == 0 or style == 7:
				var c := core_bay(style, seed_q)
				var local := (bay - c + 48) % 6
				if local == 0:
					return NO_UNIT   # the stair core cell belongs to no household
				var k8 := (bay - c + 48) / 6
				var side := 0 if local <= 2 else 1
				return Vector3i(k8 * 2 + side, flr, 1)
			# mixed-use walk-up on a non-core style: two flats per floor, split mid-face
			var half := 0 if bay * 2 < n_bays else 1
			return Vector3i(half, flr, 1)
		WindowStateTable.OCC_TOWER:
			var k := 2 + (h2u(0, 0, seed_q, 14) % 3)
			return Vector3i(mini(k - 1, (bay * k) / n_bays), flr, 1)
		WindowStateTable.OCC_OFFICE, WindowStateTable.OCC_INSTITUTIONAL, \
		WindowStateTable.OCC_HERITAGE:
			return Vector3i(0, flr, 1)
		WindowStateTable.OCC_VILLA:
			return Vector3i(0, 0, 1)
	return NO_UNIT


static func span_of(occ: int, style: int, bay: int, flr: int, n_bays: int,
		seed_q: int) -> Vector2i:
	match occ:
		WindowStateTable.OCC_WALKUP:
			if style == 0 or style == 7:
				var c := core_bay(style, seed_q)
				var local := (bay - c + 48) % 6
				if local == 0:
					return Vector2i(bay, 0)
				var p0 := bay - local   # this period's core bay (may be < 0 by up to 5)
				var lo := p0 + 1 if local <= 2 else p0 + 3
				var hi := p0 + 2 if local <= 2 else p0 + 5
				lo = maxi(lo, 0)
				hi = mini(hi, n_bays - 1)
				return Vector2i(lo, maxi(hi - lo + 1, 0))
			var half := 0 if bay * 2 < n_bays else 1
			var mid := (n_bays + 1) / 2
			return Vector2i(0, mid) if half == 0 else Vector2i(mid, n_bays - mid)
		WindowStateTable.OCC_TOWER:
			var k := 2 + (h2u(0, 0, seed_q, 14) % 3)
			var ix := mini(k - 1, (bay * k) / n_bays)
			var lo2 := (ix * n_bays + k - 1) / k
			var hi2 := n_bays - 1 if ix == k - 1 else ((ix + 1) * n_bays + k - 1) / k - 1
			return Vector2i(lo2, maxi(hi2 - lo2 + 1, 0))
		WindowStateTable.OCC_OFFICE, WindowStateTable.OCC_INSTITUTIONAL, \
		WindowStateTable.OCC_HERITAGE, WindowStateTable.OCC_VILLA:
			return Vector2i(0, n_bays)
	return Vector2i(0, 0)


# ---------------------------------------------------------------------------
# Per-unit state decode — MIRROR of ws_decode_unit in building_facade.gdshader.
# Returns a Dictionary the pool/streams/audit read; cache it per (ubay, uflr).
#   cls        dominant state (WindowStateTable.ST_*)
#   cw         curtain colourway index
#   pat        pattern id
#   cover      curtain drawn-cover base 0.45..0.90 (per-cell jitter is cover_cell)
#   blind      blind openness 0.25..0.80
#   sash_bay/sash_flr   the ONE open-sash cell, or -1
#   tape_bay/tape_flr   the ONE taped-newspaper cell, or -1
#   la_lo/la_len        the laundry span (bays), len 0 = none
#   awake      night wake gate (WS-D4)
# ---------------------------------------------------------------------------

static func decode_unit(occ: int, style: int, band: int, seed_q: int, upkeep: float,
		ubay: int, uflr: int, span_lo: int, span_len: int) -> Dictionary:
	var scale: int = WindowStateTable.SCALE
	var h_cls := h2u(ubay, uflr, seed_q, 15) % scale
	var cls := -1
	if style == 1:
		var shut: int = WindowStateTable.SHUTTER_SHARE[band]
		if h_cls < shut:
			cls = WindowStateTable.ST_SHUTTER
		else:
			h_cls = ((h_cls - shut) * scale) / (scale - shut)
	if cls < 0:
		cls = WindowStateTable.pick_state(occ, band, h_cls)
	if cls == WindowStateTable.ST_BOARDED and upkeep >= WindowStateTable.BOARD_UPKEEP_MAX:
		cls = WindowStateTable.ST_VACANT   # boarding demands a derelict biography
	var currow := 3 if occ == WindowStateTable.OCC_INSTITUTIONAL else band
	var cw := WindowStateTable.pick_curtain(currow, h2u(ubay, uflr, seed_q, 16) % scale)
	var cover := 0.45 + 0.45 * float(h2u(ubay, uflr, seed_q, 17) % 1000) * 0.001
	var blind := 0.25 + 0.55 * float(h2u(ubay, uflr, seed_q, 23) % 1000) * 0.001

	var out := {"cls": cls, "cw": cw, "pat": WindowStateTable.CUR_PAT[cw],
		"cover": cover, "blind": blind, "sash_bay": -1, "sash_flr": -1,
		"tape_bay": -1, "tape_flr": -1, "la_lo": 0, "la_len": 0,
		"awake": (h2u(ubay, uflr, seed_q, 22) % scale) < WindowStateTable.WAKE_P[style]}

	var accent_ok := cls == WindowStateTable.ST_CURTAIN \
		or cls == WindowStateTable.ST_BARE or cls == WindowStateTable.ST_MESH
	# accents need a unit with at least two cells on the face (WS-D5a): a single-cell
	# unit whose only window opens or is taped reads as per-window confetti again
	if not accent_ok or span_len <= 1:
		return out
	var rbase := occ * 3 + band

	var hs := h2u(ubay, uflr, seed_q, 18)
	if (hs % scale) < WindowStateTable.SASH_RATE[rbase]:
		out["sash_bay"] = span_lo + ((hs / scale) % span_len)
		out["sash_flr"] = ((hs / (scale * 8)) % 4) if occ == WindowStateTable.OCC_VILLA else uflr

	var ht := h2u(ubay, uflr, seed_q, 21)
	if band <= 1 and (ht % scale) < WindowStateTable.TAPE_RATE[rbase]:
		var tb: int = span_lo + ((ht / scale) % span_len)
		var tf: int = ((ht / (scale * 8)) % 4) if occ == WindowStateTable.OCC_VILLA else uflr
		if tb == int(out["sash_bay"]) and tf == int(out["sash_flr"]):
			tb = span_lo + ((tb - span_lo + 1) % span_len)   # never tape the open sash
		out["tape_bay"] = tb
		out["tape_flr"] = tf

	if span_len >= WindowStateTable.LA_SPAN_MIN:
		var hl := h2u(ubay, uflr, seed_q, 19)
		if (hl % scale) < WindowStateTable.LA_RATE[rbase]:
			var want := WindowStateTable.LA_SPAN_MIN + ((hl / scale) \
				% (WindowStateTable.LA_SPAN_MAX - WindowStateTable.LA_SPAN_MIN + 1))
			var la_len: int = mini(want, span_len)
			if la_len >= WindowStateTable.LA_SPAN_MIN:
				out["la_lo"] = span_lo + ((hl / (scale * 16)) % (span_len - la_len + 1))
				out["la_len"] = la_len
	return out


## The WS-D4 rank remap: uniform on [0,1] by construction, so every lit threshold
## keeps its exact fraction while lit windows concentrate inside awake units.
## MIRROR of ws_r_eff in the shader; the pool feeds its cached per-window r through it.
static func r_eff(style: int, r_win: float, awake: bool) -> float:
	var wp := float(WindowStateTable.WAKE_P[style]) / float(WindowStateTable.SCALE)
	if wp >= 0.9999:
		return r_win
	return r_win * wp if awake else wp + r_win * (1.0 - wp)


## Per-cell curtain cover (unit base + jitter, salt 20) — feeds the glow tint.
static func cover_cell(cover: float, bay: int, flr: int, seed_q: int) -> float:
	var j := float(h2u(bay, flr, seed_q, 20) % 1000) * 0.001
	return clampf(cover + (j - 0.5) * 0.24, 0.25, 1.0)


## Does this cell's state kill emission? (vacant/boarded unit, or the taped pane.)
static func emission_dark(u: Dictionary, bay: int, flr: int) -> bool:
	var cls := int(u["cls"])
	if cls == WindowStateTable.ST_VACANT or cls == WindowStateTable.ST_BOARDED \
			or cls == WindowStateTable.ST_SHUTTER:
		return true
	return bay == int(u["tape_bay"]) and flr == int(u["tape_flr"])


## The curtain-modified glow tint for a lit cell (WS-D4) — the pool paints its omni
## with this; the audit asserts the shader formula against it. White for stateless.
static func emis_tint(u: Dictionary, bay: int, flr: int, seed_q: int) -> Color:
	var cls := int(u["cls"])
	if cls == WindowStateTable.ST_CURTAIN:
		var open_cell: bool = bay == int(u["sash_bay"]) and flr == int(u["sash_flr"])
		var cov := 0.0 if open_cell else cover_cell(float(u["cover"]), bay, flr, seed_q)
		var a: Color = WindowStateTable.CUR_A[int(u["cw"])]
		var warm := Color(
			minf(a.r * WindowStateTable.EMIS_WMUL + WindowStateTable.EMIS_WADD.r, 1.2),
			minf(a.g * WindowStateTable.EMIS_WMUL + WindowStateTable.EMIS_WADD.g, 1.2),
			minf(a.b * WindowStateTable.EMIS_WMUL + WindowStateTable.EMIS_WADD.b, 1.2))
		var t := cov * WindowStateTable.EMIS_STRENGTH
		return Color(1.0 + (warm.r - 1.0) * t, 1.0 + (warm.g - 1.0) * t,
			1.0 + (warm.b - 1.0) * t)
	if cls == WindowStateTable.ST_BLINDS:
		var shutf := (1.0 - float(u["blind"])) * 0.40
		return Color(1.0 - shutf, 1.0 - shutf, 1.0 - shutf * 0.9)
	return Color(1.0, 1.0, 1.0)
