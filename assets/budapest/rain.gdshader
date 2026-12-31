shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, shadows_disabled, unshaded;
// Rain or snow round the camera: every drop falls through a box that goes along with the eye. INSTANCE_CUSTOM = its place in the box and a number by lot
#include "night.gdshaderinc"
uniform float snow = 0.0; uniform float amount = 1.0; uniform vec3 wind = vec3(1.2, 0.0, 0.6); uniform vec3 light = vec3(0.5); uniform vec3 eye;
const vec3 BOX = vec3(34.0, 20.0, 34.0);
varying float fade; varying vec3 at;
void vertex() {
	float lot = INSTANCE_CUSTOM.w; vec3 v = snow > 0.5 ? vec3(wind.x * 0.8, -1.1 - 0.5 * lot, wind.z * 0.8) : vec3(wind.x, -8.5 - 2.0 * lot, wind.z);
	vec3 p = INSTANCE_CUSTOM.xyz * BOX + v * TIME; if (snow > 0.5) p.xz += vec2(sin(TIME * 1.1 + lot * 40.0), cos(TIME * 0.9 + lot * 70.0)) * 0.35;
	p = eye + mod(p - eye, BOX) - BOX * 0.5; at = p; vec3 to = eye - p; float d = length(to); vec3 along = snow > 0.5 ? normalize(cross(to, vec3(0.31, 0.2, 0.9))) : normalize(v); vec3 side = normalize(cross(along, to));
	vec2 size = snow > 0.5 ? vec2(0.014 + 0.014 * lot) * (1.0 + d * 0.06) : vec2(0.0042 + 0.0009 * d, 0.24 + 0.14 * lot);
	fade = smoothstep(0.6, 1.8, d) * (1.0 - smoothstep(9.0, 16.0, d)) * step(fract(lot * 13.7), amount);
	VERTEX = fade > 0.0 ? (VIEW_MATRIX * vec4(p + side * VERTEX.x * 2.0 * size.x + along * VERTEX.y * 2.0 * size.y, 1.0)).xyz : vec3(0.0); POSITION = PROJECTION_MATRIX * vec4(VERTEX, 1.0);
}
void fragment() {
	float r = snow > 0.5 ? smoothstep(0.5, 0.2, length(UV - 0.5)) : (1.0 - abs(UV.x - 0.5) * 2.0) * smoothstep(0.0, 0.3, UV.y) * smoothstep(1.0, 0.7, UV.y);
	vec4 m = lamp_rect.w > 0.01 ? lamp_map(at.xz) : vec4(0.0); ALBEDO = light + (SODIUM * m.r + LED * m.g) * lamp_rect.w * 0.25; ALPHA = r * fade * (snow > 0.5 ? 0.95 : 0.40);
}
