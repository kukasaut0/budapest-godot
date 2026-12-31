// INSTANCE_CUSTOM for every tree: (variant = type * 3 + shape, tint, impostor half size, phase). Types in the order of TreeKit:
// 0 lime 1 plane 2 locust, pagoda tree 3 columns (Lombardy poplar) 4 spruce 5 shrub 6 maple 7 ash, hackberry, walnut 8 chestnut 9 fruit trees 10 pine 11 birch 12 willow 13 oak 14 globes 15 cypress, yew
const float LEAF_OF[16] = float[16](7.0, 8.0, 10.0, 11.0, 3.0, 12.0, 8.0, 10.0, 9.0, 12.0, 5.0, 11.0, 6.0, 13.0, 10.0, 3.0);      // cards 0 to 2: hedges only; 7 to 13: leaves.py
// in summer between these two; days: leaves come, turn, begin to fall, all down after so many days (0 = evergreen)
const vec3 GREEN_A[16] = vec3[16](vec3(0.50, 0.60, 0.42), vec3(0.56, 0.62, 0.40), vec3(0.56, 0.64, 0.46), vec3(0.40, 0.48, 0.36), vec3(0.40, 0.52, 0.44), vec3(0.42, 0.52, 0.36), vec3(0.52, 0.60, 0.38), vec3(0.54, 0.62, 0.42), vec3(0.42, 0.52, 0.34), vec3(0.50, 0.55, 0.40), vec3(0.80, 0.86, 0.72), vec3(0.50, 0.58, 0.48), vec3(0.62, 0.74, 0.60), vec3(0.44, 0.52, 0.32), vec3(0.54, 0.62, 0.42), vec3(0.42, 0.55, 0.45));
const vec3 GREEN_B[16] = vec3[16](vec3(0.80, 0.76, 0.50), vec3(0.84, 0.76, 0.46), vec3(0.76, 0.78, 0.50), vec3(0.50, 0.55, 0.46), vec3(0.58, 0.64, 0.46), vec3(0.78, 0.74, 0.50), vec3(0.80, 0.74, 0.44), vec3(0.78, 0.76, 0.48), vec3(0.62, 0.62, 0.38), vec3(0.75, 0.65, 0.45), vec3(1.10, 1.10, 0.85), vec3(0.66, 0.68, 0.54), vec3(0.88, 0.92, 0.66), vec3(0.66, 0.64, 0.38), vec3(0.76, 0.76, 0.48), vec3(0.60, 0.68, 0.50));
const vec4 YEAR[16] = vec4[16](vec4(100.0, 268.0, 292.0, 28.0), vec4(108.0, 285.0, 312.0, 40.0), vec4(118.0, 280.0, 298.0, 25.0), vec4(98.0, 278.0, 300.0, 25.0), vec4(0.0), vec4(88.0, 285.0, 318.0, 40.0), vec4(102.0, 274.0, 298.0, 24.0), vec4(116.0, 274.0, 294.0, 24.0), vec4(94.0, 250.0, 288.0, 28.0), vec4(102.0, 280.0, 300.0, 25.0), vec4(0.0), vec4(98.0, 268.0, 294.0, 28.0), vec4(84.0, 295.0, 322.0, 25.0), vec4(110.0, 286.0, 318.0, 70.0), vec4(114.0, 282.0, 300.0, 25.0), vec4(0.0));
const vec3 AUTUMN[16] = vec3[16](vec3(0.74, 0.55, 0.08), vec3(0.56, 0.36, 0.09), vec3(0.72, 0.62, 0.14), vec3(0.72, 0.56, 0.08), vec3(0.0), vec3(0.50, 0.30, 0.10), vec3(0.82, 0.42, 0.05), vec3(0.72, 0.54, 0.09), vec3(0.44, 0.21, 0.06), vec3(0.66, 0.24, 0.07), vec3(0.0), vec3(0.80, 0.62, 0.10), vec3(0.62, 0.56, 0.14), vec3(0.42, 0.23, 0.08), vec3(0.72, 0.60, 0.12), vec3(0.0));
const vec3 BARK[16] = vec3[16](vec3(0.13, 0.115, 0.09), vec3(0.30, 0.29, 0.23), vec3(0.12, 0.10, 0.08), vec3(0.14, 0.13, 0.10), vec3(0.13, 0.09, 0.07), vec3(0.12, 0.10, 0.08), vec3(0.13, 0.115, 0.09), vec3(0.16, 0.15, 0.125), vec3(0.12, 0.10, 0.085), vec3(0.12, 0.08, 0.07), vec3(0.165, 0.125, 0.10), vec3(0.50, 0.49, 0.46), vec3(0.13, 0.12, 0.09), vec3(0.12, 0.105, 0.085), vec3(0.13, 0.115, 0.09), vec3(0.14, 0.10, 0.08));
int tree_type(float variant) { return int(variant + 0.5) / 3; }
vec3 tree_tint(float variant, float t) { int sp = tree_type(variant); if (sp == 9 && fract(t * 13.7) > 0.90) return vec3(0.62, 0.17, 0.24);      // one fruit tree in ten is a cherry plum with dark red leaves
	return mix(GREEN_A[sp], GREEN_B[sp], t); }
