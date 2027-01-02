shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
// The sea of Nereth. COLOR.r says how deep the ground lies (0 = at the height of the land, 1 = 3 m below), level is the
// height of the water, COLOR.g how steep the ground is (foam needs a shore, not a flat), so the edge with its foam creeps over the sand when the tide turns.
uniform float level = 0.0;
// 1 = comes in, -1 = goes out: the lines of foam run with it.
uniform float flow = 0.0;
uniform float calm = 0.0;
varying vec2 spot;

void vertex() {
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

vec2 dice(vec2 p) {
	return fract(sin(vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)))) * 43758.5453);
}

// The net of light on shallow water: near its lines = 1.
float net(vec2 p, float t) {
	vec2 cell = floor(p);
	vec2 in_cell = fract(p);
	float near = 9.0;
	float next = 9.0;
	for (int x = -1; x <= 1; x++) {
		for (int y = -1; y <= 1; y++) {
			vec2 o = vec2(float(x), float(y));
			vec2 r = dice(cell + o);
			vec2 at = o + 0.5 + 0.4 * sin(t * (0.7 + r.x) + 6.28 * r) - in_cell;
			float d = dot(at, at);
			if (d < near) {
				next = near;
				near = d;
			} else if (d < next) {
				next = d;
			}
		}
	}
	return smoothstep(0.16, 0.0, sqrt(next) - sqrt(near));
}

void fragment() {
	float depth = level + COLOR.r * 3.0;
	vec2 p = spot * 0.55 + vec2(sin(spot.y * 0.5 + TIME * 0.5), cos(spot.x * 0.45 - TIME * 0.4)) * 0.25;
	float light = net(p, TIME * 0.7);
	float shallow = smoothstep(1.5, 0.1, depth);
	vec3 deep = mix(vec3(0.012, 0.050, 0.115), vec3(0.020, 0.085, 0.160), 0.5 + 0.5 * sin(spot.x * 0.21 + TIME * 0.35 + 2.0 * sin(spot.y * 0.17)));
	vec3 color = mix(deep, vec3(0.035, 0.34, 0.37), shallow * 0.85);
	color += vec3(0.10, 0.42, 0.42) * light * mix(0.10, 0.62, shallow);
	// the moon on the waves
	float wave = sin(spot.x * 1.7 + TIME * 1.1 + 1.6 * sin(spot.y * 0.9 - TIME * 0.6)) * sin(spot.y * 2.6 - TIME * 0.9 + spot.x * 0.35);
	color += vec3(0.50, 0.56, 0.80) * smoothstep(0.90, 1.0, wave) * 0.42;
	float alpha = max(mix(0.34, 1.0, smoothstep(0.0, 2.1, depth)), smoothstep(0.77, 0.85, COLOR.r));  // the bottom of the deep is not there
	float shore = mix(0.12, 1.0, smoothstep(0.05, 0.35, COLOR.g));
	// foam at the very edge, and lines that run to it
	float ragged = 0.035 * sin(spot.x * 3.1 + TIME) * sin(spot.y * 2.7 - TIME * 0.7);
	float edge = smoothstep(0.10, 0.02, depth + ragged) * (1.0 - calm * 0.6) * shore;
	float line = smoothstep(0.82, 1.0, sin((depth + ragged) * 21.0 + TIME * (1.3 + flow * 1.6))) * smoothstep(0.55, 0.08, depth) * (1.0 - calm) * shore;
	float foam = max(edge, line * 0.65);
	color = mix(color, vec3(0.72, 0.92, 0.95), foam);
	ALBEDO = color;
	ALPHA = clamp(max(alpha, foam * 0.85), 0.0, 1.0) * smoothstep(-0.05, 0.015, depth + ragged * 0.4);
}
