shader_type spatial;
render_mode cull_disabled, alpha_to_coverage;
#include "night.gdshaderinc"
#include "surf.gdshaderinc"
#include "tree_common.gdshaderinc"
uniform sampler2DArray leaf_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float lod = 0.0;   // 0 near, 1 middle
varying flat float layer; varying flat float kind; varying flat vec3 year; varying flat vec4 bloom; varying flat vec3 tint; varying float part; varying float thin; varying float ao; varying flat float show;
void vertex() {
	if (FAR_SHADOW) { VERTEX = vec3(0.0, -1000.0, 0.0); show = 2.0; }      // there the pictures cast the shadows
	else {
	kind = INSTANCE_CUSTOM.x; layer = LEAF_OF[tree_type(kind)]; year = tree_year(kind, season.x, INSTANCE_CUSTOM.w); bloom = tree_blossom(kind, season.x, INSTANCE_CUSTOM.w);
	bloom.a = UV2.x > 0.5 && COLOR.g < bloom.a ? 1.0 : 0.0;
	if (UV2.x > 0.5 && bloom.a < 0.5 && COLOR.g >= year.x) { layer = 4.0; if (fract(COLOR.g * 7.31) > 0.62) VERTEX = vec3(0.0); }      // this clump is bare: twigs
	tint = tree_tint(INSTANCE_CUSTOM.x, INSTANCE_CUSTOM.y); part = UV2.x; thin = COLOR.g; ao = COLOR.r; vec3 o = MODEL_MATRIX[3].xyz;
	float g = sin(TIME * 0.9 + o.x * 0.05 + o.z * 0.04) * 0.5 + 0.5; float f = sin(TIME * 3.1 + INSTANCE_CUSTOM.w * 6.28 + VERTEX.x * 1.7 + VERTEX.z * 1.3);
	VERTEX.x += UV2.y * (0.10 * g + 0.012 * f); VERTEX.z += UV2.y * 0.010 * f;      // a stronger flutter is smeared by the upscaler
	show = tree_show(tree_dist(o, cam_pos, INSTANCE_CUSTOM.w), tree_dist(o, cam_was, INSTANCE_CUSTOM.w), lod, SHADOW_PASS, false); if (show > 1.5) VERTEX = vec3(0.0, -1000.0, 0.0);      // the shadows of the outer middle ring come from the pictures (tree_far.gdshader), at a hundredth of the triangles
	}
}
void fragment() {
	if (tree_gone(show, FRAGCOORD.xy, TIME)) discard;
	vec3 up = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
	if (part < 0.5) { vec4 b = surf(UV, 11.0); vec3 bark = BARK[tree_type(kind)]; ALBEDO = mix(bark, min(bark, vec3(0.115, 0.095, 0.075)), thin) * b.rgb; ROUGHNESS = 0.95; SPECULAR = 0.1; ALPHA = 1.0; }
	else {
		vec4 l = texture(leaf_tex, vec3(UV, layer)); bool twig = layer > 3.5 && layer < 4.5; ALPHA = twig ? twig_alpha(l.a, UV, 512.0, FRAGCOORD.xy, TIME) : l.a; ALBEDO = (twig ? mix(l.rgb, vec3(dot(l.rgb, vec3(0.33))), 0.55) * 0.72 : bloom.a > 0.5 ? bloom.rgb * (0.55 + 2.2 * l.g) : leaf_colour(l.rgb, tint, kind, year)) * ao; ALBEDO = mix(ALBEDO, vec3(0.74, 0.78, 0.84), season.y * (twig ? 0.30 : 0.62) * smoothstep(0.55, 0.95, ao));
		NORMAL = normalize((FRONT_FACING ? NORMAL : -NORMAL) + 0.45 * up + 0.2 * VIEW); ROUGHNESS = 0.72; SPECULAR = 0.2; BACKLIGHT = twig ? vec3(0.0) : mix(vec3(0.036, 0.062, 0.018), AUTUMN[tree_type(kind)] * 0.18, year.y) * ao;
	}
	if (part > 0.5 && PROJECTION_MATRIX[3][3] < 0.5) ALPHA *= smoothstep(0.10, 0.32, abs(dot(normalize(cross(dFdx(VERTEX), dFdy(VERTEX))), VIEW)));      // a card seen from its edge would be a green streak; not for the shadows, whose view is parallel
	ALPHA_SCISSOR_THRESHOLD = 0.42; ALPHA_ANTIALIASING_EDGE = 0.55; ALPHA_TEXTURE_COORDINATE = UV * 512.0;
	EMISSION += ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX) * (part > 0.5 ? 0.55 : 0.8); THING_SKY HAZE
}
