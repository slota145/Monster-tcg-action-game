shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
// A soft sheet of mist standing across the land.
uniform vec4 color : source_color = vec4(0.36, 0.25, 0.48, 1.0);
uniform sampler2D clouds : repeat_enable, filter_linear_mipmap;
uniform float speed = 0.01;

void fragment() {
	float n = texture(clouds, vec2(UV.x * 2.0 + TIME * speed, UV.y * 0.5)).r;
	float edge = smoothstep(0.0, 0.2, UV.x) * smoothstep(1.0, 0.8, UV.x);
	ALBEDO = color.rgb;
	ALPHA = clamp(smoothstep(0.1, 1.0, UV.y + (n - 0.5) * 0.9), 0.0, 1.0) * smoothstep(1.0, 0.7, UV.y) * edge * color.a;
}
