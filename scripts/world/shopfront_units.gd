# TAKAVERSE — BASE-BAND OCCUPATION: the shopfront IDENTITY decoder (BB-D1).
#
# Between the building and the bare kerb there was no TRADE (BB-D0): the shader picked a
# random shutter colour + a random sign, and the ground was empty. This resolves a
# deterministic SHOP TYPE per 2.7 m shopfront module — the same value the shader decodes
# (building_facade.gdshader shopfront strip) and the same value the base-band dressing
# streams (main.gd `_add_street_detail`) and the audit (tools/check_baseband.gd) read, so
# the sign, the shutter, the interior glow and the owner-logic kit at the kerb all agree.
#
# THE SHADER'S shop_* BLOCK IS THE BIT-EXACT TWIN OF THIS FILE (the wl_pcg pairing family):
# every discrete decision compares an INTEGER hash residue against ShopTable's INTEGER
# thresholds (BB-D1, the WS-D3 rule). The module index `su` is the anchor both sides share:
# the shader reads `su = floor(UV.x / 2.7)`; main.gd iterates the same 2.7 m modules; the
# audit replays them from the frontage geometry. The building's commercial CONTEXT (2-bit
# land-value band) rides UV2.x bits 20-21 so the shader resolves the identical type.
class_name ShopfrontUnits
extends RefCounted

const MODULE := 2.7


static func _pcg(v: int) -> int:
	v = (v * 747796405 + 2891336453) & 0xFFFFFFFF
	v = (((v >> ((v >> 28) + 4)) ^ v) * 277803737) & 0xFFFFFFFF
	return ((v >> 22) ^ v) & 0xFFFFFFFF


## Module hash: PCG on the signed module index + seed byte + salt. `su` is biased +4096
## so a negative corner-margin module still hashes cleanly. MIRROR: shop_h in the shader.
static func shop_h(su: int, seed_q: int, salt: int) -> int:
	return _pcg(_pcg(su + 4096) + seed_q * 8 + salt * 2654435761)


## The shop type of one module. ctx = ShopTable.ctx_for_lv(lv). Salt 0 = type roll.
static func shop_type(su: int, seed_q: int, ctx: int) -> int:
	return ShopTable.pick_type(ctx, shop_h(su, seed_q, 0) % ShopTable.SCALE)


## Whether the module's shutter reads OPEN at a given day/night phase (0 day .. 1 night).
## Mirrors the shader: base open fraction climbs 0.28->0.58 through the evening, shifted by
## the type's open_bias. The audit uses phase 0.5 to classify the coherent day/night story.
static func is_open(t: int, su: int, seed_q: int, night: float) -> bool:
	if t == ShopTable.T_CLOSED:
		return false
	# MIRROR the shader: a commercial street is mostly open by day, closed is the exception
	var thresh := lerpf(0.62, 0.72, night) + float(ShopTable.OPEN_BIAS[t])
	return float(shop_h(su, seed_q, 1) % ShopTable.SCALE) / float(ShopTable.SCALE) < thresh


## One kit entry realised for this module: prop id + the owner-logic count. The count
## varies 0..base by a per-(module,slot) roll, and informal spill scales DOWN with land
## value (BB anti-slop: poorer = more spill, richer = neater). Returns 0 to skip.
static func kit_count(t: int, slot: int, base: int, su: int, seed_q: int, lv: float) -> int:
	if base <= 0:
		return 0
	var r := float(shop_h(su, seed_q, 10 + slot) % ShopTable.SCALE) / float(ShopTable.SCALE)
	# spill props (crate/sack/pyramid/spill) thin out on upscale streets; furniture/case
	# (bench/stool/case/board) are roughly land-value-neutral
	var spill_scale := 1.0
	var pid: int = ShopTable.KIT[(t * ShopTable.KIT_MAX + slot) * 2]
	if pid == ShopTable.P_SPILL or pid == ShopTable.P_CRATE or pid == ShopTable.P_SACK \
			or pid == ShopTable.P_PYRAMID or pid == ShopTable.P_CHIPHANG:
		spill_scale = clampf(1.35 - 0.9 * lv, 0.35, 1.35)
	var want := int(ceil(float(base) * spill_scale * (0.45 + 0.55 * r)))
	return clampi(want, 0, base + 1)


