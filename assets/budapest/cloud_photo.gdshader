shader_type canvas_item;
render_mode unshaded, blend_disabled;
// Clouds out of a real HDR photograph (skyphoto.py), lit by the sun of this hour: the cheap other half of cloud_paint.gdshader, same picture, one pass instead of 43.
// photo: red = how opaque, green = how bright among its neighbours. It is turned so that its sun stands where ours does.
#include "sky_photo.gdshaderinc"
uniform vec3 sun_dir; uniform vec3 sun_light; uniform vec3 amb; uniform vec3 haze_c; uniform float veil = 0.0; uniform vec2 drift = vec2(0.0);
uniform vec3 city_glow = vec3(0.71, 0.36, 0.15); uniform float city_under = 0.0;
varying vec2 full;
float hg(float c, float g) { float g2 = g * g; return (1.0 - g2) / pow(1.0 + g2 - 2.0 * g * c, 1.5) * 0.0795775; }
float vn(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); vec4 h = fract(sin(vec4(dot(i, vec2(12.99, 78.23)), dot(i + vec2(1, 0), vec2(12.99, 78.23)), dot(i + vec2(0, 1), vec2(12.99, 78.23)), dot(i + vec2(1), vec2(12.99, 78.23)))) * 43758.5); return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y); }
float fbm(vec2 p) { return vn(p) * 0.5 + vn(p * 2.03 + 7.1) * 0.25 + vn(p * 4.1 + 3.7) * 0.125 + vn(p * 8.3 + 9.2) * 0.0625; }
void vertex() { full = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }
void fragment() {
	vec2 q = full / vec2(6144.0, 1024.0); float az = q.x * TAU; float el = q.y * q.y * PI * 0.5; vec3 dir = vec3(cos(az) * cos(el), sin(el), sin(az) * cos(el));
	vec2 t = photo_cloud(az, el); float a = t.x; float g = t.y; float cosA = dot(dir, sun_dir);
	float phase = 0.72 + 2.6 * hg(cosA, 0.62) + 0.25 * hg(cosA, -0.22); float thin = 1.0 - smoothstep(0.2, 0.9, a);
	g = pow(g, 1.5); float lit = smoothstep(0.22, 0.98, g); vec3 lum = sun_light * phase * (mix(0.05, 0.86, lit) + thin * 0.35 * smoothstep(0.75, 1.0, cosA)) + amb * mix(0.40, 0.90, g) + city_glow * city_under * mix(0.62, 0.42, g);
	vec3 c = mix(lum, haze_c, (1.0 - exp(-1500.0 / max(dir.y, 0.02) * 0.000022)) * 0.6) * a;
	// thin ice cloud far above, combed out by the wind, as in cloud_paint.gdshader
	vec2 ic = mat2(vec2(0.88, 0.47), vec2(-0.47, 0.88)) * (dir.xz * (8500.0 / max(dir.y, 0.02)) + drift); vec2 bend = vec2(fbm(ic * 0.00009 + 3.0), fbm(ic * 0.00009 + 9.0)) * 5200.0;
	float ci = fbm((ic + bend) * vec2(0.000085, 0.00042)) * 0.72 + fbm((ic + bend) * vec2(0.0004, 0.0026) + 4.2) * 0.36; float ca = smoothstep(0.46, 0.86, ci) * smoothstep(0.42, 0.72, fbm(ic * 0.00006 + 5.0)) * 0.34;
	c += (sun_light * (0.55 + 0.9 * hg(cosA, 0.55)) + amb * 0.7) * ca * (1.0 - a); a += ca * (1.0 - a);
	if (veil > 0.0) {      // a closed grey cover with darker folds, as in cloud_paint.gdshader
		vec2 g2 = dir.xz * (1300.0 / max(dir.y, 0.01)) + drift; float fold = fbm(g2 * 0.00055) * 0.6 + fbm(g2 * vec2(0.0019, 0.0013) + 6.0) * 0.4; vec3 grey = (amb * 1.05 + sun_light * 0.055) * mix(0.62, 1.16, smoothstep(0.30, 0.62, fold)) + city_glow * city_under * 1.6;
		grey = mix(grey, haze_c, 1.0 - exp(-1300.0 / max(dir.y, 0.01) * 0.00006)); float k = mix(1.0, 0.25, veil); c = c * k + (1.0 - a * k) * veil * grey; a = a * k + (1.0 - a * k) * veil;
	}
	float low = smoothstep(0.02, mix(0.10, 0.03, veil), dir.y); COLOR = vec4(c * low, a * low);
}
