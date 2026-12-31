// TAKAVERSE — sky with volumetric clouds, done the cheap way: clouds are RAYMARCHED IN THE SKY
// SHADER, not through the scene. That means they cost only on pixels where sky is actually visible
// (a sliver of a dense-city frame), run at QUARTER resolution (use_quarter_res_pass), stay entirely
// on the GPU (zero CPU per frame), and use analytic 3D value-noise instead of a 3D volume texture
// (zero RAM). The scene's DirectionalLight3D auto-binds as LIGHT0, so the clouds light, shadow, and
// go orange at dusk / dark-blue at night straight from the day/night cycle with no extra plumbing.
//
// This shader also reproduces the old ProceduralSkyMaterial's 4-colour gradient + sun disk (DayNight
// pushes the same colours it used to set as properties), so removing PSM changes nothing by day
// except that there are now clouds.
//
// quality: 0 off · 1 cheap single-layer scroll (no march) · 2 raymarched · 3 raymarched + billow
// detail erosion + a touch more light marching. Coverage rises with the weather `rain` value, so
// storms roll in as overcast.
shader_type sky;
render_mode use_half_res_pass;

// --- gradient + sun (set per frame by DayNight, same values it fed ProceduralSkyMaterial) ---
uniform vec3 sky_top_c : source_color = vec3(0.18, 0.30, 0.6);
uniform vec3 sky_horizon_c : source_color = vec3(0.6, 0.65, 0.75);
uniform vec3 ground_horizon_c : source_color = vec3(0.3, 0.28, 0.26);
uniform vec3 ground_bottom_c : source_color = vec3(0.06, 0.06, 0.07);
uniform float sky_energy = 1.0;

// --- clouds ---
uniform int quality : hint_range(0, 3) = 2;
uniform float coverage : hint_range(0.0, 1.0) = 0.45;   // fraction of sky filled (from weather)
uniform float density_mult = 1.0;
uniform vec3 city_glow : source_color = vec3(0.86, 0.63, 0.42);  // sodium under-light at night
uniform float city_under = 0.0;                          // night_factor — cloud bellies glow orange
uniform vec2 wind_offset = vec2(0.0);                    // world-metre cloud drift; DayNight sets it
														 // from the same clock CloudField samples, so
														 // the CPU sun-occlusion lines up with the
														 // cloud you SEE over the sun
const float WARP = 900.0;

const float CLOUD_BOTTOM = 1400.0;   // metres
const float CLOUD_TOP = 3600.0;
const float BASE_FREQ = 0.00055;     // ~1.8 km cumulus cells
const float EXTINCTION = 0.0060;     // per metre at unit density (opaque cores -> bright tops)
const float MAX_DIST = 42000.0;      // stop grazing-horizon rays running to infinity
const int PRIMARY_STEPS = 24;
const int LIGHT_STEPS = 5;
const float LIGHT_STEP_LEN = 140.0;

