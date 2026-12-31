# TAKAVERSE — Dhaka district model. All of the "what do buildings look like HERE" policy lives in
# this file: real-geography district polygons (WGS84, researched + cross-checked against
# OpenStreetMap Nominatim), per-district height ranges + facade palettes + style classes, and a
# verified-landmark override table for towers whose OSM footprints carry no height data
# (City Centre 37F, Bangladesh Bank 31F, Shanta Pinnacle 40F...). Every landmark coordinate was
# validated to sit inside a real footprint of assets/dhaka.geojson.
#
# main.gd asks per footprint: style/floors/color/weathering/shopfront -> packed into the merged
# building mesh (COLOR + UV2) and consumed by assets/shaders/building_facade.gdshader.
# This file is part of the world-cache signature: editing it triggers a city rebuild.
class_name DhakaDistricts
extends RefCounted

# Facade style ids — shared contract with building_facade.gdshader (UV2.x = style + 8 * shopfront).
const STYLE_RCC := 0            # default Dhaka fabric: RCC frame + brick infill apartments
const STYLE_OLD_CITY := 1       # puran Dhaka: narrow painted shophouses, shutters, decay
const STYLE_CBD := 2            # Motijheel-style concrete office block (banks, 60s-90s)
const STYLE_GLASS := 3          # Gulshan/Karwan Bazar corporate curtain wall
const STYLE_INFORMAL := 4       # basti: corrugated CI-sheet shacks
const STYLE_INSTITUTIONAL := 5  # colonial red brick / cream government blocks
const STYLE_INDUSTRIAL := 6     # Tejgaon sheds and factories
const STYLE_VILLA := 7          # low-rise planned: cantonment bungalows, old villas

# Facade palettes (sRGB). Index = "pal" id in the district table.
const PAL_WARM := 0       # generic/Mohammadpur sand + tan renders
const PAL_COOL := 1       # Dhanmondi/Lalmatia residential PASTEL plaster (name kept for the district
                          # table's "pal": 1 references; it is no longer a cool palette — see PL-D1)
const PAL_OLD := 2        # old-city saturated paint: salmon/mint/sky/ochre
const PAL_UPSCALE := 3    # Gulshan/Banani clean whites + warm beiges
const PAL_CBD := 4        # aged cream/grey office tile, dusty blue mosaic
const PAL_TIN := 5        # galvanized sheet greys (rust added in shader)
const PAL_INST := 6       # brick red + institutional cream
const PAL_IND := 7        # pale industrial greys
const PAL_GLASS := 8      # curtain-wall spandrel/panel blue-greys
# PALETTE ENFORCEMENT (PL-D1). Dhaka's palette is a WARM score: sun-bleached whitewash and cream
# plaster as the base chord, ochre/sand/dusty-pink mid-tones, brick-red and rust accents, then small
# high-chroma punches (painted shutters/grilles/doors + signage) that the ACCENT system carries —
# NOT the body. Blue-gray belongs to glass and sky only.
#
# PL-D0 measured the tables themselves as the root cause: five of the nine palettes were grey BY
# TABLE (mean saturation < 0.12) before any runtime aging, and TIN + IND were actively blue
# (hue 197-210). The runtime fade in building_color() only costs a further 7-31% of an already-tiny
# saturation, so no amount of fade tuning could have recovered warmth — it had to be fixed at source.
# Mean saturation per table, before -> after: WARM .318->.318 (kept), RESIDENTIAL .086->.268,
# OLD .381->.392, UPSCALE .076->.155, CBD .098->.244, TIN .068->.327, INST .459 (kept), IND
# .048->.156, GLASS .283 (kept — legitimately cool). Every swatch stays inside plausible painted-
# plaster reflectance (linear 0.02-0.87); the only sub-0.02 channels are the complement channels of
# pre-existing saturated pigments (marigold 0xC9A227, brick 0x9E3B2B), which is physically correct.
#
# REFERENCE BASIS (Mandate rule 5 — logged per table):
#   0 WARM        Mohammadpur/Shyamoli mid-rise plaster renders: sand + tan with a painted minority
#   1 RESIDENTIAL Dhanmondi/Lalmatia RCC walk-ups: pastel plaster — cream, pale yellow, dusty pink/
#                 salmon, peach, tan, with a mint/sage/pale-sky MINORITY (3 of 12). Widest spread of
#                 any table (sd 0.125) because the brief demands wide per-building variance here.
#   2 OLD CITY    Shakhari Bazar / Armanitola / Farashganj: limewash + whitewash cream BASE, ochre
#                 and exposed brick mid-tones; the deep painted greens/blues stay a minority here
#                 because the ACCENT system carries old-city chroma on shutters/doors/grilles.
#   3 UPSCALE     Gulshan/Banani: clean warm whites, ivory, beige stone cladding (low but non-zero
#                 chroma — upscale Dhaka is warm-white, never grey-white).
#   4 CBD         Motijheel/Dilkusha: aged cream + tan office tile, ochre, terracotta trim, with the
#                 grey/dusty-blue mosaic kept as a minority (CBD is exempt from warm-dominance).
#   5 TIN         Karail/Sattola/Geneva Camp corrugated galvanized iron. The single biggest cold
#                 field in the city (10,196 buildings): was six blue-greys. Real basti tin is
#                 weathered galvanized, then overwhelmingly RUSTED (orange-brown), plus painted
#                 sheets (faded green, faded blue) and red-oxide primer. Shader rust rides on top.
#   6 INST        Dhaka University / Curzon Hall / BUET: red brick + institutional cream.
#   7 IND         Tejgaon industrial: pale sand/cream render, warm grey, rust staining.
#   8 GLASS       Curtain-wall spandrel blue-greys — the ONE table that is meant to be cool.
const _PALETTES: Array = [
	[0xD9CBAE, 0xCFC0A2, 0xE3D8C2, 0xC9BBA0, 0xD6C49A, 0xBFB5A2, 0xDDD3C4, 0xC8B08C],
	[0xE8DCC0, 0xF0E2C8, 0xE6C9A8, 0xDFAF95, 0xD98C7A, 0xE9D48A, 0xD8C46A, 0xC9D6B4,
		0xAFC9BE, 0xA8C0CE, 0xE3D3C4, 0xCBA98C],
	[0xE2CF9C, 0xD8BC7A, 0xE8DCC0, 0xCDBB98, 0xDCC8A4, 0xC9B79C, 0xD9B08C, 0xE4D6B4, 0xBDB29C, 0xD2A98E, 0xC4C0A6, 0xB8A88E, 0xE6DDCB, 0xCFA868],
	[0xEFE6D4, 0xE8DAB8, 0xE2CFA0, 0xDCD0BC, 0xD8C2A2, 0xEDE6DA],
	[0xDCCFAE, 0xCBBE9C, 0xC2B08A, 0xB89C74, 0xD6C8AE, 0xA8A296, 0x9CA4A8, 0xC08A62],
	[0xA89C8E, 0x968A7C, 0xB4A390, 0x8E6B4A, 0xA0653C, 0x7A5A48, 0x6E8A6A, 0x5E7E86,
		0x9E4F3A, 0x8C9096],
	[0xD9CDB2, 0xCFC2A6, 0xE2D6BC, 0xC7B793, 0xD8C08C, 0xB98F6E],
	[0xC0B6A4, 0xAEA492, 0xC9BFA8, 0x9C9080, 0xA8907C, 0xB4AFA6],
	[0x5A7A8C, 0x4C6B7F, 0x8C9499, 0x3F5A6B, 0x6B8899, 0x76828A],
]

