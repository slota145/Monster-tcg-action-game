shader_type spatial;
render_mode unshaded, blend_add, cull_back, shadows_disabled, depth_draw_never;
// The light of the lighthouse in the air: bright at the lamp, gone at its end, soft at its sides.
// 1 = at the lamp, 0 = at the far end
varying float along;

void vertex() {
	along = clamp(0.5 - VERTEX.y / 60.0, 0.0, 1.0);
}

void fragment() {
	float side = pow(abs(dot(normalize(NORMAL), VIEW)), 1.6);
	ALBEDO = vec3(1.0, 0.86, 0.60);
	ALPHA = 0.34 * side * pow(along, 1.5);
}
