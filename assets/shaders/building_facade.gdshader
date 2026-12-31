// TAKAVERSE — procedural Dhaka facades: eight regional building styles in one shader, one draw
// call for the whole merged mesh. Style policy comes from scripts/world/districts.gd. Fed per-vertex:
//   UV   = (metres along the wall from the START of this face's solved bay run, metres of
//          height) -> window/shutter/brick grids. UV.x is NEGATIVE across the left corner
//          margin: bays are solved per face and closed with piers, so bay 0 starts at 0.
//   UV2  = (facade bitfield: style/shop/street/poster/bare + edge role + archetype,
//          RHYTHM & SCALE packing: float(n_bays + 256 * rhythm_slot) + weather*0.90 + 0.05)
//   COLOR.rgb = per-building facade tint (linear)         COLOR.a = per-building 0..1 seed
// Styles (ids shared with districts.gd):
//   0 RCC apartment (balconies, grilles, AC boxes)   1 old Dhaka shophouse (paint chaos, shutters)
//   2 Motijheel CBD office (band windows, aged tile) 3 Gulshan glass tower (curtain wall, spandrels)
//   4 basti tin shed (corrugation, rust)             5 institutional (red brick / cream plaster)
//   6 Tejgaon industrial shed                        7 low-rise villa
// `night` (0 day .. 1 night) is pushed each frame from the day/night cycle.
shader_type spatial;
render_mode cull_back;
#include "res://assets/budapest/night.gdshaderinc"

// RHYTHM & SCALE: the per-building metric table (storey height, bay module, window cell).
// GENERATED together with its GDScript twin by tools/rhythm/gen_rhythm_table.py — the two
// are emitted in one pass so the CPU mirrors and this shader cannot drift apart.
#include "res://assets/shaders/rhythm_table.gdshaderinc"
// MATERIAL MIX ENFORCEMENT: family -> layer/tiling/repaint. The shader no longer
// CHOOSES a family (see MM-D0/MM-D2) — the CPU assigner does that once per building,
// neighbour-aware, and ships the index in UV2.x bits 16-19.
#include "res://assets/shaders/material_table.gdshaderinc"
// WINDOW STATE SYSTEM: the household tier (WS-D0..D8 in DECISIONS.md). Occupancy class
// per archetype, dominant-state weights, the curtain "atlas", accent rates and the
// night WAKE_P constants — all INTEGER thresholds, generated in one pass with the CPU
// twin scripts/world/window_state_table.gd by tools/window_states/gen_state_table.py.
#include "res://assets/shaders/window_state_table.gdshaderinc"
// BASE-BAND OCCUPATION: the shop-identity tier (BB-D0..D1). Per-module shop TYPE weights
// + shutter/sign/glow hues, generated in one pass with the CPU twin scripts/world/
// shop_table.gd by tools/baseband/gen_shop_table.py. The shopfront strip decodes the
// module's trade so the shutter, the sign and the glow agree with the owner-logic kit
// the CPU dressing streams land at the kerb.
#include "res://assets/shaders/shop_table.gdshaderinc"

uniform float night : hint_range(0.0, 1.0) = 0.0;
uniform vec2 lit_hours = vec2(1.0);      // share of the evening's lit windows at this hour: homes, offices and schools (main.gd)
uniform float rain : hint_range(0.0, 1.0) = 0.0;
uniform float emission_intensity = 3.5;
// received city light pollution: the block's pooled window/streetlight glow washing the lower
// floors of every wall. Driven per-preset from main._apply_quality — full strength when SDFGI
// is off (Low/Medium fake the spill), a remainder when real GI carries it (High/Ultra).
uniform float pollution_wash : hint_range(0.0, 2.0) = 1.0;
uniform vec3 sun_dir = vec3(0.3, -0.8, 0.2);   // world direction sunlight travels (pushed per-frame)
uniform sampler2D sign_tex : filter_linear_mipmap_anisotropic, repeat_disable, hint_default_black;
uniform sampler2D poster_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform bool use_posters = false;              // true once assets/textures/posters.png exists
uniform sampler2D grain_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform float grain_scale = 0.35;
uniform float grain_strength = 0.12;
// facade detail arrays (dev-baked by tools/texturu/facade_bake.gd; absent = procedural fallback)
uniform bool use_detail = false;
uniform sampler2DArray detail_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray detail_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray detail_orm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool use_grime = false;
uniform sampler2D grime_tex : filter_linear_mipmap, repeat_enable;
// facade-depth Phase 2: analytic architectural relief normal (window recess/frame lip, slab
// grooves, pilaster ridges — fd_relief_* helpers). 0 disables for perf A/B.
uniform float relief_strength : hint_range(0.0, 2.0) = 1.0;
// WINDOW-TRUTH A/B lever. true = the corrected offset-mapping (true +U tangent, 1/(view.n)
// foreshortening, shopfront Y un-inverted). Set to FALSE to reproduce the pre-2026-07-22
// behaviour bit-for-bit for before/after plates. Kept as a permanent regression lever — this
// shader is deliberately NOT in the world-cache signature, so flipping this default costs a
// shader recompile only, never a ~45 s world rebuild. See REPORT_WINDOW_TRUTH.md.
uniform bool wt_parallax_fix = true;
// window light palette (sRGB; warm interior light / dark / glass)
uniform vec3 lit0 : source_color = vec3(0.812, 0.682, 0.400);
uniform vec3 lit1 : source_color = vec3(0.847, 0.722, 0.431);
uniform vec3 lit2 : source_color = vec3(0.788, 0.573, 0.353);
uniform vec3 lit3 : source_color = vec3(0.878, 0.824, 0.627);
uniform vec3 lit_cool : source_color = vec3(0.780, 0.860, 0.980);   // cool-white LED interior
uniform vec3 lit_fluor : source_color = vec3(0.850, 0.915, 0.845);  // tube light, a little green
uniform vec3 dark_win : source_color = vec3(0.110, 0.129, 0.149);
uniform vec3 glass_modern : source_color = vec3(0.498, 0.655, 0.722);
uniform vec3 glass_old : source_color = vec3(0.224, 0.267, 0.298);

varying vec3 v_tint;
varying float v_seed;
varying vec3 v_wpos;
varying vec3 v_wnrm;
varying vec2 v_style;   // UV2 passthrough (style+shops, weathering)

const float TAU_ = 6.28318530718;

// RHYTHM & SCALE: the per-style BAY_W/FLOOR_H pair that gave 63,322 buildings one rhythm
// is GONE. Bay module, storey height and window box are per-BUILDING now, looked up in
// RH_* by the slot the building sampled once at build time and shipped in UV2.y.
// What is still keyed by style below is what gets PAINTED into the grid — how often a
// window lights, how bright, which material chain runs. Programme, not proportion.
const float LIT_FRAC[8] = {        0.060, 0.050, 0.100, 0.050, 0.015, 0.020, 0.020, 0.045 };
// deep-night multiplier on LIT_FRAC — the reference-photo skyline is 30-45% lit apartments/
// offices, sparse slums/sheds. Ramping the threshold (not a new set) means the lowest-hash
// windows switch on first: a free staggered lights-come-on cascade across the whole city at dusk.
const float LIT_BOOST[8] = {       6.3,   7.0,   3.5,   4.0,   6.0,   4.0,   3.5,   5.5  };
// DEFAULT detail array layer per style + metres per tile — the fallback when material DNA
// doesn't override (see decode_mat). Layer indices are the main._FACADE_LAYERS contract:
// 0 plaster 1 paint 2 brick 3 concrete 4 CI sheet 5 panel 6 adobe 7 metal 8 stone 9 tile
// 10 aggregate (append-only). Institutional brick branch overrides to layer 2 / 1.15 m.
const int   WALL_LAYER[8] = {      0,     1,     3,     5,     4,     0,     4,     0 };
const float WALL_TILE[8] = {       2.0,   2.0,   2.4,   1.5,   0.912, 2.0,   2.16,  2.0 };
const float DETAIL_GAIN = 1.3889;  // albedo layers baked to mean 0.72 to dodge RGB8 clipping
// trim/accent paints: maroon, deep green, navy, mustard, terracotta, teal.
// These are the brief's SMALL high-chroma punches — painted shutters, security grilles, doors,
// gates, balcony rails. Cool entries (deep green, navy, teal) are deliberately kept: Dhaka really
// does paint metalwork green/turquoise/blue, and the brief asks for exactly that. The rule is about
// AREA, not hue — high chroma is legal on small metalwork and illegal on large fields.
const vec3 ACCENTS[6] = { vec3(0.42, 0.16, 0.13), vec3(0.16, 0.32, 0.20), vec3(0.15, 0.22, 0.38),
	vec3(0.72, 0.55, 0.18), vec3(0.55, 0.28, 0.16), vec3(0.13, 0.35, 0.36) };
// PL-D2: the WARM subset (maroon / mustard / terracotta) — the only entries a LARGE surface such as
// the frontage-wide plinth band may use, so a fifth of the city can no longer wear a navy or teal
// band across its whole street face. Small metalwork keeps the full six.
const int ACC_WARM[3] = { 0, 3, 4 };
// PL-D6 material SELF-COLOUR, indexed by the CPU-assigned family (UV2.x bits 16-19). Shader-only
// and albedo-only, exactly like CBD_PAINT / ACCENTS / GLASS_TINTS, so it needs no CPU mirror and
// does NOT belong in the generated material_table.gdshaderinc. Applied as a multiply-DOWN (max
// channel is always 1.0) scaled by (1 - MAT_REPAINT[fam]): a family that takes paint keeps the
// district livery, a family that resists paint shows its own material instead of a grey texture.
// Reference: fired-clay brick, terracotta roof/wall tile, laterite + sandstone, mud adobe,
// galvanized sheet with rust cast, warm Portland cement.
const vec3 MAT_HUE[MAT_FAMILIES] = {
	vec3(1.00, 1.00, 1.00),   // 0 plaster, painted    — paint owns the colour
	vec3(1.00, 1.00, 1.00),   // 1 lime plaster        — paint owns the colour
	vec3(1.00, 0.64, 0.51),   // 2 brick               — fired clay red
	vec3(1.00, 0.96, 0.90),   // 3 concrete            — warm cement
	vec3(1.00, 0.81, 0.70),   // 4 tile                — terracotta clay tile
	vec3(1.00, 0.95, 0.88),   // 5 aggregate/terrazzo
	vec3(1.00, 0.86, 0.76),   // 6 CI sheet            — galvanized with a rust cast
	vec3(1.00, 0.80, 0.63),   // 7 adobe               — mud / earth render
	vec3(1.00, 0.97, 0.95),   // 8 metal
	vec3(1.00, 0.94, 0.84),   // 9 stone               — laterite / sandstone
	vec3(1.00, 1.00, 1.00) }; // 10 panel/spandrel     — GLASS_TINTS owns this family
// Per-building paint livery (absolute, linear). Despite the name this is NOT CBD-only: it is the
// dominant body colour for styles 0/2/7 — RCC + CBD + villa = ~47,900 buildings, 76% of the city.
//
// PALETTE (PL-D2). PL-D0 measured this table as the single largest chroma-and-warmth loss in the
// whole chain. It is picked by hash11(sseed*83) ALONE — no district, no palette input — and then
// blended 64-94% over the district tint, so the district palette was supplying only 6-36% of the
// body colour on three quarters of the city: district identity was being flattened onto one global
// 12-colour livery. Worse, its mean sRGB saturation was 0.159, BELOW every warm table it overwrites
// (WARM .318 / RESIDENTIAL .268 / OLD .392), so it actively pulled saturation DOWN — and four of
// its twelve slots were blue-grey ([1] H212, [3] H215, [4] H213) including an outright TEAL
// ([9] H191), which is a direct source of the reported "faint teal" across the fabric.
//
// Budapest: in the shares of the 903 blocks of flats whose wall colour is mapped: 24 % white, 30 % yellow and cream, 15 % beige
// and tan, 11 % grey, 7 % peach and orange, 3 % green. Pink, blue and maroon are below 2 % each and left to houses that are mapped so.
const vec3 CBD_PAINT[12] = {
	vec3(0.74, 0.71, 0.64), vec3(0.77, 0.73, 0.63), vec3(0.61, 0.60, 0.57),
	vec3(0.78, 0.68, 0.45), vec3(0.72, 0.57, 0.30), vec3(0.63, 0.47, 0.24), vec3(0.76, 0.66, 0.49),
	vec3(0.64, 0.55, 0.42), vec3(0.52, 0.42, 0.30),
	vec3(0.44, 0.43, 0.41), vec3(0.69, 0.50, 0.35), vec3(0.54, 0.57, 0.44) };
// curtain-wall mirror-glass tints (linear, pre-reflectance): blue, sea-green, bronze, silver,
// deep sky, teal, champagne — the varied mirror glass of Gulshan/Karwan Bazar towers.
// Budapest: nearly neutral glass, grey with a breath of blue or green, some bronze (it was mirror glass in strong blue).
const vec3 GLASS_TINTS[7] = { vec3(0.31, 0.38, 0.43), vec3(0.31, 0.39, 0.36), vec3(0.37, 0.33, 0.26),
	vec3(0.46, 0.49, 0.52), vec3(0.24, 0.32, 0.40), vec3(0.30, 0.37, 0.38), vec3(0.42, 0.40, 0.34) };

// panels, stone and brick of offices (linear): white, light grey, warm grey, limestone, sand, brick, bronze, anthracite
const vec3 CLADDING[8] = { vec3(0.62, 0.62, 0.60), vec3(0.42, 0.43, 0.44), vec3(0.36, 0.33, 0.29), vec3(0.54, 0.47, 0.36),
	vec3(0.45, 0.35, 0.23), vec3(0.21, 0.10, 0.07), vec3(0.16, 0.11, 0.07), vec3(0.06, 0.065, 0.07) };

const vec3 PANEL_SECOND[6] = { vec3(0.50, 0.30, 0.13), vec3(0.42, 0.17, 0.10), vec3(0.22, 0.30, 0.19), vec3(0.20, 0.27, 0.35), vec3(0.25, 0.24, 0.22), vec3(0.55, 0.42, 0.22) };
float hash11(float n) { return fract(sin(n) * 43758.5453123); }
float hash21(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123); }

// Window-state hash: PCG on uints instead of fract(sin(...)*43758). The WindowLightPool
// (scripts/world/window_light_pool.gd) parks real OmniLights on exactly the windows this
// shader draws lit, so the lit decision must be reproducible on the CPU — sin hashes are not
// (float32 GPU sin at hash-sized arguments differs per vendor, and ×43758 amplifies any ulp
// into a different window). The GDScript replica (_whash) must stay bit-identical to this.
// v_seed is COLOR.a after the mesh's 8-bit quantisation; +0.5 floor recovers the exact byte.
uint wl_pcg(uint v) {
	v = v * 747796405u + 2891336453u;
	v = ((v >> ((v >> 28u) + 4u)) ^ v) * 277803737u;
	return (v >> 22u) ^ v;
}

// Second integer stream (facade-depth Phase 3): CPU-replayable per-building/per-bay rolls that
// historically used sin-hashes (cbd_arch, style-3 sp_h, style-0 balc). Salts here are their own
// namespace: 0 = balcony roll, 1 = CBD window archetype, 2 = curtain-wall spandrel height,
// 3 = night-cycler phase/period, 4 = night-cycler on/off gate (3/4 are GPU-only state — the
// WindowLightPool never pools cyclers, so no CPU replay exists or is needed).
// Bit-exact GDScript mirror: scripts/world/facade_grid.gd _whash2 — keep in lockstep.
// WINDOW STATE SYSTEM (WS-D3): the full uint32 residue of the wl_hash2 chain. Every
// DISCRETE state decision compares (ws_h2u % WS_SCALE) against the generated INTEGER
// thresholds, so the CPU mirror (household_units.gd h2u) resolves the identical state
// on every unit — a float32-vs-double compare can never flip a pick at a boundary.
uint ws_h2u(float bay, float flr, float seed, float salt) {
	return wl_pcg(wl_pcg(wl_pcg(uint(bay) + 19u) + uint(flr) * 3u)
		+ uint(seed * 255.0 + 0.5) * 8u + uint(salt) + 40503u);
}

float wl_hash2(float bay, float flr, float seed, float salt) {
	return float(ws_h2u(bay, flr, seed, salt)) * (1.0 / 4294967296.0);
}

/// Roller shutters of flats and houses, after street photographs: how much of the window is covered, -1 = none here, 0 = rolled up into its box. MIRROR: FacadeDetail.rolls
float roll_down(int style, bool poster, bool panel, float bay, float flr, float seed, float dark) {
	float q = wl_hash2(0.0, 0.0, seed, 51.0); float share = poster ? (q < 0.40 ? 0.0 : 0.92) : style == 1 ? (q < 0.28 ? 0.0 : q < 0.70 ? 0.30 : 0.55) : panel ? (q < 0.30 ? 0.10 : 0.35) : style == 0 ? (q < 0.18 ? 0.10 : q < 0.50 ? 0.50 : 0.92) : style == 7 ? (q < 0.35 ? 0.0 : 0.90) : 0.0;
	if (wl_hash2(bay, flr, seed, 52.0) >= share) return -1.0;
	float p = wl_hash2(bay, flr, seed, 53.0); if (dark > 0.30 + 0.55 * wl_hash2(bay, flr, seed, 54.0) && p > 0.35) return 1.0;      // let down in the evening
	return p < 0.42 ? 0.0 : p < 0.86 ? 0.08 + 0.62 * (p - 0.42) / 0.44 : 1.0;
}

float wl_hash(float bay, float flr, float seed, float salt) {
	uint h = wl_pcg(wl_pcg(wl_pcg(uint(bay) + 1u) + uint(flr))
		+ uint(seed * 255.0 + 0.5) * 8u + uint(salt));
	return float(h) * (1.0 / 4294967296.0);
}

// BASE-BAND (BB-D1): per-shopfront-module PCG hash. `su` biased +4096 so negative
// corner-margin modules still hash cleanly. MIRROR: ShopfrontUnits.shop_h.
uint shop_h(int su, float seed, int salt) {
	return wl_pcg(wl_pcg(uint(su + 4096)) + uint(seed * 255.0 + 0.5) * 8u
		+ uint(salt) * 2654435761u);
}

// ---------------------------------------------------------------------------
// WINDOW DNA — one per-building identity decoded from the single v_seed byte.
// ZERO new vertex data, ZERO CPU mirror: pure hash11(v_seed*prime) rolls, all
// consumed for ALBEDO / roughness / glass-tint only. It NEVER touches the
// wl_hash lit set (salts 0-6), LIT_FRAC/LIT_BOOST, lit_on, the bay/floor grid,
// or the window centre wc that the CPU WindowLightPool mirrors — so it needs no
// window_light_pool.gd edit. A master `era` biases the other traits so every
// window in a building shares a coherent vintage (a 1980s wood-framed walk-up
// vs a 2010s bronze-glass block) with subtle per-window variation layered on
// elsewhere. Primes 137/163/173/181/167/151/179/199 are grep-verified free vs
// every existing v_seed multiplier in this shader.
// ---------------------------------------------------------------------------
struct WinDNA {
	float era;          // 0 pre-'71 masonry .. 1 modern glass
	int   frame_mat;    // 0 wood  1 aluminium  2 steel  3 PVC
	float frame_thick;  // frame-lip half-inset in cell units (chunky old .. thin modern)
	int   glass_hue;    // 0 neutral 1 green 2 bronze 3 blue (privacy tint)
	float glass_clear;  // 0 old greenish/dim .. 1 clear modern
	int   opening;      // 0 fixed 1 sliding-2-panel 2 casement 3 awning/ventilator
	int   grille;       // 0 none 1 bars 2 diagonal 3 grid 4 ornamental
	float reno;         // per-building renovation propensity
	float dust;         // per-building glass grime amount
};

// privacy-glass tints multiplied onto the sky reflection / pane body (linear)
const vec3 GLASS_PRIVACY[4] = { vec3(1.00, 1.00, 1.00), vec3(0.72, 0.95, 0.80),
	vec3(0.98, 0.82, 0.58), vec3(0.72, 0.85, 1.05) };

WinDNA decode_dna(float s, float weather) {
	WinDNA d;
	// era is per-building random BIASED toward older by the building's weathering (v_style.y is
	// higher in aged/low-value districts) — so window vintage stays coherent with the district
	// (Old Dhaka -> wood/grilles/deep chajjas/green glass; Gulshan -> aluminium/clear/no grille)
	// without any new vertex data.
	// WINDOW STATES (WS-D3): era moved OFF hash11 (prime 137 retired) onto the auditable
	// integer hash (wl_hash2 salt 8) — the state system's era-band legality must be
	// CPU-replayable, and GPU float32 sin is not. MIRROR: household_units.era_of.
	d.era = clamp(float(ws_h2u(0.0, 0.0, s, 8.0)) * (1.0 / 4294967296.0)
		- 0.45 * weather, 0.0, 1.0);
	float fr = hash11(s * 163.0);
	// low era -> wood/steel; high era -> aluminium/PVC (biased, still some spread)
	if (d.era < 0.45)      d.frame_mat = (fr < 0.62) ? 0 : 2;                       // wood, some steel
	else if (d.era < 0.78) d.frame_mat = (fr < 0.55) ? 1 : ((fr < 0.80) ? 2 : 0);  // aluminium mostly
	else                   d.frame_mat = (fr < 0.68) ? 1 : 3;                       // aluminium / PVC
	d.frame_thick = mix(0.048, 0.024, d.era) * (0.85 + 0.30 * hash11(s * 173.0));
	d.glass_hue = int(hash11(s * 181.0) * 4.0) % 4;
	if (d.era < 0.5 && d.glass_hue == 3) d.glass_hue = 1;   // blue privacy glass is a modern thing
	d.glass_clear = mix(0.40, 1.0, d.era);
	float op = hash11(s * 167.0);
	if (d.era < 0.45) d.opening = (op < 0.50) ? 2 : ((op < 0.80) ? 3 : 0);          // casement, ventilator, fixed
	else              d.opening = (op < 0.52) ? 1 : ((op < 0.78) ? 0 : 3);          // sliding, fixed, awning/vent
	float gm = hash11(s * 151.0);
	// Dhaka residential windows nearly all have security grilles — motif heavier/older, simpler/newer
	if (d.era < 0.55) d.grille = (gm < 0.35) ? 4 : ((gm < 0.65) ? 3 : 1);          // ornamental / grid / bars
	else              d.grille = (gm < 0.20) ? 0 : ((gm < 0.72) ? 1 : 3);          // mostly bars, some grid, few none
	d.reno = hash11(s * 179.0);
	d.dust = hash11(s * 199.0);
	return d;
}

// ---------------------------------------------------------------------------
// MATERIAL DNA — per-building CONSTRUCTION identity from the same v_seed byte.
// Separate struct from WinDNA on purpose (the window-realism effort owns that
// one). ZERO new vertex data, ZERO CPU mirror, ALBEDO/ROUGH/METAL-only — never
// touches wl_hash salts 0-6, the bay/floor grid, or window centres. Picks which
// SHARED detail layer this building is built from (plaster/paint/brick/concrete/
// tile/stone/adobe/aggregate/metal — one Texture2DArray, so a different material
// is a different layer INDEX in the same fetch: zero extra cost, zero new draw
// calls), an optional distinct ground-storey band (stone lobby base / tile-clad
// ground floor), and the expressed-structure reads (pilaster grid, string
// courses) that make a facade read architected rather than extruded. Weights are
// biased by style + era + weathering so material follows district character.
// Primes 139/149/157/191 are grep-verified free vs every v_seed multiplier here.
// ---------------------------------------------------------------------------
struct MatDNA {
	int   lyr;        // upper-wall detail array layer
	float tile;       // metres covered by one tile of lyr
	int   lyr_g;      // ground-band layer (-1 = walls are one material)
	float tile_g;
	float ground_h;   // ground band top (metres of UV.y)
	float pilaster;   // expressed RCC column grid at bay lines (0 = flush facade)
	float course;     // painted string-course band strength at floor lines
	float repaint;    // how much the paint livery recolours the material (brick/tile resist paint)
};