# ---------------------------------------------------------------------------
# District table — consolidated from an 11-agent research pass over real Dhaka geography
# (Wikipedia/Banglapedia/press + OSM), each boundary cross-checked so the neighbourhood's
# Nominatim centroid falls inside its polygon. Order = priority: first polygon containing a
# point wins, so small carve-outs (Karail slum, Geneva Camp, Secretariat) sit ABOVE the big
# areas they punch into. poly = [lat, lon, lat, lon, ...]; floors = [min, typical, max] for
# ordinary infill buildings (landmark towers come from _LANDMARKS). commercial = odds an
# unclassified building gets a ground-floor shopfront; weather = monsoon grime 0..1.
# ---------------------------------------------------------------------------
const _DISTRICTS: Array = [
	{"name": "Hegyvidék", "style": 7, "pal": 3, "floors": [2, 5, 7], "commercial": 0.1, "weather": 0.22, "poly": [47.51, 19.0086, 47.5084, 19.0209, 47.5061, 19.0248, 47.495, 19.0238, 47.4953, 19.0262, 47.4883, 19.0304, 47.4881, 19.0263, 47.4864, 19.0228, 47.485, 19.022, 47.4828, 19.0228, 47.4854, 19.0178, 47.4838, 19.0198, 47.4839, 19.0165, 47.4828, 19.0138, 47.4846, 19.0095, 47.4838, 19.0052, 47.481, 19.0044, 47.4822, 18.9995, 47.4812, 18.9931, 47.4785, 18.9921, 47.4763, 18.987, 47.481, 18.98, 47.4813, 18.9781, 47.4789, 18.978, 47.4795, 18.9758, 47.4761, 18.9703, 47.4823, 18.9637, 47.4863, 18.9551, 47.4843, 18.9523, 47.4824, 18.9471, 47.487, 18.9415, 47.4884, 18.9417, 47.4915, 18.9359, 47.4979, 18.9399, 47.497, 18.9446, 47.4993, 18.9455, 47.5012, 18.9439, 47.5035, 18.9441, 47.5071, 18.9339, 47.5124, 18.9383, 47.5125, 18.9399, 47.5171, 18.9429, 47.5175, 18.9448, 47.5226, 18.9353, 47.5207, 18.9335, 47.5222, 18.9269, 47.5243, 18.928, 47.5246, 18.9304, 47.5226, 18.9353, 47.5336, 18.9348, 47.5269, 18.9467, 47.5257, 18.9473, 47.5279, 18.9496, 47.5282, 18.9523, 47.5247, 18.9577, 47.5202, 18.973, 47.5173, 18.9967]},
	{"name": "Várnegyed", "style": 1, "pal": 2, "floors": [2, 5, 7], "commercial": 0.25, "weather": 0.22, "poly": [47.5075, 19.027, 47.506, 19.0335, 47.5015, 19.0368, 47.4925, 19.0425, 47.492, 19.0375, 47.4985, 19.032, 47.505, 19.0255]},
	{"name": "Víziváros", "style": 1, "pal": 2, "floors": [2, 5, 7], "commercial": 0.35, "weather": 0.38, "poly": [47.515, 19.029, 47.515, 19.04, 47.4985, 19.042, 47.5015, 19.0368, 47.506, 19.0335, 47.5075, 19.027]},
	{"name": "Gellérthegy-Tabán", "style": 7, "pal": 3, "floors": [2, 5, 7], "commercial": 0.08, "weather": 0.25, "poly": [47.4925, 19.022, 47.4925, 19.048, 47.484, 19.051, 47.48, 19.04, 47.48, 19.022]},
	{"name": "Belváros", "style": 1, "pal": 2, "floors": [2, 5, 7], "commercial": 0.75, "weather": 0.35, "poly": [47.499, 19.045, 47.498, 19.0545, 47.493, 19.061, 47.487, 19.06, 47.486, 19.0555]},
	{"name": "Lipótváros", "style": 1, "pal": 2, "floors": [2, 5, 7], "commercial": 0.6, "weather": 0.3, "poly": [47.514, 19.044, 47.5115, 19.054, 47.498, 19.0545, 47.499, 19.045]},
	{"name": "Terézváros", "style": 1, "pal": 2, "floors": [2, 5, 7], "commercial": 0.6, "weather": 0.42, "poly": [47.5115, 19.054, 47.516, 19.068, 47.513, 19.076, 47.498, 19.056]},
	{"name": "Erzsébetváros", "style": 1, "pal": 2, "floors": [2, 5, 7], "commercial": 0.6, "weather": 0.55, "poly": [47.498, 19.056, 47.513, 19.076, 47.506, 19.085, 47.499, 19.083, 47.494, 19.06]},
	{"name": "Józsefváros", "style": 1, "pal": 2, "floors": [2, 5, 7], "commercial": 0.4, "weather": 0.62, "poly": [47.494, 19.06, 47.499, 19.083, 47.496, 19.089, 47.48, 19.089, 47.486, 19.068, 47.49, 19.062]},
	{"name": "Ferencváros", "style": 1, "pal": 2, "floors": [2, 5, 7], "commercial": 0.35, "weather": 0.5, "poly": [47.488, 19.059, 47.486, 19.068, 47.48, 19.089, 47.471, 19.089, 47.471, 19.066, 47.483, 19.058]},
	{"name": "Újlipótváros", "style": 0, "pal": 0, "floors": [2, 5, 7], "commercial": 0.4, "weather": 0.32, "poly": [47.523, 19.046, 47.523, 19.066, 47.5115, 19.056, 47.514, 19.044]},
	{"name": "Városliget", "style": 5, "pal": 6, "floors": [2, 5, 7], "commercial": 0.1, "weather": 0.25, "poly": [47.521, 19.076, 47.518, 19.089, 47.509, 19.088, 47.513, 19.076]},
	{"name": "Újbuda", "style": 0, "pal": 0, "floors": [2, 5, 7], "commercial": 0.3, "weather": 0.38, "poly": [47.484, 19.051, 47.48, 19.04, 47.48, 19.022, 47.471, 19.022, 47.471, 19.06]},
]

