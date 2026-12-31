// Street light at night, from two maps of the ground that night.gd draws round the camera (fine 2 km, coarse 16 km):
// r = light of sodium lamps, g = of LED lamps, b = light times height of the ground there. Every shader adds ALBEDO * lamp_light(...) to EMISSION.
#include "season.gdshaderinc"
#include "mist.gdshaderinc"
uniform sampler2D lamp_near : filter_linear, repeat_disable, hint_default_black;
uniform sampler2D lamp_far : filter_linear, repeat_disable, hint_default_black;
uniform vec4 lamp_rect = vec4(0.0);      // corner of the fine map, 1 / its width, strength of the lamps (0 by day)
uniform vec4 lamp_rect2 = vec4(0.0);     // corner of the coarse map, 1 / its width
// Sky light: how much of the sky houses and crowns hide. A fine map round the camera (nature.gd: houses from skylight.py, crowns laid over them) and a coarse one of
// the whole city, houses only. a = hidden share, r = how high that which hides it rises (51 m = 1). Only sky light: the sun's shadow is separate.
global uniform float shadow_step;      // metres, between the widths of the first and the second shadow map of the sun (main.gd). Things close to the camera belong into the first only
#define SHADOW_PASS (PROJECTION_MATRIX[3][3] > 0.5)
#define FAR_SHADOW (PROJECTION_MATRIX[3][3] > 0.5 && 2.0 / PROJECTION_MATRIX[0][0] > shadow_step)
global uniform sampler2D crown_map : filter_linear, repeat_disable;
global uniform sampler2D crown_land : filter_linear, repeat_disable;      // height of the ground, same place as crown_map
global uniform sampler2D crown_far : filter_linear, repeat_disable;
global uniform vec4 crown_rect;          // corner of the fine map, 1 / its width, strength
global uniform vec4 crown_rect2;         // corner of the coarse map, 1 / its size
vec4 sky_map(vec2 p, bool far) {
	vec2 a = (p - crown_rect.xy) * crown_rect.z; vec2 e = abs(a - 0.5); float k = smoothstep(0.5, 0.42, max(e.x, e.y)); vec4 t = k > 0.0 ? textureLod(crown_map, a, 0.0) : vec4(0.0);
	if (!far) return vec4(t.rgb, t.a * k);
	vec2 b = (p - crown_rect2.xy) * crown_rect2.zw; return k < 1.0 && b == clamp(b, 0.0, 1.0) ? mix(textureLod(crown_far, b, 0.0), t, k) : t;
}
float sky_ground(vec2 p) { return 1.0 - sky_map(p, true).a * crown_rect.w; }
float sky_thing(vec3 w) {
	vec4 t = sky_map(w.xz, false); if (t.a < 0.01) return 1.0;
	float up = w.y - textureLod(crown_land, (w.xz - crown_rect.xy) * crown_rect.z, 0.0).r; return 1.0 - t.a * crown_rect.w * (1.0 - smoothstep(0.1, 1.2, up / max(t.r * 51.0, 4.0)));
}
float sky_wall(vec3 w, vec3 n, float up) {      // what the wall itself hides does not count: it looks away from it
	vec4 t = sky_map(w.xz + n.xz * 3.0, true); return 1.0 - clamp((t.a - 0.30) / 0.70, 0.0, 1.0) * crown_rect.w * (1.0 - clamp(up / max(t.r * 51.0, 4.0), 0.0, 1.0));
}
float sky_face(vec3 w, vec3 n) {      // sky_wall for parts that do not know their height over the street: landmarks, mouldings
	vec4 t = sky_map(w.xz + n.xz * 3.0, false); float up = w.y - textureLod(crown_land, (w.xz - crown_rect.xy) * crown_rect.z, 0.0).r;
	return 1.0 - clamp((t.a - 0.30) / 0.70, 0.0, 1.0) * crown_rect.w * (1.0 - clamp(up / max(t.r * 51.0, 4.0), 0.0, 1.0)) * smoothstep(0.75, 0.45, abs(n.y));
}
#define GROUND_SKY AO = sky_ground((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xz); AO_LIGHT_AFFECT = 0.0;
#define THING_SKY AO = sky_thing((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz); AO_LIGHT_AFFECT = 0.0;
const vec3 SODIUM = vec3(1.0, 0.50, 0.135);
const vec3 LED = vec3(1.0, 0.80, 0.55);
vec4 lamp_map(vec2 p) {
	vec2 a = (p - lamp_rect.xy) * lamp_rect.z; vec2 e = abs(a - 0.5); float k = smoothstep(0.5, 0.46, max(e.x, e.y));
	vec4 t = k > 0.0 ? textureLod(lamp_near, a, 0.0) : vec4(0.0);
	return k < 1.0 ? mix(textureLod(lamp_far, (p - lamp_rect2.xy) * lamp_rect2.z, 0.0), t, k) : t;
}
vec3 lamp_light(vec3 vertex, vec3 normal, mat4 inv_view) {      // place and normal as the camera sees them
	if (lamp_rect.w < 0.01) return vec3(0.0);
	vec3 w = (inv_view * vec4(vertex, 1.0)).xyz; vec3 n = mat3(inv_view) * normal;
	vec4 t = lamp_map(w.xz + n.xz * 3.0); float s = t.r + t.g; if (s < 0.0004) return vec3(0.0);      // walls are lit from the street, not from behind
	float h = w.y - t.b / s; float up = max(h - 4.5, 0.0) / 5.5; float v = smoothstep(-5.0, -1.5, h) / (1.0 + up * up) * (1.0 - max(n.y, 0.0) * smoothstep(4.0, 8.0, h));      // roofs above the lamps stay dark
	return (SODIUM * t.r + LED * t.g) * v * mix(0.30, 1.0, max(n.y, 0.0)) * mix(1.0, 0.45, max(-n.y, 0.0)) * lamp_rect.w;
}
// lamps mirrored in a wet street: long upright streaks, as on the river; wide = how rough it is
vec3 lamp_mirror(vec3 eye, vec3 at, float wide, float grain) {
	vec2 h = at.xz - eye.xz; float far = max(length(h), 0.5); h /= far; float t = max(eye.y - at.y, 0.3) / far; vec3 sum = vec3(0.0); if (far > 260.0) return sum;
	for (int i = 0; i < 8; i++) {
		float s = 3.0 * pow(1.55, float(i) + grain); vec4 m = lamp_map(at.xz + h * s); float k = m.r + m.g; if (k < 0.02) continue;
		float e = (7.5 / s - t) / (wide + 0.12 * t + 1.2 / s); sum += (SODIUM * m.r + LED * m.g) * k * k * exp(-e * e) * 0.32;
	}
	float c = clamp(t / sqrt(1.0 + t * t), 0.0, 1.0); return sum * (0.03 + 0.97 * pow(1.0 - c, 4.0)) * (1.0 - smoothstep(180.0, 260.0, far));
}
