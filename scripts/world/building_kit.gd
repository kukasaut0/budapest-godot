# TAKAVERSE — deterministic architectural archetype registry. Archetypes define programme,
# massing, frontage grammar and roof kit; they are not colour presets. MassingComposer bakes every
# selected recipe into the existing chunk-merged city mesh, so catalogue growth adds no draw call.
class_name BuildingKit
extends RefCounted

# --- massing recipe tokens ---
const MASS_PRISM := 0
const MASS_TOWER := 1
const MASS_STEPPED := 2
const MASS_SKELETON := 3
const MASS_BARE_TOP := 4
const MASS_STILT := 5
const MASS_SHOPHOUSE := 6
const MASS_PODIUM_APARTMENT := 7
const MASS_VILLA := 8
const MASS_COURTYARD := 9
const MASS_INFORMAL_CLUSTER := 10
const MASS_INDUSTRIAL_SHED := 11
const MASS_LANDMARK := 12

# --- roof grammar tokens ---
const ROOF_CROWDED_INCREMENTAL := 0
const ROOF_RESIDENTIAL_CLUSTER := 1
const ROOF_PREMIUM_SCREEN := 2
const ROOF_OFFICE_PLANT := 3
const ROOF_VILLA_GABLE := 4
const ROOF_INSTITUTIONAL := 5
const ROOF_INDUSTRIAL := 6
const ROOF_INFORMAL := 7
const ROOF_REBAR := 8
const ROOF_LANDMARK := 9

# --- recognizable programme archetypes (stable ids packed into facade metadata) ---
const ARCH_OLD_SHOPHOUSE := 0
const ARCH_NARROW_WALKUP := 1
const ARCH_DHANMONDI_STILT := 2
const ARCH_MIDRISE_BALCONY := 3
const ARCH_AFFLUENT_PODIUM := 4
const ARCH_MOTIJHEEL_SLAB := 5
const ARCH_CURTAIN_OFFICE := 6
const ARCH_MIXED_CORNER := 7
const ARCH_VILLA := 8
const ARCH_INSTITUTIONAL_COURTYARD := 9
const ARCH_INDUSTRIAL_SHED := 10
const ARCH_INFORMAL_CLUSTER := 11
const ARCH_ACTIVE_CONSTRUCTION := 12
const ARCH_UNFINISHED_TOP := 13
const ARCH_LANDMARK := 14

const TOWER_MIN_FLOORS := 12.0
const TOWER_MIN_AREA := 280.0
const TOWER_MAX_VERTS := 24
const STEP_MIN_FLOORS := 15.0
const STEP_MIN_AREA := 320.0
const STEP_WEALTH := 0.6
const STEP_MAX_AGE := 0.5
const STEP_CROWN_ODDS := 0.6

# The full grammar is legible in one place. `front` is consumed by detail policy and documentation;
# `mass` and `roof` drive geometry. IDs remain stable because they are cached and packed in UV2.
const ARCHETYPES: Array = [
	{"id": "old_dhaka_shophouse", "mass": MASS_SHOPHOUSE, "roof": ROOF_CROWDED_INCREMENTAL,
		"front": "attached shops + blank party walls"},
	{"id": "narrow_rcc_walkup", "mass": MASS_PRISM, "roof": ROOF_RESIDENTIAL_CLUSTER,
		"front": "single recessed gate + stair-core strip"},
	{"id": "dhanmondi_stilt_apartment", "mass": MASS_STILT, "roof": ROOF_RESIDENTIAL_CLUSTER,
		"front": "stilt parking + gate + balcony stacks"},
	{"id": "midrise_balcony_apartment", "mass": MASS_PRISM, "roof": ROOF_RESIDENTIAL_CLUSTER,
		"front": "entrance canopy + grouped balconies"},
	{"id": "affluent_podium_apartment", "mass": MASS_PODIUM_APARTMENT, "roof": ROOF_PREMIUM_SCREEN,
		"front": "finished lobby podium + guarded setback"},
	{"id": "motijheel_concrete_office_slab", "mass": MASS_TOWER, "roof": ROOF_OFFICE_PLANT,
		"front": "commercial base + concrete office bays"},
	{"id": "contemporary_curtain_office", "mass": MASS_STEPPED, "roof": ROOF_OFFICE_PLANT,
		"front": "glazed lobby + service core"},
	{"id": "mixed_use_corner", "mass": MASS_PODIUM_APARTMENT, "roof": ROOF_RESIDENTIAL_CLUSTER,
		"front": "wrapped corner commerce + upper housing"},
	{"id": "cantonment_villa", "mass": MASS_VILLA, "roof": ROOF_VILLA_GABLE,
		"front": "veranda + compound gate"},
	{"id": "institutional_courtyard_block", "mass": MASS_COURTYARD, "roof": ROOF_INSTITUTIONAL,
		"front": "formal entry + internal courtyard"},
	{"id": "industrial_shed_factory", "mass": MASS_INDUSTRIAL_SHED, "roof": ROOF_INDUSTRIAL,
		"front": "loading apron + sparse office strip"},
	{"id": "informal_incremental_cluster", "mass": MASS_INFORMAL_CLUSTER, "roof": ROOF_INFORMAL,
		"front": "attached rooms + narrow passages"},
	{"id": "active_construction_skeleton", "mass": MASS_SKELETON, "roof": ROOF_REBAR,
		"front": "scaffold + material access"},
	{"id": "occupied_unfinished_top", "mass": MASS_BARE_TOP, "roof": ROOF_REBAR,
		"front": "occupied base + unfinished extension"},
	{"id": "landmark_custom_shell", "mass": MASS_LANDMARK, "roof": ROOF_LANDMARK,
		"front": "bespoke shell; generic grid bypassed"},
]