# Fallback for points outside every polygon — the generic Dhaka fabric.
const _DEFAULT_DISTRICT := {"name": "Budapest", "style": STYLE_RCC, "pal": PAL_WARM,
	"floors": [2, 4, 7], "commercial": 0.2, "weather": 0.4, "poly": []}

# ---------------------------------------------------------------------------
# LAND VALUE (lv, 0..1) — the master affluence/desirability scalar, calibrated to real Dhaka land
# prices. Kept as a name->lv table (not inline on every row) so it's tunable in one place. lv is
# INDEPENDENT of `commercial` (land-use) and `weather` (grime): Motijheel is dear land AND grimy
# AND commercial. lv drives material finish, floor-height premium, balcony/compound treatment,
# how many footprints graduate to nicer styles, and — the strongest poverty read — how prevalent
# unfinished rebar-topped concrete is (see main.gd bare-frame gate). District lookup already wins
# for carve-outs: a Karail shack on Gulshan lake reads its basti lv (~0.05), not Gulshan's.
const _LAND_VALUE := {"Hegyvidék": 0.9, "Várnegyed": 0.92, "Víziváros": 0.75, "Gellérthegy-Tabán": 0.85, "Belváros": 0.88, "Lipótváros": 0.92, "Terézváros": 0.8, "Erzsébetváros": 0.62, "Józsefváros": 0.45, "Ferencváros": 0.5, "Újlipótváros": 0.82, "Városliget": 0.85, "Újbuda": 0.65}
const _DEFAULT_LAND_VALUE := 0.45   # generic Dhaka fabric + any un-tabled zone


# Master affluence scalar for a district record (0 poorest .. 1 richest).
func land_value(d: Dictionary) -> float:
	return float(_LAND_VALUE.get(d.get("name", ""), _DEFAULT_LAND_VALUE))


# ===========================================================================
# DISTRICT DNA — the personality system. Three hand-authored PRIMARY axes (density, wealth, age);
# every SECONDARY trait (maintenance, greenery, noise, parking, pedestrian/traffic load, lighting,
# security, construction churn...) is DERIVED from those three + the existing style/commercial, so
# a district's whole character lives in a few numbers and stays internally consistent. Any generator
# calls district_dna(d) once and reads the profile instead of hard-coding per-district behaviour.
# ===========================================================================