// ---------------------------------------------------------------------------
// BUILDING BIOGRAPHY — the single age state every weathering layer reads.
//
// WX-D0 found the weathering system was not switched off but structurally absent: a global
// noise multiply averaging 3% albedo darkening in the districts that carry most of the visible
// city, with no causal layers and no biography. Turning that dial up would have produced a
// uniformly filthy city, which is the same failure wearing different clothes.
//
// Coherence is the point (WX-D2). All three fields are MONOTONE in `weather`, which now carries
// district + era + character score (main.gd folds CityIdentity.character in before the era
// bias). So a fresh building necessarily has young paint AND high upkeep AND light exposure —
// the brief's "never mixed decay signals" holds by construction rather than by tuning. The
// per-building spread comes from wl_hash2, the PCG integer hash, so tools/check_weathering.gd
// can re-derive every value exactly; salts 9/10/11 are fresh (0/2/3/4 in use, 1 freed when the
// MATERIAL pass retired cbd_arch).
struct Bio {
	float paint_age;   // 0 = repainted recently .. 1 = not in living memory
	float upkeep;      // 1 = maintained .. 0 = abandoned
	float exposure;    // monsoon load: how hard rain drives this wall
	float patch;       // this building's repaint-patch roll (mid-age stock only)
};

Bio decode_bio(float s, float weather) {
	Bio b;
	float h1 = wl_hash2(0.0, 0.0, s, 9.0);
	float h2 = wl_hash2(0.0, 0.0, s, 10.0);
	float h3 = wl_hash2(0.0, 0.0, s, 11.0);
	// ADDITIVE, not multiplicative. A purely multiplicative form (weather * hash) compresses
	// every building toward its district mean, so a 0.3-weather district produced nothing above
	// paint_age 0.3 and the street had no decayed building to stand beside the fresh ones —
	// which is the brief's variance failure in the other direction. The district still sets the
	// centre of the distribution; the per-building term sets its WIDTH, so a neglected block in
	// Gulshan and a freshly limewashed one in Old Dhaka both exist.
	// The per-building spread NARROWS as the district weathers harder. Without this a
	// derelict block could roll a young paint age (h1 near 0), which then handed it a
	// high upkeep and produced 69 maintained-looking ruins. It is also true: nothing
	// stays freshly painted in Karail, so the fresh tail should not reach as far there.
	b.paint_age = clamp(0.22 + weather * 0.55
		+ (h1 - 0.42) * 0.85 * (1.0 - 0.55 * weather), 0.0, 1.0);
	// upkeep is DERIVED FROM paint_age, not rolled independently. Rolling it on its own
	// hash was a real bug: it let a building carry 0.95 paint age with 0.82 upkeep
	// (1,418 buildings) and let derelict stock read as maintained (261), which is exactly
	// the mixed decay signal the brief forbids. Deriving it makes coherence structural
	// instead of something the audit has to police: the small independent term lets a
	// well-kept building with old paint exist, but the two can never CONTRADICT.
	b.upkeep = clamp((1.0 - b.paint_age) * 0.78 + (h2 - 0.5) * 0.22 + 0.08, 0.0, 1.0);
	b.exposure = clamp(0.20 + weather * 0.62 + (h3 - 0.5) * 0.42, 0.0, 1.0);
	// A repaint patch is a MID-AGE event. Fresh paint has nothing to patch; a derelict block
	// has no landlord doing the patching. The window peaks around paint_age 0.55.
	b.patch = (1.0 - smoothstep(0.0, 0.45, abs(b.paint_age - 0.55))) * step(h1, 0.62);
	return b;
}


MatDNA decode_mat(float s, float weather, int style, float era, int fam) {
	MatDNA m;
	// MATERIAL MIX: the wall material is the CPU-assigned family, not a style default and
	// not a hash11 roll. This is the whole point of the programme — the family had to leave
	// the shader so it could be neighbour-aware, district-weighted and auditable (MM-D0).
	// Styles 3 and 5 used to fall through this function entirely ("keep defaults"), which
	// is why every glass and institutional building in the city wore one identical skin.
	m.lyr = MAT_LAYER[fam];
	m.tile = MAT_TILE[fam];
	m.lyr_g = -1; m.tile_g = 1.6; m.ground_h = 0.0;
	m.pilaster = 0.0; m.course = 0.0; m.repaint = MAT_REPAINT[fam];
	// The per-style layer ROLLS that used to live here are gone: they were the hash11
	// draw the programme replaced. What stays is the ZONE and EXPRESSION logic, which is a
	// property of the building's construction era and typology rather than of its surface
	// material — the ground band, the expressed RCC column grid and the string courses.
	//
	// `rgb_`/`ra` still ride hash11 because they are albedo-only reads with no CPU mirror and
	// no neighbour dependency; only the FAMILY had to become CPU-authoritative.
	float rgb_ = hash11(s * 149.0);
	float ra = hash11(s * 157.0);

	// ZONE TRUTH (MM-D4): the ground storey is a different material zone on most Dhaka
	// stock — a stone or terrazzo lobby base under a plastered body. The band is sized in
	// metres of real height and the family supplies which material it is.
	int plinth = MAT_PLINTH[fam];
	if (plinth >= 0 && rgb_ < 0.46) {
		m.lyr_g = MAT_LAYER[plinth];
		m.tile_g = MAT_TILE[plinth];
		m.ground_h = 1.1 + ra * 1.4;
		if (style == 2 || style == 3) m.ground_h = 1.5 + ra * 1.6;   // taller office lobby
	}

	// EXPRESSED FRAME: Dhaka's signature read is the RCC column-and-beam grid showing
	// through the paint on frame-built stock. It is a property of the STRUCTURE, so it is
	// gated on typology and era, not on the surface family — a brick-infilled frame and a
	// plastered frame both show their columns.
	bool frame_built = style == 2;      // in Budapest only offices show their frame; flats and schools are rendered all over
	if (style == 0 || style == 5) m.course = ra < 0.18 ? 0.35 : 0.0;
	if (frame_built) {
		m.pilaster = (hash11(s * 191.0) < (era < 0.55 ? 0.62 : 0.44)) ? 0.7 : 0.0;
		m.course = (ra < 0.55) ? 0.5 + 0.5 * ra : 0.0;
	}
	if (style == 1) m.course = 0.6;      // old-city cornice band
	return m;
}

// anti-aliased box coverage inside a unit cell (fwidth-based so grids never shimmer)
// upper end of a round-headed opening: 1 below the springing and inside the arch. c, h: box of the opening, k: width of a cell / its height
float aa_arch(vec2 cell, vec2 c, vec2 h, vec2 fw, float k) {
	float rise = min(h.x * k, h.y * 0.9); float up = max(cell.y - (c.y + h.y - rise), 0.0) / rise; float d = length(vec2((cell.x - c.x) / h.x, up));
	return up > 0.0 ? 1.0 - smoothstep(1.0 - fw.y / rise, 1.0, d) : 1.0;
}

float aa_box(vec2 cell, vec2 c, vec2 h, vec2 fw) {
	vec2 e = h - abs(cell - c);
	return smoothstep(0.0, fw.x, e.x) * smoothstep(0.0, fw.y, e.y);
}

// security-grille bar coverage along one axis: `n` bars across the pane, each widened to at least
// ~1.5 px (pxw) so it band-limits; its coverage falls off (NOT to a mean grey) as it goes subpixel,
// so distant grilles fade OUT cleanly instead of tearing into TAA static. Returns 0..1.
float grille_bars(float x, float n, float pxw) {
	float natural = (0.5 / n) * 0.34;              // bar half-width at ~34% duty
	float w = max(natural, pxw * 1.5);
	float d = abs(fract(x * n) - 0.5) / n;         // distance to nearest bar centreline
	return (1.0 - smoothstep(w * 0.6, w, d)) * clamp(natural / w, 0.0, 1.0);
}

vec2 window_uv(vec2 cell, vec2 c, vec2 h) {
	vec2 d = vec2(max(h.x * 2.0, 0.001), max(h.y * 2.0, 0.001));
	return clamp((cell - (c - h)) / d, vec2(0.0), vec2(1.0));
}

// Offset-map a pane recessed `depth_m` behind the wall face into CELL space.
//
// WINDOW-TRUTH (WT-D1/WT-D2). `tangent` MUST be the wall's +UV.x world direction — pass `Tu`
// (defined at the top of the wall branch), NEVER `T`. `T` is cross(up, n), which points along
// DECREASING UV.x: main.gd `_add_wall_ring` writes UV.x as the running perimeter a->b while
// setting the face normal to Vector3(edge.y, 0, -edge.x), so cross(up, n) == -edge_dir. Feeding
// `T` here inverts the horizontal shift — the recessed pane slides AWAY from the camera instead
// of toward it and the reveal shadow lands on the wrong jamb (0.55 m of apparent misregistration
// at the clamp for style 0, on 100% of walls).
//
// Geometry: the eye ray through this fragment continues to the interior plane and lands displaced
// by -(depth_m / (view . n)) * view_tangential. Callers sample `cell - par`, so
//     par = +(depth_m / (view . n)) * view_tangential,
// converted to cell units by the bay/floor pitch. The 1/(view . n) term is the foreshortening
// that keeps the shift tracking the camera at oblique angles; without it the offset is a
// depth*sin(theta) linearisation that is only correct face-on (13% short at 30 deg, 43% at 55 deg).
//
// `ndv` is floored so a silhouette fragment (interpolated normal nearly perpendicular to the eye)
// cannot divide by ~0. Under `render_mode cull_back` a back face never rasterises, so dot > 0
// always holds in practice; the floor is belt-and-braces and the clamps bound the result anyway.
// NOTE the clamps are deliberately UNCHANGED: they bound the sample inside the pane, and past
// roughly 17-28 deg of elevation (style 0, depth 0.42-0.90 m) the vertical term saturates on them
// and the interior stops tracking the camera. That saturation is a separate, still-open item —
// see REPORT_WINDOW_TRUTH.md; widening the clamps would sample outside the pane.
vec2 window_parallax(vec3 view_world, vec3 tangent, vec3 nrm, float depth_m, vec2 metres, vec2 h) {
	// A/B lever: the old expression, reproduced exactly. Callers now pass the TRUE +U axis, so
	// the historical `dot(view_world, T)` is recovered as `dot(view_world, -tangent)`.
	float ndv = wt_parallax_fix ? max(dot(view_world, nrm), 0.15) : 1.0;
	vec3 tan_ab = wt_parallax_fix ? tangent : -tangent;
	vec2 p = vec2(dot(view_world, tan_ab), view_world.y) * (depth_m / ndv) / metres;
	return vec2(clamp(p.x, -h.x * 0.42, h.x * 0.42), clamp(p.y, -h.y * 0.30, h.y * 0.30));
}

// ---------------------------------------------------------------------------
// WINDOW STATE SYSTEM (WS-D1..D5) — the household tier between the building and
// the window. A UNIT (flat / office floor / villa household) is a pure function
// of (style, archetype, bay, floor, n_bays, seed byte); its cells inherit ONE
// dominant state (curtain colourway / bare / blinds / mesh / shutter / vacant /
// boarded) plus capped per-cell accents (ONE open sash, ONE taped pane). The
// SAME unit key drives the night wake roll (ws_r_eff), so a household is
// coherent 24 h — the flat whose curtains you saw by day wakes as one at dusk.
// BIT-EXACT MIRROR: scripts/world/household_units.gd (unit_of / span_of /
// decode_unit / r_eff / cover_cell / emis_tint). Every discrete pick compares
// an INTEGER hash residue against WindowStateTable's INTEGER thresholds.
// ---------------------------------------------------------------------------
struct WinState {
	int cls;        // dominant state (WS_ST_*)
	int cw;         // curtain colourway
	int pat;        // pattern id (0 solid 1 stripe 2 floral 3 blocks 4 lace)
	float cover;    // curtain drawn-cover base (0.45..0.90)
	float blind;    // blind openness (0.25..0.80)
	int sash_bay;   // the ONE open-sash cell (-1 = none)
	int sash_flr;
	int tape_bay;   // the ONE taped-newspaper cell (-1 = none)
	int tape_flr;
	bool awake;     // night wake gate (WS-D4)
};

// era band over WinDNA.era (wl_hash2 salt 8 — CPU-replayable since WS-D3)
int ws_band(float era) {
	return era < WS_ERA_B0 ? 0 : (era < WS_ERA_B1 ? 1 : 2);
}

// stair-core bay for styles 0/7 — the SAME wl_hash salt-6 roll the painted core,
// the rear-face blank strip, FacadeGrid and the pool key on
int ws_core(float sseed) {
	return int(wl_hash(0.0, 0.0, sseed, 6.0) * 6.0);
}

// unit key + span: (ubay, uflr, span_lo, span_len); ubay = -1 -> the cell belongs
// to no household (stateless). MIRROR: household_units.unit_of / span_of.
ivec4 ws_unit(int occ, int style, int ibay, int iflr, int nb, float sseed) {
	if (occ == WS_OCC_NONE || nb <= 0 || ibay < 0 || ibay >= nb) {
		return ivec4(-1, 0, 0, 0);
	}
	if (occ == WS_OCC_WALKUP) {
		if (style == 0 || style == 7) {
			int c = ws_core(sseed);
			int local = (ibay - c + 48) % 6;
			if (local == 0) {
				return ivec4(-1, 0, 0, 0);   // the stair core belongs to no household
			}
			int k8 = (ibay - c + 48) / 6;
			int side = (local <= 2) ? 0 : 1;
			int p0 = ibay - local;
			int lo = (side == 0) ? p0 + 1 : p0 + 3;
			int hi = (side == 0) ? p0 + 2 : p0 + 5;
			lo = max(lo, 0);
			hi = min(hi, nb - 1);
			return ivec4(k8 * 2 + side, iflr, lo, max(hi - lo + 1, 0));
		}
		int halfu = (ibay * 2 < nb) ? 0 : 1;
		int mid = (nb + 1) / 2;
		return (halfu == 0) ? ivec4(0, iflr, 0, mid) : ivec4(1, iflr, mid, nb - mid);
	}
	if (occ == WS_OCC_TOWER) {
		int k = 2 + int(ws_h2u(0.0, 0.0, sseed, 14.0) % 3u);
		int ix = min(k - 1, (ibay * k) / nb);
		int lo = (ix * nb + k - 1) / k;
		int hi = (ix == k - 1) ? nb - 1 : ((ix + 1) * nb + k - 1) / k - 1;
		return ivec4(ix, iflr, lo, max(hi - lo + 1, 0));
	}
	if (occ == WS_OCC_VILLA) {
		return ivec4(0, 0, 0, nb);   // the whole building is one household
	}
	return ivec4(0, iflr, 0, nb);    // office / institutional / heritage: the whole floor
}

// per-unit state decode — MIRROR of household_units.decode_unit
WinState ws_decode_unit(int occ, int style, int band, float sseed, float upkeep, ivec4 u) {
	WinState w;
	float ub = float(u.x);
	float uf = float(u.y);
	int h_cls = int(ws_h2u(ub, uf, sseed, 15.0) % WS_SCALE);
	w.cls = -1;
	if (style == 1) {
		// heritage pre-slice: old-Dhaka streets shutter a share of units BEFORE the
		// occupancy table rolls (WS-D2) — the per-window salt-5 confetti is retired
		int shut = WS_SHUT_SHARE[band];
		if (h_cls < shut) {
			w.cls = WS_ST_SHUTTER;
		} else {
			h_cls = ((h_cls - shut) * 10000) / (10000 - shut);
		}
	}
	if (w.cls < 0) {
		int base = (occ * 3 + band) * WS_STATE_COUNT;
		w.cls = WS_ST_BARE;
		for (int i = 0; i < WS_STATE_COUNT; i++) {
			if (h_cls < WS_STATE_CUM[base + i]) { w.cls = i; break; }
		}
	}
	if (w.cls == WS_ST_BOARDED && upkeep >= WS_BOARD_UPKEEP_MAX) {
		w.cls = WS_ST_VACANT;   // boarding demands a derelict biography
	}
	int currow = (occ == WS_OCC_INST) ? 3 : band;
	int h_cw = int(ws_h2u(ub, uf, sseed, 16.0) % WS_SCALE);
	int cbase = currow * WS_CUR_COUNT;
	w.cw = WS_CUR_COUNT - 1;
	for (int i = 0; i < WS_CUR_COUNT; i++) {
		if (h_cw < WS_CUR_CUM[cbase + i]) { w.cw = i; break; }
	}
	w.pat = WS_CUR_PAT[w.cw];
	w.cover = 0.45 + 0.45 * float(ws_h2u(ub, uf, sseed, 17.0) % 1000u) * 0.001;
	w.blind = 0.25 + 0.55 * float(ws_h2u(ub, uf, sseed, 23.0) % 1000u) * 0.001;
	w.awake = (ws_h2u(ub, uf, sseed, 22.0) % WS_SCALE) < uint(WS_WAKE_P[style]);
	w.sash_bay = -1; w.sash_flr = -1;
	w.tape_bay = -1; w.tape_flr = -1;
	bool accent_ok = w.cls == WS_ST_CURTAIN || w.cls == WS_ST_BARE || w.cls == WS_ST_MESH;
	// accents need a unit with >= 2 cells on the face (WS-D5a) — a single-cell unit
	// whose only window opens or is taped reads as per-window confetti again
	if (!accent_ok || u.w <= 1) {
		return w;
	}
	int rbase = occ * 3 + band;
	uint hs = ws_h2u(ub, uf, sseed, 18.0);
	if (int(hs % WS_SCALE) < WS_SASH_RATE[rbase]) {
		w.sash_bay = u.z + int((hs / WS_SCALE) % uint(u.w));
		w.sash_flr = (occ == WS_OCC_VILLA) ? int((hs / (WS_SCALE * 8u)) % 4u) : u.y;
	}
	uint ht = ws_h2u(ub, uf, sseed, 21.0);
	if (band <= 1 && int(ht % WS_SCALE) < WS_TAPE_RATE[rbase]) {
		int tb = u.z + int((ht / WS_SCALE) % uint(u.w));
		int tf = (occ == WS_OCC_VILLA) ? int((ht / (WS_SCALE * 8u)) % 4u) : u.y;
		if (tb == w.sash_bay && tf == w.sash_flr) {
			tb = u.z + ((tb - u.z + 1) % u.w);   // never tape the open sash
		}
		w.tape_bay = tb;
		w.tape_flr = tf;
	}
	return w;
}

// WS-D4 rank remap: uniform on [0,1] by construction, so every lit threshold keeps
// its exact fraction while lit windows CONCENTRATE inside awake units. The pool
// feeds its cached per-window r through the mirror (household_units.r_eff).
float ws_r_eff(int style, float r_win, bool awake) {
	float wp = float(WS_WAKE_P[style]) * (1.0 / 10000.0);
	if (wp >= 0.9999) {
		return r_win;
	}
	return awake ? r_win * wp : wp + r_win * (1.0 - wp);
}

// per-cell curtain cover (unit base + salt-20 jitter) — feeds the glow tint
float ws_cover_cell(float cover, float bay, float flr, float sseed) {
	float j = float(ws_h2u(bay, flr, sseed, 20.0) % 1000u) * 0.001;
	return clamp(cover + (j - 0.5) * 0.24, 0.25, 1.0);
}

// curtain-modified glow (WS-D4): light through fabric warms and dims toward the
// colourway. MIRROR: household_units.emis_tint (the pool paints its omnis with it).
vec3 ws_emis_tint_curtain(int cw, float cov) {
	vec3 warm = min(WS_CUR_A[cw] * WS_EMIS_WMUL + WS_EMIS_WADD, vec3(1.2));
	return mix(vec3(1.0), warm, cov * WS_EMIS_STRENGTH * 0.4);
}

// ---- the procedural curtain atlas (WS-D7): fabric colour at a pane point ----
vec3 ws_fabric(int cw, vec2 puv, vec2 pfw, float fine, float sseed) {
	vec3 a = WS_CUR_A[cw];
	vec3 b = WS_CUR_B[cw];
	int pat = WS_CUR_PAT[cw];
	float mixv = 0.0;
	if (pat == 1) {
		// awning stripe: ~7 stripes across the pane, settling to the mean weave
		mixv = mix(0.5, step(0.5, fract(puv.x * 7.0)), fine) * 0.85;
	} else if (pat == 2) {
		// floral dot print: jittered dot grid, petals soften by their own footprint
		vec2 fcell = puv * vec2(6.0, 4.6);
		vec2 fid = floor(fcell);
		vec2 fc = fract(fcell) - 0.5;
		fc.x += (hash21(fid + sseed * 17.0) - 0.5) * 0.34;
		fc.y += (hash21(fid + sseed * 29.0) - 0.5) * 0.30;
		float pw = max(0.16, max(pfw.x, pfw.y) * 7.0);
		mixv = (1.0 - smoothstep(0.16 - pw * 0.5, 0.16 + pw, length(fc))) * fine * 0.9;
	} else if (pat == 3) {
		// bold print blocks: a coarse two-tone check
		float bx = mix(0.5, step(0.5, fract(puv.x * 3.0)), fine);
		float by = mix(0.5, step(0.5, fract(puv.y * 2.2)), fine);
		mixv = abs(bx - by) * 0.8;
	} else if (pat == 4) {
		// lace-net: fine woven grid, pale
		mixv = max(grille_bars(puv.x, 15.0, pfw.x), grille_bars(puv.y, 19.0, pfw.y)) * 0.6;
	}
	vec3 net = hash11(sseed * 337.0) < 0.75 ? vec3(0.72, 0.71, 0.67) : vec3(0.66, 0.60, 0.50); vec3 col = mix(mix(a, b, mixv * 0.35), net, 0.78) * 0.62;      // net curtains, white or cream, seen through glass
	// hanging folds: a soft vertical ripple, faded before it can alias (prime 269)
	float fold = mix(0.5, 0.5 + 0.5 * cos(puv.x * 30.0 + hash11(sseed * 269.0) * TAU_), fine);
	return col * (0.84 + 0.22 * fold);
}

// two curtain panels drawn from the jambs toward the centre; cov = how closed
float ws_curtain_mask(vec2 puv, vec2 pfw, float cov) {
	float hw = cov * 0.5;
	float e = max(pfw.x * 1.5, 0.01);
	float m = 1.0 - smoothstep(hw - e, hw + e, puv.x);
	m = max(m, smoothstep(1.0 - hw - e, 1.0 - hw + e, puv.x));
	return m;
}

// horizontal venetian slats hanging from the head; openness lifts the stack
float ws_blinds_mask(vec2 puv, vec2 pfw, float openness, float fine) {
	float drop = 1.0 - openness;
	float e = max(pfw.y, 0.01);
	float in_blind = smoothstep(1.0 - drop - e, 1.0 - drop + e, puv.y);
	float slats = mix(0.5, step(0.35, fract(puv.y * 14.0)), fine);
	return in_blind * (0.75 + 0.25 * slats);
}

// mosquito-net screen: fine woven film, settling to a uniform haze at range
float ws_mesh_mask(vec2 puv, vec2 pfw, float fine) {
	float g = max(grille_bars(puv.x, 22.0, pfw.x), grille_bars(puv.y, 26.0, pfw.y));
	return mix(0.22, max(g, 0.18), fine) * 0.85;
}

// sun-yellowed newsprint taped over the pane
vec3 ws_paper(vec2 puv, vec2 pfw, float fine, float sseed, out float pmask) {
	pmask = aa_box(puv, vec2(0.5, 0.5), vec2(0.46, 0.44), max(pfw, vec2(0.01)));
	float txt = texture(grain_tex, vec2(puv.x * 1.7 + sseed * 41.0, puv.y * 5.0)).r;
	float lines = mix(0.5, step(0.42, txt), fine);
	return vec3(0.60, 0.55, 0.42) * (0.82 + 0.18 * lines);
}

