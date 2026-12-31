// The time of the year for every shader (set by night.gd): x = day of the year 1..366, y = snow on the ground 0..1
global uniform vec2 season;
float season_noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); vec4 h = fract(sin(vec4(dot(i, vec2(127.1, 311.7)), dot(i + vec2(1.0, 0.0), vec2(127.1, 311.7)), dot(i + vec2(0.0, 1.0), vec2(127.1, 311.7)), dot(i + vec2(1.0), vec2(127.1, 311.7)))) * 43758.5453);
	return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y);
}
// Grass through the year, shares of the light thrown back in the middle of each month, measured by the satellite Sentinel-2 on 30 cloudless days of 2023 to 2026 (tools/budapest/satellite.py):
// LAWN is the mean of the mapped lawns and meadows of the whole city, DAMP that of watered pitches, a third further away from LAWN, because they have worn spots too. Olive in spring, straw-coloured from July to September. The satellite looks straight down between the blades; from the side one sees more of them, so 0.24 stands where 0.42 would give the measured mean.
const vec3 LAWN[12] = { vec3(0.080, 0.061, 0.033), vec3(0.083, 0.067, 0.042), vec3(0.081, 0.069, 0.045), vec3(0.076, 0.070, 0.041), vec3(0.077, 0.073, 0.040), vec3(0.086, 0.076, 0.044), vec3(0.107, 0.086, 0.053), vec3(0.106, 0.086, 0.055), vec3(0.094, 0.079, 0.049), vec3(0.087, 0.073, 0.043), vec3(0.073, 0.061, 0.030), vec3(0.072, 0.059, 0.032) };
const vec3 DAMP[12] = { vec3(0.053, 0.058, 0.022), vec3(0.057, 0.063, 0.029), vec3(0.053, 0.064, 0.031), vec3(0.050, 0.065, 0.027), vec3(0.052, 0.070, 0.029), vec3(0.049, 0.068, 0.031), vec3(0.044, 0.066, 0.031), vec3(0.042, 0.064, 0.032), vec3(0.046, 0.063, 0.029), vec3(0.045, 0.059, 0.022), vec3(0.043, 0.055, 0.021), vec3(0.047, 0.057, 0.022) };
vec3 season_lawn(vec3 c, float patch_) {      // c: the green of the map picture or of a blade; patch_ 0..1 with mean 0.5: damp hollows and dry spots
	float l = dot(c, vec3(0.3, 0.6, 0.1)) / 0.165; float wet = clamp((c.g / max(c.r, 0.001) - 1.20) * 0.95 + (patch_ - 0.5) * 0.9, 0.0, 1.0);
	float m = season.x / 30.42 + 11.5; int i = int(m); float f = fract(m); vec3 lawn = mix(LAWN[i % 12], LAWN[(i + 1) % 12], f); vec3 g = mix(DAMP[i % 12], DAMP[(i + 1) % 12], f);
	return max(lawn + (g - lawn) * (wet - 0.24) / 0.58, vec3(0.012)) * pow(max(l, 0.0), 0.75);
}
// grass and woods seen from above; leaves on the ground under trees
// How much of the lawn one sees from the side, 0 from above (as the satellite) to 1 along the ground: blades hide the soil then, and photographs taken in the street show red / green 0.7 to 1.0 in July, not 1.24.
float season_side(vec3 view, mat4 view_matrix) { return smoothstep(0.30, 0.92, 1.0 - abs(dot(view, (view_matrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz))); }
vec3 season_turf(vec3 c, float green, float woods, float bed, float side) {      // bed = 0..1, where last year's leaves still lie in summer
	float d = season.x; float litter = smoothstep(290.0, 318.0, d) * (1.0 - 0.20 * smoothstep(330.0, 366.0, d)) + (1.0 - smoothstep(82.0, 118.0, d)) * 0.80; litter = max(litter, 0.35 + 0.60 * smoothstep(0.38, 0.62, bed)); float l = dot(c, vec3(0.35, 0.55, 0.10));
	if (green * (1.0 - woods) > 0.001) c = mix(c, season_lawn(c, bed + side * 0.54), green * (1.0 - woods));
	c = mix(c, c * vec3(0.74, 0.60, 0.70), woods); return mix(c, vec3(0.135, 0.098, 0.064) * clamp(l * 9.0, 0.55, 1.5), woods * litter * 0.9);      // under trees little light arrives and little grows: brown leaves between low herbs
}
vec3 season_ground(vec3 c, float green, float woods, float bed) { return season_turf(c, green, woods, bed, 0.0); }
// snow on whatever faces up; hold = how much of it stays there
vec3 snowed(vec3 c, vec3 vertex, vec3 normal, mat4 inv_view, float hold) {
#ifdef WEATHER
	if (season.y < 0.01 || hold < 0.01) return c;
	vec3 at_w = (inv_view * vec4(vertex, 1.0)).xyz; float up = normalize(mat3(inv_view) * normal).y; float n = season_noise(at_w.xz * 0.45) * 0.6 + season_noise(at_w.xz * 2.7) * 0.4;
	float k = smoothstep(0.38, 0.72, up + (n - 0.5) * 0.25) * smoothstep(1.0 - season.y * hold * 1.25, 1.12 - season.y * hold * 1.25 + 0.12, n + 0.12); return mix(c, vec3(0.74, 0.78, 0.84) * (0.93 + 0.09 * n), k);
#else
	return c;
#endif
}
