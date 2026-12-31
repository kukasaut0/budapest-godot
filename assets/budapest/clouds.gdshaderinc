// The heaps of cloud over the city, for the picture of the sky (cloud_paint.gdshader) and for their shadows on the ground (cloud_shadow.gdshader).
// Noise functions adapted from godot-osm-city's sky shader (MIT).
uniform float coverage = 0.47;
const float WARP = 900.0;

const float CLOUD_BOTTOM = 1400.0;   // metres
const float CLOUD_TOP = 3600.0;
const float BASE_FREQ = 0.00055;     // ~1.8 km cumulus cells
const float EXTINCTION = 0.0110;     // per metre at unit density (opaque cores -> bright tops)

// --- cheap analytic 3D value noise (no texture) ---
float hash13(vec3 p) {
	p = fract(p * vec3(0.3183099, 0.3678794, 0.2743101) + vec3(0.1, 0.37, 0.71));      // different per axis, or the sky mirrors along the diagonal
	p *= 17.0;
	return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float vnoise(vec3 x) {
	vec3 i = floor(x);
	vec3 f = fract(x);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash13(i + vec3(0, 0, 0)), hash13(i + vec3(1, 0, 0)), f.x),
				   mix(hash13(i + vec3(0, 1, 0)), hash13(i + vec3(1, 1, 0)), f.x), f.y),
			   mix(mix(hash13(i + vec3(0, 0, 1)), hash13(i + vec3(1, 0, 1)), f.x),
				   mix(hash13(i + vec3(0, 1, 1)), hash13(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

float fbm4(vec3 p) {
	float s = 0.0;
	float a = 0.5;
	for (int i = 0; i < 4; i++) {
		s += a * vnoise(p);
		p *= 2.02;
		a *= 0.5;
	}
	return s;
}

float fbm2(vec3 p) {
	return 0.65 * vnoise(p) + 0.35 * vnoise(p * 2.03);
}

float remap(float v, float a, float b, float c, float d) {
	return c + (v - a) / max(1e-4, b - a) * (d - c);
}

// Henyey-Greenstein phase — forward-scatter glow (silver lining toward the sun).
float hg(float a, float g) {
	float g2 = g * g;
	return (1.0 - g2) / (4.0 * PI * pow(max(1e-3, 1.0 + g2 - 2.0 * g * a), 1.5));
}

// How much of the sky is covered, in patches of some 5 km: blue gaps and crowded places.
float local_coverage(vec3 wp) { return clamp(coverage * (0.55 + 0.9 * fbm2(vec3(wp.x, 0.0, wp.z) * BASE_FREQ * 0.45 + 40.0)), 0.0, 0.98); }

// Round bulges with sharp creases between them: 0 in the creases.
float billow(vec3 p, int octaves) { float s = 0.0; float a = 0.5; float t = 0.0; for (int i = 0; i < octaves; i++) { s += a * abs(2.0 * vnoise(p) - 1.0); t += a; p = p * 2.13 + 5.7; a *= 0.52; } return s / t; }

// The body of a cumulus without its bulges, above 0 inside: a flat foot at one height, sides that rise steeply, a top as high as the cloud is strong.
float cloud_body(vec3 p, vec2 wind, bool fine) {
	vec3 wp = p; wp.xz += wind; float hf = clamp((p.y - CLOUD_BOTTOM) / (CLOUD_TOP - CLOUD_BOTTOM), 0.0, 1.0); float w = fbm2(wp * BASE_FREQ * 0.5 + 7.0); wp.xz += (w - 0.5) * WARP;
	vec3 q = vec3(wp.x, wp.y * 0.45, wp.z) * BASE_FREQ; float base = fine ? mix(fbm4(q), 0.5 * vnoise(q) + 0.25 * vnoise(q * 2.02) + 0.09, 0.35) : 0.5 * vnoise(q) + 0.25 * vnoise(q * 2.02) + 0.09; return (base - 1.0 + local_coverage(wp) - 0.035) / 0.20 - 2.5 * pow(hf, 1.12);      // small ones stay flat: 100 m inside its edge a cloud is some 300 m high
}
float cloud_density(vec3 p, vec2 wind, float body, float grain, out float crease) {      // grain: how fine the bulges may be drawn at this distance, 0..1
	vec3 wp = p; wp.xz += wind; float hf = clamp((p.y - CLOUD_BOTTOM) / (CLOUD_TOP - CLOUD_BOTTOM), 0.0, 1.0); float b = billow(wp * BASE_FREQ * 3.1 + 11.3, grain > 0.5 ? 5 : 3); crease = smoothstep(0.05, 0.42, b);
	return smoothstep(0.0, 0.14, min(body - (0.46 - b) * mix(0.35, 0.95, smoothstep(0.0, 0.12, hf)), body * 4.0 + 0.10)) * smoothstep(0.0, 0.025, hf);
}
float cloud_density_light(vec3 p, vec2 wind) { return smoothstep(-0.05, 0.25, cloud_body(p, wind, false) - 0.05) * step(CLOUD_BOTTOM, p.y); }


