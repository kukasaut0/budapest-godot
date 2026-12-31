shader_type spatial;
render_mode cull_disabled;
#include "night.gdshaderinc"
// Plants of a flower bed (flowerbeds.py, prop_kit.gd "blooms"). INSTANCE_CUSTOM.w: its eighth is the colour, the rest chance. UV.x: 0 leaf, 1 petal, 2 heart; UV.y: height, 0 to 1.
// Planted as in the parks of the city: tulips and pansies from late March to the end of May, begonias, marigolds, petunias and salvias from June to October; bare soil in winter.
const vec3 SPRING[8] = { vec3(0.33, 0.012, 0.012), vec3(0.42, 0.13, 0.17), vec3(0.48, 0.47, 0.42), vec3(0.42, 0.12, 0.010), vec3(0.50, 0.33, 0.015), vec3(0.075, 0.075, 0.28), vec3(0.11, 0.030, 0.20), vec3(0.13, 0.008, 0.018) };
const vec3 SUMMER[8] = { vec3(0.32, 0.012, 0.018), vec3(0.40, 0.11, 0.17), vec3(0.49, 0.48, 0.44), vec3(0.44, 0.13, 0.008), vec3(0.50, 0.32, 0.015), vec3(0.16, 0.15, 0.34), vec3(0.36, 0.020, 0.010), vec3(0.28, 0.024, 0.16) };
varying float part; varying float t; varying flat vec3 petal; varying flat float chance;
void vertex() {
	int which = int(INSTANCE_CUSTOM.w * 7.999); chance = fract(INSTANCE_CUSTOM.w * 8.0); part = UV.x; t = UV.y; float d = season.x + (chance - 0.5) * 6.0; bool spring = d < 150.0;
	float grown = spring ? smoothstep(76.0, 108.0, d) : smoothstep(150.0, 186.0, d); float there = d > 80.0 && d < 302.0 ? 1.0 : 0.0; float open_ = spring ? smoothstep(96.0, 108.0, d) : smoothstep(156.0, 172.0, d);
	petal = spring ? SPRING[which] : SUMMER[which]; bool tulip = spring && (which == 0 || which == 3 || which == 4 || which == 7);
	VERTEX *= there * vec3(mix(0.5, 1.0, grown), mix(0.4, 1.0, grown) * (tulip ? 1.45 : 1.0), mix(0.5, 1.0, grown)); petal = mix(vec3(0.06, 0.11, 0.025), petal, open_);
	vec3 o = MODEL_MATRIX[3].xyz; VERTEX.xz += t * t * 0.010 * vec2(sin(TIME * 2.1 + o.x * 1.7), sin(TIME * 1.7 + o.z * 1.9)); NORMAL = normalize(vec3(NORMAL.x * 0.6, 1.0, NORMAL.z * 0.6));
}
void fragment() {
	vec3 c = part > 1.5 ? mix(petal * 0.45, vec3(0.50, 0.32, 0.03), 0.6) : part > 0.5 ? petal * mix(0.75, 1.1, chance) : mix(vec3(0.040, 0.085, 0.020), vec3(0.075, 0.125, 0.032), chance) * mix(0.45, 1.15, t);
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz + NORMAL * 0.6); ALBEDO = mix(c, vec3(0.74, 0.78, 0.84), season.y * t * 0.5); ROUGHNESS = 0.8; SPECULAR = 0.2; BACKLIGHT = (part > 0.5 ? petal * 0.3 : vec3(0.04, 0.07, 0.015)) * t;
	EMISSION += ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX); GROUND_SKY HAZE
}