static func archetype_name(arch: int) -> String:
	return String(ARCHETYPES[arch]["id"]) if arch >= 0 and arch < ARCHETYPES.size() else "unknown"


static func mass_for(arch: int) -> int:
	return int(ARCHETYPES[arch]["mass"])


static func roof_for(arch: int) -> int:
	return int(ARCHETYPES[arch]["roof"])


# Selection is entirely deterministic and visibly tied to use, district morphology, geometry and
# road relationship. Exotic recipes are gated; ordinary rectangles remain common but receive a
# functional frontage/crown grammar.
static func select_archetype(prm: Dictionary, morph: Dictionary, street_count: int) -> int:
	if not (prm["hint"] as Dictionary).is_empty():
		return ARCH_LANDMARK
	if bool(prm["construction"]):
		return ARCH_ACTIVE_CONSTRUCTION
	if bool(prm["bare"]):
		return ARCH_UNFINISHED_TOP
	var style := int(prm["style"])
	var floors := float(prm["floors"])
	var area := float(prm["area"])
	var shops := bool(prm["shops"])
	var btype := String(prm.get("btype", ""))
	var wealth := float(prm["lv"])
	var age := float(prm.get("age", 0.55))
	var r := float(prm.get("rk", 0.5))
	# Identity-layer era stratum (-1 = classic path). Era biases the massing grammar the way the
	# real decades did: 1990-2008 speculative stock is the stilt/cantilever generation, 2008+
	# graduates to finished podium apartments at lower wealth, pre-1990 stock never reads as a
	# podium/ziggurat product.
	var era := int(prm.get("era", -1))
	if style == DhakaDistricts.STYLE_INFORMAL:
		return ARCH_INFORMAL_CLUSTER
	if style == DhakaDistricts.STYLE_INDUSTRIAL:
		return ARCH_INDUSTRIAL_SHED
	if style == DhakaDistricts.STYLE_INSTITUTIONAL:
		return ARCH_INSTITUTIONAL_COURTYARD
	if style == DhakaDistricts.STYLE_VILLA:
		return ARCH_VILLA
	if style == DhakaDistricts.STYLE_OLD_CITY:
		return ARCH_OLD_SHOPHOUSE if shops or float(morph.get("attached", 0.0)) > 0.65 \
			else ARCH_NARROW_WALKUP
	if shops and street_count >= 2:
		return ARCH_MIXED_CORNER
	if style == DhakaDistricts.STYLE_GLASS:
		return ARCH_CURTAIN_OFFICE
	if style == DhakaDistricts.STYLE_CBD or btype == "office":
		return ARCH_MOTIJHEEL_SLAB
	if wealth >= (0.66 if era == 3 else 0.76) and area >= 190.0 and floors >= 7.0 \
			and r < 0.72 and (era < 0 or era >= 2):
		return ARCH_AFFLUENT_PODIUM
	if wants_pilotis(prm) and float(morph.get("stilt", 0.5)) + (1.0 - age) * 0.2 \
			+ (0.22 if era == 2 else 0.0) > 0.55:
		return ARCH_DHANMONDI_STILT
	if floors >= 4.0 and area >= 80.0:
		return ARCH_MIDRISE_BALCONY
	return ARCH_NARROW_WALKUP


static func wants_pilotis(prm: Dictionary) -> bool:
	# era 2 (1990-2008 speculative apartments) is Dhaka's stilt-parking generation: the roll
	# gate opens wider for that stratum in calibrated districts; era 0/1 stock predates it.
	var era := int(prm.get("era", -1))
	if era == 0 or era == 1:
		return false
	var stilt_odds := 0.78 if era == 2 else 0.62
	return int(prm["style"]) == DhakaDistricts.STYLE_RCC and not bool(prm["shops"]) \
		and not bool(prm["bare"]) and not bool(prm["construction"]) \
		and float(prm["floors"]) >= 5.0 and float(prm["area"]) >= 110.0 \
		and int(prm["nverts"]) <= 16 and float(prm["lv"]) >= 0.42 and float(prm["lv"]) <= 0.9 \
		and (prm["hint"] as Dictionary).is_empty() and float(prm["r11"]) < stilt_odds


static func wants_stepped(prm: Dictionary, dna: Dictionary) -> bool:
	if bool(prm["construction"]):
		return false
	# pre-1990 strata never read as ziggurat-crown podium towers (identity layer; -1 = classic)
	var era := int(prm.get("era", -1))
	if era == 0 or era == 1:
		return false
	var style := int(prm["style"])
	if style != DhakaDistricts.STYLE_CBD and style != DhakaDistricts.STYLE_GLASS:
		return false
	return float(prm["floors"]) >= STEP_MIN_FLOORS and float(prm["area"]) >= STEP_MIN_AREA \
		and float(dna["wealth"]) >= STEP_WEALTH and float(dna["age"]) <= STEP_MAX_AGE \
		and float(prm["rk"]) < STEP_CROWN_ODDS
