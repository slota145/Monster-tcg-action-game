shader_type spatial;
render_mode unshaded, blend_mix, cull_back, shadows_disabled, depth_draw_never;
// A soap bubble: clear in the middle, bright at its edge, with one small light on it.
uniform vec3 color : source_color = vec3(0.5, 0.94, 0.92);

void fragment() {
	float edge = pow(1.0 - abs(dot(normalize(NORMAL), VIEW)), 1.8);
	float spark = smoothstep(0.93, 0.97, dot(normalize(NORMAL), normalize(vec3(-0.45, 0.55, 0.70))));
	ALBEDO = mix(color * 1.25, vec3(1.3), spark);
	ALPHA = clamp(0.10 + edge * 0.95 + spark, 0.0, 1.0);
}
