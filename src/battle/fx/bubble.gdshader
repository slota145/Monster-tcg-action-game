shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;
// A thin skin of light: only its edge is seen, the hero inside stays clear.
uniform vec4 color : source_color = vec4(0.6, 0.85, 1.0, 1.0);

void fragment() {
	float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.6);
	ALBEDO = color.rgb * (0.9 + edge * 0.5);
	ALPHA = clamp(edge * 0.85 + 0.03, 0.0, 0.85) * color.a;
}
