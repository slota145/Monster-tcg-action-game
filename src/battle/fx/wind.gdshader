shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
// Streaks that run around a cylinder without caps: twisters, storms, pulling darkness, rings of sound.
uniform vec4 color : source_color = vec4(0.6, 1.0, 0.9, 1.0);
uniform float speed = 9.0;
uniform float twist = 5.0;
uniform float strength = 1.0;
uniform float solid = 0.05;

void fragment() {
	float a = UV.x * TAU;
	float y = UV.y;
	float one = sin(a * 2.0 + y * twist * 2.0 - TIME * speed);
	float two = sin(a * 3.0 - y * twist + 1.7 - TIME * speed * 1.3 + sin(y * 17.0));
	float streak = smoothstep(0.55, 0.95, one) + smoothstep(0.7, 1.0, two) * 0.7;
	float fade = smoothstep(0.0, 0.16, y) * (1.0 - smoothstep(0.82, 1.0, y));
	ALBEDO = color.rgb * (1.0 + streak * 0.5);
	ALPHA = clamp((solid + streak * 0.55) * fade, 0.0, 1.0) * strength * color.a;
}