// rough plank courses nailed across a derelict opening (prime 277 jitter)
vec3 ws_boards(vec2 puv, vec2 pfw, float fine, float sseed) {
	float cy = puv.y * 3.6 + hash11(sseed * 277.0);
	float course = fract(cy);
	float gap = mix(0.0, 1.0 - smoothstep(0.02, 0.07, min(course, 1.0 - course)), fine);
	vec3 wood = vec3(0.30, 0.225, 0.15)
		* (0.72 + 0.28 * mix(0.5, hash21(vec2(floor(cy), sseed * 53.0)), fine));
	return mix(wood, vec3(0.05, 0.045, 0.04), gap * 0.85);
}

// Apply the household state to one pane: fabric/board/paper layers into `room`,
// pane glass share into `glass_keep`, and the cell's emission tint+gate returned
// as vec4(rgb tint, gate). Every mark is pfw-widened or *fine-gated (band-limits
// like the rest of this file). SHUTTER is painted by the style-1 branch itself.
vec4 ws_apply(inout vec3 room, inout float glass_keep, WinState w, vec2 puv, vec2 pfw,
		float fine, float bay, float flr, float sseed, bool open_cell, bool tape_cell) {
	if (w.cls == WS_ST_VACANT) {
		// bare dusty glass onto an empty room: darker, flatter, never lit
		room = mix(room, mix(dark_win, vec3(0.16, 0.165, 0.17), 0.4), 0.72);
		return vec4(1.0, 1.0, 1.0, 0.0);
	}
	if (w.cls == WS_ST_BOARDED) {
		room = ws_boards(puv, pfw, fine, sseed);
		glass_keep = 0.0;
		return vec4(1.0, 1.0, 1.0, 0.0);
	}
	if (tape_cell) {
		float pmask;
		vec3 paper = ws_paper(puv, pfw, fine, sseed, pmask);
		room = mix(room, paper, pmask * 0.96);
		glass_keep *= 1.0 - pmask * 0.85;
		return vec4(1.0, 1.0, 1.0, 0.0);
	}
	if (open_cell) {
		// the sash stands open: deeper air, no pane reflection; the interior reveal
		// still emits (WS-D4) — the wsash stream hangs the real swung panel here
		room *= 0.52;
		glass_keep = 0.0;
		return vec4(1.0, 1.0, 1.0, 1.0);
	}
	if (w.cls == WS_ST_CURTAIN) {
		float cov = ws_cover_cell(w.cover, bay, flr, sseed);
		float cm = ws_curtain_mask(puv, pfw, cov);
		if (w.pat == 4) {
			cm *= 0.62;   // lace transmits
		}
		room = mix(room, ws_fabric(w.cw, puv, pfw, fine, sseed), cm);
		return vec4(ws_emis_tint_curtain(w.cw, cov), 1.0);
	}
	if (w.cls == WS_ST_BLINDS) {
		float bm = ws_blinds_mask(puv, pfw, w.blind, fine);
		room = mix(room, vec3(0.55, 0.55, 0.52) * (0.80 + 0.20 * hash11(sseed * 283.0)),
			bm * 0.9);
		float shutf = (1.0 - w.blind) * 0.40;
		return vec4(1.0 - shutf, 1.0 - shutf, 1.0 - shutf * 0.9, 1.0);
	}
	if (w.cls == WS_ST_MESH) {
		float mm = ws_mesh_mask(puv, pfw, fine);
		room = mix(room, vec3(0.14, 0.15, 0.14), mm * 0.55);
		float bord = 1.0 - aa_box(puv, vec2(0.5, 0.5), vec2(0.47, 0.47), max(pfw, vec2(0.01)));
		room = mix(room, vec3(0.22, 0.21, 0.19), bord * 0.5);
		return vec4(1.0, 1.0, 1.0, 1.0);
	}
	return vec4(1.0, 1.0, 1.0, 1.0);   // BARE
}

// ---- facade-depth Phase 2: analytic relief normal ------------------------------------------
// Height field for the facade's ARCHITECTURAL pattern (window recess + frame lip, floor slab
// groove, bay pilaster ridge) evaluated analytically from the same cell grid the branches
// paint — no textures, no authoring, and Tier-1 kit geometry (facade_kit.gd) lands on the
// same lines by construction. Finite-differenced with a pixel-footprint epsilon, so the
// resulting normal is band-limited exactly like every other pattern in this file (fw-wide
// smoothstep edges; fades to flat before features go subpixel — never per-pixel static).
// RHYTHM & SCALE killed this file's worst PAIRING RULE: the window box used to be written
// out twice — once per style branch and once again here — so a box could move in one place
// and not the other. There is now exactly ONE box, RH_HWX/RH_HWY/RH_WCY[rh_slot], and this
// function is handed it rather than re-deriving it.
// groove_fade: the slab/bay grooves are the FINEST fixed-width bands here — they fade out on
// the file's cfade discipline (gone by px_cell 0.10) while the aa_box window terms (already
// fw-widened) ride the later rfade.
float fd_relief_h(vec2 cell, vec2 wc, vec2 hw, vec2 fw, float frame_t, float groove_fade) {
	float win = aa_box(cell, wc, hw, fw);
	float inner = aa_box(cell, wc, hw - vec2(frame_t, frame_t + 0.006), fw);
	float h = -0.055 * inner;                 // recessed pane behind the wall plane
	h += 0.030 * (win - inner);               // proud frame lip ring around it
	float slab = 1.0 - smoothstep(0.020, 0.055, min(cell.y, 1.0 - cell.y));
	h -= 0.028 * slab * (1.0 - win) * groove_fade;   // floor slab joint groove
	float bayl = 1.0 - smoothstep(0.030, 0.085, min(cell.x, 1.0 - cell.x));
	h += 0.022 * bayl * (1.0 - win) * groove_fade;   // pilaster / column ridge at bay lines
	return h;
}

// Tangent-space slope (xy) of the relief at this fragment; magnitude clamped so grazing
// angles never sparkle. Returns vec2(0) wherever the style has no replayable box.
vec2 fd_relief_grad(vec2 cell, vec2 fw, int style, float sseed, vec2 metres, int rh_slot, float joints) {
	if (style != 0 && style != 1 && style != 2 && style != 5 && style != 7) {
		return vec2(0.0);
	}
	vec2 wc = vec2(0.5, RH_WCY[rh_slot]);
	vec2 hw = vec2(RH_HWX[rh_slot], RH_HWY[rh_slot]);
	float frame_t = 0.05;
	// fade the whole relief out before a cell drops under ~5 px (the finest feature is the
	// frame ring; past this the finite difference would alias instead of shade)
	float px_cell = max(fw.x, fw.y);
	float rfade = 1.0 - smoothstep(0.10, 0.24, px_cell);
	if (rfade <= 0.001) {
		return vec2(0.0);
	}
	// grooves die earlier (cfade discipline — their bands are fixed-width, not fw-widened)
	float groove_fade = (1.0 - smoothstep(0.030, 0.10, px_cell)) * joints;
	vec2 eps = max(fw * 0.75, vec2(0.006));
	// taps wrap: the field is per-cell periodic — an unwrapped tap past 1.0 pins the groove
	// term and biases the slope into a lighting seam at every floor/bay line
	float h0 = fd_relief_h(cell, wc, hw, fw, frame_t, groove_fade);
	float hx = fd_relief_h(fract(cell + vec2(eps.x, 0.0)), wc, hw, fw, frame_t, groove_fade);
	float hy = fd_relief_h(fract(cell + vec2(0.0, eps.y)), wc, hw, fw, frame_t, groove_fade);
	// slope in physical metres (cell -> metres via the bay/floor pitch)
	vec2 slope = vec2((hx - h0) / (eps.x * metres.x), (hy - h0) / (eps.y * metres.y));
	return clamp(-slope * 2.2, vec2(-1.1), vec2(1.1)) * rfade;
}

// FL-D4: sun-NEUTRAL architectural contact AO from the SAME relief height field the normal reads.
// The shader never wrote the AO channel (the only occlusion before was micro surface grain folded
// into albedo at 55%, and SSAO exists only on High/Ultra) — so window reveals, floor-slab grooves
// and bay grooves had no ambient darkening on Low/Medium and no distance-stable recess tone anywhere.
// This returns an occlusion scalar (1 = open, <1 = recessed) that darkens ONLY the ambient/GI fill,
// so it is sun-angle-neutral by construction: it can never fake a moving shadow (the real FacadeKit
// geometry throws those now) and it holds identically through a 09:00->16:00 sun sweep, which is
// exactly what the brief asks the far tier's baked recess AO to do. Only cavities (h<0) occlude;
// proud lips/pilasters do not. Kept modest ("AO is form, not grime") and band-limited — it outlasts
// the normal's rfade a little (a tonal recess that carries into the mid tier) then fades before the
// window box goes subpixel so it never specks into TAA static.
float fd_relief_ao(vec2 cell, vec2 fw, int style, float sseed, int rh_slot, float joints) {
	if (style != 0 && style != 1 && style != 2 && style != 5 && style != 7) {
		return 1.0;
	}
	float px_cell = max(fw.x, fw.y);
	float afade = 1.0 - smoothstep(0.24, 0.54, px_cell);   // outlasts fd_relief_grad's 0.10..0.24
	if (afade <= 0.001) {
		return 1.0;
	}
	vec2 wc = vec2(0.5, RH_WCY[rh_slot]);
	vec2 hw = vec2(RH_HWX[rh_slot], RH_HWY[rh_slot]);
	float groove_fade = (1.0 - smoothstep(0.030, 0.10, px_cell)) * joints;
	float h = fd_relief_h(cell, wc, hw, fw, 0.05, groove_fade);
	// deepest cavity is the recessed pane (-0.055); slab/bay grooves (-0.028) contribute less
	float occ = clamp(-h, 0.0, 0.055) * 6.9;               // -> ~0.38 at the deepest pane
	return 1.0 - occ * afade * 0.74;                        // ~0.72 floor: a form-deep recess, not dirt
}

// ---------------------------------------------------------------------------
// Per-category window interiors. Each returns the room albedo seen through the
// pane and writes `emis_mod` (0..1: dark furniture/curtains/figures occlude the
// glow). puv = 0..1 inside the parallax-shifted pane; pfw = fwidth(puv) is the
// band-limiting tool — EVERY line drawn from puv is width-aware (widens to a
// pixel + dims by coverage) or `* fine`-gated, so nothing aliases into static at
// distance. New per-window variety uses fresh hash21 seeds; r/r2 are read-only
// (they feed the CPU WindowLightPool and must stay the shader's lit/palette
// decision). Identical signature across all six so the call sites are uniform.
// ---------------------------------------------------------------------------

// RCC apartment — warm cluttered flat: blue TV flicker, half-drawn curtain,
// ceiling-fan shadow, the odd standing figure; each window randomised.
vec3 interior_apartment(vec2 puv, vec2 pfw, float fine, float lit_on, vec3 lit, float jitter, float p_night, float r, float r2, float grazing, float bay, float flr, float p_seed, out float emis_mod) {
	float h_home = hash21(vec2(bay * 12.3 + v_seed * 71.7, flr * 4.9));
	float h_cfg = hash21(vec2(bay * 5.1 + v_seed * 33.2, flr * 19.6));
	float tv_on = step(0.45, h_home);
	float has_fan = step(0.55, fract(h_home * 7.0));
	float has_fig = step(0.74, fract(h_cfg * 11.0));
	float side = step(0.5, fract(h_cfg * 3.0));
	// (the old per-window brown curtain is GONE — the WINDOW STATE layer draws the
	// household's real curtain colourway over this room, per UNIT, after it returns)
	vec3 wall = mix(vec3(0.15, 0.12, 0.10), dark_win, 0.5);
	vec3 room = wall * (0.55 + 0.45 * puv.y);
	vec2 tvp = vec2(mix(0.24, 0.76, side), 0.34);
	float tvd = length((puv - tvp) / vec2(0.95, 1.0));
	float flick = 0.70 + 0.30 * sin(TIME * 9.0 + h_home * 50.0);
	float tv = (1.0 - smoothstep(0.05, 0.34, tvd)) * tv_on * night * flick;
	room += vec3(0.28, 0.44, 0.85) * tv * 0.9;
	float fand = length((puv - vec2(0.5, 0.9)) / vec2(0.5, 0.12));
	room *= 1.0 - (1.0 - smoothstep(0.4, 1.0, fand)) * has_fan * 0.22;
	vec2 fp = vec2(mix(0.20, 0.80, side), 0.30);
	float figure = (1.0 - smoothstep(0.72, 1.0, length((puv - fp) / vec2(0.15, 0.42)))) * has_fig;
	room = mix(room, room * 0.22, figure);
	room = mix(room, room * lit * 1.5, lit_on * 0.55);
	room *= jitter * 0.5 + 0.6;
	float openf = 1.0 - 0.35 * figure - 0.12 * (1.0 - puv.y);
	emis_mod = clamp(openf, 0.15, 1.0);
	return room;
}

// The light of an office seen through its window in the evening: the ray goes on into a room as deep as real ones, with rows of lamps under the ceiling, desks, cupboards, a wall behind.
// m = metres along the front and above the floor, d = the ray (along, up, inwards), fw = metres a pixel covers. 0.35 on average.
float office_room(vec2 m, float high, vec3 d, float seed, vec2 fw) {
	const float DEEP = 6.4; float wide = 5.4 * (1.0 + floor(fract(seed * 7.7) * 2.99)); float left = floor(m.x / wide) * wide; float id = hash11(left * 0.137 + seed * 3.1);
	float ty = d.y > 0.0 ? (high - m.y) / max(d.y, 0.0001) : m.y / max(-d.y, 0.0001); float tx = (d.x > 0.0 ? left + wide - m.x : m.x - left) / max(abs(d.x), 0.0001); float tz = DEEP / max(d.z, 0.05); float t = min(ty, min(tx, tz)); vec3 h = vec3(m, 0.0) + d * t;
	if (t == ty && d.y > 0.0) {
		vec2 w = vec2(fw.x + fw.y * abs(d.x) / d.y, fw.y * d.z / d.y) + 0.01; vec2 a = abs(fract(vec2(h.x / 2.7, h.z / 2.13)) - 0.5) * vec2(2.7, 2.13); vec2 k = id < 0.5 ? vec2(0.62, 0.10) : vec2(0.31, 0.31);
		vec2 on = mix(clamp((k - a) / w + 0.5, 0.0, 1.0), 2.0 * k / vec2(2.7, 2.13), smoothstep(vec2(0.7), vec2(1.8), w)); return mix(0.30, id < 0.5 ? 3.4 : 2.8, on.x * on.y);
	}
	if (t == ty) {
		float q = (m.y - 0.75) / max(-d.y, 0.0001); vec3 e = vec3(m, 0.0) + d * q; bool desk = q > 0.0 && e.z < DEEP - 0.6 && fract(e.z / 2.6 + 0.1) > 0.55 && fract(e.x / 1.8) > 0.10; return desk ? 0.27 : 0.10;
	}
	float cup = step(h.y, 1.9) * step(hash11(floor((h.x + h.z) / 1.35) + id * 37.0), 0.4); return (0.24 + 0.16 * h.y / high) * mix(1.0, 0.40, cup) * (t == tz ? 1.0 : 0.85);
}


// Motijheel CBD office — aged concrete block: even cool fluorescent tube grid,
// half-open vertical blinds, desk/monitor + filing-cabinet silhouettes.
vec3 interior_cbd(vec2 puv, vec2 pfw, float fine, float lit_on, vec3 lit, float jitter, float p_night, float r, float r2, float grazing, float bay, float flr, float p_seed, out float emis_mod) {
	float ofcA = hash21(vec2(bay * 3.17 + v_seed * 7.71, flr * 2.29));
	float ofcB = hash21(vec2(bay * 1.93 + v_seed * 4.37, flr * 5.11));
	vec3 base = mix(dark_win, vec3(0.155, 0.175, 0.185), 0.55);
	// (the old per-window vertical blinds are GONE — blinds are a WINDOW STATE now,
	// assigned per office FLOOR and drawn by ws_apply, so a storey agrees with itself)
	float ceilZone = smoothstep(0.58, 0.70, puv.y);
	float tubes = 3.0;
	float td = abs(fract(puv.y * tubes - 0.25) - 0.5) / tubes;
	float tw = max(0.010, pfw.y * 3.0);
	float tube = (1.0 - smoothstep(tw * 0.5, tw, td)) * (0.010 / tw);
	tube *= ceilZone * fine;
	float deskY = 0.26 + ofcA * 0.05;
	float dw = max(0.014, pfw.y * 3.0);
	float desk = (1.0 - smoothstep(dw * 0.5, dw, abs(puv.y - deskY))) * (0.014 / dw) * fine;
	float mx = 0.30 + ofcB * 0.40;
	float mw = max(0.10, pfw.x * 3.0);
	float me = max(0.02, pfw.y * 3.0);
	float monitor = (1.0 - smoothstep(0.0, mw, abs(puv.x - mx)))
		* smoothstep(deskY, deskY + me, puv.y)
		* (1.0 - smoothstep(deskY + 0.14, deskY + 0.14 + me, puv.y));
	vec3 room = base;
	room = mix(room, base * 0.42, monitor * 0.75);
	room = mix(room, base * 0.55, 1.0 - smoothstep(0.0, 0.12, puv.y));
	room += vec3(0.02, 0.028, 0.034) * (tube + desk) * (1.0 - night);
	float buzz = 1.0 - 0.04 * ofcB * (0.5 + 0.5 * sin(TIME * 30.0 + flr * 2.0));
	emis_mod = 0.80 + 0.16 * tube;
	emis_mod *= 1.0 - monitor * 0.35;
	emis_mod *= 1.0 - (1.0 - smoothstep(0.0, 0.10, puv.y)) * 0.30;
	emis_mod = clamp(emis_mod * buzz, 0.0, 1.0);
	emis_mod = mix(emis_mod, max(emis_mod, 0.68), lit_on);
	return room;
}

// Low-rise villa — upscale, spacious, uncluttered: warm chandelier pool on the
// ceiling, full-length wine drapes on both jambs, a houseplant.
vec3 interior_villa(vec2 puv, vec2 pfw, float fine, float lit_on, vec3 lit, float jitter, float p_night, float r, float r2, float grazing, float bay, float flr, float p_seed, out float emis_mod) {
	float vh = hash21(vec2(bay * 3.7 + v_seed * 8.3, flr * 2.1));
	float vh2 = hash21(vec2(bay * 5.1 + v_seed * 2.9, flr * 6.4));
	vec3 wash = mix(dark_win, dark_win * vec3(1.25, 1.12, 0.95), 0.6);
	vec3 room = wash;
	vec2 src = vec2(0.42 + 0.16 * vh, 0.88);
	float d = distance(puv * vec2(1.0, 1.3), src * vec2(1.0, 1.3));
	float pool = smoothstep(0.85, 0.05, d);
	float ceil = smoothstep(0.55, 1.0, puv.y);
	float glow = pool * (0.55 + 0.45 * ceil);
	// (the old fixed wine drapes are GONE — the WINDOW STATE layer hangs the
	// household's own curtain colourway over this room, per UNIT; vh2 keeps
	// seeding the plant/side rolls so the room itself is unchanged otherwise)
	float px = mix(0.14, 0.86, step(0.5, vh));
	vec2 pd = puv - vec2(px, 0.0);
	float plant = smoothstep(0.16, 0.05, length(pd * vec2(1.0, 0.42))) * smoothstep(0.34, 0.10, puv.y) * fine;
	plant *= step(0.35, vh2);
	room = mix(room, room + lit * glow * (0.6 + 0.4 * jitter), lit_on * night);
	room = mix(room, room * 0.22, plant);
	room = mix(room, room * (0.9 + 0.2 * grazing), (1.0 - night) * 0.5);
	float openf = smoothstep(0.05, 0.35, glow);
	emis_mod = mix(0.55, 1.0, openf);
	emis_mod *= (1.0 - 0.55 * plant);
	emis_mod = clamp(emis_mod * (0.85 + 0.25 * jitter), 0.0, 1.0);
	return room;
}

// Gulshan glass tower — cool open-plan: cubicle-divider grid, monitor-glow
// points, suspended-ceiling light line, whole floors dark or lit.
vec3 interior_glass_tower(vec2 puv, vec2 pfw, float fine, float lit_on, vec3 lit, float jitter, float p_night, float r, float r2, float grazing, float bay, float flr, float p_seed, out float emis_mod) {
	float g_floor = hash21(vec2(bay * 0.73 + v_seed * 11.3, flr * 4.90));
	float g_desk = hash21(vec2(bay * 6.10 + v_seed * 3.7, flr * 9.21));
	vec3 room = mix(dark_win, dark_win * vec3(0.90, 0.99, 1.14), 0.55);
	room = mix(room, lit * jitter, lit_on * 0.58);
	float dceil = abs(puv.y - 0.90);
	float wceil = max(0.040, pfw.y * 3.0);
	float ceil_str = (1.0 - smoothstep(wceil * 0.5, wceil, dceil)) * (0.040 / wceil);
	float fx = fract(puv.x * 3.0), fy = fract(puv.y * 2.0);
	float dvx = min(fx, 1.0 - fx) / 3.0, dvy = min(fy, 1.0 - fy) / 2.0;
	float wvx = max(0.008, pfw.x * 2.5), wvy = max(0.008, pfw.y * 2.5);
	float divx = (1.0 - smoothstep(wvx * 0.5, wvx, dvx)) * (0.008 / wvx);
	float divy = (1.0 - smoothstep(wvy * 0.5, wvy, dvy)) * (0.008 / wvy);
	float divider = max(divx, divy) * fine;
	// ONE monitor-glow low on the pane with a width-aware soft edge — a 3x2 grid of blobs
	// had fixed-width edges that aliased into static at mid-distance; one calm blob reads as
	// a screen and stays clean at every range.
	vec2 mc = puv - vec2(0.30 + 0.40 * g_desk, 0.34);
	float mdist = length(mc * vec2(1.6, 1.2));
	float medge = max(0.10, pfw.x * 4.0);
	float flick = 0.90 + 0.10 * sin(TIME * 3.0 + g_desk * 31.0);
	float monitor = (1.0 - smoothstep(0.10, 0.10 + medge, mdist)) * step(0.5, g_desk) * flick * fine;
	vec2 wc = vec2(puv.x - (0.30 + 0.40 * g_desk), puv.y - 0.30);
	float wbody = length(vec2(wc.x * 3.0, max(0.0, wc.y) * 1.5));
	float worker = (1.0 - smoothstep(0.10, 0.22, wbody)) * step(0.72, g_floor) * fine;
	room *= (1.0 - divider * 0.35);
	room += ceil_str * lit * 0.15 * lit_on;
	room += monitor * vec3(0.24, 0.46, 0.92) * (0.15 + 0.85 * night);
	room *= (1.0 - worker * 0.55);
	// emis_mod is a PURELY per-window quantity (only g_floor, a per-cell hash). The furniture
	// occlusion (ceil_str line, worker blob, divider grid) stays in the ALBEDO `room` only:
	// those are derived from the parallax `puv`, whose fwidth explodes at the steep god-cam
	// (the recessed interior seen near edge-on), so gating the BRIGHT emission by them tore it
	// into per-pixel static at night. The albedo carries the detail where its low contrast hides
	// any residual aliasing; the emission just glows smoothly per window.
	emis_mod = clamp(mix(0.12, 1.0, smoothstep(0.35, 0.55, g_floor)), 0.0, 1.0);
	return room;
}

