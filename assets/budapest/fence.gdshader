shader_type spatial;
render_mode cull_disabled;
#include "night.gdshaderinc"
#include "surf.gdshaderinc"
uniform sampler2DArray leaf_tex : source_color, filter_linear_mipmap, repeat_enable;
// UV = metres along/up, UV2 = (kind, height); kind 0 iron fence 1 wall 2 hedge 3 wooden slats 4 guard rail 5 wire mesh 6 welded mesh panels 7 concrete panels 8 noise barrier 9 bars with a sheet behind 10 louvres (fencing.py), its fraction chooses colour or stone
varying vec3 w; varying flat float soft;      // soft: grass at the foot, 1 on both sides, 0.5 on one (green() in streets.py: 32 or 64 more in the height)
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; soft = floor(UV2.y / 32.0) * 0.5; UV2.y -= soft * 64.0; }
/// Long grass that no mower reaches, drawn in the plane of the fence: how bright the blade is here, 0 = none.
float blades(vec2 at) {
	float high = 0.08 + soft * (0.05 + 0.34 * smoothstep(0.30, 0.75, textureLod(noise_tex, vec2(at.x * 0.09, 0.71), 0.0).r)); if (at.y > high) return 0.0;
	float fw = max(fwidth(at.x), fwidth(at.y)); float a = 0.0;
	for (int i = 0; i < 3; i++) { float x = at.x / 0.019 + float(i) * 0.37 + (float(i) - 1.0) * at.y * 9.0; float r = fract(sin(floor(x) * 12.99 + float(i) * 4.7) * 4375.5); if (abs(fract(x) - 0.5) < 0.46 * (1.0 - at.y / (high * (0.45 + 0.55 * r)))) a = 0.55 + 0.45 * r; }
	if (fw < 0.010) return a;
	float thin = texture(noise_tex, vec2(at.x * 1.9, at.y * 0.35)).r; return thin > 0.30 + 0.42 * at.y / high ? 0.72 : 0.0;      // far away: uneven tufts that thin out upwards
}
float strand(float x, float each, float half_, float fw) {      // wires across x: farther away fewer and thicker, always a little of the picture
	each *= exp2(max(floor(log2(max(fw, 0.0001) / (each * 0.11))), 0.0)); return (0.5 - abs(fract(x / each) - 0.5)) * each < max(half_, fw * 0.30) ? 1.0 : 0.0;
}
/// Is a wire here? Near by the wires themselves; where they are finer than the picture, a thin even veil that covers as much (cover) instead of ever larger meshes.
bool wires(float near_wires, float fw, float cover, vec2 at) {
	float g = fract(52.9829189 * fract(dot(floor(at), vec2(0.06711056, 0.00583715)))); float g2 = fract(g * 7.13 + 0.37);
	return g2 < smoothstep(0.010, 0.022, fw) ? g < cover : near_wires > 0.5;
}
vec3 metal_paint(float v) { return v < 0.25 ? vec3(0.035, 0.045, 0.04) : v < 0.45 ? vec3(0.030, 0.085, 0.045) : v < 0.60 ? vec3(0.085, 0.045, 0.030) : v < 0.80 ? vec3(0.16, 0.17, 0.175) : vec3(0.060, 0.065, 0.075); }
void fragment() {
	int k = int(UV2.x + 0.001); float v = fract(UV2.x + 0.001);
	vec3 vn = normalize(cross(dFdy(VERTEX), dFdx(VERTEX))); NORMAL = dot(vn, VIEW) < 0.0 ? -vn : vn; SPECULAR = 0.25;
	float n = texture(noise_tex, vec2(UV.x * 0.05, UV.y * 0.1)).r;
	float blade = soft > 0.0 ? blades(UV) : 0.0;
	if (blade > 0.0) {
		ALBEDO = season_ground(vec3(0.105, 0.155, 0.048) * blade * mix(0.45, 1.25, smoothstep(0.0, 0.35, UV.y)) * mix(0.75, 1.2, n), 1.0, 0.0, 0.5); NORMAL = normalize(NORMAL * 0.4 + (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz); ROUGHNESS = 0.9;
	} else if (k == 0) {
		float fw = fwidth(UV.x); float each = 0.13 * exp2(max(floor(log2(max(fw, 0.0001) / 0.024)), 0.0));      // farther away fewer but thicker bars, a steady picture instead of dots
		float x = (0.5 - abs(fract(UV.x / each) - 0.5)) * each;
		bool bar = x < max(0.010, fw * 0.42) || abs(UV.y - 0.15) < 0.025 || abs(UV.y - UV2.y + 0.18) < 0.025 || abs(fract(UV.x / 2.4) - 0.5) > 0.485;
		if (UV.y < 0.12) bar = true;
		if (!bar) discard;
		ALBEDO = metal_paint(v); ROUGHNESS = 0.5; METALLIC = 0.3;
	} else if (k == 5) {      // wire mesh between posts of steel or concrete, some on a low kerb
		float fw = max(fwidth(UV.x), fwidth(UV.y)); bool thick = v > 0.5; float px = (0.5 - abs(fract(UV.x / 2.5) - 0.5)) * 2.5; bool post = px < max(thick ? 0.05 : 0.024, fw * 0.4); bool base_ = v > 0.3 && UV.y < 0.24;
		float up = UV2.y - UV.y; if (up < (post ? 0.0 : 0.06)) discard;
		if (!post && !base_ && !wires(strand(UV.x + UV.y, 0.075, 0.0022, fw * 1.41) + strand(UV.x - UV.y, 0.075, 0.0022, fw * 1.41), fw, 0.20, FRAGCOORD.xy) && abs(up - 0.07) > max(0.004, fw * 0.5)) discard;
		ALBEDO = post && thick || base_ ? vec3(0.27, 0.26, 0.24) * mix(0.75, 1.1, n) : v > 0.15 && v < 0.5 ? vec3(0.045, 0.110, 0.060) : vec3(0.25, 0.25, 0.24); ROUGHNESS = post && thick || base_ ? 0.95 : 0.55;
	} else if (k == 6) {      // panels of welded mesh
		float fw = max(fwidth(UV.x), fwidth(UV.y)); float px = (0.5 - abs(fract(UV.x / 2.5) - 0.5)) * 2.5; bool post = px < max(0.03, fw * 0.4); if (UV.y < 0.13 || !post && UV2.y - UV.y < 0.04) discard;
		if (!post && !wires(strand(UV.x, 0.05, 0.0028, fw) + strand(UV.y, 0.20, 0.0035, fw), fw, 0.24, FRAGCOORD.xy)) discard;
		ALBEDO = v < 0.5 ? vec3(0.028, 0.095, 0.050) : v < 0.75 ? vec3(0.055, 0.062, 0.070) : vec3(0.24, 0.245, 0.24); ROUGHNESS = 0.5;
	} else if (k == 7) {      // slabs of concrete pushed between posts
		float px = (0.5 - abs(fract(UV.x / 2.0) - 0.5)) * 2.0; bool post = px < 0.07; vec4 s = surf(UV / 1.7, 10.0); float joint = 1.0 - smoothstep(0.008, 0.02 + fwidth(UV.y), (0.5 - abs(fract(UV.y / 0.5) - 0.5)) * 0.5);
		ALBEDO = mix(vec3(0.29, 0.28, 0.26), vec3(0.34, 0.32, 0.28), v) * s.rgb * mix(0.68, 1.08, n) * mix(0.72, 1.0, smoothstep(0.1, 0.6, UV.y)) * (post ? 1.12 : 1.0 - 0.45 * joint) * (px > 0.07 && px < 0.09 ? 0.6 : 1.0); ROUGHNESS = 0.95;
	} else if (k == 8) {      // noise barrier: ribbed panels between steel posts
		float px = (0.5 - abs(fract(UV.x / 4.0) - 0.5)) * 4.0; bool post = px < 0.08; float rib = 0.5 + 0.5 * cos(UV.y * TAU / 0.125); rib = mix(0.5, rib, 1.0 - smoothstep(0.02, 0.06, fwidth(UV.y))); vec3 pc = v < 0.35 ? vec3(0.27, 0.30, 0.27) : v < 0.6 ? vec3(0.36, 0.34, 0.28) : v < 0.8 ? vec3(0.17, 0.25, 0.17) : vec3(0.24, 0.16, 0.10);
		ALBEDO = post ? vec3(0.30, 0.31, 0.31) : UV.y < 0.5 ? vec3(0.27, 0.26, 0.24) * mix(0.75, 1.1, n) : pc * mix(0.70, 1.05, rib) * mix(0.82, 1.08, n); ROUGHNESS = 0.8;
	} else if (k == 9) {      // iron bars with a sheet of plastic or tin behind them against curious eyes
		float fw = fwidth(UV.x); float x = (0.5 - abs(fract(UV.x / 0.13) - 0.5)) * 0.13; float up = UV2.y - UV.y; bool bar = x < 0.010 || abs(up - 0.18) < 0.025 || abs(fract(UV.x / 2.8) - 0.5) > 0.488;
		if (up < 0.07 && !bar) discard;
		vec3 sheet = v < 0.30 ? vec3(0.13, 0.27, 0.19) : v < 0.50 ? vec3(0.045, 0.115, 0.060) : v < 0.70 ? vec3(0.27, 0.28, 0.27) : vec3(0.40, 0.36, 0.27);
		ALBEDO = mix(sheet * mix(0.72, 1.08, n), metal_paint(fract(v * 7.3)), bar ? 1.0 - smoothstep(0.02, 0.08, fw) * 0.8 : 0.0); ROUGHNESS = 0.6;
	} else if (k == 10) {      // level louvres of coated steel, new houses
		float fw = fwidth(UV.y); float y = fract(UV.y / 0.115); bool post = abs(fract(UV.x / 2.8) - 0.5) > 0.487; if (UV2.y - UV.y < 0.03 || y > 0.84 && !post && fw < 0.03) discard;
		ALBEDO = (v < 0.65 ? vec3(0.050, 0.054, 0.060) : v < 0.8 ? vec3(0.20, 0.205, 0.21) : vec3(0.16, 0.085, 0.045)) * mix(mix(0.8, 1.2, y), 0.9, smoothstep(0.02, 0.05, fw)); ROUGHNESS = 0.5;
	} else if (k == 11) {      // a row of vines on posts and wires: leaves from May to October, fields.py
		float d = season.x; float fw = max(fwidth(UV.x), fwidth(UV.y)); float px = (0.5 - abs(fract(UV.x / 5.0) - 0.5)) * 5.0; float qx = (0.5 - abs(fract(UV.x / 1.1) - 0.5)) * 1.1; float h = UV2.y; if (UV.y > h) discard;
		bool post = px < max(0.045, fw * 0.4); bool stem = qx < max(0.022, fw * 0.3) && UV.y < 0.75; bool wire = strand(UV.y - 0.02, 0.48, 0.003, fw) > 0.5 && UV.y > 0.6; float grown = smoothstep(105.0, 150.0, d) * (1.0 - smoothstep(300.0, 322.0, d));
		vec3 c = vec3(0.0); float a = 0.0; float edge = smoothstep(0.42, 0.72, UV.y) * (1.0 - smoothstep(h - 0.32, h, UV.y + 0.25 * (texture(noise_tex, vec2(UV.x * 0.21, 0.3)).r - 0.5)));
		for (int i = 0; i < 3; i++) { float r = float(i) * 1.7; vec2 p = mat2(vec2(cos(r), sin(r)), vec2(-sin(r), cos(r))) * (UV + w.xz * 0.13) / 0.52 + vec2(0.31, 0.67) * float(i); vec4 l = texture(leaf_tex, vec3(p, 1.0)); float o = smoothstep(0.25, 0.5, l.a); c = mix(c, l.rgb * vec3(0.86, 0.96, 0.52) * (0.66 + 0.2 * float(i)), o); a = max(a, o); }
		a = mix(a, 0.75 + 0.25 * n, smoothstep(0.012, 0.05, fw)) * edge * grown;
		if (a > 0.42) { c = mix(c, vec3(0.080, 0.125, 0.036), 0.8 * smoothstep(0.012, 0.05, fw)); ALBEDO = mix(c, vec3(0.24, 0.15, 0.03), smoothstep(268.0, 296.0, d) * (0.5 + 0.5 * n)) * mix(0.6, 1.15, smoothstep(0.4, 1.5, UV.y)); ROUGHNESS = 0.8; }
		else if (post) { ALBEDO = vec3(0.23, 0.19, 0.14) * mix(0.75, 1.15, n); ROUGHNESS = 0.9; }
		else if (stem) { ALBEDO = vec3(0.085, 0.06, 0.04); ROUGHNESS = 0.95; }
		else if (wire) { ALBEDO = vec3(0.2); ROUGHNESS = 0.6; }
		else discard;
	} else if (k == 1 && v > 0.1) {      // brick, stone or concrete, with a coping
		bool cap = UV2.y - UV.y < 0.09;
		if (v < 0.25) {
			float row = floor(UV.y / 0.077); vec2 q = vec2(fract(UV.x / 0.26 + 0.5 * mod(row, 2.0)), fract(UV.y / 0.077)); float id = fract(sin(floor(UV.x / 0.26 + 0.5 * mod(row, 2.0)) * 12.99 + row * 78.23) * 43758.5); float fine = 1.0 - smoothstep(0.008, 0.03, fwidth(UV.y));
			float mortar = (1.0 - smoothstep(0.03, 0.06, min(q.x, 1.0 - q.x))) + (1.0 - smoothstep(0.08, 0.16, min(q.y, 1.0 - q.y))); ALBEDO = mix(vec3(0.27, 0.115, 0.070) * mix(0.75, 1.25, mix(0.5, id, fine)), vec3(0.34, 0.32, 0.28), min(mortar, 1.0) * mix(0.3, 0.8, fine)) * mix(0.75, 1.1, n);
		} else if (v < 0.5) { vec4 s = surf(vec2(UV.x * 0.82, UV.y) / 1.6, 6.0); ALBEDO = vec3(0.33, 0.30, 0.24) * s.rgb * mix(0.7, 1.12, n); }
		else { vec4 s = surf(UV / 2.4, 10.0); float joint = 1.0 - smoothstep(0.006, 0.02 + fwidth(UV.x), (0.5 - abs(fract(UV.x / 3.0) - 0.5)) * 3.0); ALBEDO = vec3(0.30, 0.295, 0.28) * s.rgb * mix(0.66, 1.1, n) * (1.0 - 0.4 * joint); }
		if (cap) ALBEDO = vec3(0.33, 0.32, 0.29) * mix(0.8, 1.1, n); ALBEDO *= mix(0.72, 1.0, smoothstep(0.0, 0.5, UV.y)); ROUGHNESS = 0.93;
	} else if (k == 1) {
		vec4 s = surf(vec2(UV.x, UV.y) / 1.9, 10.0); ALBEDO = (v < 0.01 ? vec3(0.36, 0.33, 0.27) : v < 0.045 ? vec3(0.46, 0.42, 0.34) : vec3(0.27, 0.26, 0.24)) * s.rgb * mix(0.7, 1.1, n) * (v > 0.01 && UV2.y - UV.y < 0.07 ? 1.18 : 1.0) * mix(0.7, 1.0, smoothstep(0.0, 0.5, UV.y)); ROUGHNESS = 0.92;
	} else if (k == 4) {
		float y = UV.y - 0.1; bool post = abs(fract(UV.x / 4.0) - 0.5) < 0.014 && y < 0.72;
		if ((y < 0.42 || y > 0.73) && !post) discard;
		ALBEDO = vec3(0.34, 0.35, 0.35) * mix(0.8, 1.1, n) * (y > 0.42 ? 0.72 + 0.28 * abs(sin((y - 0.42) * 20.0)) : 0.8); ROUGHNESS = 0.5; METALLIC = 0.35;
	} else if (k == 3) {
		float x = fract(UV.x / 0.12); float fw = fwidth(UV.x); float id = fract(sin(floor(UV.x / 0.12) * 12.99) * 437.5);
		bool rail = abs(UV.y - 0.35) < 0.04 || abs(UV.y - UV2.y + 0.3) < 0.04;
		if ((x > 0.82 && !rail && fw < 0.06) || UV.y < 0.12 || UV.y > UV2.y - 0.05 * id) discard;
		vec4 s = surf(vec2(UV.y, UV.x) / 1.3, 10.0); ALBEDO = vec3(0.20, 0.115, 0.06) * mix(0.75, 1.25, id) * mix(0.75, 1.15, n) * (x > 0.82 ? 0.5 : 1.0); ROUGHNESS = 0.85;
	} else {
		vec3 leaf = v < 0.40 ? vec3(0.27, 0.34, 0.24) : v < 0.80 ? vec3(0.22, 0.27, 0.17) : vec3(0.20, 0.28, 0.17); vec2 grain = v < 0.40 ? vec2(1.0) : v < 0.80 ? vec2(2.1, 1.25) : vec2(1.15);      // privet, thuja, cherry laurel
		vec3 c = vec3(0.020, 0.036, 0.012); float far = smoothstep(0.008, 0.05, max(fwidth(UV.x), fwidth(UV.y)));      // clipped leaves in five layers, the inner ones darker
		for (int i = 0; i < 5; i++) {
			float a = float(i) * 1.3; vec2 p = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * (UV * grain) / (0.78 - 0.07 * float(i)) + vec2(0.37, 0.61) * float(i); vec4 l = texture(leaf_tex, vec3(p, 1.0));
			c = mix(c, l.rgb * leaf * (0.50 + 0.13 * float(i)), smoothstep(0.25, 0.5, l.a));
		}
		NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(0.0, 0.9 * smoothstep(UV2.y * 0.55, UV2.y, UV.y) - 0.15, 0.0, 0.0)).xyz + (c - vec3(0.06)) * 2.5);      // round shoulders, leaves turned every way
		c.rb = max(c.rb, vec2(0.58, 0.32) * c.g); ALBEDO = mix(c, vec3(0.050, 0.082, 0.028), far * 0.7) * mix(0.7, 1.25, n) * mix(0.55, 1.0, smoothstep(0.0, 0.5, UV.y)); ROUGHNESS = 0.8;
	}
	ALBEDO = snowed(ALBEDO, VERTEX, NORMAL, INV_VIEW_MATRIX, 1.0); WET(0.10) EMISSION += ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX); THING_SKY HAZE
}
