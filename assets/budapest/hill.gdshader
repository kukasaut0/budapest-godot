shader_type spatial;
render_mode cull_disabled;
#include "night.gdshaderinc"
// Kissvabhegy: the fine ground mesh and its rock faces (kissvab.py). Picture alpha: 1 = ground as elsewhere, about .63 = path, about .35 = bare rock.
#include "surf.gdshaderinc"
uniform sampler2D ground : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float dolomite = 0.0;   // 1 = paler, less stained rock (Ordog-orom)
uniform vec4 rect;   // x0, z0, width, depth
varying vec3 w; varying vec3 wn;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = NORMAL; }
void fragment() {
	vec4 g = texture(ground, (w.xz - rect.xy) / rect.zw);
	float n = texture(noise_tex, w.xz * 0.013).r * 0.6 + texture(noise_tex, w.xz * 0.11).r * 0.4;
	float green = smoothstep(-0.004, 0.010, g.g - max(g.r, g.b));
	float woods = green * (1.0 - smoothstep(0.11, 0.17, g.g));
	float worn = green * (1.0 - woods) * smoothstep(0.56, 0.72, texture(noise_tex, w.xz * 0.021).r);
	float bare = 1.0 - smoothstep(0.80, 0.95, g.a);
	vec4 paved = mix(surf2(w.xz / 3.2, 3.0), surf2(w.xz / 1.9, 9.0), bare); vec4 grass = surf2(w.xz / 2.6, 7.0); vec4 litter = surf2(w.xz / 3.0, 8.0); vec4 soil = surf2(w.xz / 3.4, 9.0);
	paved.rgb = mix(paved.rgb, vec3(dot(paved.rgb, vec3(0.333))), 0.85 * bare); soil.rgb = mix(soil.rgb, vec3(dot(soil.rgb, vec3(0.333))) * vec3(1.06, 1.0, 0.90), 0.7);      // the soil photo has a violet cast
	vec4 s = mix(mix(paved, grass, green), litter, woods * 0.75);
	vec3 c = g.rgb * mix(vec3(1.0), s.rgb, 0.85) * mix(0.72, 1.18, n);
	// limestone on the faces, and wherever the ground is too steep for grass
	vec3 up = normalize(wn); vec3 N = up;
	if (COLOR.a > 0.5) {      // broken faces: part flat, part smooth, always turned to the viewer
		vec3 f = normalize((INV_VIEW_MATRIX * vec4(normalize(cross(dFdy(VERTEX), dFdx(VERTEX))), 0.0)).xyz); if (dot(f, CAMERA_POSITION_WORLD - w) < 0.0) f = -f;
		if (dot(up, f) < 0.0) up = -up; N = normalize(mix(f, up, 0.6));
	}
	float steep = max(COLOR.a, 1.0 - smoothstep(0.62, 0.74, wn.y / length(wn)));
	vec3 k = pow(abs(N), vec3(4.0)); k /= k.x + k.y + k.z;      // seen along the three axes, so nothing smears
	float photo = dot(surf(w.zy / 1.6, 9.0).rgb * k.x + surf(w.xz / 1.6, 9.0).rgb * k.y + surf(w.xy / 1.6, 9.0).rgb * k.z, vec3(0.333));
	float grit = texture(noise_tex, w.zy * 0.45).r * k.x + texture(noise_tex, w.xz * 0.45).r * k.y + texture(noise_tex, w.xy * 0.45).r * k.z;
	float side = k.x / max(k.x + k.z, 0.001);
	float bed = mix(mix(texture(noise_tex, vec2(w.x * 0.02, w.y * 0.30)).r, texture(noise_tex, vec2(w.z * 0.02, w.y * 0.30)).r, side), texture(noise_tex, w.xz * 0.12).r, k.y);
	float crack = mix(mix(texture(noise_tex, vec2(w.x * 0.28, w.y * 0.05)).r, texture(noise_tex, vec2(w.z * 0.28, w.y * 0.05)).r, side), 0.5, k.y); float blot = mix(texture(noise_tex, w.xy * 0.04).r, texture(noise_tex, w.zy * 0.04).r, side);
	vec3 lime = vec3(0.60, 0.53, 0.40) * mix(0.70, 1.22, bed) * mix(0.68, 1.08, smoothstep(0.30, 0.50, crack)) * mix(0.75, 1.22, grit) * mix(1.0, photo, 0.6) * mix(vec3(1.0), vec3(1.10, 0.88, 0.68), smoothstep(0.55, 0.75, blot));
	lime = mix(lime, vec3(dot(lime, vec3(0.40, 0.42, 0.18))) * vec3(1.42, 1.34, 1.16), 0.75 * dolomite);
	lime *= mix(1.0, clamp(COLOR.r / 0.70, 0.12, 1.3), COLOR.a);
	lime = mix(lime, vec3(0.088, 0.112, 0.042), smoothstep(0.55, 0.85, N.y) * smoothstep(0.42, 0.62, blot) * 0.8);      // moss on the ledges
	ALBEDO = mix(mix(season_turf(c, green, woods, texture(noise_tex, w.xz * 0.045 + 0.13).r, season_side(VIEW, VIEW_MATRIX)), vec3(0.142, 0.118, 0.084) * mix(1.0, dot(soil.rgb, vec3(0.333)), 0.6) * mix(0.80, 1.15, n), worn * 0.6), lime, steep);
	vec2 m = mix(texture(surf_n, vec3(w.xz / 3.2, 9.0)).xy, texture(surf_n, vec3(w.xz / 2.6, 7.0)).xy, green) * 2.0 - 1.0;
	vec3 flat_n = normalize(normalize(wn) + vec3(m.x, 0.0, -m.y) * 0.7);
	vec2 rx = texture(surf_n, vec3(w.zy / 1.6, 9.0)).xy * 2.0 - 1.0; vec2 ry = texture(surf_n, vec3(w.xz / 1.6, 9.0)).xy * 2.0 - 1.0; vec2 rz = texture(surf_n, vec3(w.xy / 1.6, 9.0)).xy * 2.0 - 1.0;
	vec3 rock_n = normalize(N + (vec3(0.0, rx.y, rx.x) * k.x + vec3(ry.x, 0.0, ry.y) * k.y + vec3(rz.x, rz.y, 0.0) * k.z) * 0.8);
	NORMAL = normalize((VIEW_MATRIX * vec4(mix(flat_n, rock_n, steep), 0.0)).xyz);
	ROUGHNESS = mix(mix(0.88, 0.97, green), 0.93, steep); SPECULAR = 0.2;
	ALBEDO = snowed(ALBEDO, VERTEX, NORMAL, INV_VIEW_MATRIX, 1.0); WET(0.32) EMISSION += ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX); GROUND_SKY HAZE
}
