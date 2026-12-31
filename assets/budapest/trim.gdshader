shader_type spatial;
render_mode cull_disabled;
#include "night.gdshaderinc"
#include "surf.gdshaderinc"
// Streamed facade ornament. Instance colour; COLOR.a: 1 stone/plaster, 0.5 painted wood, 0 iron or glass-dark metal
uniform float fade_end = 200.0;
const float ROUGH_MEAN = 0.516;      // of the plaster in surf_a
varying vec3 w; varying float a; varying vec3 col; varying vec3 org;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; org = MODEL_MATRIX[3].xyz; col = COLOR.rgb; a = COLOR.a;  if (FAR_SHADOW) VERTEX = vec3(0.0); }      // mouldings only matter in the first shadow map
void fragment() {
	float d = distance(org, CAMERA_POSITION_WORLD) / fade_end;   // dissolve in and out instead of popping
	if (d > 0.8 && fract(52.98 * fract(dot(FRAGCOORD.xy, vec2(0.0671, 0.00584)))) < (d - 0.8) * 5.0) discard;
	vec3 vn = normalize(cross(dFdy(VERTEX), dFdx(VERTEX))); if (dot(vn, VIEW) < 0.0) vn = -vn; NORMAL = vn; vec3 n = normalize((INV_VIEW_MATRIX * vec4(vn, 0.0)).xyz);
	vec3 t = length(n.xz) < 0.05 ? vec3(1.0, 0.0, 0.0) : normalize(cross(vec3(0.0, 1.0, 0.0), n)); vec3 b = cross(n, t);
	vec2 uv = vec2(dot(w, t), dot(w, b)) / 1.7; float stone = step(0.75, a);
	vec4 s = surf(uv, 10.0); float dirt = texture(noise_tex, vec2(dot(w, t) * 0.4, w.y * 0.06)).r;
	vec3 c = col * mix(vec3(1.0), s.rgb, stone * 0.8) * mix(1.0, mix(0.62, 1.12, dirt), 0.3 + 0.4 * stone);
	c *= 1.0 - 0.22 * stone * clamp(-n.y, 0.0, 1.0);
	ALBEDO = c; ROUGHNESS = mix(mix(0.45, 0.6, step(0.25, a)) + 0.16 * (dirt - 0.5), clamp(0.90 + (s.a - ROUGH_MEAN) * 3.0, 0.62, 1.0), stone); SPECULAR = 0.4; AO = sky_face(w, n); AO_LIGHT_AFFECT = 0.0;
	if (stone > 0.5) NORMAL = normalize((VIEW_MATRIX * vec4(bump(uv, 10.0, n, t, b, 0.6), 0.0)).xyz);
	ALBEDO = snowed(ALBEDO, VERTEX, NORMAL, INV_VIEW_MATRIX, 0.95); WET(0.25) EMISSION += ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX); HAZE
}
