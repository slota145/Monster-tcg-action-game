shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// Lava that breathes: plates of crust drift on light. heat 1 = flows, 0 = dark, with thin cracks.
uniform float heat = 1.0;
varying vec2 spot;

void vertex() {
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

vec2 dice(vec2 p) {
	return fract(sin(vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)))) * 43758.5453);
}

void fragment() {
	float t = TIME * 0.35;
	vec2 p = spot * 0.62;
	p += vec2(sin(p.y * 1.3 + t), cos(p.x * 1.1 - t * 0.8)) * 0.22;
	vec2 cell = floor(p);
	vec2 in_cell = fract(p);
	float near = 9.0;
	float next = 9.0;
	float tone = 0.0;
	for (int x = -1; x <= 1; x++) {
		for (int y = -1; y <= 1; y++) {
			vec2 o = vec2(float(x), float(y));
			vec2 r = dice(cell + o);
			vec2 at = o + 0.5 + 0.38 * sin(t * (0.6 + r.x) + 6.28 * r) - in_cell;
			float d = dot(at, at);
			if (d < near) {
				next = near;
				near = d;
				tone = r.x;
			} else if (d < next) {
				next = d;
			}
		}
	}
	float edge = sqrt(next) - sqrt(near);
	float wide = mix(0.07, 0.34, heat);
	float light = smoothstep(wide, 0.0, edge);
	float slow = 0.5 + 0.5 * sin(spot.x * 0.35 + spot.y * 0.28 - TIME * 0.9 + tone * 2.0);
	vec3 crust = mix(vec3(0.030, 0.018, 0.024), vec3(0.34, 0.045, 0.012), heat * (0.35 + 0.65 * tone));
	crust = mix(crust, vec3(0.95, 0.20, 0.02), heat * smoothstep(0.55, 1.0, slow) * 0.6);
	vec3 glow = mix(vec3(0.75, 0.13, 0.02), vec3(1.9, 0.78, 0.16), light * (0.35 + 0.65 * heat));
	ALBEDO = mix(crust, glow, light * mix(0.55, 1.0, heat));
}
