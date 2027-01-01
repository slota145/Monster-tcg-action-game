shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// Low cones that lick like fire. Meant for a MultiMesh of cones with the base at y = -0.5.
uniform float life = 1.0;
uniform vec3 low : source_color = vec3(1.0, 0.72, 0.22);
uniform vec3 high : source_color = vec3(1.0, 0.27, 0.06);
varying float up;

void vertex() {
	float id = float(INSTANCE_ID) * 1.7;
	up = clamp(VERTEX.y + 0.5, 0.0, 1.0);
	float tall = (0.65 + 0.35 * sin(TIME * 11.0 + id * 3.1)) * smoothstep(0.0, 0.3, life);
	VERTEX.y = (VERTEX.y + 0.5) * tall - 0.02;
	VERTEX.x += sin(TIME * 7.0 + id) * 0.22 * up * up;
	VERTEX.z += cos(TIME * 6.0 + id * 2.0) * 0.18 * up * up;
	VERTEX.xz *= smoothstep(0.0, 0.2, life);
}

void fragment() {
	ALBEDO = mix(low * 1.15, high * 1.15, smoothstep(0.05, 0.6, up));
}
