shader_type spatial;
render_mode unshaded, cull_disabled;

uniform sampler2D sheet : filter_nearest;
uniform float cells = 12.0;
uniform float clock = 0.0;
uniform float rise = 0.0;
uniform float open = 0.0;
uniform float grin = 0.0;

float pick(float at) {
	return fract(sin(at * 91.7) * 4375.85);
}

vec3 trees(vec3 under, vec2 at, float count, float top, float seed, vec3 body, vec3 rim) {
	float column = floor(at.x * count + seed);
	float x = fract(at.x * count + seed) + sin(clock * 1.1 + column) * 0.03 * (1.0 - at.y);
	float y = (at.y - top - pick(column + seed) * 0.08) / (1.0 - top);
	if (y < 0.0 || y > 1.0 || x < 0.0 || x > 1.0) {
		return under;
	}
	float kind = floor(pick(column * 3.1 + seed) * cells);
	vec4 mask = texture(sheet, vec2((kind + x) / cells, y));
	if (mask.a < 0.5) {
		return under;
	}
	return mix(body, rim, mask.r);
}

float eye(vec2 at, vec2 middle, float size, float lids) {
	return step(length((at - middle) * vec2(1.0, 1.24 / max(lids, 0.001))), size);
}

void fragment() {
	vec2 grid = vec2(96.0, 118.0);
	vec2 at = (floor(UV * grid) + 0.5) / grid;
	vec3 color = mix(vec3(0.004, 0.008, 0.035), vec3(0.02, 0.05, 0.085), at.y);
	color = mix(color, vec3(0.55, 0.52, 0.34), eye(at, vec2(0.79, 0.14), 0.08, 1.0));
	color = trees(color, at, 3.4, 0.32, 0.37, vec3(0.006, 0.016, 0.024), vec3(0.03, 0.045, 0.1));
	vec2 head = (at - vec2(0.48 + sin(clock * 0.8) * 0.012, mix(1.45, 0.45, rise))) * vec2(1.0, 0.86);
	float angle = atan(head.y, head.x);
	float edge = 0.38 + sin(angle * 11.0) * 0.014 + sin(angle * 5.0 + clock) * 0.012;
	if (length(head) < edge) {
		color = mix(vec3(0.0015, 0.001, 0.004), vec3(0.06, 0.012, 0.05), smoothstep(edge - 0.04, edge, length(head)));
		vec2 left = vec2(-0.15, -0.11);
		vec2 right = vec2(0.14, -0.07);
		float white = max(eye(head, left, 0.07, open), eye(head, right, 0.105, open));
		vec2 stare = vec2(sin(clock * 2.3) * 0.006, 0.012);
		float pupil = max(eye(head, left + stare, 0.016, open), eye(head, right + stare, 0.022, open));
		color = mix(color, vec3(1.0, 0.72, 0.03), white);
		color = mix(color, vec3(0.02, 0.0, 0.0), pupil * white);
		float jaw = abs(head.y - 0.17 + head.x * head.x * 1.5);
		float tooth = abs(fract(head.x * 15.0) - 0.5) * 2.0;
		float mouth = step(abs(head.x), 0.24) * step(jaw, 0.07 * grin);
		color = mix(color, vec3(0.16, 0.0, 0.01), mouth);
		color = mix(color, vec3(0.75, 0.68, 0.45), mouth * step(tooth * 0.07 * grin, jaw));
	}
	color = trees(color, at, 2.3, 0.82, 0.11, vec3(0.001, 0.003, 0.006), vec3(0.015, 0.02, 0.05));
	ALBEDO = color;
}
