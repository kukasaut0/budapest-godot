// the lamps themselves as bright points, seen from any distance: record = strength, share of LED (2 red, 3 green, 4 blue, 5 white strobe), radius in metres
shader_type spatial;
render_mode unshaded, blend_add, fog_disabled, depth_draw_never, cull_disabled, shadows_disabled;
#include "night.gdshaderinc"
varying flat vec3 c; varying vec2 q;
void vertex() {
	vec4 r = INSTANCE_CUSTOM; vec4 v = MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0); float d = max(-v.z, 0.1); q = VERTEX.xy * 2.0;
	float px = d / (PROJECTION_MATRIX[1][1] * VIEWPORT_SIZE.y * 0.5) * -1.0; px = abs(px);      // metres that one pixel covers there
	float real = r.z * 2.2; float size = max(real, px * 1.25); float k = min(1.0, pow(real / size, mix(1.15, 2.1, smoothstep(1200.0, 6000.0, d))));      // far lamps stay a pixel wide and get weaker
	c = (r.y < 1.5 ? mix(SODIUM, LED, r.y) : r.y < 2.5 ? vec3(1.0, 0.04, 0.02) : r.y < 3.5 ? vec3(0.05, 1.0, 0.25) : r.y < 4.5 ? vec3(0.10, 0.25, 1.0) : vec3(1.0)) * r.x * k * lamp_rect.w * 9.0 * exp(-d * 0.000045);      // through the haze (fog_density in main.gd). The fog itself must stay off: it would add its colour once for every lamp
#ifdef WEATHER
	if (mist.x + mist.y + mist.w > 0.0) c *= 1.0 - mist_ray(INV_VIEW_MATRIX[3].xyz, normalize(mat3(INV_VIEW_MATRIX) * v.xyz), d, 0.5, TIME).a;
#endif
	v.xyz += vec3(VERTEX.xy * 2.0 * size, 0.0); v.xyz *= 1.0 - min(0.25, d * 0.1) / d;      // a little nearer, before its own housing
	POSITION = lamp_rect.w < 0.01 || d > 14000.0 ? vec4(2.0, 2.0, 2.0, 1.0) : PROJECTION_MATRIX * v;
}
void fragment() { float d = dot(q, q); ALBEDO = c * exp(-d * 5.0) * step(d, 1.0); }
