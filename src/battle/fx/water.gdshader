shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// Running water: waves and geysers. UV.y = 0 at the top (foam), 1 at the bottom.
uniform float strength = 1.0;
uniform float speed = 2.5;
uniform float wide = 6.0;
// How white the top is.
uniform float foamy = 1.0;
// 1 = a column with a torn top and streaks that run up.
uniform float ragged = 0.0;

void fragment() {
	float x = UV.x * wide;
	float run = sin(x * 3.0 + sin(UV.y * 6.0 + TIME * speed * 2.0) * 1.2) * 0.5 + 0.5;
	float line = smoothstep(0.75, 0.95, sin(UV.y * 16.0 + TIME * speed * 4.0 + sin(x * 2.0) * 2.0) * 0.5 + 0.5);
	float foam = 1.0 - smoothstep(0.06, 0.15, UV.y + sin(x * 5.0 + TIME * 7.0) * 0.045);
	foam *= foamy;
	vec3 color = mix(vec3(0.04, 0.24, 0.62), vec3(0.14, 0.58, 0.98), run * 0.6 + (1.0 - UV.y) * 0.4);
	color = mix(color, vec3(0.45, 0.82, 1.0), line * 0.55);
	float streak = smoothstep(0.55, 0.95, sin(x * 9.0 + sin(UV.y * 5.0 + TIME * 16.0) * 1.1) * 0.5 + 0.5);
	color = mix(color, vec3(0.80, 0.95, 1.0), streak * ragged * (0.35 + foamy * 0.6));
	float torn = smoothstep(0.0, 0.05, UV.y - 0.12 - 0.12 * sin(x * 4.0 + TIME * 11.0) - 0.07 * sin(x * 11.0 - TIME * 17.0));
	ALBEDO = mix(color, vec3(0.88, 0.97, 1.0), foam);
	ALPHA = clamp(0.80 + foam * 0.2, 0.0, 1.0) * strength * mix(1.0, torn, ragged);
}
