# TAKAVERSE — architectural identity layer (Layer 0-4 of the identity program).
# Loads assets/dhaka_profile.json (the real-Dhaka calibration contract built by
# tools/dhaka_profile/) and turns it into deterministic per-building decisions:
# calibrated height sampling (district-model fallback population only), era
# strata, street-coherent commerce, character scoring and analog anchors.
#
# COMPAT (see COMPAT.md): this class only shapes INPUTS to the existing
# pipeline (floors / style / massing biases / weather / palette / gates).
# It writes no vertex data of its own, adds no draw calls, no new hash salts,
# and never touches the lit-window contract. Deterministic from footprint
# hashes; part of the world-cache signature.
class_name CityIdentity
extends RefCounted

# --- phase gating -----------------------------------------------------------
# Districts consuming the calibrated identity layer. Phase 1 proved the system
# on the maximum-contrast pair (Gulshan + Old Dhaka); Phase 4 rolled out to ALL
# districts. Set ALL_DISTRICTS=false + list names to re-gate for debugging.
const ALL_DISTRICTS := true
const CALIBRATED: PackedStringArray = ["Gulshan", "Old Dhaka"]

const PROFILE_PATH := "res://assets/dhaka_profile.json"

# era ids — index contract with dhaka_profile.json "eras"
const ERA_PRE71 := 0
const ERA_WALKUP := 1
const ERA_SPEC := 2
const ERA_MODERN := 3
const ERA_CONSTRUCTION := 4
const ERA_DERELICT := 5

var enabled := false
var _by_name := {}          # district name -> compiled record
var _default := {}
var _analog_cells := {}     # Vector2i(128 m cell) -> Array of analog indices (3x3 registered)
var _analogs: Array = []    # {kind, pos: Vector2, name, hint: Dictionary}

const ANALOG_CELL := 128.0
# Analog shell presets: how each analog kind enters the landmark pipeline. h = shell height,
# style/tint/weather feed the existing hint contract (tint pre-linearised at setup).
const _ANALOG_PRESETS := {
	"grand_mosque": {"h": 13.0, "style": 5, "tint": 0xF2EFE8, "weather": 0.18},
	"star_mosque": {"h": 9.0, "style": 5, "tint": 0xEFEAE0, "weather": 0.45},
	"market": {"h": 9.6, "style": 2, "tint": 0xCFC7B2, "weather": 0.55},
	"palace": {"h": 11.0, "style": 5, "tint": 0xD98A8A, "weather": 0.40},
	"mansion": {"h": 8.4, "style": 1, "tint": 0xC9A227, "weather": 0.72},
}


func setup() -> bool:
	enabled = false
	if not FileAccess.file_exists(PROFILE_PATH):
		push_warning("CityIdentity: %s missing — identity layer disabled" % PROFILE_PATH)
		return false
	var txt := FileAccess.get_file_as_string(PROFILE_PATH)
	var data: Variant = JSON.parse_string(txt)
	if typeof(data) != TYPE_DICTIONARY:
		push_warning("CityIdentity: profile parse failed — identity layer disabled")
		return false
	var dd: Dictionary = data
	_analogs.clear()
	_analog_cells.clear()
	for name in (dd.get("districts", {}) as Dictionary):
		var src: Dictionary = (dd["districts"] as Dictionary)[name]
		_by_name[name] = _compile(src)
		for a in (src.get("analogs", []) as Array):
			var kind := String((a as Dictionary).get("kind", ""))
			if not _ANALOG_PRESETS.has(kind):
				continue
			var preset: Dictionary = _ANALOG_PRESETS[kind]
			var hexv := int(preset["tint"])
			var hint := {
				"shell": kind, "style": int(preset["style"]), "weather": float(preset["weather"]),
				"tint": Color(float((hexv >> 16) & 0xFF) / 255.0, float((hexv >> 8) & 0xFF) / 255.0,
					float(hexv & 0xFF) / 255.0).srgb_to_linear(),
			}
			var pos := Vector2(float((a as Dictionary)["x"]), float((a as Dictionary)["z"]))
			var ai := _analogs.size()
			_analogs.append({"kind": kind, "pos": pos,
				"name": String((a as Dictionary).get("name", kind)), "h": float(preset["h"]),
				"hint": hint})
			var key := Vector2i(int(floor(pos.x / ANALOG_CELL)), int(floor(pos.y / ANALOG_CELL)))
			for dy in range(-1, 2):
				for dx in range(-1, 2):
					var k2 := Vector2i(key.x + dx, key.y + dy)
					if not _analog_cells.has(k2):
						_analog_cells[k2] = []
					(_analog_cells[k2] as Array).append(ai)
	_default = _compile(dd.get("default_district", {}))
	enabled = not _by_name.is_empty()
	return enabled


