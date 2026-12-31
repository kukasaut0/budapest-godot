// Shared photo surfaces (CC0). rgb = colour relative to the texture's mean, a = roughness.
// layers: 0 roof tile 1 slate 2 asphalt 3 old asphalt 4 slabs 5 fan setts 6 cobble 7 grass 8 leaf litter 9 soil 10 plaster 11 bark
uniform sampler2DArray surf_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray surf_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
vec4 surf(vec2 uv, float layer) { vec4 t = texture(surf_a, vec3(uv, layer)); return vec4(t.rgb * 2.5, t.a); }
// same surface at two scales, so the repeat is not visible from above
vec4 surf2(vec2 uv, float layer) {
	vec4 a = surf(uv, layer); vec4 b = surf(mat2(vec2(0.83, 0.56), vec2(-0.56, 0.83)) * uv * 0.23, layer);
	return vec4(a.rgb * mix(vec3(1.0), b.rgb, 0.55), a.a);
}
// xy of the normal map as a world-space offset along tangents t (u) and b (v)
vec3 bump(vec2 uv, float layer, vec3 n, vec3 t, vec3 b, float k) {
	vec2 m = texture(surf_n, vec3(uv, layer)).xy * 2.0 - 1.0; return normalize(n + (t * m.x + b * m.y) * k);
}
