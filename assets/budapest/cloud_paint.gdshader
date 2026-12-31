shader_type canvas_item;
render_mode unshaded, blend_disabled;
// Paints the clouds into a wrap-around picture, a strip at a time (cloud_painter.gd). Because it is not redone every
// frame it can afford three times the ray steps and no noise dither. Adapted from godot-osm-city's sky shader (MIT).
// Picture: x = direction, y = height above the horizon (more rows near the horizon). Colour is premultiplied.
#include "clouds.gdshaderinc"
uniform vec3 sun_dir; uniform vec3 sun_light; uniform vec3 amb; uniform vec3 haze_c; uniform float veil = 0.0;
uniform vec3 city_glow = vec3(0.71, 0.36, 0.15); uniform float city_under = 0.0; uniform vec2 drift = vec2(0.0); 
varying vec2 full;
const int PRIMARY_STEPS = 72;
const int LIGHT_STEPS = 6;
const float LIGHT_STEP_LEN = 140.0;
const float MAX_DIST = 42000.0;      // stop grazing-horizon rays running to infinity


void vertex() { full = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }
void fragment() {
	vec2 q = full / vec2(6144.0, 1024.0); float az = q.x * TAU; float el = q.y * q.y * PI * 0.5; vec3 dir = vec3(cos(az) * cos(el), sin(el), sin(az) * cos(el));
	vec3 scatter = vec3(0.0); float T = 1.0; float cosA = dot(dir, sun_dir);
	if (dir.y > 0.012) {
		float t0 = CLOUD_BOTTOM / dir.y; float t1 = min(CLOUD_TOP / dir.y, MAX_DIST); float step_len = (t1 - t0) / float(PRIMARY_STEPS); float phase = 0.72 + 2.6 * hg(cosA, 0.62) + 0.25 * hg(cosA, -0.22);
		float t = t0 + step_len * 0.5; float bit = step_len / 5.0;
		for (int i = 0; i < PRIMARY_STEPS * 3 && t < t1; i++) {
			vec3 p = dir * t; float body = cloud_body(p, drift, true); if (body < -0.35) { t += step_len; continue; }      // clear air in long steps, near and in a cloud short ones
			float crease; float dens = cloud_density(p, drift, body, 1.0 - smoothstep(9000.0, 16000.0, t), crease); t += bit; if (dens < 0.002) continue;
			float s = exp(-dens * EXTINCTION * bit); float od = 0.0;
			for (int j = 0; j < LIGHT_STEPS; j++) od += cloud_density_light(p + sun_dir * (float(j) + 0.5) * LIGHT_STEP_LEN, drift);
			od *= EXTINCTION * LIGHT_STEP_LEN; float ms = exp(-od) * 0.62 + exp(-od * 0.22) * 0.38; float hf = clamp((p.y - CLOUD_BOTTOM) / (CLOUD_TOP - CLOUD_BOTTOM), 0.0, 1.0);
			vec3 lum = sun_light * ms * phase * mix(1.0, 1.0 - exp(-dens * 3.0), 0.35) * mix(0.50, 1.12, crease) + amb * mix(0.30, 0.95, smoothstep(0.0, 0.5, hf)) * mix(0.72, 1.08, crease) + city_glow * city_under * (1.0 - hf) * 0.6;
			scatter += T * (1.0 - s) * lum; T *= s; if (T < 0.02) break;
		}
		float a = 1.0 - T; scatter = mix(scatter, haze_c * a, (1.0 - exp(-t0 * 0.000022)) * 0.6);
		// thin ice cloud far above, combed out by the wind
		vec2 c = dir.xz * (8500.0 / dir.y) + drift; vec2 g = mat2(vec2(0.88, 0.47), vec2(-0.47, 0.88)) * c; vec2 bend = vec2(fbm2(vec3(g * 0.00009, 3.0)), fbm2(vec3(g * 0.00009, 9.0))) * 5200.0;
		float ci = fbm4(vec3((g.x + bend.x) * 0.000085, (g.y + bend.y) * 0.00042, 1.7)); float patchy = smoothstep(0.42, 0.72, fbm2(vec3(g * 0.00006, 5.0)));
		float fine = fbm4(vec3((g.x + bend.x) * 0.0004, (g.y + bend.y) * 0.0026, 4.2)); float ca = smoothstep(0.46, 0.86, ci * 0.72 + fine * 0.36) * patchy * 0.34;
		vec3 cc = (sun_light * (0.55 + 0.9 * hg(cosA, 0.55)) + amb * 0.7) * ca; scatter += cc * T; a += ca * T;
		if (veil > 0.0) {      // a closed grey cover with darker folds
			vec2 g2 = dir.xz * (1300.0 / dir.y) + drift; float fold = fbm4(vec3(g2 * 0.00055, 2.0)) * 0.6 + fbm4(vec3(g2 * vec2(0.0019, 0.0013), 6.0)) * 0.4; vec3 grey = (amb * 1.05 + sun_light * 0.055) * mix(0.62, 1.16, smoothstep(0.30, 0.62, fold)) + city_glow * city_under * 1.6;
			grey = mix(grey, haze_c, 1.0 - exp(-1300.0 / dir.y * 0.00006)); scatter = scatter * mix(1.0, 0.25, veil) + (1.0 - a * mix(1.0, 0.25, veil)) * veil * grey; a = a * mix(1.0, 0.25, veil) + (1.0 - a * mix(1.0, 0.25, veil)) * veil;
		}
		float low = smoothstep(0.02, mix(0.14, 0.03, veil), dir.y); COLOR = vec4(scatter * low, a * low);
	} else COLOR = vec4(0.0);
}
