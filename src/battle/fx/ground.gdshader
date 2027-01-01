shader_type spatial;
render_mode unshaded, depth_draw_never, shadows_disabled, blend_mix;
// What a skill leaves on the ground: 0 fire, 1 lava, 2 water, 3 warm light, 4 a whirl of darkness,
// 5 broken ground (rim = the glow in the cracks, goes out with life), 6 thin ice.
uniform int kind = 0;
uniform vec4 rim : source_color = vec4(1.0);
// Meters, so that the pattern has the same size everywhere.
uniform float radius = 2.0;
// Empty middle, 0..1 of the radius.
uniform float hole = 0.0;
// 1 = whole, 0 = gone.
uniform float life = 1.0;
uniform float seed = 0.0;

float hash(vec2 p) {
	p = fract(p * vec2(0.3183, 0.3678) + 0.1);
	p *= 17.0;
	return fract(p.x * p.y * (p.x + p.y));
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float a = atan(p.y, p.x);
	vec2 m = p * radius + seed * 7.0;
	float ragged = (noise(m * 1.7) - 0.5) * (kind == 3 || kind == 4 ? 0.02 : 0.16);
	float edge_at = 0.9 * smoothstep(0.0, 0.25, life) + ragged;
	float inside = 1.0 - smoothstep(edge_at - 0.03, edge_at, r);
	if (hole > 0.0) {
		inside *= smoothstep(hole - ragged - 0.03, hole - ragged, r);
	}
	float line = smoothstep(edge_at - 0.16 / radius, edge_at - 0.08 / radius, r) * inside;
	vec3 color;
	float alpha;
	if (kind == 5) {
		float rough = r + (noise(m * 2.3) - 0.5) * 0.45;
		float vein = 1.0 - smoothstep(0.0, 0.07, abs(noise(m * 1.5 + 3.0) - 0.5));
		float ray = 1.0 - smoothstep(0.0, 0.10 * r + 0.02, abs(sin(a * 3.5 + noise(m * 1.2) * 2.5)) * 0.5);
		float lines = max(vein, ray) * (1.0 - smoothstep(0.55, 0.95, rough));
		ALBEDO = mix(vec3(0.05, 0.035, 0.09), rim.rgb * 1.3, lines * smoothstep(0.3, 1.0, life));
		ALPHA = max((1.0 - smoothstep(0.25, 0.8, rough)) * 0.5, lines * 0.85) * smoothstep(0.0, 0.3, life);
	} else {
	if (kind == 0) {
		float n = noise(m * 2.1 + vec2(0.0, TIME * 1.6)) * 0.65 + noise(m * 4.7 - vec2(TIME * 0.8, 0.0)) * 0.35;
		color = mix(vec3(0.42, 0.03, 0.01), vec3(0.95, 0.20, 0.02), smoothstep(0.3, 0.55, n));
		color = mix(color, vec3(1.35, 0.62, 0.10), smoothstep(0.58, 0.78, n));
		alpha = 0.45 + 0.4 * smoothstep(0.35, 0.6, n);
	} else if (kind == 1) {
		vec2 q = m + vec2(sin(TIME * 0.5 + m.y), cos(TIME * 0.4 + m.x)) * 0.25;
		float vein = 1.0 - smoothstep(0.0, 0.16, abs(noise(q * 1.25) - 0.5));
		float vein2 = 1.0 - smoothstep(0.0, 0.12, abs(noise(q * 2.6 + 9.0) - 0.5));
		float heat = max(vein, vein2 * 0.6);
		color = mix(vec3(0.20, 0.035, 0.03), vec3(1.6, 0.42, 0.05), heat);
		alpha = 0.92;
	} else if (kind == 2) {
		vec2 q = m + vec2(TIME * 0.35, TIME * 0.2);
		float shine = 1.0 - smoothstep(0.0, 0.09, abs(noise(q * 1.8 + noise(m * 1.3 - TIME * 0.3) * 1.5) - 0.5));
		color = mix(vec3(0.05, 0.24, 0.52), vec3(0.55, 1.15, 1.5), shine * 0.75);
		alpha = 0.62 + shine * 0.25;
	} else if (kind == 6) {
		float cell = abs(noise(m * 1.1 + 4.0) - 0.5);
		float crack = 1.0 - smoothstep(0.0, 0.035, cell);
		float fine = 1.0 - smoothstep(0.0, 0.03, abs(noise(m * 2.7) - 0.5));
		float snow = smoothstep(0.55, 0.75, noise(m * 0.9 + 11.0));
		color = mix(vec3(0.07, 0.26, 0.46), vec3(0.22, 0.52, 0.76), noise(m * 0.7));
		color = mix(color, vec3(0.90, 1.05, 1.15), max(crack, max(fine * 0.45, snow * 0.35)));
		alpha = 0.72 + crack * 0.25;
	} else if (kind == 3) {
		float rays = 0.5 + 0.5 * sin(a * 9.0 + TIME * 0.7);
		float turn = smoothstep(0.60, 0.63, r) * (1.0 - smoothstep(0.65, 0.68, r)) * step(0.0, sin(a * 6.0 - TIME * 1.2));
		color = mix(vec3(1.0, 0.56, 0.12), vec3(1.15, 0.86, 0.34), 1.0 - r) * (1.0 + turn * 0.5);
		alpha = 0.42 + 0.12 * rays * (1.0 - r) + turn * 0.4;
	} else {
		float arms = smoothstep(0.1, 0.9, sin(a * 3.0 + log(max(r, 0.02)) * 5.0 + TIME * 4.0));
		color = mix(vec3(0.02, 0.0, 0.05), vec3(0.34, 0.08, 0.75), arms * smoothstep(0.12, 0.5, r));
		alpha = 0.85 - r * 0.25;
	}
	line *= rim.a;
	color = mix(color, rim.rgb * 1.3, line * 0.9);
	alpha = max(alpha, line * 0.95);
	ALBEDO = color;
	ALPHA = inside * alpha * smoothstep(0.0, 0.2, life);
	}
}
