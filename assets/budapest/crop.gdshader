shader_type spatial;
render_mode cull_disabled;
#include "night.gdshaderinc"
// Standing crops near the camera (nature.gd). INSTANCE_CUSTOM: random, random, kind, 1 = a clump that stands for many plants farther away. COLOR.r: 0 leaf and stalk, 0.5 petals or tassel, 1 disc of a sunflower.
// kinds: 0 maize, 1 sunflower, 2 reed. They grow and dry with the date (season.x).
uniform float reach = 42.0;
varying float t; varying float part; varying float dry; varying vec2 r; varying flat float kind; varying flat float far_off; varying float along;
void vertex() {
	kind = INSTANCE_CUSTOM.z; float clump = INSTANCE_CUSTOM.w; float d = season.x + (INSTANCE_CUSTOM.x - 0.5) * 9.0; r = INSTANCE_CUSTOM.xy; t = UV.y; part = COLOR.r; far_off = clump; along = UV.x;
	float grown = kind < 0.5 ? smoothstep(122.0, 196.0, d) * (1.0 - step(280.0, season.x)) : kind < 1.5 ? smoothstep(112.0, 182.0, d) * (1.0 - step(264.0, season.x)) : 1.0;
	dry = kind < 0.5 ? smoothstep(232.0, 274.0, d) : kind < 1.5 ? smoothstep(218.0, 246.0, d) : max(smoothstep(285.0, 320.0, d), 1.0 - smoothstep(100.0, 145.0, d));
	vec3 o = MODEL_MATRIX[3].xyz; float far = distance(o.xz, CAMERA_POSITION_WORLD.xz); grown *= clump > 0.5 ? smoothstep(reach * 0.66, reach * 0.84, far) * (1.0 - smoothstep(145.0, 168.0, far)) : 1.0 - smoothstep(reach * 0.78, reach * 0.98, far);
	if (clump > 0.5 && kind > 0.5 && kind < 1.5) VERTEX.y *= 0.78;
	if (clump > 0.5 && kind > 1.5) VERTEX.y *= 1.12;
	VERTEX *= vec3(mix(0.6, 1.0, grown), grown, mix(0.6, 1.0, grown)) * step(0.02, grown);
	VERTEX.xz += t * t * 0.07 * vec2(sin(TIME * 1.6 + o.x * 0.35 + o.z * 0.2), 0.5 * sin(TIME * 1.3 + o.z * 0.4)); NORMAL = normalize(vec3(NORMAL.x * 0.5, 1.0, NORMAL.z * 0.5));
}
void fragment() {
	float shade = 1.0; float head = part;
	if (far_off > 0.5) {      // plants cut out of a sheet: a pointed top of its own height for each, gaps between them higher up
		float u = along * (kind > 1.5 ? 26.0 : 13.0) + r.x * 40.0; float n = fract(sin(floor(u) * 12.9898 + r.y * 7.0) * 43758.5453); float w = abs(fract(u) - 0.5) * 2.0; float top = 0.74 + 0.26 * n;
		float wide = kind > 0.5 && kind < 1.5 ? mix(1.0, 0.45, smoothstep(0.55, 0.8, t)) : 1.02 - pow(clamp(t / top, 0.0, 1.0), 3.0) * 0.9;
		if (t > top || w > wide && t > 0.25) discard;
		shade = mix(1.12, 0.62, w) * (0.8 + 0.4 * n) * (0.86 + 0.28 * fract(sin(floor(u * 2.0) + floor(t * 9.0) * 57.0) * 437.5)) * (kind < 0.5 ? 1.25 : 1.0); if (kind < 1.5 && t > top - (kind > 0.5 ? 0.11 : 0.10)) head = 0.5; else if (kind > 1.5 && t > top - 0.09) head = 0.5;
	}
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz + NORMAL * 0.6); vec3 leaf = kind > 1.5 ? mix(vec3(0.075, 0.115, 0.035), vec3(0.15, 0.19, 0.07), r.x) : mix(vec3(0.045, 0.095, 0.020), vec3(0.085, 0.150, 0.035), r.x);
	vec3 straw = kind > 1.5 ? vec3(0.36, 0.29, 0.17) : kind > 0.5 ? vec3(0.13, 0.10, 0.055) : vec3(0.33, 0.25, 0.11); vec3 c = mix(leaf, straw, dry * (0.75 + 0.25 * r.y));
	if (head > 0.75) c = mix(vec3(0.10, 0.07, 0.02), vec3(0.035, 0.025, 0.018), dry); else if (head > 0.25) c = kind > 0.5 && kind < 1.5 ? mix(mix(leaf, vec3(0.75, 0.42, 0.02), smoothstep(178.0, 189.0, season.x + (r.y - 0.5) * 6.0)), vec3(0.12, 0.08, 0.03), dry) : kind > 1.5 ? vec3(0.21, 0.145, 0.09) : mix(vec3(0.34, 0.27, 0.12), vec3(0.26, 0.19, 0.10), dry);
	c *= mix(0.42, 1.08, smoothstep(0.0, 0.8, t)) * shade; c = mix(c, vec3(0.74, 0.78, 0.84), season.y * t * 0.5); ALBEDO = c; ROUGHNESS = 0.9; SPECULAR = kind > 1.5 ? 0.03 : 0.12; BACKLIGHT = vec3(0.05, 0.08, 0.02) * t * (1.0 - dry); EMISSION += ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX); GROUND_SKY HAZE
}