# URBAN DENSITY (0 open/planned/leafy .. 1 crushed-together/no-sky). Drives block packing feel,
# tree/parking room, sky visibility, pedestrian crowding, and traffic congestion.
const _URBAN_DENSITY := {"Hegyvidék": 0.25, "Várnegyed": 0.55, "Víziváros": 0.75, "Gellérthegy-Tabán": 0.25, "Belváros": 0.92, "Lipótváros": 0.85, "Terézváros": 0.92, "Erzsébetváros": 0.97, "Józsefváros": 0.92, "Ferencváros": 0.8, "Újlipótváros": 0.85, "Városliget": 0.15, "Újbuda": 0.65}
const _DEFAULT_DENSITY := 0.62

# BUILDING AGE (0 brand-new/constantly-redeveloped .. 1 oldest/most-aged stock). Drives paint/roof
# condition, window styles, renovation vs decay, and how often you see fresh construction.
const _BUILDING_AGE := {"Hegyvidék": 0.5, "Várnegyed": 0.95, "Víziváros": 0.8, "Gellérthegy-Tabán": 0.55, "Belváros": 0.92, "Lipótváros": 0.85, "Terézváros": 0.88, "Erzsébetváros": 0.9, "Józsefváros": 0.88, "Ferencváros": 0.75, "Újlipótváros": 0.55, "Városliget": 0.8, "Újbuda": 0.55}
const _DEFAULT_AGE := 0.55


func urban_density(d: Dictionary) -> float:
	return float(_URBAN_DENSITY.get(d.get("name", ""), _DEFAULT_DENSITY))

func building_age(d: Dictionary) -> float:
	return float(_BUILDING_AGE.get(d.get("name", ""), _DEFAULT_AGE))

# Road/infrastructure upkeep scalar (0 broken/potholed .. 1 pristine) — the `maintenance` DNA trait
# without the dict alloc, for hot per-road/per-cell loops (RoadDetailSystem). Age-aware: an old
# wealthy core (Motijheel) reads rougher than its land value alone, a new posh area smoother.
func road_condition(d: Dictionary) -> float:
	return clampf(0.12 + 0.78 * land_value(d) - 0.28 * building_age(d), 0.0, 1.0)


# Full personality profile for a district: the 3 primary axes + every derived secondary trait, all
# 0..1. Generators call this once and read what they need. Derivations are intentionally simple and
# monotonic so the numbers stay legible and tunable; tweak a primary and the whole character shifts.
func district_dna(d: Dictionary) -> Dictionary:
	var de := urban_density(d)
	var lv := land_value(d)
	var ag := building_age(d)
	var co := float(d.get("commercial", 0.25))
	var gw := float(d.get("weather", 0.6))   # existing monsoon-grime axis
	return {
		# --- primary (hand-authored) ---
		"density": de, "wealth": lv, "age": ag,
		# --- derived secondary traits ---
		"maintenance": clampf(0.12 + 0.78 * lv - 0.28 * ag, 0.0, 1.0),          # upkeep / cleanliness
		"infrastructure": clampf(0.15 + 0.70 * lv + 0.12 * (1.0 - ag) - 0.08 * de, 0.0, 1.0),
		"lighting": clampf(0.10 + 0.82 * lv, 0.0, 1.0),                          # street-light coverage/quality
		"greenery": clampf(0.04 + 0.62 * lv * (1.0 - de) + 0.12 * (1.0 - de), 0.0, 1.0),  # trees/gardens
		"parking": clampf(0.72 * lv * (1.0 - de), 0.0, 1.0),                     # off/on-street parking room
		"pedestrian": clampf(0.18 + 0.48 * de + 0.42 * co, 0.0, 1.0),           # sidewalk crowd density
		"traffic": clampf(0.14 + 0.46 * de + 0.46 * co, 0.0, 1.0),             # congestion / horn load
		"noise": clampf(0.10 + 0.40 * de + 0.42 * co + 0.10 * (1.0 - lv), 0.0, 1.0),
		"security": clampf(0.05 + 0.90 * lv, 0.0, 1.0),                          # guards/gates/CCTV
		"vehicle_quality": clampf(0.08 + 0.85 * lv, 0.0, 1.0),                   # parked-car niceness
		"shop_quality": clampf(0.10 + 0.80 * lv - 0.10 * ag, 0.0, 1.0),
		"construction": clampf(0.15 + 0.55 * (1.0 - ag) * lv, 0.0, 1.0),         # active building churn
		"decay": clampf(0.5 * ag + 0.5 * gw - 0.3 * lv, 0.0, 1.0),               # visible deterioration
	}


