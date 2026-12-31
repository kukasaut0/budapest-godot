shader_type spatial;
render_mode cull_disabled;
#include "night.gdshaderinc"
// Buildings beyond the mapped square: a plain block with a tiled or flat roof and painted windows.
uniform bool block = false;      // true: baked outlines (seed in COLOR.r, tiled roof in COLOR.g), false: one shared model per house (seed and roof in the instance data)
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform float night = 0.0;
varying vec3 w; varying float base; varying vec2 info;      // seed, pitched
void vertex() {
	info = block ? vec2(COLOR.r, COLOR.g) : vec2(INSTANCE_CUSTOM.x, INSTANCE_CUSTOM.y);
	if (!block && VERTEX.y > 1.5) VERTEX.y = 1.0 + info.y;      // the ridge
	w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; base = block ? 0.0 : MODEL_MATRIX[3].y;
}
float h1(float a) { return fract(sin(a * 91.7) * 4375.85); }
void fragment() {
	vec3 vn = normalize(cross(dFdy(VERTEX), dFdx(VERTEX))); if (dot(vn, VIEW) < 0.0) vn = -vn; NORMAL = vn;
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(vn, 0.0)).xyz); float s = info.x; float r = h1(s + 0.31); float d = texture(noise_tex, w.xz * 0.03 + w.y * 0.02).r;
	vec3 wall = r < 0.30 ? vec3(0.62, 0.57, 0.47) : (r < 0.52 ? vec3(0.60, 0.50, 0.34) : (r < 0.72 ? vec3(0.55, 0.54, 0.51) : (r < 0.86 ? vec3(0.66, 0.64, 0.60) : vec3(0.50, 0.38, 0.30))));
	vec3 tile = mix(vec3(0.30, 0.125, 0.075), vec3(0.20, 0.115, 0.085), h1(s + 0.77)); vec3 flat_c = mix(vec3(0.20, 0.195, 0.185), vec3(0.34, 0.33, 0.31), h1(s + 0.55));
	vec3 col; EMISSION = vec3(0.0); ROUGHNESS = 0.9; SPECULAR = 0.2;
	if (abs(n.y) > 0.25) col = (info.y > 0.01 ? tile : flat_c) * (0.8 + 0.4 * d);
	else {
		vec3 t = normalize(cross(vec3(0.0, 1.0, 0.0), n)); vec2 uv = vec2(dot(w, t) / 2.7, (w.y - base) / 3.0); vec2 f = fract(uv); vec2 c = floor(uv);
		float fw = max(fwidth(uv.x), fwidth(uv.y)); float near = 1.0 - smoothstep(0.25, 0.8, fw);
		float win = step(0.30, f.x) * step(f.x, 0.72) * step(0.28, f.y) * step(f.y, 0.80); win = mix(0.22, win, near);
		col = mix(wall * (0.82 + 0.3 * d), vec3(0.055, 0.065, 0.075), win * 0.72); ROUGHNESS = mix(0.9, 0.25, win * near);
		float lit = step(0.62, h1(c.x * 3.1 + c.y * 7.7 + floor(s * 97.0))); EMISSION = vec3(1.0, 0.58, 0.25) * night * win * mix(0.3, lit, near) * 0.16;
	}
	ALBEDO = col;
	ALBEDO = snowed(ALBEDO, VERTEX, NORMAL, INV_VIEW_MATRIX, 1.0); WET(0.34) EMISSION += ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX); HAZE
}
