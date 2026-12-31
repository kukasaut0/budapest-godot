// light of the headlamps on the road before a moving car: a flat patch that slides along like the car itself (vehicle.gdshader)
shader_type spatial;
render_mode unshaded, blend_add, fog_disabled, depth_draw_never, cull_disabled, shadows_disabled;
uniform float blend = 1.0; uniform float night = 0.0;
varying vec2 q;
void vertex() {
	q = UV; float back = 1.0 - blend; vec2 d = INSTANCE_CUSTOM.yz; vec3 f = MODEL_MATRIX[2].xyz; float run = length(d);
	float t = -INSTANCE_CUSTOM.w * back; mat2 r = mat2(vec2(cos(t), -sin(t)), vec2(sin(t), cos(t))); VERTEX.xz = r * VERTEX.xz;
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - vec3(d.x, f.y / max(length(f.xz), 0.01) * run * sign(dot(f.xz, d) + 0.0001), d.y) * back;
	vec4 v = VIEW_MATRIX * vec4(w, 1.0); float far = length(v.xyz); v.xyz *= 1.0 - min(0.12, far * 0.004);      // above bumps of the road
	POSITION = night < 0.05 || far > 900.0 ? vec4(2.0, 2.0, 2.0, 1.0) : PROJECTION_MATRIX * v;
}
void fragment() {
	float x = abs(q.x - 0.5) * 2.0; float cone = 0.30 + 0.70 * q.y; float side = 1.0 - smoothstep(cone * 0.35, cone, x);
	ALBEDO = vec3(1.0, 0.90, 0.72) * night * side * smoothstep(0.0, 0.10, q.y) * pow(1.0 - q.y, 1.8) * 0.085;
}
