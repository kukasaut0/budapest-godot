shader_type spatial;
#include "night.gdshaderinc"
// Distant trees: one picture per tree, taken by make_impostors.gd from three heights. Hidden where nature.gd shows models.
render_mode world_vertex_coords, cull_disabled, alpha_to_coverage;
#include "tree_common.gdshaderinc"
uniform sampler2DArray impostor : source_color, filter_linear_mipmap, repeat_disable;
uniform float grow = 1.0;      // fewer, larger pictures far away (nature.gd)
varying flat vec3 tint; varying flat float layer; varying flat float kind; varying flat vec3 year; varying flat vec4 bloom; varying flat float bare; varying flat float shade; varying flat float show;
uniform float shadow_end = 1600.0;      // main.gd: how far shadows reach
const float LAYERS = 144.0;      // pictures of trees in leaf, then as many of bare ones
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; float e = INSTANCE_CUSTOM.z; float sx = length(MODEL_MATRIX[0].xyz) * grow; float sy = length(MODEL_MATRIX[1].xyz) * mix(1.0, grow, 0.5);
	vec3 c = o + vec3(0.0, e * 0.94 * sy, 0.0); vec3 v = PROJECTION_MATRIX[3][3] > 0.5 ? -CAMERA_DIRECTION_WORLD : normalize(CAMERA_POSITION_WORLD - c);      // for shadows it turns to the sun
	 float el = asin(clamp(v.y, -1.0, 1.0));
	kind = INSTANCE_CUSTOM.x; year = tree_year(kind, season.x, INSTANCE_CUSTOM.w); bloom = tree_blossom(kind, season.x, INSTANCE_CUSTOM.w); bare = year.x < 0.12 + 0.76 * fract(INSTANCE_CUSTOM.w * 11.3) && bloom.a < 0.3 ? 1.0 : 0.0;
	tint = tree_tint(kind, INSTANCE_CUSTOM.y); layer = bare * LAYERS + INSTANCE_CUSTOM.x * 3.0 + (el < 0.32 ? 0.0 : (el < 0.86 ? 1.0 : 2.0));
	vec3 r = normalize(vec3(v.z, 0.0, -v.x) + vec3(0.00001, 0.0, 0.0)); vec3 u = cross(v, r); vec2 k = (UV - 0.5) * vec2(2.0, -2.0); if (INSTANCE_CUSTOM.w > 0.5) UV.x = 1.0 - UV.x;
	VERTEX = c + r * k.x * e * sx + u * k.y * e * sy;
	NORMAL = normalize(r * k.x * 0.8 + u * k.y * 0.8 + v * 0.45 + vec3(0.0, 0.45, 0.0));
	shade = mix(1.0, 0.76, smoothstep(shadow_end * 0.75, shadow_end, distance(o, cam_pos)));      // further off nothing shades the crowns
	show = tree_show(tree_dist(o, cam_pos, INSTANCE_CUSTOM.w), tree_dist(o, cam_was, INSTANCE_CUSTOM.w), 2.0, SHADOW_PASS, FAR_SHADOW); if (show > 1.5) VERTEX = vec3(0.0, -1000.0, 0.0);
}
void fragment() {
	if (tree_gone(show, FRAGCOORD.xy, TIME)) discard;
	vec4 l = texture(impostor, vec3(UV, layer)); ALBEDO = bare > 0.5 ? mix(l.rgb, vec3(dot(l.rgb, vec3(0.33))), 0.55) * 0.72 : mix(leaf_colour(l.rgb, tint, kind, year), bloom.rgb * (0.4 + 1.6 * l.g), bloom.a); ALBEDO = mix(ALBEDO, vec3(0.74, 0.78, 0.84), season.y * (bare > 0.5 ? 0.25 : 0.55) * smoothstep(0.30, 0.85, UV.y < 0.5 ? 1.0 - UV.y : 0.5)); ALPHA = bare > 0.5 ? smoothstep(0.0, 0.02, l.a * 1.15 - 0.03 - 0.94 * fract(52.9829189 * fract(dot(floor(FRAGCOORD.xy) + 5.588238 * floor(mod(TIME * 60.0, 64.0)), vec2(0.06711056, 0.00583715))))) : l.a; ALPHA_SCISSOR_THRESHOLD = 0.5;      // no ALPHA_ANTIALIASING_EDGE: with it large trees vanish from zoomed pictures
	ALBEDO *= shade * (bare > 0.5 ? 1.0 : mix(1.0, 0.62, smoothstep(0.30, 0.80, UV.y)));      // crowns are darker below
	ROUGHNESS = 0.8; SPECULAR = 0.15; BACKLIGHT = vec3(0.028, 0.047, 0.015);
	EMISSION += ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX) * 0.55; HAZE
}
