# TAKAVERSE — RHYTHM & SCALE: which metric family a building speaks, and the
# bay solver that closes a face without clipping a window.
#
# This is the POLICY half of the rhythm system. The DATA half — the 64 metric
# slots and their legal ranges — is generated into `rhythm_table.gd` by
# tools/rhythm/gen_rhythm_table.py, which also emits the byte-identical GLSL copy
# the shader reads. Nothing here is mirrored on the GPU: a building's slot is
# resolved ONCE on the CPU and then travels as an integer, so this file is free
# to read era, land value, district and archetype — none of which the shader has.
#
# CONTRACT (RS2-D2/D4/D5 in DECISIONS.md):
#   * A building samples ONE family. Every ring of that building uses it; only the
#     zone VARIANT changes (body vs retail podium), and a variant changes the bay
#     module and window cell, never the storey height. That is what keeps floor
#     lines continuous through a transfer line.
#   * The slot travels in UV2.y packed alongside the per-face bay count:
#         UV2.y = float(n_bays + 256 * slot) + (weather * 0.90 + 0.05)
#     and in the stride-12 wall record's `pack` bits 16-21.
#   * Bays are solved PER FACE with corner margins. The pitch is never flexed, so
#     the bay module is identical on every face of a building; the remainder is
#     absorbed into equal end margins that read as corner piers.
class_name BuildingRhythm
extends RefCounted

# Zone variants (index into a family's slot pair).
const ZONE_BODY := 0
const ZONE_PODIUM := 1

# Bay solver. MARGIN_MIN is the narrowest corner pier that still reads as
# structure rather than as a mistake; a face too short to hold one full bay plus
# two piers carries no window grid at all (blank end wall — which is what a 2 m
# party-wall return really is).
const MARGIN_MIN := 0.34
const MAX_BAYS := 255          # the UV2.y low byte

# UV2.y packing. The weather fraction is squeezed into [0.05, 0.95] so that
# floor()/fract() can never be pushed across an integer boundary by the +-1 ULP
# varying wobble: at the largest packed value (16,383) a float32 ULP is 0.00195,
# leaving a 25x margin on the 0.05 guard. See RS2-D4.
const W_LO := 0.05
const W_SPAN := 0.90


## Pack a wall's UV2.y. `nb` is that face's solved bay count, `slot` the ring's
## rhythm slot, `weather` the building's 0..1 grime. Non-wall surfaces (roofs,
## soffits, columns) pass nb = 0, slot = 0 and still decode their weather.
static func uv2_y(weather: float, nb: int, slot: int) -> float:
	var packed := clampi(nb, 0, MAX_BAYS) + 256 * clampi(slot, 0, RhythmTable.SLOT_COUNT - 1)
	return float(packed) + clampf(weather, 0.0, 1.0) * W_SPAN + W_LO


## CPU-side decode, for audits that read the built mesh back.
static func unpack_uv2_y(y: float) -> Dictionary:
	var packed := int(floor(y))
	return {"nb": packed & 255, "slot": packed >> 8,
		"weather": clampf((y - floor(y) - W_LO) / W_SPAN, 0.0, 1.0)}


## How many whole bays fit on a face of `wlen` metres at bay module `bw`, and how
## far in from the face's start the run begins.
##
## The run is centred, so the leftover splits into two equal corner margins. A
## margin is never smaller than MARGIN_MIN, which is why the bay COUNT is solved
## against `wlen - 2 * MARGIN_MIN` rather than against `wlen`: it guarantees the
## first and last window sit a real pier's width inside the corner instead of
## being sliced by it.
static func solve_bays(wlen: float, bw: float) -> int:
	if bw <= 0.01:
		return 0
	var usable := wlen - 2.0 * MARGIN_MIN
	if usable < bw:
		return 0
	return mini(int(floor(usable / bw)), MAX_BAYS)


## Where bay 0 starts, as the `u0` offset the whole grid replays on: the shader
## computes bay = floor(UV.x / bw) with UV.x = u0 + (distance along the face), and
## FacadeGrid.window_cells takes the same u0. Returning a NEGATIVE u0 places the
## left margin in bay -1, outside the painted run.
static func run_u0(wlen: float, bw: float, nb: int) -> float:
	if nb <= 0:
		return 0.0
	return -(wlen - float(nb) * bw) * 0.5


## Does this face carry a painted window grid at all?
static func face_has_grid(wlen: float, bw: float) -> bool:
	return solve_bays(wlen, bw) > 0


# ---------------------------------------------------------------------------
# Family selection
# ---------------------------------------------------------------------------

## The metric class a building speaks, from the archetype BuildingKit already
## chose for it plus the era/wealth context that decides whether it reads as its
## archetype's default programme or as the neighbouring one.
##
## Archetype is the right key because it is the only identifier that encodes
## PROGRAMME — office vs walk-up vs shophouse vs shed — and storey height and bay
## module are functions of programme, not of surface material. `style` lumps the
## narrow walk-up, the balcony mid-rise, the stilt apartment and the affluent
## podium under one 3.10 m bay and 3.05 m floor, which is a large part of why the
## city reads as one drawing.
##
## `r` is a decorrelated 0..1 stream (main.gd's rhy stream); `lv` land value.
static func class_for(arch: int, era: int, lv: float, r: float) -> int:
	var primary: int = RhythmTable.ARCH_CLASS[clampi(arch, 0, RhythmTable.ARCH_CLASS.size() - 1)]
	var alt: int = RhythmTable.ARCH_CLASS_ALT[clampi(arch, 0, RhythmTable.ARCH_CLASS_ALT.size() - 1)]
	if primary == alt:
		return primary
	# The alternate class is a MINORITY read, and how big a minority is the one
	# place district character enters the metric language: rich, new stock leans
	# to its archetype's default programme, older and poorer stock drifts toward
	# the class next door (a "walk-up" in Old Dhaka really is built to masonry
	# proportions, whatever its archetype says).
	var p := 0.30 - 0.18 * clampf(lv, 0.0, 1.0)
	if era == 0 or era == 1:        # pre-71 / walk-up strata
		p += 0.16
	elif era == 3:                  # 2008+ modern
		p -= 0.10
	return alt if r < clampf(p, 0.02, 0.55) else primary


## The family a building samples, once, from its metric class.
static func family_for(cls: int, r: float) -> int:
	var fams: Array = RhythmTable.CLASS_FAMILIES[clampi(cls, 0, RhythmTable.CLASS_FAMILIES.size() - 1)]
	if fams.is_empty():
		return 0
	return int(fams[mini(int(r * float(fams.size())), fams.size() - 1)])


## Resolve a building's family from its archetype and context. Deterministic:
## the two streams come from the footprint hash, so a rebuild reproduces it.
static func resolve(arch: int, era: int, lv: float, r_class: float, r_fam: float) -> int:
	return family_for(class_for(arch, era, lv, r_class), r_fam)


## The slot a given ring uses. `podium` is true only for the retail/lobby base of
## a podium-tower composition — the one zone whose bays are shop modules rather
## than rooms.
static func ring_slot(family: int, podium: bool) -> int:
	return RhythmTable.slot(family, ZONE_PODIUM if podium else ZONE_BODY)
