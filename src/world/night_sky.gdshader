shader_type sky;
// Night: a violet glow over the horizon, stars and a big moon.
uniform vec3 moon_dir = vec3(0.35, 0.3, -1.0);
// Over Cyndra the lava lights the sky from below.
uniform float ember = 0.0;

float hash(vec3 p) {
	p = fract(p * 0.3183 + 0.1);
	p *= 17.0;
	return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

void sky() {
	float h = clamp(EYEDIR.y, 0.0, 1.0);
	vec3 c = mix(vec3(0.15, 0.055, 0.20), vec3(0.035, 0.03, 0.12), smoothstep(0.0, 0.32, h));
	c = mix(c, vec3(0.007, 0.009, 0.036), smoothstep(0.25, 0.9, h));
	c += vec3(0.17, 0.06, 0.05) * exp(-h * 16.0);
	vec3 cell = EYEDIR * 95.0;
	float s = hash(floor(cell));
	float dist = length(fract(cell) - 0.5);
	c += vec3(0.8, 0.88, 1.0) * step(0.988, s) * smoothstep(0.34, 0.05, dist) * smoothstep(0.04, 0.3, h)
			* (0.6 + 0.4 * sin(TIME * (1.0 + s * 40.0 - 39.0) + s * 900.0));
	float d = distance(EYEDIR, normalize(moon_dir));
	float moon = smoothstep(0.092, 0.089, d);
	vec3 m = normalize(moon_dir);
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), m));
	vec2 p = vec2(dot(EYEDIR, side), dot(EYEDIR, cross(m, side))) / 0.09;
	float marks = 1.0;  // a few round seas
	marks -= 0.13 * smoothstep(0.36, 0.33, length(p - vec2(-0.3, 0.28)));
	marks -= 0.10 * smoothstep(0.24, 0.21, length(p - vec2(0.35, 0.05)));
	marks -= 0.12 * smoothstep(0.17, 0.14, length(p - vec2(-0.1, -0.42)));
	marks -= 0.09 * smoothstep(0.12, 0.09, length(p - vec2(0.5, 0.5)));
	c = mix(c, vec3(0.86, 0.74, 0.52) * marks * marks, moon);
	c += vec3(0.22, 0.14, 0.16) * exp(-max(d - 0.09, 0.0) * 8.0) * (1.0 - moon) * 0.55;
	c += vec3(0.34, 0.07, 0.03) * ember * exp(-h * 3.5);
	COLOR = c;
}