// --- cheap analytic 3D value noise (no texture) ---
float hash13(vec3 p) {
	p = fract(p * 0.3183099 + 0.1);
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

// spatially-varying coverage: clear-blue patches and cloudy clumps (~5 km cells — small enough
// that any framing catches several cumulus masses, not two lonely puffs). Must stay bit-matched
// with CloudField._local_coverage for the sun occlusion. Returns the local coverage threshold.
float local_coverage(vec3 wp) {
	float field = fbm2(wp * BASE_FREQ * 0.45 + 40.0);   // large-scale weather field
	return clamp(coverage * (0.55 + 0.9 * field), 0.0, 0.98);
}

// cloud density at a world point (0 clear .. 1 solid), shaped by coverage + height + optional billows
float cloud_density(vec3 p, vec2 wind, int q) {
	vec3 wp = p;
	wp.xz += wind;
	// domain warp: a low-freq noise bends the sample grid so cells aren't round cotton-balls —
	// clouds get organic, drifting, torn shapes (matched in CloudField for the sun occlusion)
	float w = fbm2(wp * BASE_FREQ * 0.5 + 7.0);
	wp.xz += (w - 0.5) * WARP;
	float hf = clamp((p.y - CLOUD_BOTTOM) / (CLOUD_TOP - CLOUD_BOTTOM), 0.0, 1.0);
	float base = fbm4(wp * BASE_FREQ);
	float d = clamp(remap(base, 1.0 - local_coverage(wp), 1.0, 0.0, 1.0), 0.0, 1.0);
	// sharpen: crisp cloud/clear boundary with real gaps of blue sky (not a translucent smear)
	d = smoothstep(0.05, 0.55, d);
	// height gradient: rounded bottom, softly tapered top (cumulus, not slab stratus)
	d *= smoothstep(0.0, 0.14, hf) * smoothstep(1.0, 0.55, hf);
	// billow erosion: eat the edges with high-freq noise for cauliflower shapes. HIGH gets one
	// octave, ULTRA a second finer one for wispy torn edges.
	if (q >= 2) {
		float det = fbm4(wp * BASE_FREQ * 4.0 + 11.3);
		d = clamp(remap(d, det * 0.35, 1.0, 0.0, 1.0), 0.0, 1.0);
	}
	if (q >= 3) {
		float det2 = fbm4(wp * BASE_FREQ * 9.0 + 23.1);
		d = clamp(remap(d, det2 * 0.22, 1.0, 0.0, 1.0), 0.0, 1.0);
	}
	return d * density_mult;
}

// cheap density for the light march (2 octaves — the shadow ray doesn't need fine detail)
float cloud_density_light(vec3 p, vec2 wind) {
	vec3 wp = p;
	wp.xz += wind;
	float hf = clamp((p.y - CLOUD_BOTTOM) / (CLOUD_TOP - CLOUD_BOTTOM), 0.0, 1.0);
	float base = fbm2(wp * BASE_FREQ);
	float d = clamp(remap(base, 1.0 - local_coverage(wp), 1.0, 0.0, 1.0), 0.0, 1.0);
	d = smoothstep(0.05, 0.55, d);
	d *= smoothstep(0.0, 0.14, hf) * smoothstep(1.0, 0.55, hf);
	return d * density_mult;
}

// the 4-colour gradient + sun disk (what PSM used to draw)
vec3 sky_background(vec3 dir, vec3 sun_dir, vec3 sun_col, float sun_energy, bool sun_on) {
	float up = dir.y;
	vec3 skyc = mix(sky_horizon_c, sky_top_c, pow(clamp(up, 0.0, 1.0), 0.5));
	vec3 grdc = mix(ground_horizon_c, ground_bottom_c, pow(clamp(-up, 0.0, 1.0), 0.5));
	vec3 bg = mix(grdc, skyc, smoothstep(-0.02, 0.02, up)) * sky_energy;
	if (sun_on) {
		float sd = dot(dir, sun_dir);
		float disk = smoothstep(0.9975, 0.9992, sd);
		float glow = pow(max(sd, 0.0), 220.0) * 0.35 + pow(max(sd, 0.0), 7.0) * 0.06;
		bg += sun_col * sun_energy * (disk * 12.0 + glow);
	}
	return bg;
}

void sky() {
	vec3 dir = EYEDIR;
	vec3 sun_dir = LIGHT0_DIRECTION;       // points toward the sun (the scene DirectionalLight3D)
	vec3 sun_col = LIGHT0_COLOR;
	float sun_energy = LIGHT0_ENERGY;
	bool sun_on = LIGHT0_ENABLED;
	vec2 wind = wind_offset;                // deterministic drift shared with the CPU CloudField

	// ---- QUARTER-RES PASS: raymarch the clouds only, output premultiplied colour + coverage ----
	if (AT_HALF_RES_PASS) {
		vec3 scatter = vec3(0.0);
		float alpha = 0.0;
		if (quality >= 1 && dir.y > 0.02) {
			vec3 ro = POSITION;
			vec3 amb_sky = mix(sky_horizon_c, sky_top_c, 0.6) * sky_energy;
			if (quality == 1) {
				// cheap: two coverage-shaded noise layers on the cloud plane, no depth march. No
				// self-shadow, but with the spatial coverage field + fake sun/shade it reads as a
				// believable cloudy sky for integrated GPUs at near-zero cost.
				float t = (CLOUD_BOTTOM - ro.y) / dir.y;
				if (t > 0.0 && t < MAX_DIST) {
					vec3 p = ro + dir * t;
					vec2 uv2 = p.xz + wind;
					float lc = local_coverage(vec3(uv2.x, CLOUD_BOTTOM, uv2.y));
					float c = clamp(remap(fbm4(vec3(uv2.x, CLOUD_BOTTOM, uv2.y) * BASE_FREQ),
						1.0 - lc, 1.0, 0.0, 1.0), 0.0, 1.0);
					c = smoothstep(0.02, 0.45, c);
					// a thinner high wisp layer adds depth
					float c2 = clamp(remap(fbm2(vec3(uv2.x * 1.7, CLOUD_TOP, uv2.y * 1.7) * BASE_FREQ + 21.0),
						1.0 - lc * 0.8, 1.0, 0.0, 1.0), 0.0, 1.0);
					c = max(c, smoothstep(0.1, 0.7, c2) * 0.45);
					float a = c * smoothstep(0.02, 0.2, dir.y);
					float lit = smoothstep(0.05, 0.75, c);
					vec3 shade = amb_sky * 0.72 + city_glow * city_under * 0.55;
					vec3 col = mix(shade, sun_col * sun_energy + amb_sky * 0.5, lit);
					float haze = 1.0 - exp(-t * 0.000018);
					col = mix(col, sky_horizon_c * sky_energy, haze * 0.5);
					scatter = col * a;
					alpha = a;
				}
			} else {
				// raymarched slab: entry/exit where the ray crosses the two cloud planes
				float tb = (CLOUD_BOTTOM - ro.y) / dir.y;
				float tt = (CLOUD_TOP - ro.y) / dir.y;
				float tstart = max(min(tb, tt), 0.0);
				float tend = min(max(tb, tt), MAX_DIST);
				if (tend > tstart) {
					float step_len = (tend - tstart) / float(PRIMARY_STEPS);
					float cosA = dot(dir, sun_dir);
					float phase = 0.8 + 2.6 * hg(cosA, 0.62) + 0.25 * hg(cosA, -0.22);
					float T = 1.0;
					// dither the start a little so banding from few steps breaks up
					float jitter = hash13(vec3(dir.xy * 977.0, TIME));
					for (int i = 0; i < PRIMARY_STEPS; i++) {
						float t = tstart + (float(i) + jitter) * step_len;
						vec3 p = ro + dir * t;
						float dens = cloud_density(p, wind, quality);
						if (dens > 0.002) {
							float od = dens * EXTINCTION * step_len;
							float sample_t = exp(-od);
							// light march toward the sun -> shadow / self-occlusion
							float sun_od = 0.0;
							for (int j = 0; j < LIGHT_STEPS; j++) {
								vec3 lp = p + sun_dir * (float(j) + 0.5) * LIGHT_STEP_LEN;
								sun_od += cloud_density_light(lp, wind);
							}
							sun_od *= EXTINCTION * LIGHT_STEP_LEN;
							// 2-lobe multiple-scattering approx: keeps thick cores from going black
							float ms = exp(-sun_od) * 0.55 + exp(-sun_od * 0.3) * 0.45;
							float powder = 1.0 - exp(-dens * 3.0);
							float hf = clamp((p.y - CLOUD_BOTTOM) / (CLOUD_TOP - CLOUD_BOTTOM), 0.0, 1.0);
							vec3 sun_lit = sun_col * sun_energy * ms * phase * mix(1.0, powder, 0.35);
							vec3 amb = amb_sky * mix(0.35, 1.0, hf) + city_glow * city_under * (1.0 - hf) * 0.6;
							vec3 lum = sun_lit + amb;
							scatter += T * (1.0 - sample_t) * lum;
							T *= sample_t;
							if (T < 0.02) {
								break;
							}
						}
					}
					alpha = 1.0 - T;
					// aerial perspective: far / near-horizon clouds haze into the horizon sky
					float haze = 1.0 - exp(-tstart * 0.000018);
					scatter = mix(scatter, sky_horizon_c * sky_energy * alpha, haze * 0.55);
					alpha *= smoothstep(0.03, 0.16, dir.y);
					scatter *= smoothstep(0.03, 0.16, dir.y);
				}
			}
		}
		COLOR = scatter;   // premultiplied
		ALPHA = alpha;
	} else if (AT_CUBEMAP_PASS) {
		// ---- radiance / reflection cubemap: gradient + sun only (clouds excluded from ambient) ----
		COLOR = sky_background(dir, sun_dir, sun_col, sun_energy, sun_on);
		ALPHA = 1.0;
	} else {
		// ---- full-res screen pass: gradient + sharp sun, then composite the quarter-res clouds ----
		vec3 bg = sky_background(dir, sun_dir, sun_col, sun_energy, sun_on);
		vec4 cl = HALF_RES_COLOR;
		COLOR = bg * (1.0 - cl.a) + cl.rgb;
		ALPHA = 1.0;
	}
}
