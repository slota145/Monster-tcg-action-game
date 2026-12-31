shader_type spatial;
render_mode unshaded, depth_draw_never, shadows_disabled, blend_mix;
// A sign on the ground: circle, cone or strip, with an edge and a filling part (0..1).
uniform vec4 color : source_color = vec4(1.0);
uniform float fill = 0.0;
// 0 = circle, 1 = cone (opens to +X), 2 = strip
uniform int shape = 0;
uniform float half_angle = 0.5;
uniform float strength = 1.0;

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float inside;
	float edge;
	float done;
	if (shape == 2) {
		inside = 1.0;
		edge = max(smoothstep(0.86, 0.94, abs(p.y)), smoothstep(0.96, 0.98, abs(p.x)));
		done = step(UV.x, fill);
	} else {
		inside = step(r, 1.0);
		edge = smoothstep(0.92, 0.96, r);
		if (shape == 1) {
			float a = abs(atan(p.y, p.x));
			inside *= step(a, half_angle);
			edge = max(edge, smoothstep(half_angle - 0.06 / max(r, 0.1), half_angle, a));
		}
		done = step(r, fill);
	}
	ALBEDO = color.rgb * (1.0 + edge * 0.8);
	ALPHA = inside * clamp(0.16 + done * 0.26 + edge * 0.75, 0.0, 1.0) * color.a * strength;
}
