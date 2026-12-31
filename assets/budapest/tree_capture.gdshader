shader_type spatial;
// Flat colour of a tree for the impostor pictures (used only by make_impostors.gd), once in leaf and once bare. The colours of the season are applied later per tree.
render_mode unshaded, cull_disabled;
#include "surf.gdshaderinc"
#include "tree_common.gdshaderinc"
uniform sampler2DArray leaf_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable; uniform bool bare = false;
varying flat float layer; varying float part; varying float ao; varying flat vec3 bark;
void vertex() {
	int sp = tree_type(INSTANCE_CUSTOM.x); layer = LEAF_OF[sp]; bark = BARK[sp] * 1.5; part = UV2.x; ao = COLOR.r;
	if (bare && part > 0.5 && YEAR[sp].x > 1.0) { layer = 4.0; if (fract(COLOR.g * 7.31) > 0.62) VERTEX = vec3(0.0); }
}
void fragment() {
	if (part < 0.5) ALBEDO = bark * surf(UV, 11.0).rgb;
	else { vec4 l = texture(leaf_tex, vec3(UV, layer)); if (l.a < (layer > 3.5 && layer < 4.5 ? 0.18 : 0.42)) discard; ALBEDO = l.rgb * ao; }
}