# Architectural morphology biases — form and plot behaviour, independent of colour. BuildingKit
# consumes this profile once per footprint so districts remain distinguishable in grayscale.
func district_morphology(d: Dictionary) -> Dictionary:
	var style := int(d.get("style", STYLE_RCC))
	var name := String(d.get("name", ""))
	var dna := district_dna(d)
	var m := {
		"attached": 0.15 + float(dna["density"]) * 0.35,
		"stilt": 0.42 + float(dna["wealth"]) * 0.25,
		"balcony": 0.48,
		"podium": float(dna["wealth"]) * 0.45,
		"courtyard": 0.12 + (1.0 - float(dna["density"])) * 0.25,
		"compound": float(dna["security"]) * (1.0 - float(dna["density"])),
		"incremental": float(dna["decay"]) * 0.45,
		"service_roof": 0.30,
		"setback": (1.0 - float(dna["density"])) * (0.35 + float(dna["wealth"]) * 0.45),
	}
	match style:
		STYLE_OLD_CITY:
			m.merge({"attached": 0.96, "stilt": 0.02, "balcony": 0.36, "podium": 0.02,
				"courtyard": 0.06, "compound": 0.01, "incremental": 0.94,
				"service_roof": 0.75, "setback": 0.01}, true)
		STYLE_INFORMAL:
			m.merge({"attached": 0.92, "stilt": 0.0, "balcony": 0.03, "podium": 0.0,
				"courtyard": 0.16, "compound": 0.02, "incremental": 1.0,
				"service_roof": 0.68, "setback": 0.04}, true)
		STYLE_CBD:
			m.merge({"attached": 0.42, "stilt": 0.08, "balcony": 0.04, "podium": 0.78,
				"courtyard": 0.10, "compound": 0.05, "incremental": 0.08,
				"service_roof": 0.92, "setback": 0.22}, true)
		STYLE_GLASS:
			m.merge({"attached": 0.10, "stilt": 0.12, "balcony": 0.20, "podium": 0.94,
				"courtyard": 0.18, "compound": 0.62, "incremental": 0.02,
				"service_roof": 0.96, "setback": 0.86}, true)
		STYLE_VILLA:
			m.merge({"attached": 0.01, "stilt": 0.05, "balcony": 0.64, "podium": 0.0,
				"courtyard": 0.28, "compound": 0.98, "incremental": 0.06,
				"service_roof": 0.18, "setback": 0.95}, true)
		STYLE_INSTITUTIONAL:
			m.merge({"attached": 0.04, "stilt": 0.02, "balcony": 0.10, "podium": 0.12,
				"courtyard": 0.88, "compound": 0.78, "incremental": 0.04,
				"service_roof": 0.35, "setback": 0.72}, true)
		STYLE_INDUSTRIAL:
			m.merge({"attached": 0.18, "stilt": 0.0, "balcony": 0.0, "podium": 0.05,
				"courtyard": 0.08, "compound": 0.55, "incremental": 0.15,
				"service_roof": 1.0, "setback": 0.64}, true)
	if name == "Dhanmondi" or name == "Wari-Sutrapur":
		m["stilt"] = 0.86
		m["balcony"] = 0.90
	if name == "Gulshan" or name == "Banani":
		m["podium"] = 0.96
		m["setback"] = 0.90
	return m

# ---------------------------------------------------------------------------
# Verified landmark heights (metres) for buildings whose OSM footprint has no usable height tag.
# Floor counts / heights verified against Wikipedia, tallest-buildings lists and press; every
# coordinate below was checked to fall INSIDE a real footprint of assets/dhaka.geojson (points
# snapped to the footprint interior where the published coordinate missed by a few metres).
# Matched point-in-footprint at build time, so entries win even for unnamed footprints.
# [lat, lon, height_m, "name/source note", optional massing hint]
# Hint keys (all optional): "m" = massing ("setback" = podium + inset tower), "pf" podium floors
# OR "ph" podium height metres, "inset" tower inset metres, "style"/"tint"(hex sRGB)/"weather"
# facade overrides. Tints are pre-linearised in setup().
# ---------------------------------------------------------------------------
const _LANDMARKS: Array = []   # Budapest landmarks come from OSM 3D parts + tools/budapest

var _geo  # GeoJsonProjector (duck-typed; avoids a hard preload cycle)
var _polys: Array = []            # PackedVector2Array per district, world metres
var _poly_bounds: Array = []      # Rect2 per district for the cheap pre-test
var _cell_cache := {}             # Vector2i(64 m cell) -> district index (lazy)
var _landmark_cells := {}         # Vector2i(128 m cell) -> Array of landmark indices
var _landmarks_world: Array = []  # Vector2 per landmark
var _landmark_hints: Array = []   # resolved massing-hint Dictionary per landmark ({} if none)
var _palettes_linear: Array = []  # Array[Array[Color]] pre-linearised

const CELL := 64.0
const LM_CELL := 128.0


func setup(geo) -> void:
	_geo = geo
	_polys.clear()
	_poly_bounds.clear()
	for d in _DISTRICTS:
		var src: Array = d["poly"]
		var pts := PackedVector2Array()
		var bmin := Vector2(INF, INF)
		var bmax := Vector2(-INF, -INF)
		for k in range(0, src.size(), 2):
			var w: Vector2 = _geo.project(float(src[k]), float(src[k + 1]))
			pts.push_back(w)
			bmin = bmin.min(w)
			bmax = bmax.max(w)
		_polys.append(pts)
		_poly_bounds.append(Rect2(bmin, bmax - bmin))
	_landmarks_world.clear()
	_landmark_cells.clear()
	_landmark_hints.clear()
	for li in _LANDMARKS.size():
		var lm: Array = _LANDMARKS[li]
		var w: Vector2 = _geo.project(float(lm[0]), float(lm[1]))
		_landmarks_world.append(w)
		var hint := {}
		if lm.size() > 4 and lm[4] is Dictionary:
			hint = (lm[4] as Dictionary).duplicate()
			if hint.has("tint"):
				var hexv := int(hint["tint"])
				hint["tint"] = Color(float((hexv >> 16) & 0xFF) / 255.0,
					float((hexv >> 8) & 0xFF) / 255.0, float(hexv & 0xFF) / 255.0).srgb_to_linear()
		_landmark_hints.append(hint)
		var key := Vector2i(int(floor(w.x / LM_CELL)), int(floor(w.y / LM_CELL)))
		# register in the 3x3 neighbourhood so footprints spanning cell borders still find it
		for dy in range(-1, 2):
			for dx in range(-1, 2):
				var k2 := Vector2i(key.x + dx, key.y + dy)
				if not _landmark_cells.has(k2):
					_landmark_cells[k2] = []
				_landmark_cells[k2].append(li)
	_palettes_linear.clear()
	for pal in _PALETTES:
		var cols: Array = []
		for hexv in pal:
			var c := Color(float((hexv >> 16) & 0xFF) / 255.0, float((hexv >> 8) & 0xFF) / 255.0,
				float(hexv & 0xFF) / 255.0).srgb_to_linear()
			cols.append(c)
		_palettes_linear.append(cols)
	_cell_cache.clear()


