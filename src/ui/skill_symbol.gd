class_name SkillSymbol
extends RefCounted

## Simple signs, so a skill is known without reading.
## No skill = the dodge.
static func draw(on: CanvasItem, skill: Skill, at: Vector2, r: float, color: Color) -> void:
	if skill == null:
		for i: int in 2:
			var x := at.x - r * 0.6 + i * r * 0.7
			on.draw_polyline([Vector2(x, at.y - r * 0.6), Vector2(x + r * 0.55, at.y), Vector2(x, at.y + r * 0.6)], color, 5.0, true)
		return
	match skill.kind:
		Skill.Kind.SHOT:
			for i: int in skill.count:
				var way := Vector2.UP.rotated((i - (skill.count - 1) * 0.5) * 0.6)
				on.draw_line(at - way * r * 0.6 if skill.count == 1 else at + Vector2.DOWN * r * 0.6, at + way * r * 0.6, Color(color, color.a * 0.6), 4.0, true)
				on.draw_circle(at + way * r * 0.7, r * (0.45 if skill.radius > 0.7 else 0.26), color)
		Skill.Kind.SLASH:
			for i: int in 3:
				on.draw_arc(at + Vector2.DOWN * r * 0.7, r * (0.6 + i * 0.4), -PI * 0.78, -PI * 0.22, 16, color, 5.0, true)
		Skill.Kind.RUSH:
			on.draw_line(at + Vector2(-r, r) * 0.7, at + Vector2(r, -r) * 0.6, color, 6.0, true)
			on.draw_polyline([at + Vector2(0, -r * 0.7), at + Vector2(r, -r) * 0.7, at + Vector2(r * 0.7, 0)], color, 6.0, true)
		Skill.Kind.BLAST:
			on.draw_arc(at, r * 0.85, 0, TAU, 28, color, 4.0, true)
			for i: int in 8:
				var way := Vector2.UP.rotated(i * TAU / 8.0)
				on.draw_line(at + way * r * 0.15, at + way * r * (1.1 if skill.ultimate else 0.55), color, 4.0, true)
		Skill.Kind.LINE:
			for i: int in 3:
				var x := at.x + (i - 1) * r * 0.65
				var tall := r * (0.9 + 0.5 * (i % 2))
				on.draw_colored_polygon([Vector2(x - r * 0.34, at.y + r * 0.7), Vector2(x, at.y + r * 0.7 - tall), Vector2(x + r * 0.34, at.y + r * 0.7)], color)
		Skill.Kind.NOVA:
			for i: int in 3:
				on.draw_arc(at, r * (0.3 + i * 0.35), 0, TAU, 28, color, 4.0, true)
		Skill.Kind.SHIELD when skill.heal > 0.0:
			on.draw_rect(Rect2(at + Vector2(-0.22, -0.85) * r, Vector2(0.44, 1.7) * r), color)
			on.draw_rect(Rect2(at + Vector2(-0.85, -0.22) * r, Vector2(1.7, 0.44) * r), color)
		Skill.Kind.SHIELD:
			on.draw_colored_polygon([at + Vector2(-0.7, -0.75) * r, at + Vector2(0.7, -0.75) * r, at + Vector2(0.7, 0.1) * r, at + Vector2(0, 0.95) * r, at + Vector2(-0.7, 0.1) * r], color)
		Skill.Kind.RAIN:
			for i: int in 5:
				var spot := at + Vector2((i - 2) * r * 0.42, [0.1, -0.5, 0.45, -0.25, 0.35][i] * r)
				on.draw_line(spot + Vector2(-0.35, -0.55) * r, spot, Color(color, color.a * 0.5), 4.0, true)
				on.draw_circle(spot, r * 0.17, color)
		Skill.Kind.BEAM:
			on.draw_polyline([at + Vector2(-0.8, 0.5) * r, at + Vector2(0, -0.7) * r, at + Vector2(0.8, 0.5) * r], color, 6.0, true)
		Skill.Kind.BLINK:
			on.draw_arc(at + Vector2(-0.45, 0.35) * r, r * 0.4, 0, TAU, 20, Color(color, color.a * 0.5), 4.0, true)
			on.draw_circle(at + Vector2(0.45, -0.35) * r, r * 0.45, color)
		Skill.Kind.STORM:
			for i: int in 3:
				on.draw_arc(at, r * (0.35 + i * 0.32), i * 2.0, i * 2.0 + PI * 1.4, 24, color, 5.0, true)
