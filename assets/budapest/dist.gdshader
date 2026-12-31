shader_type spatial;
render_mode cull_disabled;
// Far-away houses (bake_city.gd, _shell), seen from kilometres off: the house's own colours, windows only as an average. COLOR.a: 1 = roof.
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform float night = 0.0;
varying vec3 w;
#include "season.gdshaderinc"
#include "mist.gdshaderinc"
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 vn = normalize(cross(dFdy(VERTEX), dFdx(VERTEX))); if (dot(vn, VIEW) < 0.0) vn = -vn; NORMAL = vn; float roof = step(0.5, COLOR.a);
	float d = texture(noise_tex, w.xz * 0.03 + w.y * 0.02).r; ROUGHNESS = 0.85; SPECULAR = 0.2;
	ALBEDO = COLOR.rgb * mix(mix(0.62, 0.80, d), mix(0.8, 1.1, d), roof); ALBEDO = mix(ALBEDO, vec3(0.70, 0.74, 0.80), season.y * roof * 0.9); EMISSION = vec3(1.0, 0.58, 0.25) * night * (1.0 - roof) * 0.016;
	HAZE
}