# District record for a world-space point (64 m cell cache: ~50k pip tests for 200k buildings).
func district_at(p: Vector2) -> Dictionary:
	var key := Vector2i(int(floor(p.x / CELL)), int(floor(p.y / CELL)))
	var idx: int = _cell_cache.get(key, -2)
	if idx == -2:
		idx = -1
		var c := Vector2((float(key.x) + 0.5) * CELL, (float(key.y) + 0.5) * CELL)
		for i in _polys.size():
			if _poly_bounds[i].has_point(c) and Geometry2D.is_point_in_polygon(c, _polys[i]):
				idx = i
				break
		_cell_cache[key] = idx
	return _DISTRICTS[idx] if idx >= 0 else _DEFAULT_DISTRICT


# Verified landmark override: {} when this footprint is no landmark, else
# {"h": height metres, "hint": massing-hint Dictionary ({} if the entry has none)}.
func landmark_info(pts: PackedVector2Array) -> Dictionary:
	var key := Vector2i(int(floor(pts[0].x / LM_CELL)), int(floor(pts[0].y / LM_CELL)))
	var cands: Array = _landmark_cells.get(key, [])
	for li in cands:
		if Geometry2D.is_point_in_polygon(_landmarks_world[li], pts):
			return {"h": float(_LANDMARKS[li][2]), "name": String(_LANDMARKS[li][3]),
				"hint": _landmark_hints[li]}
	return {}


func landmark_height_m(pts: PackedVector2Array) -> float:
	var info := landmark_info(pts)
	return float(info["h"]) if not info.is_empty() else -1.0


# ---------------------------------------------------------------------------
# Per-building policy. r/r2 are decorrelated 0..1 footprint hashes from main.gd so results
# stay deterministic across rebuilds.
# ---------------------------------------------------------------------------
const _INSTITUTIONAL_BTYPES := ["school", "university", "college", "hospital", "government",
	"public", "civic", "train_station", "museum", "mosque", "temple", "church", "cathedral",
	"academic", "dormitory", "religious", "community_use", "kindergarten"]
const _INDUSTRIAL_BTYPES := ["industrial", "warehouse", "factory", "hangar", "depot"]
const _COMMERCIAL_BTYPES := ["commercial", "retail", "office", "mixed", "supermarket", "hotel",
	"shop", "restaurant", "mall", "residential;commercial"]


func building_style(d: Dictionary, btype: String, area: float, r: float,
		arterial := false, derelict := false) -> int:
	if btype in _INDUSTRIAL_BTYPES:
		return STYLE_INDUSTRIAL
	if btype in _INSTITUTIONAL_BTYPES:
		return STYLE_INSTITUTIONAL
	var ds: int = d["style"]
	# land value tilts the graduation gates: rich zones push more footprints up to pukka/glass,
	# poor zones drop more to tin. lv is a district constant so the outcome stays deterministic.
	var lv := land_value(d)
	match ds:
		STYLE_INFORMAL:
			# a few pukka buildings poke out of every basti (a touch more where land is dearer)
			return STYLE_RCC if area > 160.0 and r > (0.82 - 0.35 * lv) else STYLE_INFORMAL
		STYLE_CBD:
			if btype in _COMMERCIAL_BTYPES or area > 260.0 or r > 0.45:
				# newer bank towers in the CBD are glassy; most stock is aging concrete. Affluent
				# CBD land (Motijheel/Gulshan-adjacent) skews glassier and at lower area threshold.
				# `not derelict` for the same reason as the GLASS branch below: an abandoned
				# curtain wall has lost its glazing and is no longer a curtain wall.
				return STYLE_GLASS if not derelict and r > (0.90 - 0.30 * lv) \
					and area > (320.0 - 130.0 * lv) else STYLE_CBD
			return STYLE_RCC
		STYLE_GLASS:
			# MM-D0 failure 1. This branch used to be an OR-chain:
			#   area > (440 - 140*lv) or (commercial and area > 180) or r > (0.93 - 0.20*lv)
			# In Gulshan (lv 0.95) the roll alone was `r > 0.74`, so a QUARTER of every
			# footprint became curtain wall on a coin toss, and the area gate at 307 m2
			# caught most of the rest — 49% of Gulshan and 55% of Banani rendered as one
			# dark glass skin. It was also inverted against the CBD branch above, which
			# is an AND: the districts that should be glassiest were gated more strictly
			# than the residential ones.
			#
			# Gulshan and Banani are diplomatic-residential in real Dhaka: RCC apartment
			# blocks and villas, with curtain wall confined to the avenue and the circles.
			# So glass now needs what it needs in reality — a main road to face, a plot
			# big enough and a commercial programme — ANDed, not ORed.
			# `derelict` excludes glass: a curtain wall abandoned long enough to read as
			# derelict would have lost its glazing — that is a different building.
			if arterial and not derelict and area > (300.0 - 60.0 * lv) \
					and (btype in _COMMERCIAL_BTYPES or r > (0.55 - 0.25 * lv)):
				return STYLE_GLASS
			return STYLE_RCC
		STYLE_OLD_CITY:
			return STYLE_OLD_CITY
		STYLE_INDUSTRIAL:
			return STYLE_INDUSTRIAL if area > 120.0 or r < 0.6 else STYLE_RCC
		STYLE_INSTITUTIONAL:
			return STYLE_INSTITUTIONAL if area > 150.0 or r < 0.5 else STYLE_RCC
		STYLE_VILLA:
			return STYLE_VILLA
	# residential fabric: sheds/tiny outbuildings read as tin — and more of them in poorer areas
	if area < (22.0 + 26.0 * (1.0 - lv)) and r < (0.5 + 0.18 * (1.0 - lv)):
		return STYLE_INFORMAL
	return STYLE_RCC


