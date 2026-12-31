shader_type spatial;
render_mode cull_disabled;
#include "night.gdshaderinc"
#include "surf.gdshaderinc"
uniform float night = 0.0;
const float ROUGH_MEAN = 0.516;      // of the plaster in surf_a
varying vec3 w;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 vn = normalize(cross(dFdy(VERTEX), dFdx(VERTEX))); if (dot(vn, VIEW) < 0.0) vn = -vn;
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(vn, 0.0)).xyz);
	vec3 t = length(n.xz) < 0.02 ? vec3(1.0, 0.0, 0.0) : normalize(cross(vec3(0.0, 1.0, 0.0), n)); vec3 b = cross(n, t);
	vec2 uv = vec2(dot(w, t), dot(w, b));
	float lum = dot(COLOR.rgb, vec3(0.333)); float warm = COLOR.r - COLOR.b;
	float stone = smoothstep(0.02, 0.06, warm) * smoothstep(0.12, 0.2, lum);   // limestone; painted steel stays smooth
	bool through = COLOR.a > 0.17 && COLOR.a < 0.2; bool home = COLOR.a < 0.1 || through; if (home) stone = 0.0;      // houses of Kissvabhegy: render, wood and metal, no floodlight
	vec4 s = surf(uv / 2.2, 10.0); float drip = texture(noise_tex, vec2(uv.x * 0.3, uv.y * 0.035)).r;
	vec3 c = COLOR.rgb * mix(vec3(1.0), s.rgb, stone * 0.9) * mix(1.0, mix(0.62, 1.15, drip), 0.35 + 0.5 * stone);
	float row = uv.y / 0.55; float fw = max(fwidth(row), fwidth(uv.x)); float jf = (1.0 - smoothstep(0.1, 0.5, fw)) * stone * step(abs(n.y), 0.5);
	float jx = fract(uv.x / 1.1 + 0.5 * mod(floor(row), 2.0)); float j = max(1.0 - smoothstep(0.02, 0.05, min(fract(row), 1.0 - fract(row))), 1.0 - smoothstep(0.01, 0.025, min(jx, 1.0 - jx)));
	c *= 1.0 - 0.35 * j * jf;
	float skin = home ? smoothstep(0.30, 0.45, lum) * step(abs(n.y), 0.5) : 0.0; vec4 pl = surf(uv / 1.7, 10.0); c *= mix(vec3(1.0), pl.rgb, 0.6 * skin);      // rendered house walls
	float worn = mix(0.50, 0.72, drip); worn = mix(worn, 0.84, smoothstep(0.25, 0.5, n.y));      // paint and metal: streaks of rain and soot, dust on what lies flat
	ALBEDO = c; ROUGHNESS = mix(worn, clamp(0.90 + (s.a - ROUGH_MEAN) * 3.0, 0.62, 1.0), max(stone, skin)); SPECULAR = 0.4; AO_LIGHT_AFFECT = 0.0; if (COLOR.a < 0.1 || COLOR.a > 0.2) AO = sky_face(w, n);
	NORMAL = normalize((VIEW_MATRIX * vec4(bump(uv / (home ? 1.7 : 2.2), 10.0, n, t, b, 0.7 * max(stone, skin)), 0.0)).xyz);
	vec3 flood = vec3(1.0, 0.66, 0.29); bool liberty = abs(w.x + 7.0) < 190.0 && abs(w.z - 1311.0) < 150.0 && COLOR.a > 0.9;      // its green paint is no glass
	if (COLOR.a > 0.9 && night > 0.0) flood = liberty ? vec3(0.95, 1.0, 0.72) * 6.0 : abs(w.x + 860.0) < 230.0 && abs(w.z + 165.0) < 110.0 ? vec3(1.0, 0.90, 0.72) : abs(w.x + 330.0) < 260.0 && abs(w.z - 770.0) < 190.0 ? vec3(0.86, 0.92, 1.0) * 0.55 : flood;      // Liberty Bridge greenish, Chain Bridge and Elisabeth Bridge white
	bool pane_ = COLOR.a > 0.20 && COLOR.a < 0.24; bool sign_ = COLOR.a > 0.24 && COLOR.a < 0.28; bool plain = COLOR.a > 0.20 && COLOR.a < 0.35;      // bigshops.py: glass, lit sign, and what no floodlight shines on
	EMISSION = COLOR.rgb * flood * night * (home || plain ? 0.0 : 0.27) * smoothstep(7.0, 16.0, w.y) * (COLOR.a > 0.9 ? 1.0 : COLOR.a * clamp(0.55 - 0.45 * n.y + 0.30 * n.x + 0.15 * n.z, 0.12, 1.0) * mix(0.55, 1.2, drip));   // floodlit bridges; churches and public buildings (alpha < 1) softer, lit from below
	if (pane_) {      // shop floors behind the glass: storeys with rows of lamps, darker bays between
		float fl = w.y / 4.6; vec2 q = vec2(floor(uv.x / 3.2), floor(fl)); float h = fract(sin(dot(q, vec2(12.9, 78.2))) * 4375.5); float fine = 1.0 - smoothstep(0.03, 0.12, fwidth(fl)); float lamps = smoothstep(0.72, 0.80, fract(fl)) * (1.0 - smoothstep(0.84, 0.92, fract(fl))) * step(0.35, fract(uv.x / 1.6));
		ROUGHNESS = 0.10; SPECULAR = 0.7; EMISSION = vec3(1.0, 0.76, 0.48) * night * (0.06 + 0.15 * h + 0.42 * mix(0.05, lamps, fine)); }
	else if (sign_) { ROUGHNESS = 0.4; EMISSION = COLOR.rgb * 0.95 * night; }
	else if (through) { bool lamp = lum > 0.85; ROUGHNESS = 0.8; EMISSION = lamp ? vec3(1.0, 0.92, 0.78) * mix(0.35, 1.0, night) : c * vec3(1.0, 0.86, 0.66) * 0.16 * night; }      // passages.py: lamps burn at night
	else if (COLOR.a > 0.1 && COLOR.a < 0.2) { bool lamp = lum > 0.85; ROUGHNESS = 0.55; EMISSION = lamp ? vec3(1.0, 0.95, 0.86) * mix(1.6, 1.0, night) : c * vec3(1.0, 0.94, 0.84) * mix(0.30, 0.13, night); }      // below the street, subways.py: light of its own at any hour
	else if (COLOR.r < 0.03 && COLOR.g > COLOR.r * 2.2 && !liberty) { ROUGHNESS = 0.1; if (home) { ROUGHNESS = 0.06; SPECULAR = 0.8; vec3 r = floor(vec3(w.x, w.y + 0.4, w.z) / vec3(3.4, 3.0, 3.4)); EMISSION = vec3(1.0, 0.70, 0.40) * night * 0.9 * step(0.60, fract(sin(dot(r, vec3(12.9, 4.1, 78.2))) * 4375.5)); float cur = fract(sin(dot(r, vec3(4.7, 31.3, 9.1))) * 9137.3); ALBEDO = mix(vec3(0.035, 0.05, 0.06), cur > 0.8 ? vec3(0.30, 0.28, 0.24) : vec3(0.10, 0.13, 0.15), smoothstep(0.35, 0.9, cur)); } else if (COLOR.a < 0.9) { vec3 ey = normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz); vec3 rf = reflect(-ey, n); float fr = 0.08 + 0.92 * pow(1.0 - abs(dot(n, ey)), 4.0); float pane = fract(sin(dot(floor(vec2(uv.x / 1.4, w.y / 1.7)), vec2(12.9, 78.2))) * 4375.5);      // churches and public buildings: the panes mirror sky and street
		vec3 sky = mix(vec3(0.42, 0.50, 0.58), vec3(0.13, 0.24, 0.42), clamp(rf.y * 1.8, 0.0, 1.0)); sky = mix(vec3(0.10, 0.095, 0.085), sky, smoothstep(-0.10, 0.06, rf.y)); ALBEDO = mix(vec3(0.022, 0.032, 0.040), sky, (0.24 + 0.16 * pane) + 0.5 * fr); ROUGHNESS = 0.12; SPECULAR = 0.6; NORMAL = vn; EMISSION = vec3(1.0, 0.62, 0.30) * night * 0.10 * (0.4 + fract(sin(floor(w.y / 5.0) * 4.1 + floor(uv.x / 4.7) * 12.9) * 4375.5)); } else EMISSION = vec3(1.0, 0.70, 0.38) * night * (0.25 + 1.1 * step(0.35, fract(sin(floor(uv.x / 2.6) * 12.9 + floor(w.y / 2.7) * 4.1) * 4375.5))); }      // cabin windows of moored ships
	if (COLOR.a > 0.59 && COLOR.a < 0.69) {      // natural bank of the river: by the height over the water silt, stones, mud and grass, with ragged borders; a beach (0.66) is pebbles higher up
		bool beach = COLOR.a > 0.64; float n1 = texture(noise_tex, w.xz * 0.11).r; float n2 = texture(noise_tex, w.xz * 0.023 + 0.4).r; float h = w.y + (n1 - 0.5) * 1.3 + (n2 - 0.5) * 1.1; vec4 gr = surf2(w.xz / 2.6, 7.0); vec4 so = surf2(w.xz / 2.2, 5.0);
		vec3 turf = season_ground(vec3(0.128, 0.178, 0.056) * mix(vec3(1.0), gr.rgb, 0.9) * mix(0.70, 1.20, n1), 1.0, 0.0, n2); vec3 mud = vec3(0.150, 0.125, 0.088) * so.rgb * mix(0.8, 1.15, n2); vec3 stones = vec3(0.225, 0.215, 0.190) * mix(vec3(1.0), so.rgb, 1.2) * mix(0.75, 1.15, n1);
		vec3 g = beach ? mix(stones, turf, smoothstep(2.6, 3.4, h)) : mix(mix(stones, mud, smoothstep(0.55, 1.10, h)), turf, smoothstep(1.05, 1.70, h)); g *= mix(0.42, 1.0, smoothstep(0.05, 0.40, w.y + (n1 - 0.5) * 0.3));      // wet at the edge
		ALBEDO = g; ROUGHNESS = mix(0.55, 0.95, smoothstep(0.05, 0.40, w.y)); SPECULAR = 0.3; EMISSION = vec3(0.0); NORMAL = normalize((VIEW_MATRIX * vec4(bump(w.xz / 2.4, 5.0, n, t, b, 0.8), 0.0)).xyz);
	}
	ALBEDO = snowed(ALBEDO, VERTEX, NORMAL, INV_VIEW_MATRIX, COLOR.a > 0.1 && COLOR.a < 0.2 ? 0.0 : 0.95); WET(0.12) EMISSION += ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX); HAZE
}