## Does this module actively SPILL onto the street? Not every shop does — a share stay
## behind their shutter/glass (rest), which is what turns a dressed frontage into
## cluster-and-rest instead of an even picket line (BB anti-slop). Denser/poorer streets
## spill more (informal life); upscale streets are neater.
## Two layers: (1) a STRUCTURAL guaranteed rest module once every four contiguous modules
## (salt 13 phase) so no run — however same-typed — can ever be a solid picket line; (2) an
## organic per-module activity roll (salt 9) that rests more, irregularly, on top. The
## structural layer guarantees the audit's cluster-and-rest floor by construction; the
## organic layer keeps the gaps from reading as a regular comb.
static func spills_to_street(su: int, seed_q: int, lv: float) -> bool:
	var phase := int(shop_h(0, seed_q, 13) % 4)
	if ((su % 4) + 4) % 4 == phase:
		return false   # the guaranteed rest module in this 4-run
	var activity := int(round(lerpf(76.0, 54.0, clampf(lv, 0.0, 1.0))))
	return int(shop_h(su, seed_q, 9) % 100) < activity


## Walk a type's kit: array of {pid, count} entries with count > 0. Used by the dressing
## stream and the audit alike, so the emitted props and the expected props come from ONE
## function. A module that does not spill to the street (rest) returns an empty kit.
static func realised_kit(t: int, su: int, seed_q: int, lv: float) -> Array:
	var out: Array = []
	if not spills_to_street(su, seed_q, lv):
		return out
	for slot in ShopTable.KIT_MAX:
		var pid: int = ShopTable.KIT[(t * ShopTable.KIT_MAX + slot) * 2]
		var base: int = ShopTable.KIT[(t * ShopTable.KIT_MAX + slot) * 2 + 1]
		if pid == ShopTable.P_NONE:
			break
		var cnt := kit_count(t, slot, base, su, seed_q, lv)
		if cnt > 0:
			out.append({"pid": pid, "count": cnt, "slot": slot})
	return out


## Does this module draw a leaned vehicle at its kerb (owner logic — a tea stall's
## rickshaw, a mess's laden bike)? Salt 20. Only street-facing modules qualify (the caller
## gates on that). Returns 0 none, 2 rickshaw, 3 cng, 1 bike — the road_streetscape kinds.
static func leaned_vehicle(t: int, su: int, seed_q: int, lv: float) -> int:
	var odds := float(ShopTable.LEAN_VEH[t]) / float(ShopTable.SCALE)
	if float(shop_h(su, seed_q, 20) % ShopTable.SCALE) / float(ShopTable.SCALE) >= odds:
		return 0
	# dense/poor streets lean rickshaws + bikes; upscale leans the odd car-substitute bike
	var kr := float(shop_h(su, seed_q, 21) % ShopTable.SCALE) / float(ShopTable.SCALE)
	if lv < 0.42:
		return 2 if kr < 0.62 else 1        # rickshaw majority
	if lv < 0.66:
		return 2 if kr < 0.35 else (1 if kr < 0.80 else 3)
	return 1 if kr < 0.7 else 3             # bike / the odd CNG


## Per-module curb offset (metres out from the wall) + along-module jitter, so a kit
## clusters TIGHT to its own shopfront and reads as owner-placed, not a block-long picket
## line. Salt 30+idx. Returns Vector2(out_metres, along_metres_within_module).
static func prop_offset(su: int, seed_q: int, idx: int) -> Vector2:
	var ro := float(shop_h(su, seed_q, 30 + idx * 2) % 1000) / 1000.0
	var ra := float(shop_h(su, seed_q, 31 + idx * 2) % 1000) / 1000.0
	# out: 0.55..1.25 m from the wall (goods hug the shopfront); along: within the module
	return Vector2(0.55 + 0.70 * ro, (ra - 0.5) * (MODULE - 0.9))