// Institutional — austere red-brick / govt block: one bare ceiling tube, tall
// empty proportions, a lone desk figure, slow overhead fan. Cool, unwelcoming.
vec3 interior_institutional(vec2 puv, vec2 pfw, float fine, float lit_on, vec3 lit, float jitter, float p_night, float r, float r2, float grazing, float bay, float flr, float p_seed, out float emis_mod) {
	float inst_pick = hash21(vec2(bay * 3.7 + v_seed * 13.1, flr * 2.3));
	float inst_fig = hash21(vec2(bay * 1.9 + v_seed * 7.7, flr * 5.1));
	vec3 inst_wall = mix(dark_win, vec3(0.150, 0.180, 0.170), 0.55);
	inst_wall *= mix(0.72, 1.06, smoothstep(0.04, 0.60, puv.y));
	float d_tube = abs(puv.y - 0.865);
	float hw_t = 0.016;
	float w_t = max(hw_t, pfw.y * 2.0);
	float tube = (1.0 - smoothstep(w_t * 0.5, w_t, d_tube)) * (hw_t / w_t);
	float has_fig = step(0.65, inst_fig);
	vec2 fc = vec2(0.30 + 0.34 * inst_pick, 0.26);
	float fig = has_fig * (1.0 - smoothstep(0.10, 0.165, length((puv - fc) * vec2(1.0, 0.72))));
	float fan_amp = (1.0 - smoothstep(0.012, 0.05, pfw.x));
	float fan = -0.06 * fan_amp * abs(sin(TIME * 2.4 + (bay + flr) * 1.7))
		* smoothstep(0.45, 0.72, puv.y) * (1.0 - smoothstep(0.80, 0.95, puv.y));
	vec3 room = inst_wall;
	room = mix(room, room * 1.14, tube * fine * 0.5);
	room = mix(room, vec3(0.045, 0.050, 0.055), fig);
	room = mix(room, room * (0.55 + 0.9 * lit), lit_on * night * 0.5);
	emis_mod = mix(0.48, 0.82, smoothstep(0.0, 0.90, puv.y));
	emis_mod = max(emis_mod, tube);
	emis_mod *= (1.0 + fan);
	emis_mod *= (1.0 - 0.90 * fig);
	emis_mod = clamp(emis_mod, 0.0, 1.0);
	return room;
}

// Old Dhaka shophouse — cluttered warm: a swinging bare bulb, stacked crates,
// a laundry-cloth string. The messiest, warmest interior.
vec3 interior_old_dhaka(vec2 puv, vec2 pfw, float fine, float lit_on, vec3 lit, float jitter, float p_night, float r, float r2, float grazing, float bay, float flr, float p_seed, out float emis_mod) {
	float hc = hash21(vec2(bay * 7.13 + v_seed * 3.71, flr * 5.29));
	float hc2 = hash21(vec2(bay * 2.57 + v_seed * 9.11, flr * 1.83));
	vec3 base = mix(dark_win, lit * jitter, lit_on);
	base = mix(base, base * vec3(1.14, 1.00, 0.80), 0.35 * (1.0 - night));
	vec3 room = base;
	float amp = 1.0 - smoothstep(0.012, 0.05, pfw.x);
	float wob = mix(0.5, 0.5 + 0.5 * sin(puv.x * 18.0 + hc2 * 6.283), amp);
	float boxTop = 0.16 + 0.22 * hc + 0.06 * wob;
	float bw = max(0.012, pfw.y * 3.0);
	float boxMask = 1.0 - smoothstep(boxTop - bw, boxTop + bw, puv.y);
	room = mix(room, vec3(0.055, 0.045, 0.035), boxMask * 0.88);
	// (the old half-drawn red curtain is GONE — the WINDOW STATE layer draws the
	// household's own curtain colourway over this room, per UNIT, after it returns)
	float sw = sin(TIME * 0.7 + v_seed * 6.283) * 0.03;
	vec2 bpos = vec2(0.5 + sw, 0.80);
	float bd = length(puv - bpos);
	float bhw = 0.045, bwd = max(bhw, pfw.y * 2.0);
	float bulb = (1.0 - smoothstep(bwd * 0.5, bwd, bd)) * (bhw / bwd);
	float cxc = abs(puv.x - (0.5 + sw));
	float cw = max(0.004, pfw.x * 2.0);
	float cord = (1.0 - smoothstep(cw * 0.5, cw, cxc)) * (0.004 / cw)
		* smoothstep(bpos.y - 0.02, bpos.y + 0.01, puv.y) * fine;
	vec3 bulbCol = mix(vec3(0.20, 0.20, 0.22), vec3(1.0, 0.72, 0.40), lit_on);
	room = mix(room, vec3(0.05, 0.04, 0.04), cord * 0.7);
	room = mix(room, bulbCol, clamp(bulb, 0.0, 1.0));
	float ly = 0.66;
	float dph = sin(puv.x * 22.0 + hc * 6.283);
	float drape = smoothstep(0.55, 0.95, mix(0.75, dph, amp));
	float cbot = ly - (0.09 + 0.05 * hc2) * drape;
	float cloth = smoothstep(cbot - bw, cbot + bw, puv.y)
		* (1.0 - smoothstep(ly - bw, ly + bw, puv.y)) * drape * fine;
	room = mix(room, vec3(0.55, 0.52, 0.47), cloth * 0.6);
	emis_mod = (1.0 - boxMask * 0.90) * (1.0 - cloth * 0.50) * (0.85 + 0.15 * hc);
	emis_mod = clamp(max(emis_mod, bulb), 0.0, 1.0);
	return room;
}

