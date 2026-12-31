shader_type spatial;
// Land beyond the mapped area: woods, fields and built-up patches from a cover picture, all averaged by distance.
#include "season.gdshaderinc"
#include "mist.gdshaderinc"
uniform sampler2D cover : filter_linear_mipmap, repeat_disable;
uniform sampler2D shore_tex : filter_linear_mipmap, repeat_disable;
uniform sampler2D noise_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 shore_rect;
uniform vec4 known;      // inside it outskirts.py knows the real houses
varying vec3 w; varying vec3 wn;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = NORMAL; }
float h21(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void fragment() {
	vec4 c = texture(cover, w.xz / 50400.0 + 0.5); vec2 q = max(known.xy - w.xz, w.xz - known.xy - known.zw); float out_m = max(q.x, q.y);
	vec2 uv = (w.xz - shore_rect.xy) / shore_rect.zw; bool near = all(greaterThan(uv, vec2(0.0))) && all(lessThan(uv, vec2(1.0)));
	if ((near ? 1.0 - textureLod(shore_tex, uv, 0.0).r : c.b) > 0.5) discard;      // the Danube shows through
	float n = texture(noise_tex, w.xz * 0.0021).r; float n2 = texture(noise_tex, w.xz * 0.017).r; float px = length(fwidth(w.xz));
	vec2 f = mat2(vec2(0.94, 0.34), vec2(-0.34, 0.94)) * w.xz + (n - 0.5) * 260.0; vec2 cell = floor(f / vec2(420.0, 170.0)); float r = h21(cell);
	vec3 field = r < 0.4 ? vec3(0.150, 0.185, 0.070) : (r < 0.72 ? vec3(0.225, 0.205, 0.105) : vec3(0.170, 0.140, 0.090)); field *= 0.85 + 0.3 * h21(cell + 9.0);
	vec3 wood = mix(vec3(0.030, 0.052, 0.018), vec3(0.058, 0.082, 0.028), n2);
	float turn = smoothstep(272.0, 300.0, season.x) * (1.0 - smoothstep(304.0, 340.0, season.x)); float bare = max(smoothstep(300.0, 340.0, season.x), 1.0 - smoothstep(88.0, 122.0, season.x));      // the woods over the year
	wood = mix(mix(wood, mix(vec3(0.115, 0.070, 0.022), vec3(0.150, 0.100, 0.024), n2), turn), mix(vec3(0.058, 0.047, 0.036), vec3(0.084, 0.070, 0.054), n2), bare); field = mix(field, season_ground(field, 1.0, 0.0, 0.5), step(0.0, 1.0 - r));
	// built-up land: gardens and paving where outskirts.py puts real houses, painted roofs only beyond them
	float n3 = texture(noise_tex, w.xz * 0.061).r; vec3 yard = mix(vec3(0.085, 0.105, 0.045), vec3(0.150, 0.142, 0.125), smoothstep(0.42, 0.62, n2 * 0.5 + n3 * 0.5));
	vec2 rq = mat2(vec2(0.88, 0.47), vec2(-0.47, 0.88)) * w.xz / vec2(17.0, 21.0); vec2 b = floor(rq); vec2 bf = fract(rq); float hb = h21(b); vec3 roof = hb < 0.62 ? mix(vec3(0.24, 0.115, 0.075), vec3(0.17, 0.11, 0.085), h21(b + 3.0)) : vec3(0.24, 0.23, 0.215);
	float house = step(0.18, bf.x) * step(0.22, bf.y) * step(hb, 0.72); float far_t = smoothstep(-100.0, 100.0, out_m); float fine = 1.0 - smoothstep(0.25, 1.1, px / 17.0);
	vec3 town = mix(yard, mix(mix(yard, vec3(0.185, 0.145, 0.105), 0.55), mix(yard, roof, house), fine), far_t) * (0.8 + 0.4 * n2);
	town = mix(town, vec3(0.20, 0.195, 0.185) * (0.75 + 0.5 * n3), smoothstep(0.72, 0.95, c.g));      // industry and rail
	vec3 col = mix(field, town, smoothstep(0.25, 0.5, c.g)); col = mix(col, wood, smoothstep(0.3, 0.6, c.r));
	col = mix(col, vec3(0.115, 0.115, 0.12), smoothstep(0.15, 0.6, c.a) * 0.85); col = mix(col, vec3(0.045, 0.065, 0.070), smoothstep(0.2, 0.4, c.b));
	col = mix(col, vec3(0.70, 0.74, 0.80), season.y * (1.0 - smoothstep(0.2, 0.4, c.b)) * mix(0.85, 0.35, smoothstep(0.3, 0.6, c.r)) * (0.8 + 0.3 * n2)); ALBEDO = col; ROUGHNESS = mix(0.95, 0.15, smoothstep(0.2, 0.4, c.b)); SPECULAR = 0.15; NORMAL = normalize((VIEW_MATRIX * vec4(normalize(wn), 0.0)).xyz);
	HAZE
}