# Analog-landmark lookup, mirroring DhakaDistricts.landmark_info: {} when this footprint
# anchors no analog, else {"h", "name", "hint"} ready for the existing landmark route.
func analog_info(pts: PackedVector2Array) -> Dictionary:
	if _analogs.is_empty():
		return {}
	var key := Vector2i(int(floor(pts[0].x / ANALOG_CELL)), int(floor(pts[0].y / ANALOG_CELL)))
	for ai in (_analog_cells.get(key, []) as Array):
		var a: Dictionary = _analogs[ai]
		if Geometry2D.is_point_in_polygon(a["pos"], pts):
			return {"h": float(a["h"]), "name": String(a["name"]),
				"hint": (a["hint"] as Dictionary).duplicate()}
	return {}


# Per-district promotion probability for the neighborhood-mosque kit (untagged fabric in the
# 90-650 m² window; known tagged/named mosques promote unconditionally at the call site).
func mosque_p(dname: String) -> float:
	return float(_rec(dname)["mosque_p"])


# Height-band ordering of the eras: which stratum owns the low vs high quantiles of the
# district histogram. Construction sits with its speculative peers; derelict is old-low stock.
const _ERA_HEIGHT_ORDER: Array = [ERA_PRE71, ERA_DERELICT, ERA_WALKUP, ERA_SPEC,
	ERA_CONSTRUCTION, ERA_MODERN]
# How much a building's roll may escape its era band (0 = strict stratification). The escape
# blend re-distorts the mixture by ~this fraction — kept small so histograms stay calibrated
# while the odd tall-old / short-new exception survives.
const _ERA_BAND_ESCAPE := 0.15


func _compile(src: Dictionary) -> Dictionary:
	var floors := PackedFloat32Array()
	var cum := PackedFloat32Array()
	var acc := 0.0
	for pair in (src.get("height_hist", []) as Array):
		floors.push_back(float(pair[0]))
		acc += float(pair[1])
		cum.push_back(acc)
	# guard against rounding: force the last cum to 1
	if not cum.is_empty():
		cum[cum.size() - 1] = 1.0
	var mix: Array = src.get("era_mix", [])
	var emix := PackedFloat32Array()
	var eacc := 0.0
	for w in mix:
		eacc += float(w)
		emix.push_back(eacc)
	if not emix.is_empty():
		emix[emix.size() - 1] = 1.0
	# Era height BANDS: each era owns a quantile slice of the height histogram, sized by its
	# share and ordered old->low / new->high. The mixture of banded draws is uniform by
	# construction, so the district histogram stays exactly calibrated under era conditioning.
	var band0 := PackedFloat32Array()
	var band1 := PackedFloat32Array()
	band0.resize(6)
	band1.resize(6)
	if mix.size() == 6:
		var start := 0.0
		for e in _ERA_HEIGHT_ORDER:
			var w := float(mix[e])
			band0[e] = start
			band1[e] = maxf(w, 0.0001)
			start += w
	else:
		for e in 6:
			band0[e] = 0.0
			band1[e] = 1.0
	return {
		"hist_floors": floors, "hist_cum": cum, "era_cum": emix,
		"band0": band0, "band1": band1,
		"abias": float(src.get("arterial_height_bias", 0.45)),
		"chr_bias": float(src.get("character_bias", 0.6)),
		"mosque_p": float(src.get("mosque_promotion_p", 0.0)),
		"grand_mosque": bool(src.get("grand_mosque", false)),
	}


func _rec(dname: String) -> Dictionary:
	return _by_name.get(dname, _default)


# Does this district consume the calibrated layer this phase?
func calibrated(dname: String) -> bool:
	return enabled and (ALL_DISTRICTS or dname in CALIBRATED)


