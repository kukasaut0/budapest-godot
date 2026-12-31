shader_type spatial;
render_mode cull_disabled;
// A model with photographs on it, made by tools/hybrid/skin.py. UV2.x: 0 the photograph at UV, 1 a repeated piece of wall, 2 of roof, 3 glass, 4 the colour alone
#include "night.gdshaderinc"
#include "surf.gdshaderinc"
uniform float night = 0.0;
uniform float gain = 1.45;      // by day: a photographed wall, windows and all, averages darker than its neighbours
uniform sampler2D sheet : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 wall_rect;
uniform vec4 roof_rect;
uniform float texel = 0.000244;
varying vec3 w;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 vn = normalize(cross(dFdy(VERTEX), dFdx(VERTEX))); if (dot(vn, VIEW) < 0.0) vn = -vn;
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(vn, 0.0)).xyz);
	int mode = int(UV2.x + 0.5); vec3 c = COLOR.rgb; float rough = 0.88;
	if (mode == 0) c *= texture(sheet, UV).rgb;
	else if (mode < 3) {
		vec4 r = mode == 1 ? wall_rect : roof_rect; vec2 half_texel = vec2(0.5 * texel);
		c *= textureGrad(sheet, clamp(r.xy + fract(UV) * r.zw, r.xy + half_texel, r.xy + r.zw - half_texel), dFdx(UV) * r.zw, dFdy(UV) * r.zw).rgb;
	} else if (mode == 3) rough = 0.12;
	float lift = mode == 3 ? 1.0 : mix(gain, 1.0, night); c *= lift;
	ALBEDO = c; ROUGHNESS = rough; SPECULAR = 0.4; AO_LIGHT_AFFECT = 0.0; AO = sky_face(w, n); NORMAL = vn;
	// floodlit from below, sides lit unlike, as props.gdshader does it
	float drip = texture(noise_tex, vec2(dot(w.xz, vec2(0.21, 0.19)), w.y * 0.035)).r;
	EMISSION = c * vec3(1.0, 0.66, 0.29) * night * 0.27 * clamp(0.62 - 0.40 * n.y + 0.25 * n.x + 0.12 * n.z, 0.2, 1.0) * mix(0.6, 1.0, smoothstep(6.0, 16.0, w.y)) * mix(0.55, 1.2, drip);
	if (mode == 3) EMISSION = vec3(1.0, 0.70, 0.38) * night * 0.25;
	ALBEDO = snowed(ALBEDO, VERTEX, NORMAL, INV_VIEW_MATRIX, 0.95); WET(0.12) EMISSION += ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX); HAZE
}
