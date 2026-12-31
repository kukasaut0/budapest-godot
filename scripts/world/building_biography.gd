# TAKAVERSE — CAUSAL AGING: the CPU mirror of the per-building biography.
#
# The biography itself lives in `building_facade.gdshader` (`struct Bio` / `decode_bio`),
# because unlike the material family it needs no neighbour awareness — it is a pure
# function of the building's own weathering scalar and seed byte. What it DOES need is
# to be auditable, which the old system was not: WX-D0 found the weathering rolls used
# `hash11`, a sin-hash the file itself documents as not CPU-reproducible, so no audit
# could ever report what the city actually looked like.
#
# So the biography rolls on `wl_hash2` — the PCG integer hash that already carries the
# WindowLightPool pairing contract — and this file replays it exactly. Every number here
# must match the shader line for line; the audit's determinism check (e) is what proves
# it still does.
#
# PAIRING RULE: decode_bio() in the shader is the original. Salts 9/10/11 are the
# biography's; 12/13 belong to the repaint patch. If either side moves, move both.
class_name BuildingBiography
extends RefCounted

const SALT_PAINT := 9.0
const SALT_UPKEEP := 10.0
const SALT_EXPOSURE := 11.0

# Legal envelopes. These are the ranges decode_bio can actually produce given
# weather in [0.05, 1.0] and a hash in [0, 1); the audit asserts membership so a future
# edit to either side cannot silently drift out of the band the layers were tuned for.
const PAINT_MIN := 0.0
const PAINT_MAX := 1.0
const UPKEEP_MIN := 0.0
const UPKEEP_MAX := 1.0


## The wl_hash2 replay already exists and is already proven against the shader by the
## WindowLightPool pairing — reusing it is the point. A second private copy of a hash is
## exactly how the four BAY_W tables drifted apart before the RHYTHM pass consolidated them.
static func hash2(bay: int, flr: int, seed_byte: int, salt: int) -> float:
	return FacadeGrid._whash2(bay, flr, seed_byte, salt)


## The building's age state. `weather` is the value that rode UV2.y — district weathering
## already folded with era and (since WX-D1) the character score.
static func decode(seed_byte: int, weather: float) -> Dictionary:
	var h1 := hash2(0, 0, seed_byte, int(SALT_PAINT))
	var h2 := hash2(0, 0, seed_byte, int(SALT_UPKEEP))
	var h3 := hash2(0, 0, seed_byte, int(SALT_EXPOSURE))
	# The per-building spread NARROWS as the district weathers harder. Without this a
	# derelict block could roll a young paint age (h1 near 0), which then handed it a
	# high upkeep and produced 69 maintained-looking ruins. It is also true: nothing
	# stays freshly painted in Karail, so the fresh tail should not reach as far there.
	var paint_age := clampf(0.22 + weather * 0.55
		+ (h1 - 0.42) * 0.85 * (1.0 - 0.55 * weather), 0.0, 1.0)
	# upkeep is DERIVED FROM paint_age, not rolled independently. Rolling it on its own
	# hash was a real bug: it let a building carry 0.95 paint age with 0.82 upkeep
	# (1,418 buildings) and let derelict stock read as maintained (261), which is exactly
	# the mixed decay signal the brief forbids. Deriving it makes coherence structural
	# instead of something the audit has to police: the small independent term lets a
	# well-kept building with old paint exist, but the two can never CONTRADICT.
	var upkeep := clampf((1.0 - paint_age) * 0.78 + (h2 - 0.5) * 0.22 + 0.08, 0.0, 1.0)
	var exposure := clampf(0.20 + weather * 0.62 + (h3 - 0.5) * 0.42, 0.0, 1.0)
	# A repaint patch is a MID-AGE event: fresh paint has nothing to patch and a derelict
	# block has no landlord doing the patching.
	var patch := (1.0 - smoothstep(0.0, 0.45, absf(paint_age - 0.55))) \
		* (1.0 if h1 <= 0.62 else 0.0)
	return {"paint_age": paint_age, "upkeep": upkeep, "exposure": exposure, "patch": patch}


## Is this state internally coherent? The three fields are monotone in `weather` by
## construction, so what can still go wrong is a drift in the constants that breaks the
## relationship — a building with fresh paint AND no upkeep, which is the exact "mixed
## decay signals" the brief forbids. The tolerance is wide because the per-building hash
## deliberately spreads the fields; what is asserted is that they cannot CONTRADICT.
static func coherent(bio: Dictionary) -> bool:
	var age := float(bio["paint_age"])
	var up := float(bio["upkeep"])
	# fresh paint on an abandoned building, or ancient paint on a pristine one
	if age < 0.30 and up < 0.28:
		return false
	if age > 0.85 and up > 0.80:
		return false
	return true


## Rising-damp height in metres, the same expression the shader uses. The brief's band is
## 0.5-1.5 m; the audit asserts the realised height sits inside it.
static func damp_height(bio: Dictionary) -> float:
	return 0.5 + 1.0 * float(bio["exposure"])


## How far a sill streak travels, in storey-cell units.
static func streak_run(bio: Dictionary) -> float:
	return 0.35 + 2.6 * float(bio["paint_age"]) * float(bio["exposure"])
