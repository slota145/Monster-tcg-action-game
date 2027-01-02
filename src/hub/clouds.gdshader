shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Clouds of mist under the town, seen from above. They drift back as the colossus walks.
uniform vec4 color : source_color = vec4(0.45, 0.38, 0.66, 0.6);
uniform sampler2D clouds : repeat_enable, filter_linear_mipmap;
uniform vec2 speed = vec2(0.02, 0.0);

void fragment() {
	float a = texture(clouds, UV * 2.0 + TIME * speed).r;
	float b = texture(clouds, UV * 5.3 + TIME * speed * 2.1 + 0.37).r;
	float n = a * 0.68 + b * 0.32;
	float edge = smoothstep(0.5, 0.36, length(UV - 0.5));
	ALBEDO = mix(color.rgb * 0.55, color.rgb * 1.25, smoothstep(0.45, 0.8, n));
	ALPHA = smoothstep(0.34, 0.72, n) * edge * color.a;
}
