// The photograph of the clouds, turned and stretched so that its sun lies on ours. Used for the sky and for the shadows of the clouds on the ground.
uniform sampler2D photo : filter_linear, repeat_enable;
uniform float photo_sun = 0.845;      // height of the photographed sun
uniform vec3 toward = vec3(0.0, 0.8, 0.0);      // our sun: direction, height
uniform float coverage = 0.47;
vec2 photo_cloud(float az, float el) {
	float x = el / (PI * 0.5); float s = clamp(toward.y / (PI * 0.5), 0.05, 0.9); float ps = photo_sun / (PI * 0.5); float c = clamp(ps * (1.0 - s) / (s * (1.0 - ps)), 0.6, 1.7); x = x * c / (1.0 + (c - 1.0) * x);
	float u = (az - toward.x) / TAU; vec2 t = textureLod(photo, vec2(u, clamp(sqrt(x), 0.002, 0.998)), 0.0).rg;
	float who = 0.5 + 0.25 * sin(u * TAU * 3.0 + 1.3 + x * 5.0) + 0.25 * sin(u * TAU * 7.0 + 4.1 - x * 9.0);      // with less cover some clouds go, not a bit of each
	t.x *= smoothstep(who - 0.18, who + 0.18, clamp((coverage - 0.20) * 4.6, 0.0, 1.3)); return t;
}
