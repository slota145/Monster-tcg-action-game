shader_type spatial;
render_mode cull_disabled;
// Stone broken into cells with light in the gaps: the rolling boulder and the shell of rock.
uniform vec3 stone : source_color = vec3(0.56, 0.52, 0.50);
uniform vec3 seam : source_color = vec3(1.0, 0.74, 0.25);
uniform float cells = 2.6;
// Above this height nothing is drawn, so that the hero inside is seen.
uniform float cut = 99.0;
varying vec3 here;

vec3 spot(vec3 p) {
	p = vec3(dot(p, vec3(12.7, 31.1, 74.7)), dot(p, vec3(26.9, 18.3, 24.6)), dot(p, vec3(11.3, 27.1, 12.4)));
	return fract(sin(p) * 437.58);
}

void vertex() {
	here = VERTEX;
}

void fragment() {
	vec3 p = here * cells;
	vec3 cell = floor(p);
	float near = 9.0;
	float second = 9.0;
	float tone = 0.0;
	for (int x = -1; x <= 1; x++) {
		for (int y = -1; y <= 1; y++) {
			for (int z = -1; z <= 1; z++) {
				vec3 c = cell + vec3(float(x), float(y), float(z));
				vec3 s = spot(c);
				float d = length(c + 0.15 + s * 0.7 - p);
				if (d < near) {
					second = near;
					near = d;
					tone = s.x;
				} else if (d < second) {
					second = d;
				}
			}
		}
	}
	float gap = 1.0 - smoothstep(0.03, 0.10, second - near);
	if (here.y > cut + (tone - 0.5) * 0.35) {
		discard;
	}
	ALBEDO = mix(stone * (0.75 + tone * 0.5), vec3(0.1, 0.05, 0.02), gap);
	EMISSION = seam * gap * 1.1 + stone * (1.0 - gap) * (0.22 + tone * 0.16);
	ROUGHNESS = 1.0;
}
