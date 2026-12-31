shader_type spatial;
#include "night.gdshaderinc"
#include "surf.gdshaderinc"
uniform sampler2D ground : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 rect;   // x0, z0, width, depth
varying vec3 w; varying vec3 wn;
// The fields through the year. fields.py paints them in one colour per kind and leaves the kind of crop in the alpha: 245, 253 wheat, 251 barley (cut in mid June), 249 maize, 247 sunflowers, 243 reeds, 241 bare soil.
// The tables are factors on that colour for ten days of 2026 on which the satellite Sentinel-2 saw the fields (crops.py): cereals green in April, dry at the end of June, stubble until autumn.
varying flat vec3 cereal; varying flat vec3 barley; varying flat vec3 maize; varying flat vec3 sunflower; varying flat vec3 bare_soil;
const float DAYS[12] = { -47.0, 66.0, 98.0, 123.0, 146.0, 176.0, 210.0, 226.0, 271.0, 301.0, 318.0, 431.0 };
const vec3 CEREAL[10] = { vec3(0.16, 0.18, 0.26), vec3(0.14, 0.16, 0.20), vec3(0.16, 0.18, 0.24), vec3(0.14, 0.16, 0.22), vec3(0.23, 0.21, 0.31), vec3(0.37, 0.34, 0.48), vec3(0.38, 0.34, 0.49), vec3(0.28, 0.26, 0.35), vec3(0.22, 0.20, 0.27), vec3(0.15, 0.14, 0.14) };
const vec3 BARLEY[10] = { vec3(0.22, 0.22, 0.30), vec3(0.16, 0.18, 0.20), vec3(0.14, 0.16, 0.20), vec3(0.15, 0.18, 0.19), vec3(0.54, 0.46, 0.62), vec3(0.48, 0.42, 0.57), vec3(0.49, 0.42, 0.57), vec3(0.37, 0.33, 0.47), vec3(0.26, 0.22, 0.24), vec3(0.16, 0.14, 0.13) };
const vec3 MAIZE[10] = { vec3(0.82, 0.41, 1.07), vec3(1.00, 0.47, 1.09), vec3(1.14, 0.57, 1.48), vec3(1.12, 0.58, 1.43), vec3(0.62, 0.41, 0.96), vec3(0.80, 0.50, 0.98), vec3(0.92, 0.50, 1.03), vec3(0.93, 0.43, 0.86), vec3(1.00, 0.45, 0.96), vec3(0.65, 0.27, 0.41) };
const vec3 SUNFLOWER[10] = { vec3(0.41, 0.30, 0.74), vec3(0.48, 0.35, 0.77), vec3(0.57, 0.41, 0.98), vec3(0.56, 0.43, 0.98), vec3(0.35, 0.31, 0.73), vec3(0.48, 0.39, 0.83), vec3(0.55, 0.39, 0.86), vec3(0.60, 0.40, 0.86), vec3(0.51, 0.35, 0.74), vec3(0.32, 0.20, 0.31) };
const vec3 SOIL[10] = { vec3(0.60, 0.66, 0.73), vec3(0.73, 0.80, 0.81), vec3(0.84, 0.92, 1.01), vec3(0.77, 0.88, 0.95), vec3(0.72, 0.80, 0.91), vec3(0.87, 0.94, 0.99), vec3(0.89, 0.93, 0.99), vec3(0.76, 0.78, 0.80), vec3(0.69, 0.71, 0.67), vec3(0.53, 0.52, 0.43) };
void crops(float d, out vec3 c, out vec3 e, out vec3 m, out vec3 s, out vec3 b) {
	int i = 0; while (i < 10 && d >= DAYS[i + 1]) i++;
	float f = (d - DAYS[i]) / (DAYS[i + 1] - DAYS[i]); int p = (i + 9) % 10; int q = i % 10;      // the last day of a year is followed by the first of the next
	c = mix(CEREAL[p], CEREAL[q], f); e = mix(BARLEY[p], BARLEY[q], f); m = mix(MAIZE[p], MAIZE[q], f); s = mix(SUNFLOWER[p], SUNFLOWER[q], f); b = mix(SOIL[p], SOIL[q], f);
}
vec4 crop(float a, vec3 c, vec3 e, vec3 m, vec3 s, vec3 b) {      // factor, 1 = a field
	a = a * 255.0; if (a > 253.5 || a < 240.5) return vec4(1.0, 1.0, 1.0, 0.0);
	return a > 252.0 || a > 244.0 && a < 246.0 ? vec4(c, 1.0) : a > 250.0 ? vec4(e, 1.0) : a > 248.0 ? vec4(m, 1.0) : a > 246.0 ? vec4(s, 1.0) : a > 242.0 ? vec4(1.0, 1.0, 1.0, 0.0) : vec4(b, 1.0);
}
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = NORMAL; vec3 c; vec3 e; vec3 m; vec3 s; vec3 b; crops(season.x, c, e, m, s, b); cereal = c; barley = e; maize = m; sunflower = s; bare_soil = b; }
void fragment() {
	vec4 g = texture(ground, (w.xz - rect.xy) / rect.zw);
	if (g.a < 0.5) discard;   // the Danube
	float field = 0.0;
	if (g.a > 0.94 && g.a < 0.9999) {      // the kinds must not be mixed by the filter, only their colours
		vec2 size = vec2(textureSize(ground, 0)); vec2 st = (w.xz - rect.xy) / rect.zw * size - 0.5; vec2 f = fract(st); vec4 a = textureGather(ground, (floor(st) + 1.0) / size, 3);
		vec4 c = mix(mix(crop(a.w, cereal, barley, maize, sunflower, bare_soil), crop(a.z, cereal, barley, maize, sunflower, bare_soil), f.x), mix(crop(a.x, cereal, barley, maize, sunflower, bare_soil), crop(a.y, cereal, barley, maize, sunflower, bare_soil), f.x), f.y); g.rgb *= c.rgb; field = c.a;
	}
	vec2 q = max(max(rect.xy - w.xz, w.xz - rect.xy - rect.zw), vec2(0.0));
	g.rgb = mix(g.rgb, vec3(0.17, 0.19, 0.12), smoothstep(0.0, 250.0, max(q.x, q.y)));
	float n = texture(noise_tex, w.xz * 0.013).r * 0.6 + texture(noise_tex, w.xz * 0.11).r * 0.4;
	float green = smoothstep(0.006, 0.026, g.g - max(g.r, g.b));      // the narrow zone between lawn and bare ground counts as bare: raw, it was a yellow rim
	float woods = green * (1.0 - smoothstep(0.11, 0.17, g.g));
	float worn = green * (1.0 - woods) * smoothstep(0.56, 0.72, texture(noise_tex, w.xz * 0.021).r);
	vec4 paved = surf2(w.xz / 3.2, 3.0); vec4 grass = surf2(w.xz / 2.6, 7.0); vec4 litter = surf2(w.xz / 3.0, 8.0); vec4 soil = surf2(w.xz / 3.4, 9.0);
	float old_town = (1.0 - green) * step(g.a, 0.9) * step(0.7, g.a);      // Castle Hill: fan setts and cobbles (alpha 200 in ground.png)
	paved = mix(paved, mix(surf2(w.xz / 2.4, 5.0), surf2(w.xz / 2.2, 6.0), smoothstep(0.45, 0.55, texture(noise_tex, w.xz * 0.006).r)), old_town);
	if (field > 0.01) { vec4 e = mix(soil, surf2(w.zx / 9.1 + 0.37, 9.0), 0.55); e.rgb = mix(vec3(dot(e.rgb, vec3(0.33))), e.rgb, 0.35); paved = mix(paved, mix(e, vec4(vec3(dot(e.rgb, vec3(0.33)) * 0.5 + 0.45), e.a), 0.35), field); } float yard = (1.0 - green) * (1.0 - old_town) * (1.0 - field);
	if (yard > 0.01) {      // yards and factory grounds: old asphalt here, poured concrete there, each site as old as it is; cracks, damp and oily places, weeds in the joints
		float px = length(fwidth(w.xz)); float slab = smoothstep(0.50, 0.53, texture(noise_tex, w.xz * 0.0031 + 0.31).r); float age = texture(noise_tex, w.xz * 0.0047 + 0.77).r; float near = 1.0 - smoothstep(0.04, 0.4, px);
		vec3 y = mix(vec3(0.69, 0.70, 0.73), vec3(1.10, 1.08, 1.03), slab) * mix(0.84, 1.16, age) * mix(vec3(1.0), paved.rgb, 0.45);
		y *= 1.0 - 0.45 * near * smoothstep(0.42, 0.58, age) * (1.0 - smoothstep(0.001, 0.004, abs(texture(noise_tex, w.xz * 0.05 + 0.2).r - 0.5)));
		y *= mix(1.0, 0.80, smoothstep(0.60, 0.72, texture(noise_tex, w.xz * 0.037 + 0.5).r)); y = mix(y, y * vec3(0.82, 1.0, 0.62), 0.5 * smoothstep(0.58, 0.70, texture(noise_tex, w.xz * 0.063 + 0.9).r) * smoothstep(0.40, 0.55, age));
		float earth = yard * smoothstep(1.42, 1.70, g.r / max(g.b, 0.001)); paved.rgb = mix(mix(paved.rgb, y, yard), vec3(mix(1.0, dot(soil.rgb, vec3(0.333)), 0.8)), earth);      // warm colours are earth and gravel, not concrete
		g.rgb = mix(g.rgb, vec3(0.80, 0.655, 0.46) * dot(g.rgb, vec3(0.30, 0.59, 0.11)), earth);
	}
	vec4 s = mix(mix(paved, grass, green), litter, woods * 0.75);
	ALBEDO = g.rgb * mix(vec3(1.0), s.rgb, 0.85) * mix(0.72, 1.18, n);
	vec2 m = mix(texture(surf_n, vec3(w.xz / 3.2, 3.0)).xy, texture(surf_n, vec3(w.xz / 2.6, 7.0)).xy, green) * 2.0 - 1.0; m *= mix(1.0, 0.4, yard);
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(wn + vec3(m.x, 0.0, -m.y) * 0.7), 0.0)).xyz);
	ROUGHNESS = mix(0.88, 0.97, green); SPECULAR = 0.2;
	ALBEDO = mix(season_turf(ALBEDO, green, woods, texture(noise_tex, w.xz * 0.045 + 0.13).r, season_side(VIEW, VIEW_MATRIX)), ALBEDO, field); ALBEDO = mix(ALBEDO, vec3(0.142, 0.118, 0.084) * mix(1.0, dot(soil.rgb, vec3(0.333)), 0.6) * mix(0.80, 1.15, n), worn * (0.6 - 0.3 * season_side(VIEW, VIEW_MATRIX)));      // bare, trodden earth
	ALBEDO = snowed(ALBEDO, VERTEX, NORMAL, INV_VIEW_MATRIX, 1.0); WET(0.32) EMISSION += ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX); GROUND_SKY HAZE
}
