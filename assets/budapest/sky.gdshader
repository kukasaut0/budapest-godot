// Sky gradient and sun disk, with the clouds read from a picture painted by cloud_painter.gd.
// Gradient adapted from godot-osm-city (MIT).
shader_type sky;
#include "mist.gdshaderinc"
uniform vec3 sun_dir = vec3(0.0, 1.0, 0.0); uniform vec3 sun_col = vec3(1.0); uniform vec3 moon_dir = vec3(0.0, -1.0, 0.0); uniform float moon_e = 0.0; uniform vec3 rise_c = vec3(0.0); uniform vec4 belt = vec4(0.0);      // rise_c: colour of the sky over a low sun
uniform vec3 sky_top_c : source_color = vec3(0.18, 0.30, 0.6);
uniform vec3 sky_horizon_c : source_color = vec3(0.6, 0.65, 0.75);
uniform vec3 ground_horizon_c : source_color = vec3(0.3, 0.28, 0.26);
uniform vec3 ground_bottom_c : source_color = vec3(0.06, 0.06, 0.07);
uniform float sky_energy = 1.0;
uniform sampler2D clouds : filter_linear, repeat_enable, hint_default_transparent;
uniform float painted = 0.0;      // changes when the painter has finished, so that the picture for reflections is made anew
vec4 cloud_at(vec3 d) { return textureLod(clouds, vec2(atan(d.z, d.x) / TAU, sqrt(asin(clamp(d.y, 0.0, 1.0)) / (PI * 0.5))), 0.0); }

// the 4-colour gradient + sun disk (what PSM used to draw)
vec3 sky_background(vec3 dir, bool sharp) {
	float up = dir.y;
	vec3 skyc = mix(sky_horizon_c, sky_top_c, pow(clamp(up, 0.0, 1.0), 0.5));
	vec2 flat_d = normalize(dir.xz + vec2(0.00001)); float near_sun = clamp(0.5 + 0.5 * dot(flat_d, normalize(sun_dir.xz + vec2(0.00001))), 0.0, 1.0); skyc += rise_c * pow(near_sun, 4.0) * exp(-max(up, 0.0) * 7.0); float bh = (up - belt.w) / 0.075; skyc += belt.rgb * pow(1.0 - near_sun, 1.5) * exp(-bh * bh);
	vec3 grdc = mix(ground_horizon_c, ground_bottom_c, pow(clamp(-up, 0.0, 1.0), 0.5));
	vec3 bg = mix(grdc, skyc, smoothstep(-0.02, 0.02, up)) * sky_energy;
	{
		float sd = dot(dir, sun_dir);
		float disk = sharp ? smoothstep(0.999972, 0.999986, sd) * 9.0 : smoothstep(0.9975, 0.9992, sd);      // half a degree wide
		float glow = pow(max(sd, 0.0), 220.0) * 0.35 + pow(max(sd, 0.0), 7.0) * 0.06;
		bg += sun_col * (disk * 12.0 + glow) * smoothstep(-0.02, 0.0, up);
	}
	return bg;
}

void sky() {
	vec3 bg = sky_background(EYEDIR, !AT_CUBEMAP_PASS);
	if (!AT_CUBEMAP_PASS && EYEDIR.y > 0.0) {
		float md = dot(EYEDIR, moon_dir);
		if (moon_e > 0.001 && md > 0.9994) {      // the moon, lit from where the sun is
			vec3 mr = normalize(cross(moon_dir, vec3(0.0, 1.0, 0.0))); vec3 mu = cross(mr, moon_dir); vec2 q = vec2(dot(EYEDIR, mr), dot(EYEDIR, mu)) / 0.0062; float r2 = dot(q, q);
			if (r2 < 1.0) { vec3 n = mr * q.x + mu * q.y - moon_dir * sqrt(1.0 - r2); float seas = 0.72 + 0.28 * smoothstep(-0.5, 0.7, sin(q.x * 4.1 + 1.0) * sin(q.y * 3.3 + 0.6) + 0.5 * sin(q.x * 7.0 - q.y * 5.0)); bg += vec3(1.0, 0.96, 0.88) * smoothstep(-0.02, 0.12, dot(n, sun_dir)) * seas * smoothstep(1.0, 0.86, r2) * moon_e; }
			else bg += vec3(0.8, 0.85, 1.0) * moon_e * 0.03 * exp(-(sqrt(r2) - 1.0) * 1.4);
		}
		vec4 c = textureLod(clouds, vec2(atan(EYEDIR.z, EYEDIR.x) / TAU, sqrt(asin(clamp(EYEDIR.y, 0.0, 1.0)) / (PI * 0.5))), 0.0);
		bg = bg * (1.0 - c.a) + c.rgb;
	}
#ifdef WEATHER
	if (mist.x + mist.y + mist.w > 0.0) {
		vec4 mz = mist_ray(POSITION, EYEDIR, min(30000.0, 450.0 / max(EYEDIR.y, 0.015)), AT_CUBEMAP_PASS ? 0.5 : fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715)) + TIME * 7.0)), TIME); bg = mix(bg, mz.rgb, mz.a);
	}
#endif
	if (AT_CUBEMAP_PASS && EYEDIR.y > 0.0) {      // for reflections and the light of the sky: the clouds a little blurred, as this picture is coarse
		vec4 c = vec4(0.0); vec3 a = normalize(cross(EYEDIR, vec3(0.31, 0.95, 0.07))); vec3 b = cross(EYEDIR, a);
		for (int i = 0; i < 5; i++) { float r = float(i) * 1.2566; c += cloud_at(normalize(EYEDIR + (a * cos(r) + b * sin(r)) * 0.004)); }
		bg = bg * (1.0 - c.a * 0.2) + c.rgb * 0.2 + vec3(painted * 0.0);
	}
	COLOR = bg;
}