func building_floors(d: Dictionary, style: int, area: float, r: float, r2: float) -> float:
	var f: Array = d["floors"]
	var fmin := float(f[0])
	var ftyp := float(f[1])
	var fmax := float(f[2])
	match style:
		STYLE_INFORMAL:
			# RS2-D6 (RHYTHM & SCALE height-spread fix). This line used to read
			# `return 1.0 + (1.0 if r > 0.75 else 0.0)` — a coin flip that could only ever
			# emit 1 or 2 storeys, so Karail, Sattola and Geneva Camp each rendered as a
			# single height band no matter what their profile histogram said. The calibrated
			# sampler could not rescue them either: main.gd gates CityIdentity.floors_for to
			# RCC/OLD_CITY/CBD/GLASS, so an informal footprint never reaches the histogram.
			# The shape below matches the researched marginal (~70/24/6 across 1/2/3F) and
			# adds the thin pukka minority that is actually there: 4-6 storey concrete
			# walk-ups on the bigger road-frontage plots, tin behind them. `r2` is a stream
			# decorrelated from `r`, so the tall minority is not conditioned on the style roll.
			# The area gate is what puts these on the road frontages: Karail's median plot is
			# 24 m2, so only the larger consolidated plots (which is where the concrete stock
			# actually stands) can carry a walk-up at all.
			if r2 > 0.955 and area >= 40.0:
				return 4.0 + floorf((r2 - 0.955) / 0.015)
			if r > 0.94:
				return 3.0
			return 2.0 if r > 0.70 else 1.0
		STYLE_INDUSTRIAL:
			return clampf(1.0 + r * 2.5, 1.0, 4.0)
		STYLE_VILLA:
			return clampf(1.0 + r * 3.0, fmin, fmax)
		STYLE_INSTITUTIONAL:
			var fl := fmin + r * (ftyp - fmin) * 2.0
			if area > 800.0:
				fl += r2 * (fmax - ftyp)
			return clampf(fl, fmin, fmax)
	# skewed distribution: most buildings near typical, a tail reaching for fmax. Land value lifts
	# the tail — affluent plots build closer to fmax, poor plots stay squat.
	var lv := land_value(d)
	var fl := lerpf(fmin, ftyp, minf(r * 1.6, 1.0))
	if r > 0.72:
		fl = lerpf(ftyp, fmax, (r - 0.72) / 0.28 * clampf(r2 + 0.25, 0.0, 1.0) * (0.75 + 0.5 * lv))
	# plot size caps ambition: tiny plots can't carry towers, big plots push up in CBD/glass zones
	# (and dear land opens the tower push earlier).
	if area < 45.0:
		fl = minf(fl, 4.0)
	elif area < 90.0:
		fl = minf(fl, ftyp + 2.0)
	elif area > 600.0 and (style == STYLE_CBD or style == STYLE_GLASS) and r2 > (0.55 - 0.35 * lv):
		fl = maxf(fl, ftyp + (fmax - ftyp) * (0.4 + 0.35 * lv))
	return maxf(fl, 1.0)


func floor_height(style: int, lv := _DEFAULT_LAND_VALUE) -> float:
	var base := 3.05
	match style:
		STYLE_INDUSTRIAL:
			return 4.2
		STYLE_GLASS:
			base = 3.4
		STYLE_CBD:
			base = 3.3
		STYLE_INSTITUTIONAL:
			return 3.8
		STYLE_INFORMAL:
			return 2.6
	# airy ceilings are a premium: affluent RCC/CBD/GLASS/villa flats run taller storeys (±~0.3 m)
	return base + (lv - _DEFAULT_LAND_VALUE) * 0.55