// share of its leaves that a tree has, how far they have turned, how fresh they are; every tree some days earlier or later, in autumn up to two weeks (after photographs of 6, 19 and 23 October)
vec3 tree_year(float variant, float day, float phase) {
	vec4 y = YEAR[tree_type(variant)]; if (y.x < 1.0 || (y.x < 89.0 && y.x > 87.0 && fract(phase * 5.3) < 0.45)) return vec3(1.0, 0.0, 0.0);      // almost half of the shrubs are evergreen
	float d = day + (fract(phase * 3.7) - 0.5) * 14.0; float a = day - 13.0 + (fract(phase * 5.9) - 0.5) * 30.0; return vec3(smoothstep(y.x - 6.0, y.x + 12.0, d) * (1.0 - smoothstep(y.z, y.z + y.w, a + 5.0)), smoothstep(y.y, y.y + 34.0, a), 1.0 - smoothstep(y.x, y.x + 34.0, d));
}
// share of the clumps in blossom (w) and its colour: fruit trees in April, chestnuts in May, locusts after them
vec4 tree_blossom(float variant, float day, float phase) {
	int sp = tree_type(variant); float d = day + (fract(phase * 3.7) - 0.5) * 8.0;
	if (sp == 9) return vec4(mix(vec3(0.86, 0.60, 0.68), vec3(0.88, 0.85, 0.82), step(0.4, fract(phase * 9.1))), 0.92 * smoothstep(92.0, 98.0, d) * (1.0 - smoothstep(108.0, 117.0, d)));
	if (sp == 8) return vec4(0.80, 0.74, 0.66, 0.13 * smoothstep(117.0, 123.0, d) * (1.0 - smoothstep(133.0, 142.0, d)));
	if (sp == 2) return vec4(0.80, 0.78, 0.66, 0.24 * smoothstep(130.0, 135.0, d) * (1.0 - smoothstep(145.0, 152.0, d)) * step(0.35, fract(phase * 9.1)));
	return vec4(0.0);
}
const float SHADE = 0.70;      // leaves shade each other: a crown sends back 4 to 5 % of the light, a single leaf 7 (visible light)
vec3 leaf_colour(vec3 leaf, vec3 tint, float variant, vec3 year) {
	vec3 c = leaf * mix(tint, vec3(0.98, 0.92, 0.50), year.z * 0.5); c.g *= 0.86; c.rb = max(c.rb, vec2(0.72, 0.41) * c.g);      // between the patch "foliage" of colour charts (red 0.63, blue 0.37 of the green) and what a satellite measured over the woods of Buda in June (0.85, 0.60, with some haze)
	vec3 a = AUTUMN[tree_type(variant)]; a = mix(vec3(0.66, 0.61, 0.13), a, smoothstep(0.45, 1.0, year.y)); a = mix(a, vec3(dot(a, vec3(0.35, 0.55, 0.10))), 0.28); return SHADE * mix(c, a * dot(leaf, vec3(0.3, 0.6, 0.1)) * 2.9, year.y * (0.72 + 0.28 * step(0.3, fract(tint.r * 57.0))));
}
// twigs are thinner than a pixel from some metres on: then a speckle with their density, another one in every frame, which the smoothing over time turns into the grey veil that bare crowns are
float twig_alpha(float a, vec2 uv, float size, vec2 px, float time) {
	float mip = max(log2(max(length(fwidth(uv * size)) * 0.7, 0.001)), 0.0); float h = fract(52.9829189 * fract(dot(floor(px) + 5.588238 * floor(mod(time * 60.0, 64.0)), vec2(0.06711056, 0.00583715))));
	return a * 1.15 > mix(0.38, 0.03 + 0.94 * h, smoothstep(0.0, 1.2, mip)) ? 1.0 : 0.0;
}
// switch distance varies per tree, so no visible ring where the versions change
// Which of its three forms a tree has (0 full, 1 middle, 2 picture), now and before the last change: 1 = drawn whole, 0..1 = the share by which it has appeared, -1..0 = what has gone, 2 = not drawn.
uniform vec3 cam_pos; uniform vec2 ranges = vec2(110.0, 250.0); uniform vec3 cam_was; uniform vec2 ranges_was = vec2(0.0); uniform float turn = 1.0;
float tree_show(float now_d, float was_d, float lod, bool shadow, bool far) {      // in the shadows the pictures begin right behind the inner ring; in the second to fourth shadow map there are only pictures
	vec2 r = ranges; vec2 q = ranges_was; if (shadow) { r = far ? vec2(0.0) : r.xx; q = far ? vec2(0.0) : q.xx; }
	bool a = (now_d < r.x ? 0.0 : (now_d < r.y ? 1.0 : 2.0)) == lod; bool b = (was_d < q.x ? 0.0 : (was_d < q.y ? 1.0 : 2.0)) == lod;
	if (turn >= 1.0 || shadow) return (turn >= 0.5 ? a : b) ? 1.0 : 2.0;
	return a && b ? 1.0 : (a ? turn : (b ? -max(turn, 0.001) : 2.0));
}
bool tree_gone(float show, vec2 at, float time) {      // the two forms fill each other's gaps; the upscaler smooths the grain
	float g = fract(52.9829189 * fract(dot(at, vec2(0.06711056, 0.00583715))) + time * 7.0); return show < 1.0 && (show > 0.0 ? g > show : g <= -show);
}
float tree_dist(vec3 o, vec3 cam, float phase) { return distance(o, cam) * (0.88 + 0.24 * fract(phase * 7.3)); }