void vertex() {
	v_tint = COLOR.rgb;
	v_seed = COLOR.a;
	v_style = UV2;
	v_wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	// UV2.x: legacy low bits + edge role at 7..9, archetype at 10..14, bespoke shell at bit 15.
	int code = int(round(v_style.x));
	int style = code & 7;
	bool shops = (code & 8) != 0;
	bool street = (code & 16) != 0;   // road-facing wall: real balcony geometry takes over
	bool poster = (code & 32) != 0;
	bool bare = (code & 64) != 0;     // unfinished top storey: raw RCC frame
	int edge_role = (code >> 7) & 7;  // 0 primary, 1 secondary, 2 party, 3 rear, 4 courtyard
	int archetype = (code >> 10) & 31;
	bool custom_shell = (code & 32768) != 0;
	// MM-D3: bits 16-19 = material family. The decoded integer reaches 1,048,575, where a
	// float32 ULP is 0.0625 — an 8x margin on the +-0.5 that round() tolerates.
	int mat_fam = clamp((code >> 16) & 15, 0, MAT_FAMILIES - 1);
	// BB-D1: bits 20-21 = shop commercial context (land-value band) so the shopfront strip
	// resolves the SAME trade the CPU dressing streams do. Max decoded integer is now
	// 4,194,303, where a float32 ULP is 0.5 — the exact tolerance of round(); UV2.x is
	// uncompressed 2xfloat32 so integers stay exact to 2^24, 4x the ceiling.
	int shop_ctx = (code >> 20) & 3;
	bool kept = shop_ctx < 2 && !shops;      // the colour comes from the map: no livery over it
	bool panel = (shop_ctx == 3 || shop_ctx == 0) && !shops && style == 0;      // block of flats made of concrete panels (housing estates)
	// RHYTHM & SCALE (RS2-D4): UV2.y packs this face's solved bay count and the ring's
	// rhythm slot into the integer part, weathering into the fraction. The packed integer
	// stays under 16,384 where a float32 ULP is 0.00195, so the 0.05 fraction guard has a
	// 25x margin against the +-1 ULP varying wobble that once fizzed whole walls.
	int rh_packed = int(floor(v_style.y));
	int n_bays = rh_packed & 255;
	int rh_slot = clamp(rh_packed >> 8, 0, RH_SLOTS - 1);
	float weather = clamp((fract(v_style.y) - 0.05) / 0.90, 0.0, 1.0);
	// v_seed snapped back to its exact packed byte: varying interpolation wobbles +-1 ulp
	// even between bitwise-identical vertex values, and the big-multiplier seed hashes
	// (floor(seed*997) balcony roll, hash11(seed*k) palettes/DNA) amplify that wobble across
	// floor()/step() boundaries -> the balcony/window decision flips PER PIXEL on buildings
	// whose byte lands near a boundary, fizzing whole walls (the "glitching facade" report).
	// wl_hash snaps internally (idempotent); every consumer below uses the snapped seed.
	float sseed = floor(v_seed * 255.0 + 0.5) / 255.0;
	vec3 n = normalize(v_wnrm);
	WinDNA dna = decode_dna(sseed, weather);   // per-building window identity (albedo-only, no pool mirror)
	MatDNA mdna = decode_mat(sseed, weather, style, dna.era, mat_fam);   // per-building construction identity
	if (panel) { mdna.lyr_g = -1; mdna.ground_h = 0.0; mdna.pilaster = 0.0; mdna.course = 0.0; }
	else if (poster) mdna.ground_h = 0.30 + 0.30 * (mdna.ground_h - 1.1);      // a small house stands on a low base of stone, 0.3 to 0.7 m
	else if (style == 0) mdna.ground_h = 0.55 + 0.5 * (mdna.ground_h - 1.1);
	float base_h = poster ? 0.60 + 0.30 * hash11(sseed * 163.0) : 0.92;      // painted base
	Bio bio = decode_bio(sseed, weather);   // per-building age state (WX-D2)

	// per-face sun incidence for daytime facade grading (sun_dir = direction sunlight travels;
	// gate on the sun actually being up so night is untouched). 1 = wall in full sun, 0 = shade.
	float sun_up = clamp(-sun_dir.y * 2.5, 0.0, 1.0);
	float sun_face = smoothstep(-0.22, 0.55, dot(n, -normalize(sun_dir))) * sun_up;
	// window reveals under one sun: sun-side recesses hold hard shade (contrast UP) while
	// shade-side reveals flood with ambient and flatten (contrast DOWN). Multiplies the
	// per-branch constant reveal darkening; 1.0 at night so the night look is bit-identical.
	float reveal_mul = mix(1.0, mix(1.45, 0.82, sun_face), sun_up);

	// grain projection: dominant wall axis x height for walls, world xz for roofs (both
	// wall candidates contain the constant Y on a roof -> 1-D stripes without the xz case)
	vec2 guv = (abs(n.y) > 0.6) ? v_wpos.xz : ((abs(n.x) > abs(n.z)) ? v_wpos.zy : v_wpos.xy);
	float grain = texture(grain_tex, guv * grain_scale).r;
	vec3 base = v_tint * mix(1.0, grain, grain_strength);

	vec3 alb = base;
	float rough = 0.92;
	float metal = 0.0;
	float spec = 0.5;         // dielectric reflectance; matte walls drop below this, glass to full
	float glassiness = 0.0;   // 1 where a real window pane should reflect the sky (see end of frag)
	vec3 emis = vec3(0.0);
	float fd_ao = 1.0;        // FL-D4: architectural recess AO (set in the wall relief block; written to AO at frag end)

	if (abs(n.y) > 0.6) {
		// ------------------------------------------------ roofs
		if (style == 4 || style == 6) {
			// corrugated CI-sheet roof: ripple + sheet seams + rust blotches
			float cor = 0.5 + 0.5 * sin(v_wpos.x * TAU_ / 0.076);
			alb = v_tint * (0.72 + 0.28 * cor);
			float seam = step(fract(v_wpos.z / 0.90), 0.025);
			alb *= 1.0 - 0.25 * seam;
			float rr = texture(grain_tex, guv * 0.13).r;
			// patchy rust, not camouflage (same retune as the style-4 wall branch): high-weather
			// districts were turning whole roofs into hard orange/grey camo blobs
			float rust = smoothstep(0.60, 1.00, rr + weather * 0.16);
			alb = mix(alb, vec3(0.38, 0.19, 0.10) * (0.6 + 0.4 * cor), rust * (style == 4 ? 0.62 : 0.28));
			rough = mix(0.55, 0.95, rust);
			metal = mix(0.30, 0.0, rust);
		} else if (style == 3) {
			alb = vec3(0.10, 0.11, 0.12);
			rough = 0.55;
		} else {
			// weathered concrete slab, blotched by monsoon stains; some roofs keep the classic
			// red-oxide floor paint. Slabs still pull hard away from the wall paint (a fully tinted
			// slab reads as candy from above) — but PALETTE (PL-D5): roofs are half the pixels in
			// any rooftop-height or aerial frame, so landing them on a NEUTRAL luminance grey greyed
			// the whole city from above. The desaturation target is now WARM weathered cement
			// (dust + cement buff, r>g>b) and the dim sits inside real concrete albedo (~0.15-0.30).
			vec3 slab = mix(v_tint, vec3(dot(v_tint, vec3(0.333))) * vec3(1.10, 1.02, 0.90), 0.62) * 0.50;
			// per-building roof tone spread: fresh lime-washed through sooty, plus rare bitumen
			slab *= 0.55 + 0.50 * hash11(sseed * 91.0);
			if (hash11(sseed * 77.0) < 0.10) slab = vec3(0.16, 0.15, 0.14);
			// Red-oxide (and the rarer green) floor paint is a real, common Dhaka roof finish. It
			// used to be gated on `style == 1` (old-city shophouse) — a typology the post-CUT-2 map
			// contains ZERO of, so this colour never rendered anywhere. Now a minority of masonry
			// roofs citywide carry it, which is where a lot of the warm chroma in an aerial frame
			// comes from. Primes 313/331 claimed fresh (channel ledger: odd primes >= 269 free).
			float rpaint = hash11(sseed * 313.0);
			float rpv = 0.85 + 0.35 * hash11(sseed * 331.0);
			if (style != 3 && style != 4 && style != 6) {
				if (rpaint < 0.13) {
					slab = vec3(0.30, 0.125, 0.085) * rpv;        // red-oxide floor paint
				} else if (rpaint < 0.175) {
					slab = vec3(0.17, 0.215, 0.145) * rpv;        // the rarer green floor paint
				}
			}
			float blotch = texture(grain_tex, guv * 0.055).r;
			alb = slab * (1.0 - 0.28 * weather * smoothstep(0.35, 0.8, blotch));
			if (use_detail) {
				alb *= texture(detail_albedo, vec3(v_wpos.xz / 2.4, 3.0)).rgb * DETAIL_GAIN;
			}
			rough = 0.95;
		}
	} else {
		// ------------------------------------------------ walls
		// RHYTHM & SCALE: this building's own module and storey height.
		float bw = RH_BW[rh_slot];
		float fh = RH_FH[rh_slot];
		float bay = floor(UV.x / bw);
		float flr = floor(UV.y / fh);
		// The bay run was closed with corner margins on the CPU, so bay -1 and bay n_bays
		// are the piers: no window, no grille, no balcony may be painted there. This is what
		// makes a clipped window at a corner structurally impossible rather than merely rare.
		float in_run = (bay >= 0.0 && bay < float(n_bays)) ? 1.0 : 0.0;
		vec2 uvper = vec2(UV.x / bw, UV.y / fh);
		vec2 cell = fract(uvper);
		vec2 fw = fwidth(uvper) + 1e-5;
		// Exact mirror of BuildingArchitecture.opening_allowed / FacadeGrid: party walls are
		// blank, rear/service walls sparse, courtyard faces mostly inhabited. No hash salt added.
		int role_key = abs(int(bay) * 5 + int(flr) * 3 + int(floor(sseed * 255.0 + 0.5)));
		float opening_gate = in_run;
		if (edge_role == 2) opening_gate = 0.0;
		else if (edge_role == 3) opening_gate *= (role_key % 3 == 0) ? 1.0 : 0.0;
		else if (edge_role == 4) opening_gate *= (role_key % 4 != 0) ? 1.0 : 0.0;
		// RS2-D5: the stair/lift core is a blank vertical strip on the REAR/service face of a
		// walk-up — Dhaka's classic windowless stair tower. It is gated to that face because
		// bay indices restart per face, so a modulo core would repeat at the same relative bay
		// on every elevation. PAIRING RULE: FacadeGrid.window_cells and window_light_pool.
		if ((style == 0 || style == 7) && edge_role == 3) {
			int core_bay = int(wl_hash(0.0, 0.0, sseed, 6.0) * 6.0);
			if (int(bay) - 6 * (int(bay) / 6) == core_bay) opening_gate = 0.0;
		}

		// content LOD: procedural micro-detail (blinds, curtain folds, grilles, louvres, brick
		// tones, corrugation) must FADE TO ITS AVERAGE before its features drop below a pixel.
		// Undersampled step/sin/hash patterns alias into per-pixel static that TAA smears into
		// crawling grain — the "glitching windows". Textures mip-filter themselves; these don't.
		// px_cell = pixel footprint in window-cell units. Fade bands are WIDE on purpose:
		// fwidth is computed per 2x2 pixel quad and jitters slightly between quads — a narrow
		// smoothstep band turns that jitter into per-quad grain (measured, not theory).
		float px_cell = max(fw.x, fw.y);
		float cfade = 1.0 - smoothstep(0.030, 0.10, px_cell);
		float corfade = 1.0 - smoothstep(0.004, 0.030, px_cell);

		// window state (lit / palette / brightness) via wl_hash: salts 0..4 here (5, the old
		// per-window shutter, is RETIRED — shutters are a household state now), 6 = stair-core
		// bay — the CPU WindowLightPool replays these exact values
		// WINDOW STATES (WS-D1/D4): resolve this cell's household unit, then remap the lit
		// rank so households wake as UNITS. r_eff stays uniform on [0,1] by construction, so
		// the core/cycler/marginal thresholds keep their exact fractions while lit windows
		// concentrate inside awake flats. Styles 3/4/6 and stateless cells pass through.
		int ws_occ_i = WS_OCC_OF_ARCH[archetype];
		ivec4 ws_u = ws_unit(ws_occ_i, style, int(bay), int(flr), n_bays, sseed);
		bool ws_has = ws_u.x >= 0 && style != 3 && style != 4 && style != 6;
		float r = wl_hash(bay, flr, sseed, 0.0);
		if (ws_has) {
			bool ws_awake = (ws_h2u(float(ws_u.x), float(ws_u.y), sseed, 22.0) % WS_SCALE)
				< uint(WS_WAKE_P[style]);
			r = ws_r_eff(style, r, ws_awake);
		}
		float r2 = wl_hash(bay, flr, sseed, 1.0);
		// interior palette: warm CFL Dhaka default, with a per-building bias toward cool-white/
		// tube lighting so modern blocks read differently from old walk-ups at night
		vec3 lit = (r2 < 0.25) ? lit0 : ((r2 < 0.5) ? lit1 : ((r2 < 0.75) ? lit2 : lit3));
		float fam = wl_hash(0.0, 0.0, sseed, 3.0);
		float coolr = wl_hash(bay, flr, sseed, 2.0);
		float cshare = mix(0.10, 0.55, step(0.72, fam));
		if (coolr < cshare)
			lit = (coolr < cshare * 0.3) ? lit_fluor : lit_cool;
		// per-room brightness spread: dim table lamps through bright ceiling tubes
		float jitter = 0.45 + 0.85 * wl_hash(bay, flr, sseed, 4.0);
		// night ramp on the lit fraction (day keeps the exact classic classification)
		float nramp = smoothstep(0.15, 0.85, night);
		float lit_p = LIT_FRAC[style] * mix(1.0, LIT_BOOST[style], nramp) * (style == 2 || style == 3 || style == 5 ? lit_hours.y : lit_hours.x);
		// ---- night window life: the lit set splits into an always-on CORE and CYCLERS.
		// CORE (r < lit_p*0.72): lit the entire night — the ONLY windows the CPU
		//   WindowLightPool may pool. PAIRING RULE: 0.72 == window_light_pool.gd WL_CORE.
		// CYCLERS (lit_p*0.72 <= r <= lit_p): rooms that visibly flick on and off over
		//   minutes — per-window period (34..110 s) + phase from wl_hash2 salt 3, on/off
		//   gate per tick from wl_hash2 salt 4 at ~72% duty so the skyline stays dense.
		//   GPU-only state (the pool never parks a light on one), per-CELL not per-pixel
		//   (integer hash of bay/flr/tick — sseed rule holds), and the dusk cascade is
		//   preserved: both thresholds ride lit_p's nramp ramp.
		float lit_on = step(r, lit_p * 0.72) * night;
		float cyc = step(lit_p * 0.72, r) * step(r, lit_p);
		if (cyc > 0.5) {
			float cph = wl_hash2(bay, flr, sseed, 3.0);
			float period = mix(34.0, 110.0, fract(cph * 7.0));
			float ctick = floor(TIME / period + cph * 64.0);
			float con = step(wl_hash2(bay + ctick * 13.0, flr, sseed, 4.0), 0.72);
			lit_on = max(lit_on, cyc * con * night);
		}
		// a thin "marginal" band above the threshold flips on/off every ~45 s per-window phase —
		// the city breathes instead of freezing (the always-on core never toggles; that reads broken)
		float tick = floor(TIME / 45.0 + hash21(vec2(bay * 1.7, flr * 2.3 + sseed * 41.0)) * 7.0);
		float marginal = step(lit_p, r) * step(r, lit_p + 0.05)
			* step(hash21(vec2(bay + tick * 13.0, flr + sseed * 31.0)), 0.5);
		lit_on = max(lit_on, marginal * night);
		lit_on *= opening_gate;

		// per-building trim paint (plinths, rails, sunshade fins) — Dhaka loves an accent colour
		int acc_i = int(hash11(sseed * 131.0) * 6.0) % 6;
		vec3 accent = ACCENTS[acc_i];
		float acc_roll = hash11(sseed * 219.0); acc_roll = 0.5 + 0.42 * acc_roll;      // nor strong colours on base, fins and bands

		// ---- baked detail layer (albedo/normal/ORM) under everything the branches paint.
		// Tangent frame without vertex tangents: T is analytic (cross(up, n) — constant per wall,
		// no TAA swim), B = world up.
		//
		// WINDOW-TRUTH corrections to this comment's former claims:
		//  * "T from screen derivatives" — it is NOT; it is the analytic cross product below (the
		//    dFdx-based version was replaced long ago, see the FRONT_FACING note further down).
		//  * "cull_disabled" — the file declares `render_mode cull_back` (top of file).
		//  * "UV.y IS metres up" — FALSE in general. UV.y is V, and main.gd `_add_wall_ring`
		//    maps V->worldY affinely: worldY = vmin + (V - vmin) * yscale. V == metres only where
		//    yscale == 1. Measured on the live v20 cache that is 124,512 of 124,541 wall records
		//    (99.977%, and 32,765/32,765 street-facing), so the assumption is currently harmless —
		//    but it is an assumption, not a fact, and any future phase that re-stretches a ring
		//    re-arms it. Anything converting cell-units <-> METRES vertically (window_parallax's
		//    `metres.y`, fd_relief_grad's `metres.y`) is only exact on yscale == 1 rings.
		//    See tools/dump_grid_census.gd and REPORT_WINDOW_TRUTH.md (WT-D3).
		vec3 det_nm = vec3(0.0, 0.0, 1.0);
		vec3 T = normalize(cross(vec3(0.0, 1.0, 0.0), n));
		// The wall's TRUE +UV.x world direction (T points the other way — see window_parallax).
		// Derived from `n` rather than from `T` so it is immune to the FRONT_FACING flip below.
		vec3 Tu = normalize(cross(n, vec3(0.0, 1.0, 0.0)));
		vec2 roll_c = vec2(0.5); vec2 roll_h = vec2(0.1); float roll_win = 0.0;      // the window that may have a roller shutter
		float nm_flat = 0.0;   // 1 where glass/openings replace the wall surface
		// ground-band flag shared by the layer pick below and the repaint gate in the 0/2/7 branch
		bool gband = !shops && mdna.lyr_g >= 0 && UV.y < mdna.ground_h;
		if (use_detail) {
			// material DNA picks the layer: same single array fetch, different INDEX — this is
			// what makes two same-style neighbours read as different construction (plaster vs
			// mosaic tile vs bare brick vs aggregate), for zero added cost.
			int lyr = mdna.lyr;
			float dtile = mdna.tile;
			// (An institutional-brick override used to sit here — `style == 5 && sseed < 0.45`,
			// a SECOND material decision outside decode_mat that gave institutional stock exactly
			// two materials and, worse, keyed them off the raw seed rather than a hash, so it
			// correlated with every other raw-seed consumer in the file. The institutional context
			// in MaterialTable now carries brick at 30% alongside plaster, lime, concrete, stone
			// and aggregate, and the CPU assigner picks from it — so the override is gone.)
			// distinct ground-storey band (stone lobby base / tile-clad ground floor): a hard
			// material switch at a floor line, like real Dhaka refits. Shopfronts overpaint the
			// street level anyway, so skip under shops.
			if (gband) { lyr = mdna.lyr_g; dtile = mdna.tile_g; }
			vec2 duv = UV / dtile;
			vec3 lcoord = vec3(duv, float(lyr));
			vec3 det_alb = texture(detail_albedo, lcoord).rgb * DETAIL_GAIN;
			vec3 det_orm = texture(detail_orm, lcoord).rgb;
			vec3 traw = texture(detail_normal, lcoord).rgb;
			det_nm.xy = traw.xy * 2.0 - 1.0;
			det_nm.z = sqrt(max(1e-4, 1.0 - dot(det_nm.xy, det_nm.xy)));
			// tangent DIRECTION is analytic (cross(up, n) — constant per wall, no TAA swim).
			// SIGN comes from FRONT_FACING, which is stable per-primitive. The old dFdx-based
			// sign LOOKED stable but flipped per-pixel at steep/grazing angles (near-zero, noisy
			// derivatives); combined with the deep glass parallax it sampled between lit and
			// unlit windows per pixel -> full-contrast night hash static (clean by day, when the
			// interior albedo is uniform). FRONT_FACING removes the flip entirely.
			// WINDOW-TRUTH: under `render_mode cull_back` a back face never rasterises, so
			// FRONT_FACING is ALWAYS true here and this line is a NO-OP. It is kept because it
			// would become load-bearing again the moment this shader went cull_disabled. It is
			// also why the parallax tangent `Tu` is derived from `n` and not from `T`: `T`'s sign
			// is conditional and scoped to `use_detail`, `Tu`'s is not.
			T *= FRONT_FACING ? 1.0 : -1.0;
			// soften baked AO so the tint's colour survives (full AO multiply greyed the city)
			base = v_tint * det_alb * mix(1.0, det_orm.r, 0.55);
			// PL-D6: the baked detail layers are deliberately grey MASTERS so paint can tint them
			// (measured: plaster/concrete/tile/aggregate/CI-sheet all S=0.000, brick 0.046). That is
			// right for painted families — but the families that RESIST paint then had no colour
			// source at all, so their entire colour was the district paint tint on a grey texture:
			// exposed brick, Dhaka's strongest warm red field, could only read brick-red inside the
			// institutional palette. MAT_HUE gives each family its own material colour, applied in
			// INVERSE proportion to how much paint it accepts, so painted plaster still obeys the
			// district palette while exposed brick / clay tile / laterite / adobe / rusted sheet
			// finally read as themselves. Pure multiply-down (max channel 1.0) so albedo can only
			// move toward the material hue, never brighten out of plausible reflectance.
			base *= mix(vec3(1.0), MAT_HUE[mat_fam], 1.0 - mdna.repaint);
			alb = base;
			rough = clamp(det_orm.g + 0.05, 0.0, 1.0);
			metal = det_orm.b;
		}

		if (custom_shell) {
			// Bespoke Baitul Mukarram shell: white-stone monumental cube, deep lower arcade and
			// tall recessed qibla-like panels. It deliberately bypasses the generic window grid.
			float module = 6.4;
			float xm = (fract(UV.x / module) - 0.5) * module;
			vec2 mfw = fwidth(UV) + 1e-5;
			vec3 stone = mix(vec3(0.62, 0.60, 0.54), vec3(0.82, 0.81, 0.75),
				0.55 + 0.35 * grain);
			float lower_rect = (1.0 - smoothstep(1.72, 1.72 + mfw.x, abs(xm)))
				* step(0.38, UV.y) * (1.0 - smoothstep(3.45, 3.45 + mfw.y, UV.y));
			float arch_top = 1.0 - smoothstep(1.72, 1.72 + max(mfw.x, mfw.y),
				length(vec2(xm, UV.y - 3.45)));
			arch_top *= step(3.42, UV.y);
			float arcade = max(lower_rect, arch_top) * (1.0 - smoothstep(5.25, 5.35, UV.y));
			float tall_x = 1.0 - smoothstep(1.55, 1.55 + mfw.x, abs(xm));
			float tall_y = smoothstep(7.2, 7.2 + mfw.y, UV.y)
				* (1.0 - smoothstep(29.0, 29.0 + mfw.y, UV.y));
			float tall_panel = tall_x * tall_y;
			float pier = 1.0 - smoothstep(0.17, 0.17 + mfw.x, min(fract(UV.x / module), 1.0 - fract(UV.x / module)) * module);
			float course = 1.0 - smoothstep(0.025, 0.025 + mfw.y, min(fract(UV.y / 1.15), 1.0 - fract(UV.y / 1.15)) * 1.15);
			alb = stone;
			alb = mix(alb, vec3(0.075, 0.085, 0.085), arcade * 0.92);
			alb = mix(alb, vec3(0.24, 0.255, 0.25), tall_panel * 0.68);
			alb = mix(alb, stone * 1.12, pier * 0.75 + course * 0.14);
			rough = mix(0.92, 0.76, tall_panel);
			metal = 0.0;
			emis = vec3(0.0);
			nm_flat = max(arcade, tall_panel);
		} else if (bare) {
			// ---- unfinished top storey: bare RCC frame waiting for the next floor — grey
			// columns and slabs around dark voids, the odd half-height brick infill
			vec3 conc = vec3(0.60, 0.58, 0.55) * mix(1.0, grain, 0.3);
			float colm = 1.0 - smoothstep(0.13, 0.13 + fw.x, min(cell.x, 1.0 - cell.x));
			float slab = 1.0 - smoothstep(0.10, 0.10 + fw.y, min(cell.y, 1.0 - cell.y));
			float frame = max(colm, slab);
			vec3 void_col = vec3(0.055, 0.05, 0.048);
			float rb = hash21(vec2(bay + sseed * 53.0, 9.0));
			if (rb < 0.30) {
				// brick infill wall partway up, mortar left rough
				float bh = 0.35 + 0.3 * hash21(vec2(bay, sseed * 27.0));
				float infill = 1.0 - smoothstep(bh, bh + fw.y, cell.y);
				void_col = mix(void_col, vec3(0.48, 0.24, 0.16) * (0.8 + 0.4 * grain), infill);
			}
			alb = mix(void_col, conc, frame);
			rough = 0.95;
			metal = 0.0;
			emis = vec3(0.0);
			nm_flat = 1.0 - frame;
		} else if (style == 4) {
			// ---- basti: material DNA splits the informal fabric into three real constructions —
			// rusty tin (majority), kancha mud/adobe walls, and the odd brand-new shiny sheet
			if (use_detail && mdna.lyr == 6) {
				// kancha mud/adobe: the baked earth-render layer carries the SURFACE, but the
				// CHROMA must escape the district's galvanized-grey v_tint — swap it for a real
				// earth tone (per-building spread from ochre to dark river clay), modulated by
				// the detail layer's own luminance so cracks/trowel relief still read
				float mudl = dot(base, vec3(0.333)) / max(dot(v_tint, vec3(0.333)), 0.02);
				vec3 mud = mix(vec3(0.36, 0.255, 0.16), vec3(0.24, 0.17, 0.115), hash11(sseed * 193.0));
				alb = mud * mudl * (0.94 + 0.06 * grain);
				rough = max(rough, 0.92);
				metal = 0.0;
				float damp = texture(grain_tex, guv * 0.11).r;
				alb *= 1.0 - 0.30 * weather * smoothstep(0.35, 0.9,
					damp + clamp(1.0 - UV.y * 0.55, 0.0, 1.0) * 0.35);
			} else if (use_detail && mdna.lyr == 7) {
				// new galvanised sheet: bright ribbed METAL — gloss/metalness ride the baked ORM,
				// only a light dust film and the sheet laps; the just-built counterpoint to rust
				alb = base;
				float lap2 = step(fract(UV.y / 2.05), 0.02) * corfade;
				alb *= 1.0 - 0.16 * lap2;
				alb *= 1.0 - 0.12 * weather * texture(grain_tex, guv * 0.15).r;
			} else {
				// corrugated tin + rust (ripple + seams fade to their mean before going subpixel)
				float cor = 0.5 + 0.5 * sin(UV.x * TAU_ / 0.076) * corfade;
				alb = v_tint * (0.74 + 0.26 * cor);
				float seam = step(fract(UV.x / 0.81), 0.032) * corfade;
				float lap = step(fract(UV.y / 2.05), 0.02) * corfade;
				alb *= 1.0 - 0.22 * max(seam, lap);
				float rr = texture(grain_tex, guv * 0.15).r;
				// patchy rust, not camouflage: the old 0.48-threshold + weather*0.25 shift let the
				// weather~0.95 basti districts rust MOST of the noise range at 85% opacity — whole
				// walls became hard orange/grey camo blobs (the "entire building glitches" report).
				// Higher threshold + capped shift + lower opacity keep it to rust patches on tin.
				float rust = smoothstep(0.60, 1.00, rr + weather * 0.18);
				alb = mix(alb, vec3(0.40, 0.20, 0.11) * (0.6 + 0.4 * cor), rust * 0.62);
				rough = mix(0.5, 0.95, rust);
				metal = mix(0.35, 0.0, rust);
			}
			float dr = hash21(vec2(bay + sseed * 31.0, 7.0));
			if (flr < 0.5 && dr < 0.35 && opening_gate > 0.5) {
				float door = aa_box(cell, vec2(0.5, 0.42), vec2(0.16, 0.40), fw);
				alb = mix(alb, vec3(0.05, 0.045, 0.04), door);
				emis += vec3(0.9, 0.55, 0.25) * door * step(dr, 0.10) * night * emission_intensity * 0.35;
			}
		} else if (style == 3) {
			// ---- curtain wall: thin mullions, per-floor spandrel band, reflective glass
			// per-building mirror tint + spandrel proportion + spandrel colour, so a row of towers
			// reads as distinct buildings instead of one repeated curtain wall
			int gi = int(hash11(sseed * 53.0) * 7.0) % 7;
			vec3 gcol = GLASS_TINTS[gi];
			// repair pass (defect 12 — adjacent near-clones): towers sharing a tint bin still
			// separate via a continuous per-building glass brightness/hue shift (free primes
			// 241/251, albedo-only, no pool/kit pairing impact)
			float gvar = hash11(sseed * 241.0);
			gcol = clamp(gcol * (0.82 + 0.36 * gvar)
				+ vec3(0.020, 0.012, -0.010) * (hash11(sseed * 251.0) - 0.5), vec3(0.0), vec3(1.0));
			float sp_h = mix(0.09, 0.24, wl_hash2(0.0, 0.0, sseed, 2.0));   // ribbon .. gridded band
		// ^ integer roll (wl_hash2 salt 2), CPU-replayable for future pool/kit coverage (Phase 3)
			float sp_roll = hash11(sseed * 97.0);
			vec3 spandrel_col = (sp_roll < 0.45) ? vec3(0.07, 0.08, 0.10)          // dark stone/metal
				: (sp_roll < 0.75 ? gcol * 0.45 : ACCENTS[gi % 6] * 0.7);          // glass-matched or accent
			// Budapest: most offices are clad in pale panels, stone or brick round tall windows, or have
			// long bands of windows; only some are all glass. 0 glass, 1 tall windows, 2 bands
			float sk = hash11(sseed * 151.0);
			int skin = kept ? (sk < 0.6 ? 1 : 2) : (sk < 0.30 ? 0 : (sk < 0.60 ? 1 : (sk < 0.80 ? 2 : 3)));      // 3: aluminium grid of the 1960s and 70s, a coloured panel under each window
			vec3 clad = kept ? v_tint : CLADDING[int(hash11(sseed * 163.0) * 8.0) % 8] * (0.90 + 0.2 * gvar);
			float win_hx = 0.455; float win_cx = 0.5;
			if (skin == 1) {
				sp_h = 0.10 + 0.10 * hash11(sseed * 173.0);
				win_hx = 0.24 + 0.13 * hash11(sseed * 181.0);
				win_cx += (0.42 - win_hx) * (hash11(flr * 7.0 + sseed * 191.0) - 0.5) * 2.0 * step(0.55, hash11(sseed * 193.0));   // windows out of line from floor to floor on some
				spandrel_col = clad;
			} else if (skin == 2) {
				sp_h = 0.30 + 0.12 * hash11(sseed * 173.0);
				win_hx = 0.49;
				spandrel_col = clad;
			}
			else if (skin == 3) {
				const vec3 PARAPET[7] = { vec3(0.075, 0.150, 0.230), vec3(0.085, 0.185, 0.135), vec3(0.260, 0.070, 0.040), vec3(0.420, 0.290, 0.090), vec3(0.200, 0.215, 0.225), vec3(0.420, 0.420, 0.390), vec3(0.130, 0.085, 0.055) };
				sp_h = 0.36 + 0.10 * hash11(sseed * 173.0); win_hx = 0.455; spandrel_col = PARAPET[int(hash11(sseed * 167.0) * 7.0) % 7] * (0.94 + 0.12 * hash21(vec2(bay, flr) + sseed * 31.0));
			}
			float win_cy = (1.0 + sp_h) * 0.5;                      // window centred above its spandrel
			float win_hy = (1.0 - sp_h) * 0.5 - (skin == 0 ? 0.045 : 0.01);
			vec2 fwc = min(fw, vec2(0.12));  // clamp edge softness so the window interior stays a solid 1.0 (else grain)
			float win = aa_box(cell, vec2(win_cx, win_cy), vec2(win_hx, win_hy), fwc);
			win *= opening_gate;
			float spandrel = 1.0 - smoothstep(sp_h, sp_h + fwc.y, cell.y);
			win *= 1.0 - spandrel;
			nm_flat = max(nm_flat, win);
			vec3 vw = normalize(CAMERA_POSITION_WORLD - v_wpos);
			vec2 ihw = vec2(win_hx * 0.88, min(0.32, win_hy - 0.06));
			vec2 par = window_parallax(vw, Tu, n, 0.55 + 0.25 * r2, vec2(bw, fh), ihw);
			float pane = win * aa_box(cell - par, vec2(win_cx, win_cy), ihw, fw);
			vec2 puv = window_uv(cell - par, vec2(win_cx, win_cy), ihw);
			float floor_lit = step(hash21(vec2(flr, sseed * 211.0)), mix(0.32, 0.48, nramp));
			// WINDOW STATES (style 3): a floor IS the unit. A per-floor VACANCY share
			// (salt 15) never lights; a blinded share (salt 23) slats the pane and dims
			// the glow. Blinds/bare/vacant are the ONLY legal curtain-wall states (WS-D2).
			bool f_vac = int(ws_h2u(0.0, flr, sseed, 15.0) % WS_SCALE) < WS_VAC3_FLOOR;
			bool f_blind = int(ws_h2u(0.0, flr, sseed, 23.0) % WS_SCALE) < WS_BLIND3_FLOOR;
			float f_open = 0.25 + 0.55 * float(ws_h2u(0.0, flr, sseed, 23.0) % 1000u) * 0.001;
			if (f_vac) {
				floor_lit = 0.0;
			}
			float office = floor_lit * night;
			vec2 pfw = fwidth(puv) + 1e-5;
			float fine = 1.0 - smoothstep(0.008, 0.05, max(pfw.x, pfw.y));
			float grazing = pow(1.0 - abs(dot(vw, n)), 2.0);
			vec3 office_col = mix(vec3(0.72, 0.82, 0.98), vec3(1.0, 0.82, 0.55), step(0.55, r2));
			// cool open-plan interior — cubicle grid, monitor glow, ceiling line; gated on
			// `office` (the tower's signature whole-floor lighting, not per-window lit_on)
			float emis_mod;
			vec3 room = interior_glass_tower(puv, pfw, fine, office, office_col, jitter, night, r, r2, grazing, bay, flr, sseed, emis_mod);
			if (night > 0.0) emis_mod = 1.5 * office_room(vec2(UV.x, cell.y * fh), fh - 0.35, vec3(dot(-vw, Tu), -vw.y, dot(vw, n)), sseed + flr * 0.37, fw * vec2(bw, fh));
			// blinded floors: horizontal slat band over the pane, whole floor together
			if (f_blind) {
				float bm3 = ws_blinds_mask(puv, pfw, f_open, fine);
				room = mix(room, vec3(0.52, 0.54, 0.55), bm3 * 0.85);
			}
			vec3 glass_ref = gcol * (0.40 + 0.45 * grazing);
			// mullion tone rides the same per-building spread (defect 12) — anodized dark..pale frames
			vec3 mullion = vec3(0.055, 0.060, 0.065) * (0.80 + 0.45 * hash11(sseed * 251.0));
			float bare_wall = 0.0;
			if (skin > 0) {      // panels with thin joints; a frame round the glass, a post in wide windows
				vec2 jw = max(fwidth(UV) * 0.7, vec2(0.012)); vec2 jd = abs(fract(vec2(UV.x / bw, UV.y / fh) * vec2(2.0, 2.0) + 0.5) - 0.5) * vec2(bw, fh) * 0.5;
				float joint = max(1.0 - smoothstep(0.0, jw.x, jd.x), 1.0 - smoothstep(0.0, jw.y, jd.y)) * corfade;
				mullion = clad * (0.96 + 0.08 * grain) * (1.0 - 0.28 * joint);
				if (skin == 3) { mullion = vec3(0.36, 0.37, 0.37) * (0.92 + 0.10 * grain); spandrel_col = mix(spandrel_col * (0.93 + 0.14 * grain), mullion, 1.0 - aa_box(cell, vec2(0.5, sp_h * 0.5), vec2(0.462, sp_h * 0.5 - 0.022), fwc)); bare_wall = 0.45; }
				else { spandrel_col = mullion; bare_wall = 1.0; }
				float fr = win * (1.0 - aa_box(cell, vec2(win_cx, win_cy), vec2(win_hx - 0.05 / bw, win_hy - 0.05 / fh), fwc));
				float px = skin >= 2 ? abs(fract(cell.x * 2.0) - 0.5) * 0.5 * bw : abs(cell.x - win_cx) * bw;
				fr = max(fr, win * (1.0 - smoothstep(0.03, 0.03 + fwc.x * bw, skin >= 2 ? 0.25 * bw - px : px)));
				glass_ref = mix(glass_ref, vec3(0.05), fr); room = mix(room, vec3(0.05), fr);
			}
			alb = mix(mullion, glass_ref, win);                             // mullion vs glass
			alb = mix(alb, room + glass_ref * (0.18 + 0.30 * grazing), pane);
			alb = mix(alb, spandrel_col, spandrel);                         // spandrel panel (per-building)
			rough = mix(mix(0.35, 0.72, bare_wall), 0.13 + 0.12 * grazing, win);
			metal = mix(0.25 * (1.0 - bare_wall), 0.85, win);
			// EMISSION is gated by the SOLID window mask, never the parallax pane. `pane` =
			// win * aa_box(cell-par) and fwidth-driven fades over it grain from the per-2x2-quad
			// fwidth jitter; multiplied into the BRIGHT night emission that grain becomes full-
			// contrast static (bisected: emission-off => flat, flat-interior => still noisy, so the
			// noise was purely the coverage term). `win`'s interior is a stable 1.0 — the lit glow
			// fills the whole pane cleanly. The recessed-pane look stays on the ALBEDO only.
			// Discrete per-window emission (bright lit offices, dark neighbours, per-cell colour).
			// On the steep god-cam the tilted, foreshortened face packs many bay/floor cells per
			// pixel, so this high-contrast per-cell signal ALIASES into grunge static at night.
			// Fix: fold the window CONTENT toward its statistical mean as the cell shrinks, but keep
			// the `win` mask factored OUT so the dark mullions/walls stay dark (a wall-inclusive
			// aggregate would glow the whole slab and wash the night look). wfade rises before the
			// cell hits the pixel grid, so the emission is already smooth by the time it undersamples.
			// blinded floors dim their spill; vacant floors kill the residual per-window
			// glow too (floor_lit already died above)
			float f_dim = f_blind ? 0.72 : 1.0;
			vec3 e_disc = (office_col * office * (0.65 + 0.35 * r2) * emis_mod * 0.34
				+ lit * lit_on * (1.0 - floor_lit) * (f_vac ? 0.0 : 1.0) * emis_mod * jitter * 0.32) * f_dim;
			vec3 e_mean = mix(vec3(0.72, 0.82, 0.98), vec3(1.0, 0.82, 0.55), 0.5)
				* mix(0.32, 0.48, nramp) * 0.34 * 0.56;   // mean lit colour × lit fraction × mean emis_mod
			float wfade = smoothstep(0.055, 0.120, max(fw.x, fw.y));
			emis = win * emission_intensity * mix(e_disc, e_mean, wfade);
			glassiness = max(glassiness, win * (1.0 - office * 0.6));   // lit offices keep their interior read
		} else if (style == 6) {
			// ---- industrial shed: pale ribbed sheet, high strip windows, big shutter doors
			float cor = 0.94 + 0.06 * sin(UV.x * TAU_ / 0.18) * corfade;
			alb = v_tint * cor;
			rough = 0.7;
			float strip = aa_box(cell, vec2(0.5, 0.80), vec2(0.44, 0.11), fw);
			strip *= opening_gate;
			alb = mix(alb, vec3(0.30, 0.35, 0.36), strip);
			rough = mix(rough, 0.4, strip);
			if (flr < 0.5 && opening_gate > 0.5 && (edge_role == 0 || edge_role == 1)) {
				float dhash = hash21(vec2(bay + sseed * 47.0, 3.0));
				if (dhash < 0.5) {
					float door = aa_box(cell, vec2(0.5, 0.40), vec2(0.34, 0.38), fw);
					float ribs = 0.82 + 0.18 * sin(UV.x * TAU_ / 0.10) * corfade;
					alb = mix(alb, vec3(0.32, 0.33, 0.34) * ribs, door);
				}
			}
			if (mdna.lyr == 2) {
				// old works of brick: round-headed windows with iron bars, piers, a toothed course under each floor line
				alb = base; alb = mix(alb, vec3(dot(alb, vec3(0.3333))) * vec3(1.06, 1.0, 0.92), 0.30) * 0.92; rough = 0.92;
				float n_w = max(1.0, floor(bw / 2.7 + 0.5)); float w_m = bw / n_w; vec2 bc = vec2(fract(cell.x * n_w), cell.y); vec2 bfw = vec2(fw.x * n_w, fw.y);
				float sill = 1.15 / fh; float head = min(fh - 0.75, 4.0) / fh; vec2 wc = vec2(0.5, (sill + head) * 0.5); vec2 wh = vec2(min(0.78 / w_m, 0.36), (head - sill) * 0.5);
				vec2 rim = vec2(0.16 / w_m, 0.16 / fh); float ring = aa_box(bc, wc, wh + rim, bfw) * aa_arch(bc, wc, wh + rim, bfw, w_m / fh);
				strip = aa_box(bc, wc, wh, bfw) * aa_arch(bc, wc, wh, bfw, w_m / fh);
				float gate6 = flr < 0.5 && (edge_role == 0 || edge_role == 1) && hash21(vec2(bay + sseed * 47.0, 3.0)) < 0.24 ? 1.0 : 0.0;
				float gh = min(3.6, fh - 0.5) / fh; vec2 dc = vec2(0.5, gh * 0.5); vec2 dh = vec2(min(1.5 / bw, 0.40), gh * 0.5);
				float door = aa_box(cell, dc, dh, fw) * aa_arch(cell, dc, dh, fw, bw / fh) * gate6 * opening_gate;
				strip *= opening_gate * (1.0 - gate6); ring *= opening_gate * (1.0 - gate6);
				alb *= 1.0 + 0.16 * (ring - strip);
				float pier = (1.0 - smoothstep(0.30, 0.30 + fw.x * bw, min(cell.x, 1.0 - cell.x) * bw)) * (1.0 - door); alb *= 1.0 + 0.07 * pier;
				float ym = (1.0 - cell.y) * fh; float yfw = fw.y * fh; float band = smoothstep(0.16 - yfw, 0.16, ym) * (1.0 - smoothstep(0.40, 0.40 + yfw, ym));
				float teeth = mix(0.5, step(0.5, fract(UV.x / 0.30)), 1.0 - smoothstep(0.05, 0.14, fw.x * bw)); alb *= 1.0 - 0.42 * band * teeth;
				vec2 gm = vec2((bc.x - 0.5) * w_m, bc.y * fh); vec2 gf = bfw * vec2(w_m, fh); vec2 gl = abs(fract(gm / vec2(0.31, 0.42)) - 0.5) * vec2(0.31, 0.42);
				float lines = max(smoothstep(0.155 - 0.018 - gf.x, 0.155 - 0.018, gl.x), smoothstep(0.21 - 0.018 - gf.y, 0.21 - 0.018, gl.y)); lines = mix(lines, 0.20, smoothstep(0.03, 0.12, max(gf.x, gf.y)));
				float pane_h = mix(0.5, hash21(floor(gm / vec2(0.31, 0.42)) + vec2(bay * 7.0 + sseed * 31.0, flr)), cfade);
				alb = mix(alb, mix(vec3(0.10, 0.12, 0.13) * (0.7 + 0.7 * pane_h), vec3(0.055, 0.05, 0.045), lines), strip);
				vec3 leaf = hash21(vec2(sseed * 61.0, 5.0)) < 0.5 ? vec3(0.40, 0.38, 0.28) : vec3(0.16, 0.24, 0.20);
				alb = mix(alb, leaf * (1.0 - 0.45 * (1.0 - smoothstep(0.02, 0.02 + fw.x * bw, abs(cell.x - 0.5) * bw))), door);
				rough = mix(rough, 0.45, strip); strip *= (1.0 - lines) * 0.5; nm_flat = max(nm_flat, max(strip, door));
			}
			emis = lit * strip * lit_on * emission_intensity * 0.6;
			glassiness = max(glassiness, strip * (1.0 - lit_on * 0.6));
		} else if (style == 5) {
			// ---- institutional: colonial red brick or cream government plaster, tall windows
			bool brick = sseed < 0.45;
			// brick-space LOD: courses are 23 x 7.5 cm — bay-space corfade fades far too late for
			// them, so both brick paths used to tear into per-pixel blue/tan wall fizz at 40-100 m
			// (the "glitching facade" report). Fade everything to its MEAN on the brick footprint.
			float bpx = max(fwidth(UV.x) / 0.23, fwidth(UV.y) / 0.075);
			float bfade = 1.0 - smoothstep(0.20, 0.60, bpx);
			if (brick && use_detail) {
				// the baked brick layer carries courses + per-brick tone; lift mortar toward
				// neutral so red tints don't dye it. BAND-LIMITED: the old hard step() on the
				// mip-blended brick/mortar ratio flipped per pixel at range; widen the contour
				// by its own footprint and settle to the mean lift once courses are subpixel.
				float dl = dot(alb, vec3(0.333)) / max(dot(v_tint, vec3(0.333)), 0.02);
				float dfw = fwidth(dl) + 1e-4;
				float lift = smoothstep(1.02 - dfw, 1.02 + dfw, dl);
				alb = mix(alb, vec3(dot(alb, vec3(0.333))) * 1.1,
					lift * 0.55 * bfade + (1.0 - bfade) * 0.17);
			} else if (brick) {
				float row = floor(UV.y / 0.075);
				float by = fract(UV.y / 0.075);
				float bx = fract((UV.x + step(0.5, fract(row * 0.5)) * 0.115) / 0.23);
				vec2 bfw = vec2(fwidth(UV.x / 0.23), fwidth(UV.y / 0.075)) + 1e-5;
				float mortar = max(1.0 - smoothstep(0.05, 0.05 + bfw.x, bx),
					1.0 - smoothstep(0.13, 0.13 + bfw.y, by));
				mortar = mix(0.28, mortar, bfade);   // 0.28 ~= mortar area fraction (the mean)
				// per-brick tone settles to its mean at distance (23 cm bricks alias hard)
				vec3 bcol = v_tint * (0.82 + 0.36 * mix(0.5, hash21(vec2(floor(UV.x / 0.23), row)), corfade * bfade));
				alb = mix(bcol, vec3(0.72, 0.69, 0.62), mortar * 0.85 * mix(0.4, 1.0, corfade * bfade));
				rough = 0.9;
			} else {
				alb = base;
				float band = aa_box(cell, vec2(0.5, 0.985), vec2(0.55, 0.045), fw);
				alb *= 1.0 + 0.10 * band;   // lintel band
			}
			// RHYTHM & SCALE: one box for the whole building, from its sampled slot.
			vec2 r_wc = vec2(0.5, RH_WCY[rh_slot]);
			vec2 r_hw = vec2(RH_HWX[rh_slot], RH_HWY[rh_slot]);
			float win = aa_box(cell, r_wc, r_hw, fw);
			win *= opening_gate;
			nm_flat = max(nm_flat, win);
			vec3 vw = normalize(CAMERA_POSITION_WORLD - v_wpos);
			vec2 ihw = vec2(max(r_hw.x - 0.05, 0.04), max(r_hw.y - 0.055, 0.04));
			vec2 par = window_parallax(vw, Tu, n, 0.42 + 0.18 * r2, vec2(bw, fh), ihw);
			float pane = win * aa_box(cell - par, r_wc, ihw, fw);
			vec2 puv = window_uv(cell - par, r_wc, ihw);
			vec2 pfw = fwidth(puv) + 1e-5;
			float bw_eff = max(0.029, max(pfw.x, pfw.y));
			float bars = max(1.0 - smoothstep(bw_eff * 0.6, bw_eff * 1.4, abs(puv.x - 0.5)),
				1.0 - smoothstep(bw_eff * 0.6, bw_eff * 1.4, abs(puv.y - 0.52))) * (0.029 / bw_eff);
			float fine = 1.0 - smoothstep(0.008, 0.05, max(pfw.x, pfw.y));
			// WINDOW STATES: institutional floors are units too (beige/grey curtain row,
			// blinds, vacancy) — decoded before the interior so the gate reaches its lit read
			WinState wst5;
			bool ws5_ok = ws_has;
			bool ws5_open = false;
			bool ws5_tape = false;
			float ws5_gate = 1.0;
			if (ws5_ok) {
				wst5 = ws_decode_unit(ws_occ_i, style, ws_band(dna.era), sseed, bio.upkeep, ws_u);
				ws5_open = street && int(bay) == wst5.sash_bay && int(flr) == wst5.sash_flr;
				ws5_tape = street && int(bay) == wst5.tape_bay && int(flr) == wst5.tape_flr;
				if (wst5.cls == WS_ST_VACANT || wst5.cls == WS_ST_BOARDED || ws5_tape) {
					ws5_gate = 0.0;
				}
			}
			float lit5 = lit_on * ws5_gate;
			// austere govt interior — one bare ceiling tube, tall empty room, lone figure, fan
			float emis_mod;
			vec3 room = interior_institutional(puv, pfw, fine, lit5, lit, jitter, night, r, r2, 0.0, bay, flr, sseed, emis_mod);
			float ws5_glass = 1.0;
			vec3 ws5_tint = vec3(1.0);
			if (ws5_ok) {
				vec4 eg5 = ws_apply(room, ws5_glass, wst5, puv, pfw, fine, bay, flr,
					sseed, ws5_open, ws5_tape);
				ws5_tint = eg5.rgb;
			}
			alb = mix(alb, base * (0.32 * reveal_mul), win * (1.0 - pane));
			alb = mix(alb, room, pane);
			alb = mix(alb, vec3(0.025, 0.025, 0.024), pane * bars * 0.50);   // heavy window bars over the glass
			rough = mix(rough, 0.42, pane * ws5_glass);
			emis = lit * ws5_tint * pane * lit5 * emission_intensity * 0.34 * emis_mod;
			glassiness = max(glassiness, pane * ws5_glass * (1.0 - lit5 * 0.6));
		} else if (style == 1) {
			// ---- old Dhaka: per-floor paint chaos, tall shuttered windows, cornice lines
			float ph = hash21(vec2(flr, sseed * 53.0));
			vec3 paint = v_tint;      // one house, one colour; the ground floor of some is a shade darker
			if (flr < 0.5) paint *= 0.86 + 0.14 * hash21(vec2(3.0, sseed * 11.0));
			// repainted floors pull toward real Dhaka paint stock (limewash cream / pale green /
			// sky / ochre) — the old channel swizzle invented full-saturation purples and greens
			if (false && ph > 0.78) {
				int rp = int(hash21(vec2(flr, sseed * 19.0)) * 4.0) % 4;
				vec3 repc = (rp == 0) ? vec3(0.78, 0.72, 0.58) : ((rp == 1) ? vec3(0.55, 0.62, 0.48)
					: ((rp == 2) ? vec3(0.55, 0.64, 0.70) : vec3(0.72, 0.58, 0.38)));
				paint = mix(paint, repc, 0.5);
			}
			alb = use_detail ? paint * (base / max(v_tint, vec3(0.02)))
				: paint * mix(1.0, grain, grain_strength);
			// RHYTHM & SCALE: one box for the whole building, from its sampled slot.
			vec2 r_wc = vec2(0.5, RH_WCY[rh_slot]);
			vec2 r_hw = vec2(RH_HWX[rh_slot], RH_HWY[rh_slot]);
			float win = aa_box(cell, r_wc, r_hw, fw);
			// round heads on the ground floor, on some houses on the first floor too; MIRROR: FacadeDetail.arched
			float heads = wl_hash2(0.0, 0.0, sseed, 31.0); bool round_head = (flr < 0.5 && heads < 0.46) || (flr > 0.5 && flr < 1.5 && heads < 0.12);
			if (round_head) win *= aa_arch(cell, r_wc, r_hw, fw, bw / fh);
			win *= opening_gate;
			// banded masonry on the ground floor
			float rustic = wl_hash2(0.0, 0.0, sseed, 32.0);
			if (flr < 0.5 && rustic < 0.55 && street) {
				float ry = cell.y * fh; float rfw = fw.y * fh; float row = floor(ry / 0.44); float groove = 1.0 - smoothstep(0.018, 0.018 + rfw, abs(fract(ry / 0.44) - 0.5) * 0.44); groove = mix(groove, 0.09, smoothstep(0.03, 0.16, rfw));
				if (rustic < 0.22) { float rx = UV.x / 0.92 + 0.5 * mod(row + step(0.5, fract(ry / 0.44)), 2.0); float vfw = fw.x * bw; float vj = 1.0 - smoothstep(0.016, 0.016 + vfw, abs(fract(rx) - 0.5) * 0.92); groove = max(groove, mix(vj, 0.04, smoothstep(0.03, 0.16, vfw))); }
				alb *= 1.0 - 0.46 * groove * (1.0 - win);
			}
			nm_flat = max(nm_flat, win);
			// WINDOW STATES (WS-D2): shutters are a HOUSEHOLD state now — whole flats
			// shutter together (heritage pre-slice) instead of the per-window wl_hash
			// salt-5 confetti (that roll is retired; the pool's salt-5 gate went with it).
			WinState wst1;
			bool ws1_ok = ws_has;
			bool shuttered = false;
			bool ws1_open = false;
			bool ws1_tape = false;
			float ws1_gate = 1.0;
			if (ws1_ok) {
				wst1 = ws_decode_unit(ws_occ_i, style, ws_band(dna.era), sseed, bio.upkeep, ws_u);
				shuttered = wst1.cls == WS_ST_SHUTTER && hash11(sseed * 347.0) < 0.10; if (!shuttered && (wst1.cls == WS_ST_SHUTTER || wst1.cls == WS_ST_MESH)) wst1.cls = WS_ST_CURTAIN; if (wst1.cls == WS_ST_BOARDED) wst1.cls = WS_ST_VACANT;
				ws1_open = street && int(bay) == wst1.sash_bay && int(flr) == wst1.sash_flr;
				if (wst1.cls == WS_ST_VACANT || wst1.cls == WS_ST_BOARDED || ws1_tape) {
					ws1_gate = 0.0;
				}
			}
			if (shuttered) {
				// closed louvred shutter (weathered green or brown wood; slats settle to mean)
				vec3 shut = (hash11(sseed * 89.0) < 0.5) ? vec3(0.16, 0.26, 0.19) : vec3(0.28, 0.19, 0.12);
				float louvre = 0.8 + 0.2 * mix(0.5, step(0.5, fract(cell.y * 22.0)), corfade);
				alb = mix(alb, shut * louvre, win);
				rough = mix(rough, 0.8, win);
			} else {
				vec3 vw = normalize(CAMERA_POSITION_WORLD - v_wpos);
				vec2 ihw = vec2(max(r_hw.x - 0.045, 0.04), max(r_hw.y - 0.055, 0.04));
				vec2 par = window_parallax(vw, Tu, n, 0.16 + 0.07 * r2, vec2(bw, fh), ihw);
				float pane = win * aa_box(cell - par, r_wc, ihw, fw) * (round_head ? aa_arch(cell - par, r_wc, ihw, fw, bw / fh) : 1.0);
				vec2 puv = window_uv(cell - par, r_wc, ihw);
				vec2 pfw = fwidth(puv) + 1e-5;
				float fine = 1.0 - smoothstep(0.008, 0.05, max(pfw.x, pfw.y));
				float lit_c1 = lit_on * ws1_gate;
				// cluttered warm interior — swinging bare bulb, stacked crates, laundry cloth
				float emis_mod;
				vec3 room = interior_apartment(puv, pfw, fine, lit_c1, lit, jitter, night, r, r2, 0.0, bay, flr, sseed, emis_mod);
				// the household layer (curtain/mesh/tape/boards/vacancy) over the room
				float ws1_glass = 1.0;
				vec3 ws1_tint = vec3(1.0);
				if (ws1_ok) {
					vec4 eg1 = ws_apply(room, ws1_glass, wst1, puv, pfw, fine, bay, flr,
						sseed, ws1_open, ws1_tape);
					ws1_tint = eg1.rgb;
				}
				alb = mix(alb, paint * (0.33 * reveal_mul), win * (1.0 - pane));
				alb = mix(alb, room, pane);
				rough = mix(rough, 0.44, pane * ws1_glass);
				emis = lit * ws1_tint * pane * lit_c1 * emission_intensity * 0.36 * jitter * emis_mod;
				glassiness = max(glassiness, pane * ws1_glass * (1.0 - lit_c1 * 0.6));
			}
			if (!round_head && !shuttered) { roll_c = r_wc; roll_h = r_hw; roll_win = win; }
			float cornice = 1.0 - smoothstep(0.035, 0.05, min(cell.y, 1.0 - cell.y));
			alb *= 1.0 - 0.22 * cornice;
		} else {
			// ---- RCC apartment / CBD office / villa share the grid machinery
			// RHYTHM & SCALE: the CBD archetype roll and the villa/RCC constants are replaced
			// by the building's own sampled window box. The archetype variety they provided is
			// now carried by the metric family — and it varies per BUILDING rather than per
			// style, which is the whole point of the programme.
			vec2 hw = vec2(RH_HWX[rh_slot], RH_HWY[rh_slot]);
			vec2 wc = vec2(0.5, RH_WCY[rh_slot]);
			// The four-way CBD archetype roll (wl_hash2 salt 1) and the villa override that used
			// to sit here are RETIRED. They existed to stop Motijheel reading as one repeated
			// concrete grid — a per-STYLE fix for a per-BUILDING problem, and it could only ever
			// produce four looks. The office_concrete and office_curtain metric classes now give
			// every tower its own bay module, storey height and window proportion, and the CPU
			// mirrors read the same table, so salt 1 is free again.
			// per-building paint livery — RCC apartments, CBD offices and villas all share this. Real
			// Dhaka blocks are painted a huge colour range (most "commercial" stock here is RCC), so
			// recolour toward a family HUE, keeping the base LUMINANCE (frames/grain/detail stay
			// legible). This is what breaks the identical-grey-row read the eye was catching.
			vec3 fam_col = CBD_PAINT[int(hash11(sseed * 83.0) * 12.0) % 12];
			// blend TOWARD the family colour directly so the paint carries its own mid value — a
			// luminance-preserving tint just washed back to white under the bright sun. Keep the
			// base grain via a light multiply. Material DNA gates the repaint: bare brick, mosaic
			// tile and the stone ground band keep their OWN colour (paint doesn't own masonry) —
			// that material-vs-paint split is half of what breaks the cloned-row read.
			// repaint depth itself varies per building (0.64..0.94) so two neighbours that land
			// on the same family colour still read as different paint jobs, not clones
			// PL-D2: the livery used to own 64-94% of the body colour, leaving the DISTRICT palette
			// only 6-36% — which is why every district read the same. Pulled back to 42-70% so the
			// district table (the "district palette score" the brief asks for) carries the dominant
			// share while the per-building livery still supplies the wide between-building variance.
			float rep = (0.42 + 0.28 * hash11(sseed * 229.0)) * (gband ? 0.22 : mdna.repaint) * (kept || panel ? 0.0 : 1.0);
			base = mix(base, fam_col, rep) * mix(1.0, grain, grain_strength * 0.6);
			alb = base;
			float balc = 0.0;
			// street-facing walls carry REAL balcony geometry (WorldBalconies MultiMesh) —
			// the painted stand-in only covers the alley sides
			// integer roll (wl_hash2 salt 0) so the CPU kit/grid replay it bit-exactly (Phase 3)
		if (style == 0 && (!street || panel) && !poster) balc = step(wl_hash2(bay, 0.0, sseed, 0.0), 0.32);
		balc *= opening_gate;
			// one bay column in ~6 is the blank stair core: solid wall + small vent slits
			bool core = (style == 0 || style == 7) && opening_gate > 0.5 && !poster      // bit 32: a small house, no staircase column, no balconies painted on
				&& int(mod(bay, 6.0)) == int(floor(wl_hash(0.0, 0.0, sseed, 6.0) * 6.0));

			// blocks of flats made of panels: insulated ones are painted in two colours; MIRROR: FacadeDetail.scheme
			vec3 pan_rail = vec3(0.0); float glazed = 0.0;
			if (panel) {
				vec3 second = PANEL_SECOND[int(wl_hash2(0.0, 0.0, sseed, 22.0) * 6.0) % 6]; float pat = wl_hash2(0.0, 0.0, sseed, 23.0); float pq = wl_hash2(0.0, 0.0, sseed, 25.0); bool renewed = mat_fam == 0;
				pan_rail = renewed ? (pq < 0.50 ? second : pq < 0.75 ? vec3(0.62, 0.60, 0.56) : base * 0.80) : (pq < 0.50 ? mix(base, vec3(0.62, 0.60, 0.56), 0.35) * 1.05 : pq < 0.70 ? second * 0.80 : vec3(0.27, 0.29, 0.30));
				glazed = step(wl_hash2(bay, flr, sseed, 24.0), 0.24);
				if (renewed && !kept && ((balc > 0.5 && !core && pat < 0.60) || (flr < 0.5 && (pat < 0.35 || (pat > 0.60 && pat < 0.80))))) base = mix(base, second, 0.80);
				alb = base;
			}
			if (core) {
				// the staircase: landing windows between the storeys, the entrance below them
				alb = base * 0.97; vec2 m1 = 1.0 / vec2(bw, fh); bool low = flr < 0.5;
				vec2 sc = low ? vec2(0.5, 1.10 * m1.y) : vec2(0.5, 0.75 * m1.y); vec2 sh = (low ? vec2(0.70, 1.10) : vec2(0.50, 0.62)) * m1; bool none = low;      // the door is real (doors.py, facade_detail.gd)
			
				float open = none ? 0.0 : aa_box(cell, sc, sh, fw); float pane = none ? 0.0 : aa_box(cell, sc + (low ? vec2(0.0, 0.12) * m1 : vec2(0.0)), sh - (low ? vec2(0.12, 0.30) : vec2(0.06, 0.07)) * m1, fw);
				pane *= smoothstep(0.02 * m1.x, 0.02 * m1.x + fw.x, abs(cell.x - 0.5));
				float sroll = hash11(sseed * 263.0); vec3 leaf = low ? (sroll < 0.4 ? vec3(0.13, 0.075, 0.04) : sroll < 0.7 ? vec3(0.045, 0.085, 0.06) : vec3(0.28, 0.29, 0.29)) : vec3(0.52, 0.51, 0.48);
				alb = mix(alb, leaf, open); alb = mix(alb, dark_win * 1.6, pane); rough = mix(rough, 0.6, open); rough = mix(rough, 0.12, pane); glassiness = max(glassiness, pane * 0.8); nm_flat = max(nm_flat, open);
				emis = vec3(1.0, 0.80, 0.52) * pane * step(hash21(vec2(flr + 3.0, sseed * 97.0)), 0.30) * night * emission_intensity * 0.22;
			} else if (balc > 0.5) {
				// balcony column: recessed dark opening + railing bars + slab lip
				alb = base;
				float open = aa_box(cell, vec2(0.5, 0.55), vec2(0.40, 0.38), fw);
				nm_flat = max(nm_flat, open);
				alb = mix(alb, base * mix(0.52, 0.26, smoothstep(0.45, 0.93, cell.y)), open);      // the wall at the back lies in the shade of the ceiling
				{ float dside = hash11(sseed * 317.0) < 0.5 ? 0.36 : 0.64; float leaf = aa_box(cell, vec2(dside, 0.49), vec2(0.19, 0.33), fw); float gl = aa_box(cell, vec2(dside, 0.49), vec2(0.165, 0.30), fw) * smoothstep(0.012, 0.012 + fw.x, abs(cell.x - dside)); alb = mix(alb, vec3(0.34, 0.33, 0.31), leaf); alb = mix(alb, vec3(0.045, 0.052, 0.060), gl); }      // door and window to the room
				float railzone = open * step(0.17, cell.y) * (1.0 - smoothstep(0.40, 0.44, cell.y));
				// railing bars settle to their 0.5 mean on the BAR footprint (27 cm period), not
				// cfade's cell footprint — the raw step() stayed full-contrast while bars dropped
				// below 2 px, aliasing whole alley-side balcony walls into tan/dark per-pixel fizz
				// (the "glitching facade/windows" report; TAA smeared it into a crawling mottle)
				float barfade = 1.0 - smoothstep(0.008, 0.026, px_cell);
				float bars = mix(0.5, step(0.5, fract(cell.y * 11.0)), cfade * barfade);
				float pr = hash11(sseed * 331.0); vec3 railc = pr < 0.55 ? mix(base, vec3(0.62, 0.60, 0.56), 0.35) * 1.05 : pr < 0.8 ? vec3(0.27, 0.29, 0.30) : vec3(0.15, 0.15, 0.16);      // mostly a closed parapet
				if (panel) { railc = pan_rail; pr = 0.0; }
				alb = mix(alb, railc, railzone * (pr < 0.8 ? 1.0 : bars));
				{ float up = open * glazed * smoothstep(0.42, 0.42 + fw.y, cell.y); float post = mix(0.12, step(0.44, abs(fract((cell.x - 0.1) * 5.0) - 0.5)), cfade); alb = mix(alb, mix(vec3(0.050, 0.058, 0.066), vec3(0.50, 0.49, 0.46), post), up); glassiness = max(glassiness, up * (1.0 - post) * 0.7); }      // closed in with glass by the owner
				rough = mix(rough, 0.6, open);
				emis = vec3(0.9, 0.62, 0.32) * open * (1.0 - railzone)
					* step(r, 0.05 + 0.22 * nramp) * night * emission_intensity * 0.5 * jitter;
			} else {
				float win = aa_box(cell, wc, hw, fw);
				win *= opening_gate;
				// FACADE-REPAIR (defect 4, FR-D3): street-facing ground floors WITHOUT shopfronts
				// stop repeating the upper window grid — row 0 gets a ground treatment (entrance
				// door bay / service wall, painted below) instead of a pavement-level window.
				// PAIRING RULE: FacadeGrid.window_cells + WindowLightPool skip these same cells,
				// so no night light can land on a suppressed ground cell.
				bool ground_treat = false;      // here people live on the ground floor too, and doors are real
				if (ground_treat) { win = 0.0; }
				// recessed glass plane: parallax-shift the pane 12 cm behind the wall face
				vec3 vw = normalize(CAMERA_POSITION_WORLD - v_wpos);
				vec2 ihw = vec2(max(hw.x - 0.050, 0.045), max(hw.y - 0.055, 0.045));
				// deeper reveals on older masonry (thicker walls), shallow on modern curtain-ish blocks
				vec2 par = window_parallax(vw, Tu, n, 0.13 + 0.05 * r2 + 0.07 * (1.0 - dna.era), vec2(bw, fh), ihw);
				float win_glass = win * aa_box(cell - par, wc, ihw, fw);
				vec2 puv = window_uv(cell - par, wc, ihw);
				nm_flat = max(nm_flat, win);
				// ---- interior content band-limiting: every line/fold below is drawn width-
				// aware in PANE-pixel space (pfw). Sub-pixel lines widen to a pixel and dim by
				// their coverage instead of tearing into static; the fold ripple fades over a
				// WIDE band (narrow fwidth bands re-grain from per-quad fwidth jitter).
				vec2 pfw = fwidth(puv) + 1e-5;
				float fine = 1.0 - smoothstep(0.008, 0.05, max(pfw.x, pfw.y));
				float grazing = pow(1.0 - abs(dot(vw, n)), 2.0);
				// WINDOW STATES (WS-D2/D5): decode the household unit's state ONCE for this
				// cell. The emission gate (vacant/boarded/taped) must kill the interior's own
				// lit read too, so it resolves BEFORE the interior paints.
				WinState wst;
				bool ws_open = false;
				bool ws_tape = false;
				float ws_gate = 1.0;
				if (ws_has) {
					wst = ws_decode_unit(ws_occ_i, style, ws_band(dna.era), sseed, bio.upkeep, ws_u);
					// accents are STREET-face only (WS-D5): the swung-sash kit hangs on the
					// street, and a unit spanning front+rear must not double its deviants
					ws_open = street && int(bay) == wst.sash_bay && int(flr) == wst.sash_flr;
					ws_tape = false; if (wst.cls == WS_ST_BOARDED) wst.cls = WS_ST_VACANT; if (wst.cls == WS_ST_MESH) wst.cls = WS_ST_CURTAIN;      // no boards, newspapers or mosquito nets here
					if (wst.cls == WS_ST_VACANT || wst.cls == WS_ST_BOARDED || ws_tape) {
						ws_gate = 0.0;
					}
				}
				float lit_cell = lit_on * ws_gate;
				// per-category interior — apartment (0) / CBD office (2) / villa (7): distinct
				// furniture, lighting and clutter, each window randomised; the functions are
				// band-limited internally so nothing tears into static at distance.
				float emis_mod;
				vec3 room;
				if (style == 0) room = interior_apartment(puv, pfw, fine, lit_cell, lit, jitter, night, r, r2, grazing, bay, flr, sseed, emis_mod);
				else if (style == 2) room = interior_cbd(puv, pfw, fine, lit_cell, lit, jitter, night, r, r2, grazing, bay, flr, sseed, emis_mod);
				if (style == 2 && night > 0.0) emis_mod = 1.4 * office_room(vec2(UV.x, cell.y * fh), fh - 0.35, vec3(dot(-vw, Tu), -vw.y, dot(vw, n)), sseed + flr * 0.37, fw * vec2(bw, fh));
				if (style == 7) room = interior_villa(puv, pfw, fine, lit_cell, lit, jitter, night, r, r2, grazing, bay, flr, sseed, emis_mod);
				// the household layer over the interior: curtains / blinds / mesh / taped
				// newspaper / boards / vacancy — assigned per UNIT, inherited by this cell
				float ws_glass_keep = 1.0;
				vec3 ws_tint = vec3(1.0);
				if (ws_has) {
					vec4 eg = ws_apply(room, ws_glass_keep, wst, puv, pfw, fine, bay, flr,
						sseed, ws_open, ws_tape);
					ws_tint = eg.rgb;
				}
				// shared glass sheen: an unlit pane still reads as glass, not a flat hole
				// clarity from era (old glass greener/dimmer -> modern clear) + coloured privacy tint
				vec3 glass_ref = mix(glass_old * 1.35, glass_modern, dna.glass_clear) * (0.35 + 0.45 * grazing);
				glass_ref *= mix(vec3(1.0), GLASS_PRIVACY[dna.glass_hue], 0.30 * dna.era);
				room = mix(room, glass_ref,
					(1.0 - lit_cell) * (0.16 + 0.20 * grazing) * step(0.30, r) * ws_glass_keep);
				// per-building security-grille motif (dna.grille) — every mark pfw-widened and *fine-
				// gated (incl. the diagonal lattice) so nothing tears into TAA static at range
				float grille = 0.0;
				if ((style == 0 || style == 7) && dna.grille > 0 && flr < 0.5 && hash11(sseed * 311.0) < 0.22) {      // in Budapest only some ground floors have bars
					float gv = grille_bars(puv.x, 6.0, pfw.x);
					if (dna.grille == 1) {                               // vertical bars + a mid crossrail
						grille = max(gv, grille_bars(puv.y, 3.0, pfw.y) * 0.7);
					} else if (dna.grille == 2) {                        // diagonal lattice
						grille = max(grille_bars(puv.x + puv.y, 5.0, max(pfw.x, pfw.y)),
							grille_bars(puv.x - puv.y + 2.0, 5.0, max(pfw.x, pfw.y)));
					} else if (dna.grille == 3) {                        // rectangular grid
						grille = max(gv, grille_bars(puv.y, 6.0, pfw.y));
					} else {                                             // grid + ornamental centre ring
						float ring = abs(length((puv - 0.5) * vec2(1.0, 1.5)) - 0.17);
						float rw = max(0.02, max(pfw.x, pfw.y) * 2.0);
						float rr = (1.0 - smoothstep(rw * 0.6, rw, ring)) * clamp(0.02 / rw, 0.0, 1.0);
						grille = max(max(gv, grille_bars(puv.y, 6.0, pfw.y)) * 0.8, rr);
					}
					grille *= fine;
				}
				alb = mix(alb, base * (0.35 * reveal_mul), win * (1.0 - win_glass));   // reveal shadow, sun-aware
				alb = mix(alb, room, win_glass);
				alb = mix(alb, vec3(0.20, 0.21, 0.23), win_glass * grille);   // metal bars catch daylight vs the dark pane
				// state-dark panes (boards/newsprint) are matte paper/wood, not glass —
				// ws_glass_keep pulls the pane's gloss/metal back toward the wall
				rough = mix(rough, 0.30, win_glass * ws_glass_keep);
				metal = mix(metal, 0.18 + 0.30 * grazing, win_glass * ws_glass_keep);
				rough = mix(rough, 0.62, win_glass * grille);   // grille reads as matte painted metal, not glass
				metal = mix(metal, 0.10, win_glass * grille);
				// fade emission coverage from the recessed pane toward the solid window as the
				// EMISSION is gated by the SOLID `win`, never the parallax `win_glass` pane: the
				// aa_box(cell-par) coverage grains from per-2x2-quad fwidth jitter and, multiplied
				// into the bright night emission, that grain is full-contrast static (bisected to
				// the coverage term). The recessed-pane look stays on the albedo (win_glass) only.
				// WS-D4: the glow tints through the household's curtain colour (ws_tint) and
				// dies entirely on vacant/boarded/taped cells (lit_cell carries the gate)
				emis = lit * ws_tint * win * lit_cell * emission_intensity * jitter * 0.42 * emis_mod;
				glassiness = max(glassiness, win_glass * ws_glass_keep * (1.0 - lit_cell * 0.6));
				// painted concrete window frame lip around the opening — thickness from DNA
				// (chunky old timber frames .. thin modern aluminium); material look comes later
				float inner = aa_box(cell, wc, hw - vec2(dna.frame_thick, dna.frame_thick + 0.006), fw);
				float frame_m = win * (1.0 - inner);
				alb = mix(alb, min(base * 1.5, vec3(0.90)), frame_m);   // frame = a lighter shade of the building's own paint
				rough = mix(rough, 0.65, frame_m);
				metal = mix(metal, 0.0, frame_m);
				if (style != 2) { roll_c = wc; roll_h = hw; roll_win = win; }
				// AC box beside the window
				float ac = hash21(vec2(bay + sseed * 43.0, flr + sseed * 61.0));
				float acf = 0.05;
				if (style != 7 && ac < acf && !ground_treat) {
					float box = aa_box(cell, vec2(0.85, 0.36), vec2(0.075, 0.085), fw);
					alb = mix(alb, vec3(0.30, 0.31, 0.32), box);
					rough = mix(rough, 0.55, box);
					emis *= 1.0 - box;
				}
				// ground treatment painting (the suppressed row-0 cells, defect 4): one entrance
				// bay per ~7 (hash 257, free prime — shader-only, cells are pool-suppressed
				// wholesale so no CPU pairing needed for the door pick), service wall elsewhere
				// with a high vent slit and the odd meter box; the plinth band paints beneath.
				if (ground_treat) {
					bool door_bay = panel || int(mod(bay, 7.0)) == int(floor(hash11(sseed * 257.0) * 7.0));
					if (door_bay) {
						float door = aa_box(cell, vec2(0.5, 0.40), vec2(0.17, 0.38), fw);
						float dframe = clamp(aa_box(cell, vec2(0.5, 0.41), vec2(0.21, 0.42), fw) - door, 0.0, 1.0);
						alb = mix(alb, min(base * 1.4, vec3(0.85)), dframe);
						vec3 doorc = panel ? vec3(0.20, 0.23, 0.25) : (acc_roll < 0.5) ? accent * 0.55 : vec3(0.16, 0.12, 0.09);
						alb = mix(alb, doorc, door);
						rough = mix(rough, 0.55, door);
						float dstep = aa_box(cell, vec2(0.5, 0.035), vec2(0.24, 0.035), fw);
						alb = mix(alb, base * 0.70, dstep);
						// a doorway holds a dim warm lamp after dark — the lived-in entrance read
						emis += vec3(0.9, 0.62, 0.30) * door * step(hash11(sseed * 263.0), 0.35)
							* night * emission_intensity * 0.18;
					} else {
						float vent = aa_box(cell, vec2(0.5, 0.80), vec2(0.085, 0.045), fw);
						alb = mix(alb, vec3(0.15, 0.15, 0.16), vent);
						float mbox = (hash21(vec2(bay, sseed * 47.0)) < 0.18)
							? aa_box(cell, vec2(0.22, 0.45), vec2(0.05, 0.075), fw) : 0.0;
						alb = mix(alb, vec3(0.26, 0.27, 0.28), mbox);
						rough = mix(rough, 0.75, max(vent, mbox));
					}
				}
				// concrete sunshade (chajja) over the window head + its sun-driven drop shadow —
				// deeper/wider on older stock (a third paint the fins in their accent colour)
				// (the painted sunshades and ventilators of the shader's first home are gone: Budapest has none)
				// weep stains: rust/mold drip tails under a minority of sills, more where the
				// district weathers hard. Column structure from the stretched grain tex so the
				// tails read as separate dribbles; *fine so they dissolve before going sub-pixel.
				float drip = hash21(vec2(bay + sseed * 211.0, flr + sseed * 227.0));
				if (drip < 0.24 + weather * 0.38) {
					float below = (wc.y - hw.y) - cell.y;
					if (below > 0.0) {
						float tail = 1.0 - smoothstep(0.0, 0.20 + 0.34 * drip, below);
						float span = smoothstep(wc.x - hw.x - 0.02, wc.x - hw.x + 0.07, cell.x)
							* (1.0 - smoothstep(wc.x + hw.x - 0.07, wc.x + hw.x + 0.02, cell.x));
						float cols = texture(grain_tex, vec2(UV.x * 0.9 + sseed * 31.0, UV.y * 0.02)).r;
						float wisp = smoothstep(0.40, 0.78, cols * (0.72 + 0.55 * drip));
						alb *= 1.0 - (0.30 + 0.25 * weather) * tail * span * wisp * fine;
					}
				}
			}
			// expressed RCC frame: material-DNA buildings read their column grid at every bay
			// line — unpainted structural concrete against the painted infill panels. The single
			// strongest "this was architected, not extruded" cue, and pure ALU.
			if (mdna.pilaster > 0.0 && !poster) {      // the plain walls of small houses show neither columns nor floors
				float pil = 1.0 - smoothstep(0.055, 0.055 + fw.x, min(cell.x, 1.0 - cell.x));
				pil *= 1.0 - nm_flat;   // structure never crosses glass/openings
				// PL-D2: the expressed RCC pilaster grid is bay-periodic and runs the full facade
				// height on 44-62% of frame-built stock — it is a LARGE share of wall pixels, not
				// trim. Desaturating it 70% toward neutral turned every framed facade into grey
				// stripes (the "gray frames" symptom) and diluted the warm infill between them.
				// Exposed structural concrete IS less saturated than the paint beside it, so it
				// still desaturates — but only 42%, and toward a WARM cement grey, not neutral.
				vec3 pneutral = vec3(dot(base, vec3(0.333))) * vec3(1.07, 1.01, 0.90);
				vec3 pcol = mix(base, pneutral, 0.42) * 0.94;
				alb = mix(alb, pcol, pil * mdna.pilaster);
				rough = mix(rough, 0.92, pil * mdna.pilaster * 0.5);
			}
			// floor line: a plain slab shadow, or on string-course buildings a painted band —
			// accent-coloured on some (the classic Dhaka horizontal livery stripe)
			float slabline = 1.0 - smoothstep(0.025, 0.045, min(cell.y, 1.0 - cell.y));
			if (poster) {
			} else if (mdna.course > 0.0) {
				vec3 ccol = (acc_roll < 0.45) ? accent : base * 1.18;
				alb = mix(alb, ccol, slabline * mdna.course * (1.0 - nm_flat) * 0.8);
			} else {
				alb *= 1.0 - (style == 2 ? 0.10 : 0.0) * slabline;
			}
		}

		if (roll_win > 0.0) {
			float down = roll_down(style, poster, panel, bay, flr, sseed, night);
			if (down >= 0.0) {
				vec2 half_m = roll_h * vec2(bw, fh); vec2 m = (cell - roll_c) * vec2(bw, fh); vec2 mf = fw * vec2(bw, fh) + 1e-4; float top = half_m.y - m.y;
				float hc = wl_hash2(style == 1 ? bay : 0.0, style == 1 ? flr : 0.0, sseed, 55.0); vec3 rc = hc < 0.42 ? vec3(0.62, 0.61, 0.58) : hc < 0.62 ? vec3(0.52, 0.47, 0.36) : hc < 0.78 ? vec3(0.33, 0.33, 0.32) : hc < 0.93 ? vec3(0.14, 0.085, 0.05) : vec3(0.40, 0.33, 0.22);
				float sashes = max(1.0 - smoothstep(0.035, 0.035 + mf.x, abs(m.x)), max(1.0 - smoothstep(0.03, 0.03 + mf.y, abs(top - 0.56 * half_m.y)), smoothstep(half_m.x - 0.07 - mf.x, half_m.x - 0.07, abs(m.x)))) * roll_win;      // the crossbars that FacadeDetail leaves out here
				alb = mix(alb, hc > 0.78 && hc < 0.93 ? vec3(0.12, 0.07, 0.04) : vec3(0.60, 0.58, 0.54), sashes); emis *= 1.0 - sashes; glassiness *= 1.0 - sashes;
				float edge = max(0.17, down * 2.0 * half_m.y); float on = roll_win * (1.0 - smoothstep(edge - mf.y, edge, top)); float slat = fract(top / 0.045); float sf = 1.0 - smoothstep(0.012, 0.030, mf.y);
				vec3 sc = rc * mix(0.93, 0.72 + 0.34 * smoothstep(0.0, 0.35, slat) * (1.0 - 0.35 * slat), top > 0.17 ? sf : 0.0); sc *= top < 0.17 ? 0.96 : 0.86 + 0.14 * hash21(vec2(bay * 3.0 + flr, sseed * 77.0)); sc *= 1.0 - 0.45 * (1.0 - smoothstep(0.004, 0.012 + mf.y, abs(top - 0.17))) - 0.25 * smoothstep(half_m.x - 0.045 - mf.x, half_m.x - 0.045, abs(m.x));
				alb *= 1.0 - 0.45 * roll_win * (1.0 - on) * (1.0 - smoothstep(0.0, 0.14, top - edge)) * sun_up;      // its shade on the glass
				alb = mix(alb, sc, on); rough = mix(rough, 0.62, on); metal = mix(metal, 0.0, on); glassiness *= 1.0 - on; emis *= 1.0 - 0.98 * on;
			}
		}
		if (panel) {      // joints between the panels, storey by storey and bay by bay
			vec2 jd = vec2(abs(fract(UV.x / bw + 0.5) - 0.5) * bw, abs(fract(UV.y / fh + 0.5) - 0.5) * fh); vec2 jw = max(vec2(0.014), fwidth(UV) * 0.75);
			vec2 jl = (1.0 - smoothstep(jw * 0.6, jw * 1.4, jd)) * clamp(vec2(0.014) / jw, 0.0, 1.0); alb *= 1.0 - 0.45 * max(jl.x, jl.y);
		}
		// ---- painted plinth band around the base (where shopfronts don't own the street level;
		// buildings with a real stone/tile ground band keep the material instead of paint).
		// FACADE-REPAIR (defect 4, FR-D3): the old gate covered styles 0/2/7 only, rolled 40% of
		// buildings bald, and stopped at 0.55 m — bases met the pavement as a razor line. Now every
		// masonry style carries a base zone (a rare 8% exception stays), two-tone: a darker splash
		// course at the ground joint under a painted/tonal band to ~0.9 m.
		if (!shops && !bare && !gband && style != 3 && style != 4 && style != 6
				&& UV.y < base_h + 0.03 && acc_roll < 0.92) {
			float pb = 1.0 - smoothstep(base_h - (poster ? 0.02 : 0.14), base_h, UV.y);
			// PL-D2 / anti-slop: the plinth band runs the WHOLE street frontage of ~92% of masonry
			// buildings at exactly the height a pedestrian frame samples most — it is a LARGE
			// surface, and the brief forbids accent chroma on large surfaces. It used to draw from
			// the full ACCENTS table, half of which is cool (navy H218, teal H182, deep green H137),
			// so roughly a fifth of all masonry wore a COOL band across its entire frontage. Large
			// areas now take the WARM accent subset only (maroon / mustard / terracotta — the
			// red-oxide plinth Dhaka actually paints); navy/teal/green stay available to the SMALL
			// high-chroma metalwork (shutters, grilles, doors, rails) where the brief wants them.
			vec3 warm_accent = ACCENTS[ACC_WARM[acc_i % 3]];
			vec3 pcol = (acc_roll < 0.45) ? warm_accent * (0.75 + 0.25 * grain)
				: v_tint * (0.52 + 0.10 * grain);   // painted warm plinth OR tonal stone base
			if (poster) { float pr = hash11(sseed * 271.0); pcol = pr < 0.38 ? vec3(0.235, 0.228, 0.215) : pr < 0.62 ? pcol : pr < 0.84 ? vec3(0.165, 0.118, 0.085) : vec3(0.27, 0.235, 0.185); pcol *= 0.82 + 0.30 * grain; }      // foot of a family house: cement, a darker shade of the wall, brown paint, stone
			alb = mix(alb, pcol, pb * 0.9);
			if (panel) { pcol = vec3(0.30, 0.295, 0.28) * (0.85 + 0.2 * grain); pb = 1.0 - smoothstep(0.45, 0.48, UV.y); alb = mix(base, pcol, pb); }      // bare concrete base
			float pdark = 1.0 - smoothstep(poster ? 0.02 : 0.26, poster ? 0.12 : 0.40, UV.y);   // splash course at the joint
			alb = mix(alb, pcol * vec3(0.55, 0.53, 0.50), pdark * (panel ? 0.2 : 0.85));
			rough = mix(rough, 0.85, pb);
			metal = mix(metal, 0.0, pb);
		}

		// ---- ground-floor shopfront strip (shutters + signboards), Dhaka's street level
		if (shops && UV.y < 3.2 && style != 3) {
			nm_flat = 1.0;
			float su = floor(UV.x / 2.7);
			// BUDAPEST SHOPFRONT: framed glass on a stone base, transom lights and a plain fascia board
			int stype = shop_pick_type(shop_ctx, shop_h(int(su), sseed, 0) % SHOP_SCALE);
			float sh1 = hash21(vec2(su, sseed * 101.0)); float sh2 = float(shop_h(int(su), sseed, 1) % SHOP_SCALE) / float(SHOP_SCALE);
			float fpick = hash21(vec2(floor(su / 2.0), sseed * 57.0));   // two modules share one shop
			vec3 frame = fpick < 0.3 ? vec3(0.035, 0.05, 0.042) : fpick < 0.55 ? vec3(0.10, 0.055, 0.03) : fpick < 0.8 ? vec3(0.03) : vec3(0.32, 0.31, 0.29);
			vec2 iuv = vec2(fract(UV.x / 2.7), UV.y); float mx = (iuv.x - 0.5) * 2.7; float fw = fwidth(UV.x) + 0.002;
			bool door = mod(su, 2.0) < 0.5 && sh1 > 0.35; bool shut_now = sh2 > mix(0.90, 0.80, night);
			float pier = smoothstep(1.13 - fw, 1.13 + fw, abs(mx)); float dh = door && abs(mx) < 0.52 ? 0.12 : 0.55;
			if (pier > 0.5 || UV.y < dh) { alb = base * (UV.y < dh ? 0.62 : 0.92); rough = 0.85; nm_flat = 0.0; }
			else if (UV.y < 2.72) {
				vec3 svw = normalize(CAMERA_POSITION_WORLD - v_wpos); vec3 shop_glow = mix(SHOP_GLOW_HUE[stype], vec3(1.0, 0.86, 0.66), 0.65);
				float bars = max(smoothstep(1.06 - fw, 1.06 + fw, abs(mx)), 1.0 - smoothstep(0.03, 0.03 + fw, abs(UV.y - 2.18)));
				bars = max(bars, 1.0 - smoothstep(0.03, 0.03 + fw, door ? abs(abs(mx) - 0.55) : abs(mx)));
				bars = max(bars, smoothstep(2.66 - fw, 2.66 + fw, UV.y)); bars = max(bars, 1.0 - smoothstep(dh + 0.06, dh + 0.06 + fw, UV.y));
				if (shut_now) { alb = vec3(0.30, 0.31, 0.31) * (0.8 + 0.2 * sin(UV.y * 62.0) * cfade); rough = 0.5; metal = 0.4; }
				else {
					// shop room seen through the glass: floor, back wall with shelves, window display
					vec3 rd = vec3(dot(-svw, Tu), -svw.y, max(-dot(svw, n) * -1.0, 0.08)); float dz = 3.0;
					vec2 bp = vec2(mx, UV.y) + rd.xy / rd.z * dz; float fl = step(bp.y, 0.1); float ce = step(3.0, bp.y);
					float shelf = max(1.0 - smoothstep(0.03, 0.06, abs(fract(bp.y / 0.45) - 0.5) * 0.45), 0.0) * cfade;
					float item = hash21(floor(vec2(bp.x / 0.22, bp.y / 0.45)) + vec2(su, sseed * 91.0));
					vec3 goods = mix(vec3(0.30, 0.26, 0.21), 0.5 + 0.5 * cos(6.283 * (item + vec3(0.0, 0.33, 0.67))), 0.10) * (0.25 + 0.6 * item);
					vec3 room = mix(goods, vec3(0.42, 0.38, 0.32), shelf * 0.6); room = mix(room, vec3(0.20, 0.16, 0.12), fl); room = mix(room, vec3(0.55), ce * 0.7);
					vec2 dp = vec2(mx, UV.y) + rd.xy / rd.z * 0.5; float dh2 = 0.75 + 0.75 * hash21(vec2(floor(dp.x / 0.34), su + sseed * 13.0));
					float disp = step(dp.y, dh2) * step(0.12, abs(fract(dp.x / 0.34) - 0.5) * -1.0 + 0.5) * (door ? 0.0 : 1.0) * cfade;
					room = mix(room, mix(vec3(0.24, 0.20, 0.17), 0.5 + 0.5 * cos(6.283 * (hash21(vec2(floor(dp.x / 0.34), sh1 * 71.0)) + vec3(0.1, 0.4, 0.6))), 0.12) * 0.6, disp);
					float fres = pow(1.0 - abs(dot(svw, n)), 4.0);
					alb = room * 0.20 * (1.0 - fres); rough = 0.06; metal = 0.0; emis = room * shop_glow * mix(0.10, emission_intensity * 0.42, night) * (0.7 + 0.5 * sh1);
				}
				alb = mix(alb, frame, bars); rough = mix(rough, 0.45, bars); emis *= 1.0 - bars;
			} else {
				vec3 board = mix(frame, SHOP_SIGN_HUE[stype] * 0.45, step(0.72, fpick)); float half_w = 0.45 + 0.45 * sh1;
				// raised lettering: a generic Hungarian shop word per module (tools/budapest/signs.py)
				float word = floor(hash21(vec2(su + 3.0, sseed * 211.0)) * 32.0); vec2 lp = vec2(0.5 - mx / 2.24, (3.13 - UV.y) / 0.28);
				vec2 suv = (vec2(mod(word, 2.0), floor(word / 2.0)) + clamp(lp, 0.0, 1.0)) / vec2(2.0, 16.0);
				float ink = textureGrad(sign_tex, suv, dFdx(UV) / vec2(-4.48, 4.48), dFdy(UV) / vec2(-4.48, 4.48)).r * step(abs(lp.x - 0.5), 0.5) * step(abs(lp.y - 0.5), 0.5);
				alb = mix(board, vec3(0.78, 0.70, 0.50), ink * mix(0.35, 1.0, cfade)); emis = vec3(1.0, 0.82, 0.52) * ink * night * emission_intensity * 0.5; rough = 0.45;
				alb *= 1.0 - 0.5 * smoothstep(3.13, 3.17, UV.y);
			}
		}

		// ---- poster band: layered political/cinema posters on street-level walls (bit 32)
		float poster_tear = 0.0;   // facade-depth Phase 2 reads this: relief mutes under paper
		if (poster && !shops && use_posters && !bare && UV.y > 0.25 && UV.y < 2.05) {
			float pcol = floor(UV.x / 0.56);
			float pcell = floor(hash21(vec2(pcol, sseed * 37.0)) * 32.0);
			vec2 pbase = vec2(mod(pcell, 8.0) * 0.125, floor(pcell / 8.0) * 0.25);
			vec2 puv = vec2(fract(UV.x / 0.56), 1.0 - (UV.y - 0.25) / 1.8);
			vec3 pc = texture(poster_tex, pbase + puv * vec2(0.125, 0.25)).rgb;
			// tear mask: grain + weathering rips posters off in patches
			float tear = smoothstep(0.30, 0.62,
				texture(grain_tex, vec2(UV.x * 0.21, UV.y * 0.4)).r - (weather - 0.5) * 0.25);
			alb = mix(alb, pc, tear * 0.92);
			rough = mix(rough, 0.7, tear);
			nm_flat = max(nm_flat, tear);
			poster_tear = tear;
		}

		// ---- emission LOD: past ~1 window cell per pixel the aa_box coverage integrates toward
		// zero and the skyline dies to black from the air. Blend the discrete windows into their
		// statistical aggregate (lit fraction × window area × mean interior colour) so aerial
		// views keep the photo's glowing-carpet energy instead of losing it to subpixel collapse.
		// Blend to the aggregate glow inside the MOIRÉ ZONE (was 0.7..2.4, then 0.4..1.15 — both
		// too late). A lit window is bright emission on a near-black wall; once the window cell
		// shrinks under ~5 px (fw > ~0.2 cell-units, measured: steep god-cam faces sit at 0.2-0.4)
		// adjacent lit/dark/differently-coloured windows can't be resolved and the high-contrast
		// grid tears into per-pixel static — a flat interior still does it, so it's the window
		// PATTERN aliasing, not interior content. Replacing the grid with its statistical mean
		// (lit fraction × mean colour) before it aliases is the only stable fix at this contrast.
		// Aggregate-glow LOD: only once a window cell shrinks under ~2 px (truly subpixel, where
		// the discrete windows would otherwise integrate to black from the air) do we fall back to
		// the statistical mean. CONSERVATIVE band on purpose — engaging early turns the whole
		// visible city into one flat wall-inclusive glow (the "giant grey mesh" from distance).
		// Mid/near distance keeps its discrete lit-window SPARKLE (the glowing-carpet look); the
		// window-masked averaging in the branches already de-aliases resolved facades without wash.
		float farf = smoothstep(0.45, 1.10, max(fw.x, fw.y));
		if (farf > 0.0 && !bare && !custom_shell && opening_gate > 0.5) {
			vec3 mean_lit = (lit0 + lit1 + lit2 + lit3) * 0.22 + (lit_cool + lit_fluor) * 0.06;
			// per-building brightness + warm/cool bias so the far belt is a VARIED carpet of glows,
			// not a single uniform slab — a hash on the building seed drives both.
			float bvar = 0.42 + 1.05 * hash21(vec2(sseed * 41.0, 7.0));
			mean_lit *= mix(vec3(0.86, 0.94, 1.12), vec3(1.16, 1.02, 0.80), hash21(vec2(sseed * 13.0, 3.0)));
			// WS: the mean vacancy share (units that never light) thins the aggregate
			// carpet the same way it thins the resolved windows — no pop at the blend
			float dens = lit_p * 0.30 * 0.90;
			if (style == 3) dens = mix(0.32, 0.48, nramp) * 0.5 * 0.90;   // lit office floors dominate
			// 1.35x base (was a flat 1.8 that overexposed the far city into pale mud); bvar spreads it
			vec3 agg = mean_lit * dens * emission_intensity * night * 0.55 * bvar;
			emis = mix(emis, agg, farf);
		}

		// ---- CAUSAL AGING (WX-D3): every mark below is anchored to a real source and runs
		// the way water runs. The global noise multiply that used to sit here is GONE: it
		// averaged 3% darkening (WX-D0), and scaling it up would only have made a uniformly
		// filthy city. Nothing here is free-floating — each term names its cause.
		if (style != 3) {
			float px = max(fw.x, fw.y);
			float agefade = 1.0 - smoothstep(0.16, 0.34, px);   // band-limit like every pattern here
			vec3 mildew_col = vec3(0.24, 0.26, 0.22);

			// (1) SILL STREAKS. Rain sheets off every window sill and runs DOWN the wall. The
			// anchor is the real sill of the rhythm grid — RH_WCY-RH_HWY is where the window
			// box bottom sits, so the streak starts on geometry the facade actually has, and
			// the run continues into the cells below rather than resetting per cell.
			float sill_v = RH_WCY[rh_slot] - RH_HWY[rh_slot];
			float d_below = (cell.y <= sill_v) ? (sill_v - cell.y) : (1.0 + sill_v - cell.y);
			float run_len = 0.35 + 2.6 * bio.paint_age * bio.exposure;   // cells of travel
			float streak_fall = exp(-d_below / max(run_len, 0.08));
			// horizontally: water leaves the sill just inside its ends, and the plume widens
			// as it falls. Ragged edge from the grime texture, not a hard rectangle.
			float sill_half = RH_HWX[rh_slot] * (0.86 + 0.5 * d_below);
			float across = 1.0 - smoothstep(sill_half * 0.55, sill_half, abs(cell.x - 0.5));
			float fib = texture(grime_tex, vec2(UV.x * 0.9, UV.y * 0.10)).r;
			float streak = streak_fall * across * smoothstep(0.32, 0.78, fib) * agefade;
			streak *= opening_gate;      // no window, no sill, no streak
			alb = mix(alb, alb * mildew_col * 1.4, clamp(streak * (0.15 + 0.28 * bio.exposure), 0.0, 0.34));

			// (3) RISING DAMP. Splash-back and capillary rise climb 0.5-1.5 m out of the
			// pavement, higher and darker where the monsoon load is worse. Distinct from the
			// base-grime band below, which is street dust rather than water.
			float damp_h = 0.5 + 1.0 * bio.exposure;
			float dampn = texture(grime_tex, vec2(UV.x * 0.35, UV.y * 0.6)).g;
			float damp = (1.0 - smoothstep(damp_h * 0.45, damp_h * (0.85 + 0.5 * dampn), UV.y));
			damp *= (0.35 + 0.65 * bio.exposure) * (1.0 - 0.5 * bio.upkeep);
			alb = mix(alb, alb * vec3(0.62, 0.63, 0.60), clamp(damp, 0.0, 0.55));
			rough = mix(rough, 0.97, clamp(damp, 0.0, 1.0) * 0.6);

			// (4) MILDEW BY ORIENTATION. Black bloom needs shade to hold moisture, so north
			// faces and anything the sun rarely reaches carry it. This is the term that makes
			// two walls of ONE building read differently, which is check (d) in the audit.
			float northness = clamp(-n.z, 0.0, 1.0);
			float shade = (1.0 - sun_face) * mix(0.55, 1.0, northness);
			float blotch = texture(grime_tex, vec2(UV.x * 0.16, UV.y * 0.13)).r;
			float mildew = smoothstep(0.42, 0.92, blotch + 0.22 * bio.exposure)
				* shade * bio.exposure * (1.0 - 0.6 * bio.upkeep) * agefade;
			alb = mix(alb, mildew_col, clamp(mildew * 0.55, 0.0, 0.5));

			// (5) SUN-FADE. The opposite wall of the same building: south and west paint
			// bleaches — desaturates and lightens. Old paint only; fresh paint has not had
			// time, which is why this reads as biography rather than as a lighting effect.
			float sunward = clamp(max(n.z, -n.x), 0.0, 1.0);
			float fade = sunward * bio.paint_age * mdna.repaint * agefade;
			vec3 grey = vec3(dot(alb, vec3(0.299, 0.587, 0.114)));
			alb = mix(alb, mix(alb, grey, 0.45) * 1.11, clamp(fade * 0.55, 0.0, 0.45));

			// (6) REPAINT PATCH. A landlord repaints ONE flat and stops. Humans repaint in
			// rational rectangles, so the patch snaps to whole bays and whole floors, and its
			// colour is deliberately a near-miss of the original rather than a fresh hue.
			float pb = floor(bay * 0.5);        // a flat is about two bays wide
			float pf = floor(flr);
			float proll = wl_hash2(pb, pf, sseed, 12.0);
			float patched = step(proll, 0.13 * bio.patch);
			// the patch is cleaner than its surroundings: it resets the local age
			vec3 patch_col = alb * mix(vec3(1.06, 1.04, 1.0), vec3(0.94, 0.97, 1.05),
				wl_hash2(pb, pf, sseed, 13.0));
			alb = mix(alb, patch_col, patched * 0.85);

			// (7) BAY-LINE AND CORNER GRIME. Dirt collects where planes meet: the reveals
			// beside every expressed column, and the party-wall seams at the run ends. Keyed
			// to the same bay grid the columns stand on, so it can never float.
			float seam = (1.0 - smoothstep(0.02, 0.16, min(cell.x, 1.0 - cell.x)));
			float corner = seam * (0.35 + 0.65 * mdna.pilaster) * bio.exposure
				* (1.0 - 0.5 * bio.upkeep) * agefade;
			alb *= 1.0 - clamp(corner * 0.22, 0.0, 0.22);
		}

		// ---- base grime: splash-back + street dust stain the first couple of metres of every
		// wall (noise-ragged top edge), darkest right at the plinth line — buildings GROW out of
		// the street instead of meeting it at a razor edge. Glass towers get less (maintained).
		{
			float bgn = texture(grain_tex, vec2(guv.x * 0.23, guv.y * 0.05)).r;
			float bg = 1.0 - smoothstep(0.35, 2.3 + weather * 0.9, UV.y);
			bg *= 0.55 + 0.45 * smoothstep(0.25, 0.75, bgn + weather * 0.2);
			float splash = 1.0 - smoothstep(0.0, 0.55, UV.y);
			float bstr = (0.15 + 0.30 * weather) * ((style == 3) ? 0.4 : 1.0);
			alb *= 1.0 - bstr * bg - 0.10 * splash;
			rough = mix(rough, 0.97, bg * 0.5);
		}
		// ---- daytime face grading on top of the engine Lambert: sunlit walls warm a touch,
		// shade walls cool and sink — every facade binds to the same sun even in soft light
		// PL-D2: the shade half of this was an outright COOL ALBEDO multiplier (r -4.5%, b +0.5%)
		// applied to whichever walls face away from the sun — in a street frame that is most of the
		// visible wall area, so it biased the largest pixel population in the frame cool at the DATA
		// level, duplicating what the lighting already does. The sunlit warm lift is kept (paint
		// really does read warmer in direct sun); the shade side is now hue-NEUTRAL and only drops
		// value slightly, leaving the cool-side cast to the lighting/GI where it belongs.
		alb *= mix(vec3(1.0), mix(vec3(0.982, 0.982, 0.984), vec3(1.04, 1.025, 0.985), sun_face), sun_up * 0.9);

		// ---- facade-depth Phase 2: analytic ARCHITECTURAL relief (window recess + frame lip,
		// slab grooves, pilaster ridges) — the pattern the material normal never carried and
		// nm_flat erases. Composes AFTER the nm_flat flatten so openings get their edges back.
		// Gated off bare frames, stair-core bays (wl_hash salt 6 — same rule the branches use),
		// and the shopfront strip; styles 4/6/3 have no replayable window box (tin/industrial
		// corrugation lives in the material normal; curtain wall stays glass-flat).
		vec2 fd_rel = vec2(0.0);
		if (relief_strength > 0.001 && !bare && !custom_shell) {
			bool relief_ok = style == 0 || style == 1 || style == 2 || style == 5 || style == 7;
			if (opening_gate < 0.5) relief_ok = false;
			if ((style == 0 || style == 7) && !poster      // a small house has no staircase column (as in the grid branch)
					&& int(mod(bay, 6.0)) == int(floor(wl_hash(0.0, 0.0, sseed, 6.0) * 6.0))) {
				relief_ok = false;
			}
			// painted balcony bays (style-0 alley walls) have no window box — same roll as the
			// grid branch's `balc` (PAIRING RULE: keep this expression identical to it)
			if (style == 0 && !street && !poster && step(wl_hash2(bay, 0.0, sseed, 0.0), 0.32) > 0.5) {
				relief_ok = false;
			}
			if (shops && UV.y < 3.2) {
				relief_ok = false;
			}
			if (relief_ok) {
				fd_rel = fd_relief_grad(cell, fw, style, sseed, vec2(bw, fh), rh_slot, style == 2 ? 1.0 : 0.0) * relief_strength;
				// glass panes keep their flat mirror (the razor-pane TAA shimmer the glass block
				// exists to prevent); relief stays on frames/reveals/wall
				fd_rel *= 1.0 - 0.85 * glassiness;
				// intact poster paper drapes OVER the architecture — mute relief under it
				fd_rel *= 1.0 - poster_tear;
				// FL-D4: the recess AO rides the SAME gates as the relief normal — no ambient
				// occlusion on glass panes (they mirror the sky) or under intact posters (paper
				// drapes the recess flat). Written to the AO channel at frag end; sun-neutral.
				fd_ao = mix(1.0, fd_relief_ao(cell, fw, style, sseed, rh_slot, style == 2 ? 1.0 : 0.0),
					(1.0 - 0.85 * glassiness) * (1.0 - poster_tear));
			}
		}

		// ---- baked surface relief: rotate the detail normal into world space (flattened over
		// glass/openings/posters) and hand it to the lighting pass
		if (use_detail) {
			vec3 dn = normalize(mix(det_nm, vec3(0.0, 0.0, 1.0), clamp(nm_flat, 0.0, 1.0)));
			dn = normalize(vec3(dn.xy + fd_rel, dn.z));
			vec3 wn = normalize(T * dn.x + vec3(0.0, 1.0, 0.0) * dn.y + n * dn.z);
			if (!FRONT_FACING) wn = -wn;
			NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);
		} else if (abs(fd_rel.x) + abs(fd_rel.y) > 1e-4) {
			// procedural-fallback path (no baked arrays): relief still shades
			vec3 T2 = T * (FRONT_FACING ? 1.0 : -1.0);
			vec3 wn2 = normalize(T2 * fd_rel.x + vec3(0.0, 1.0, 0.0) * fd_rel.y + n);
			if (!FRONT_FACING) wn2 = -wn2;
			NORMAL = normalize((VIEW_MATRIX * vec4(wn2, 0.0)).xyz);
		}
	}

	// ---- street-level light pollution: the block's own pooled glow catching the first floors.
	// Height e-fold ~6 m (floors 1-2 hottest, dying out by floor 5), walls catch more than roof
	// planes, glass towers reflect rather than diffuse. Modelled as RECEIVED light — albedo-
	// tinted, warm sodium-window mix — so dark paint stays dark and it reads as light falling
	// ON the building, not the building glowing.
	// (now the real light of the lamps around, night.gdshaderinc)
	emis += alb * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX) * (style == 3 ? 0.5 : 1.0);

	// ---- SPECULAR channel (previously never written -> engine default 0.5, which put a faint
	// plastic sheen on matte concrete/brick at grazing angles). Rough dielectric masonry drops
	// its reflectance so it reads genuinely solid and matte; painted/satin surfaces (mid rough)
	// keep more; smooth or metallic surfaces are untouched. Keyed off the final roughness so every
	// style benefits without per-branch edits. Glass overrides this just below.
	spec = mix(0.5, 0.30, smoothstep(0.55, 0.94, rough) * (1.0 - metal));

	// ---- unified reflective glass: every window pane across all eight styles reflects the sky
	// with a real Fresnel rise — clear enough to see the interior head-on, a bright sky mirror at
	// grazing (the look real glass buildings have). One place so all styles read consistently.
	// No SSR/probes needed: low roughness + full specular makes Godot's BRDF reflect the procedural
	// sky, and the Schlick term ramps reflectance from ~4% face-on toward a mirror at the edges.
	if (glassiness > 0.001) {
		vec3 vw2 = normalize(CAMERA_POSITION_WORLD - v_wpos);
		float ndv = clamp(abs(dot(vw2, n)), 0.0, 1.0);
		float fres = pow(1.0 - ndv, 3.5);                        // reflectance rises early across the pane
		// SPECULAR ANTI-ALIAS (fixes "glitchy windows"): a razor-mirror metallic pane reflecting the
		// cloudy sky SHIMMERS/crawls under TAA as the camera moves. So (a) keep a sane roughness FLOOR
		// even up close — a perfect 0.02 mirror aliases; (b) as the pane shrinks on screen (distance
		// or grazing) roughen toward matte and fade the mirror out, so far/moving glass stays stable.
		float foot = max(fwidth(UV.x), fwidth(UV.y));            // metres of wall per pixel (grows w/ distance)
		float faded = smoothstep(0.06, 0.40, foot);             // 0 near .. 1 when the pane is ~subpixel
		float gr = mix(0.16, 0.12, fres) + weather * 0.10;      // reflective but stable (no razor mirror)
		gr = mix(gr, 0.55, faded);                              // distant glass -> matte, no crawl
		// ---- GLASS AGING (WX-D4). `dna.dust` was rolled at decode_dna and then never read by
		// anything — a dead field, and part of why glass was the one surface that never aged.
		// Dust settles from the street, so it is heaviest low down and lighter with every storey;
		// it kills reflection rather than darkening albedo, which is what a dirty window actually
		// does. Upkeep is the counterweight: a maintained tower has its glass washed.
		float dust_h = 1.0 - smoothstep(2.0, 26.0, UV.y);        // lower floors are dustier
		float film = clamp(dna.dust * (0.35 + 0.65 * dust_h) * bio.exposure
			* (1.0 - 0.72 * bio.upkeep), 0.0, 0.85);
		// a rare unwashed pane goes properly streaked rather than merely dull
		float wash = step(0.90, dna.dust) * bio.paint_age;
		float wstr = texture(grime_tex, vec2(UV.x * 1.7, UV.y * 0.05)).r;
		film = clamp(film + wash * smoothstep(0.45, 0.95, wstr) * 0.35, 0.0, 0.9);
		gr = mix(gr, 0.62, film);                                // dust scatters the reflection
		rough = mix(rough, gr, glassiness);
		spec = mix(spec, mix(1.0, 0.42, film), glassiness);      // dust dampens the sky mirror
		// treat the pane as metallic so it reflects the sky, tinted by a cool glass F0 that stays
		// bright (a dim interior tint would kill the reflection). Reflective head-on, stronger at
		// grazing, but the mirror FADES OUT with distance so it can't sparkle. Lit interiors already
		// faded glassiness down.
		float mref = mix(0.30, 0.72, fres) * (1.0 - 0.85 * faded);
		vec3 gtint = mix(vec3(0.58, 0.68, 0.76), vec3(0.80, 0.87, 0.95), fres);
		metal = mix(metal, max(metal, mref), glassiness);
		alb = mix(alb, mix(alb, gtint, mref), glassiness);
		// FACADE-REPAIR (defect 1/3, FR-D1): the distance fade used to hand the pane back to its
		// faded-out interior, so mid-range unlit windows collapsed to flat near-black voids and the
		// frame/glass contrast died. As the mirror fades, land the pane on a stable sky-lit glass
		// tone instead — distant windows keep reading as framed glass at every range. Night is
		// untouched (emission rides the separate lit path; an unlit far pane stays dim under the
		// night ambient exactly like real dark glass).
		vec3 far_pane = gtint * (0.33 + 0.09 * fres);
		alb = mix(alb, far_pane, glassiness * faded * 0.85);
	}

	// ---- rain wetness: wet masonry darkens and glosses; water sheets on near-horizontal faces
	// and pools toward lower floors. Skips glass (already smooth). Driven by the weather system.
	if (rain > 0.001 && glassiness < 0.5) {
		float wetf = rain * mix(0.5, 1.0, clamp(n.y * 0.5 + 0.5, 0.0, 1.0));
		alb *= 1.0 - 0.26 * wetf;
		rough = mix(rough, rough * 0.45, wetf);
		spec = mix(spec, 0.5, wetf);
	}

	ALBEDO = alb;
	ROUGHNESS = rough;
	METALLIC = metal;
	SPECULAR = spec;
	EMISSION = emis;
	// FL-D4: architectural recess AO (masonry window cavities + slab/bay grooves). Ambient-only,
	// sun-neutral, modest — the contact darkening SSAO can't author on Low/Medium and the tonally
	// consistent recess the far tier needs. 1.0 everywhere the relief is gated off (roofs, glass,
	// shopfronts, styles 3/4/6), so it is a no-op there.
	AO = fd_ao; if (abs(v_wnrm.y) < 0.6) AO *= sky_wall(v_wpos, normalize(v_wnrm), UV.y);      // streets and courts: below, the houses opposite hide the sky
	WET(0.20) HAZE      // weather, mist.gdshaderinc
}