# --- Layer 1+2: calibrated era-stratified height ----------------------------
# Inverse-CDF sample of the district's researched height histogram for the
# MODEL-fallback population (hsrc==3, fabric styles only — see main.gd).
# r = the building's r3 stream (uniform, deterministic); r2 jitters within the
# bucket. era >= 0 stratifies the draw into that era's quantile BAND (old->low,
# new->high) with a small escape blend; the band mixture reproduces the district
# histogram by construction. `arterial` pushes the quantile toward the top of
# the SAME histogram so towers cluster on main roads (residual delta audited).
func floors_for(dname: String, r: float, r2: float, arterial: bool, era := -1) -> float:
	var rc := _rec(dname)
	var fl: PackedFloat32Array = rc["hist_floors"]
	var cum: PackedFloat32Array = rc["hist_cum"]
	if fl.is_empty():
		return -1.0
	var q := r
	if era >= 0 and era < 6:
		# 15% of buildings fully escape their era band (exceptions: the odd tall-old or
		# short-new). A FULL escape keeps the mixture exactly uniform — a partial lerp
		# would re-distort the calibrated histogram (measured L1 0.2-0.35, rejected).
		if fposmod(r2 * 7.31, 1.0) >= _ERA_BAND_ESCAPE:
			q = float(rc["band0"][era]) + r * float(rc["band1"][era])
	var bias: float = rc["abias"]
	if arterial:
		q = 1.0 - (1.0 - q) * (1.0 - 0.55 * bias)
	else:
		# near-neutral: the arterial push affects few buildings (~3-14% front arterials),
		# so the interior compensation must be tiny or the whole district slides down.
		q *= 1.0 - 0.03 * bias
	for i in cum.size():
		if q <= cum[i]:
			return maxf(fl[i] + (r2 - 0.5) * 0.35, 1.0)
	return fl[fl.size() - 1]


# --- Layer 2: era strata ----------------------------------------------------
# District-weighted era roll. The caller then expresses the era through
# existing levers (style/floors band/massing/palette/weather/gates).
func era_for(dname: String, r_era: float) -> int:
	var rc := _rec(dname)
	var cum: PackedFloat32Array = rc["era_cum"]
	if cum.is_empty():
		return -1
	for i in cum.size():
		if r_era <= cum[i]:
			return i
	return ERA_SPEC


# --- Layer 1/3: street-coherent commerce ------------------------------------
# Same-street shopfront correlation: buildings fronting the same road stretch
# share a base roll, so bazaar streets and quiet streets emerge as units.
# Key is canonical for both carriageway sides and A->B direction.
static func street_unit(nr: Dictionary) -> float:
	if nr.is_empty():
		return -1.0
	var d: Vector2 = nr["dir"]
	if d.x < -0.0001 or (absf(d.x) <= 0.0001 and d.y < 0.0):
		d = -d
	var pnt: Vector2 = nr["point"]
	var along := floorf(pnt.dot(d) / 56.0)
	var cross := floorf(pnt.dot(Vector2(-d.y, d.x)) / 14.0)
	var ang := floorf((d.angle() + PI) * 5.093)
	return fposmod(absf(sin(along * 12.9898 + cross * 78.233 + ang * 37.719) * 43758.5453), 1.0)


# --- Layer 4: character -----------------------------------------------------
# Per-building character score 0..1 (patina/clutter/irregularity scalar) from
# era + district bias + building hash. Consumed as multiplicative density
# gates on EXISTING detail streams + a weather nudge.
static func character(era: int, chr_bias: float, lv: float, r_chr: float) -> float:
	var e := 0.5
	match era:
		ERA_PRE71: e = 0.92
		ERA_WALKUP: e = 0.68
		ERA_SPEC: e = 0.45
		ERA_MODERN: e = 0.12
		ERA_CONSTRUCTION: e = 0.30
		ERA_DERELICT: e = 1.0
	return clampf(0.42 * e + 0.34 * chr_bias + 0.10 * (1.0 - lv) + 0.22 * (r_chr - 0.5), 0.0, 1.0)


func chr_bias(dname: String) -> float:
	return float(_rec(dname)["chr_bias"])