func building_color(d: Dictionary, style: int, seed: float, fam: float, era := -1) -> Color:
	var pal_id: int = d["pal"]
	# style overrides the district palette where the material demands it
	match style:
		STYLE_GLASS:
			pal_id = PAL_GLASS
		STYLE_INFORMAL:
			pal_id = PAL_TIN
		STYLE_INSTITUTIONAL:
			pal_id = PAL_INST
		STYLE_INDUSTRIAL:
			pal_id = PAL_IND
		STYLE_OLD_CITY:
			pal_id = PAL_OLD
	var pal: Array = _palettes_linear[pal_id]
	var c: Color = pal[int(fam * float(pal.size())) % pal.size()]
	var lv := land_value(d)
	var ag := building_age(d)
	# Identity-layer era stratum (optional, -1 = classic path): the era overrides the DISTRICT
	# age for the fade math, so a pre-71 survivor between 2000s blocks reads chalked while its
	# neighbours stay crisp — same palette family, no hue break with the district identity.
	var fade_age := ag
	match era:
		0: fade_age = maxf(ag, 0.85)          # heritage_pre71: heavily sun-worn
		1: fade_age = maxf(ag, 0.62)          # walkup_7290: aged paint
		3: fade_age = minf(ag, 0.18)          # modern_08plus: near-fresh finish
		5: fade_age = 1.0                     # derelict: fully chalked
	# mild land-value shade: poorer stock reads a touch dingier, affluent a touch cleaner/brighter.
	# (Heavy grime still rides `weather` in the shader — this is only a gentle base-tone nudge.)
	var sh := 0.93 + 0.11 * lv
	# renovation minority: in older districts a small share of buildings are freshly repainted —
	# a crisp, saturated facade standing out among faded neighbours (the odd renovated plot).
	# (era 5 never reads renovated; era 3 IS the fresh stratum so it skips the boost gate.)
	if ag > 0.55 and fam > 0.88 and era != 5:
		var boost := 1.05 + 0.06 * lv
		return Color(minf(c.r * boost, 1.0), minf(c.g * boost, 1.0), minf(c.b * boost, 1.0), seed)
	# aged paint fades: chalked, sun-bleached facades desaturate and dim a little. Old Dhaka reads
	# weathered and washed-out; a new Gulshan block stays crisp.
	# PALETTE (PL-D2): this used to fade every channel toward the SAME luminance, i.e. toward a
	# NEUTRAL grey — so a sun-bleached facade lost its hue outright and the aging pass became the
	# second half of the palette collapse. Real limewash/distemper chalks toward a warm dusty cream
	# as the binder powders out; it does not go neutral. So the fade target is now a WARM grey
	# (r>g>b at matched luminance), which is exactly the brief's "faded versions of the same warmth,
	# desaturated by the aging pass, not gray by default". Strength also eased 0.34 -> 0.24 now that
	# the source tables (PL-D1) carry real chroma to spend.
	var fade := fade_age * 0.24
	var lum := c.r * 0.30 + c.g * 0.59 + c.b * 0.11
	var dim := sh * (1.0 - fade_age * 0.10)
	if era == 5:
		dim *= 0.88   # derelict: visibly dimmer than even its oldest neighbours
	var fr := lum * 1.07
	var fg := lum * 1.005
	var fb := lum * 0.895
	return Color(minf(lerpf(c.r, fr, fade) * dim, 1.0), minf(lerpf(c.g, fg, fade) * dim, 1.0),
		minf(lerpf(c.b, fb, fade) * dim, 1.0), seed)


func building_weather(d: Dictionary, r2: float) -> float:
	return clampf(float(d["weather"]) + (r2 - 0.5) * 0.3, 0.05, 1.0)


func wants_shopfront(d: Dictionary, style: int, btype: String, floors: float, r2: float) -> bool:
	if style == STYLE_INFORMAL or style == STYLE_INSTITUTIONAL or style == STYLE_VILLA \
			or style == STYLE_INDUSTRIAL or floors < 2.0:
		return false
	if btype in _COMMERCIAL_BTYPES:
		return true
	return r2 < float(d["commercial"])


func parapet_height(style: int, floors: float, r: float, lv := _DEFAULT_LAND_VALUE) -> float:
	if style == STYLE_INFORMAL or style == STYLE_GLASS or style == STYLE_INDUSTRIAL or floors < 2.0:
		return 0.0
	# affluent roofs get taller finished coping / railed parapets; poor roofs a raw low lip
	return 0.42 + r * 0.33 + lv * 0.35


# Compound boundary wall + gate along the road frontage — standalone houses and institutions
# in Dhaka almost always sit behind one. Caller must also have found a street-facing wall.
func wants_compound(d: Dictionary, style: int, floors: float, area: float, shops: bool) -> bool:
	if shops:
		return false
	var lv := land_value(d)
	if style == STYLE_VILLA:
		return true
	if style == STYLE_INSTITUTIONAL:
		return area > 150.0
	if style == STYLE_RCC:
		# standalone houses everywhere; affluent apartment blocks stay walled even when they rise
		return floors <= 2.0 or (lv >= 0.68 and area > 120.0)
	if style == STYLE_INDUSTRIAL:
		# real RMG factories sit behind a boundary wall; scrappier low-value sheds often don't
		return area > 200.0 and lv >= 0.28
	return false


# Political-poster / cinema-poster band on street-level walls: dense and tattered in the old
# city and worn commercial fabric, absent in upscale/guarded districts.
func wants_posters(d: Dictionary, style: int, shops: bool, r: float) -> bool:
	if shops or (style != STYLE_RCC and style != STYLE_OLD_CITY):
		return false
	var odds := 0.15 + float(d["weather"]) * 0.45
	if style == STYLE_OLD_CITY:
		odds += 0.15
	return r < odds
