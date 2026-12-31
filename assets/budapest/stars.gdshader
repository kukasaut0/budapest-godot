shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;
// Real stars (tools/budapest/stars.py): direction in the instance, turned by the node; INSTANCE_CUSTOM = magnitude, colour index
uniform sampler2D clouds : filter_linear, repeat_enable, hint_default_transparent; uniform float strength = 0.0;
varying flat vec3 tone; varying flat float bright;
void vertex() {
	vec3 d = normalize(mat3(MODEL_MATRIX) * vec3(INSTANCE_CUSTOM.xyz)); float m = INSTANCE_CUSTOM.w; float hazy = smoothstep(0.02, 0.35, d.y);
	vec4 c = textureLod(clouds, vec2(atan(d.z, d.x) / TAU, sqrt(asin(clamp(d.y, 0.0, 1.0)) / (PI * 0.5))), 0.0);
	float e = pow(10.0, -0.4 * (m - 1.0)); float blink = 1.0 + 0.25 * (1.0 - d.y) * sin(TIME * (5.0 + 4.0 * fract(m * 37.0)) + m * 90.0); bright = clamp(e * 1.6, 0.05, 6.0) * blink * hazy * (1.0 - c.a) * strength; tone = COLOR.rgb;
	vec4 p = PROJECTION_MATRIX * vec4(mat3(VIEW_MATRIX) * d * 1000.0, 1.0); float px = mix(1.5, 3.4, clamp((2.6 - m) / 4.0, 0.0, 1.0)); p.xy += VERTEX.xy * 2.0 * px * 2.0 / VIEWPORT_SIZE * p.w; p.z = 0.000001 * p.w;
	POSITION = d.y > 0.0 && bright > 0.004 ? p : vec4(0.0, 0.0, -1.0, 1.0);
}
void fragment() { float r = length(UV - 0.5) * 2.0; ALBEDO = tone * bright * smoothstep(1.0, 0.1, r); }
