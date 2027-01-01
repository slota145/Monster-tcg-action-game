shader_type spatial;
// Cut crystal: light seems to run inside it and its edges shine. Colours come from the model.
render_mode cull_back, diffuse_burley;

uniform float hit = 0.0;

void fragment() {
	vec3 c = pow(COLOR.rgb, vec3(1.3));
	float front = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float rim = pow(1.0 - front, 2.6);
	// every facet bends the view another way, so each one shows other bands of light
	vec3 way = refract(-VIEW, NORMAL, 0.66);
	vec3 deep = (INV_VIEW_MATRIX * vec4(VERTEX + way * 0.22, 1.0)).xyz;
	float bands = sin(dot(deep, vec3(17.0, 11.0, 14.0)) + way.x * 9.0) * 0.5 + 0.5;
	float fine = sin(dot(deep, vec3(-31.0, 43.0, 27.0)) + way.y * 14.0) * 0.5 + 0.5;
	float inside = bands * bands * 0.7 + pow(fine, 6.0) * 0.5;
	ALBEDO = c * (0.45 + 0.35 * front);
	ROUGHNESS = 0.10;
	SPECULAR = 0.9;
	EMISSION = c * (0.08 + inside * 0.62) + mix(c, vec3(1.0), 0.3) * rim * 0.6 + vec3(1.0) * pow(fine * bands, 12.0) * 0.5;
	EMISSION = mix(EMISSION, vec3(1.6), hit);
}
