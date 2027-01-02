shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// A thin waterfall: pale streaks run down.
varying vec3 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	float streak = sin(at.x * 9.0 + sin(at.y * 0.7) * 0.8) * 0.5 + 0.5;
	float run = sin(at.y * 2.1 + TIME * 9.0 + at.x * 5.0) * 0.5 + 0.5;
	float fine = sin(at.y * 5.3 + TIME * 15.0 - at.x * 11.0) * 0.5 + 0.5;
	float light = streak * 0.45 + run * 0.35 + fine * 0.2;
	ALBEDO = mix(vec3(0.16, 0.24, 0.48), vec3(0.68, 0.80, 1.0), light * light);
	ALPHA = (0.28 + 0.45 * light) * smoothstep(-13.5, -8.0, at.y);
}
