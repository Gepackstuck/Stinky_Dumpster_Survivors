shader_type canvas_item;
// Цветокоррекция ужаса для ВСЕГО кадра (игра + интерфейс): приглушённые цвета, ржавый оттенок, плотные тени, лёгкое дрожание
// и хроматическая «дрожь» по краям, редкие всплески помех. Неоновые рамки интерфейса становятся грязными, а не мультяшными.

uniform sampler2D screen_tex : hint_screen_texture, filter_linear;   // без мипмапов
uniform float saturation = 1.0;
uniform float darken = 1.0;        // >1 - плотнее тени
uniform vec3 tint = vec3(1.02, 1.0, 0.96);
uniform float aberration = 0.0005;
uniform float glitch = 0.25;
uniform float crt_flat = 1.0;
uniform float frame_flat = 1.0;
uniform float inset = 0.93;
uniform float barrel = 0.0;
uniform float corner_radius = 0.10;
uniform float scan = 0.0;
uniform float scan_lines = 270.0;
uniform float roll = 0.0;
uniform float roll_period = 12.0;
uniform float roll_sec = 2.5;
uniform float flicker = 0.0;
uniform float glare = 0.0;
uniform float wide = 1.0;
uniform float bezel = 0.012;
uniform sampler2D room_tex;
uniform bool use_room = false;
uniform float power = 1.0;
uniform float power_noise = 0.0;
uniform float body = 1.0;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453);
}

void fragment() {
	float aspect = SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x;
	float w = max(wide, 1.0);
	float k = 1.0 - crt_flat;
	float kf = 1.0 - frame_flat;
	float inset_e = mix(1.0, inset, kf);
	float barrel_e = barrel * k;
	float corner_e = corner_radius * kf;
	float scan_e = scan * k;
	float roll_e = roll * k;
	float glare_e = glare * k;
	vec2 pos = (SCREEN_UV - 0.5) * 2.0 / inset_e;
	pos.x *= w;
	pos *= vec2(1.0 + pos.y * pos.y * barrel_e, 1.0 + pos.x * pos.x * barrel_e);
	vec2 uv = vec2(pos.x / w, pos.y) * 0.5 + 0.5;
	vec2 pa = pos * vec2(aspect / w, 1.0);
	vec2 hs = vec2(aspect / w, 1.0);
	vec2 d = abs(pa) - hs + vec2(corner_e);
	float sdf = length(max(d, vec2(0.0))) + min(max(d.x, d.y), 0.0) - corner_e;
	bool inside = sdf < 0.0 && uv.x >= 0.0 && uv.x <= 1.0 && uv.y >= 0.0 && uv.y <= 1.0;
	if (!inside) {
		float room_scale = (32.0 / 9.0) / aspect;
		vec2 room_uv = vec2(0.5 + (SCREEN_UV.x - 0.5) / room_scale, SCREEN_UV.y);
		vec3 room_col = use_room ? texture(room_tex, room_uv).rgb : mix(vec3(0.10, 0.095, 0.085), vec3(0.04, 0.04, 0.035), SCREEN_UV.y);
		vec3 bezel_col = mix(vec3(0.08, 0.075, 0.07), vec3(0.03, 0.03, 0.03), SCREEN_UV.y);
		bezel_col += 0.04 * smoothstep(0.5, 0.0, distance(SCREEN_UV, vec2(0.12, 0.10)));
		float bezel_s = 2.0 * bezel * kf / inset_e + 0.0001;
		float to_bezel = kf * (1.0 - smoothstep(0.0, bezel_s, sdf));
		vec3 col = room_col;
		float body_e = body * kf;
		if (body_e > 0.0) {
			vec2 bp = (SCREEN_UV - 0.5) * 2.0 / inset_e * vec2(aspect, 1.0);
			vec2 bc = vec2(0.085, 0.02);
			vec2 bh = vec2(hs.x + 0.155, 1.12);
			float br = 0.11;
			vec2 db = abs(bp - bc) - bh + vec2(br);
			float sdb = length(max(db, vec2(0.0))) + min(max(db.x, db.y), 0.0) - br;
			float bmask = 1.0 - smoothstep(-0.003, 0.0, sdb);
			vec3 pl = mix(vec3(0.50, 0.47, 0.40), vec3(0.28, 0.26, 0.22), clamp(bp.y * 0.45 + 0.5, 0.0, 1.0));
			pl += 0.07 * smoothstep(0.6, 0.0, distance(bp, vec2(-hs.x * 0.7, -1.0)));
			pl *= 1.0 - 0.55 * smoothstep(-0.025, 0.0, sdb);
			pl *= 1.0 - 0.5 * (1.0 - smoothstep(0.0, 0.06, sdf));
			float dirt = hash(floor(bp * vec2(70.0, 40.0))) * 0.07 + hash(vec2(floor(bp.x * 90.0), 1.0)) * 0.05;
			pl *= 1.0 - dirt;
			float px = hs.x + 0.155;
			float knob1 = 1.0 - smoothstep(0.040, 0.046, distance(bp, vec2(px, -0.62)));
			float knob2 = 1.0 - smoothstep(0.040, 0.046, distance(bp, vec2(px, -0.36)));
			vec3 kc = vec3(0.16, 0.15, 0.14) + 0.12 * smoothstep(0.05, 0.0, distance(bp, vec2(px - 0.015, -0.64)));
			pl = mix(pl, kc, max(knob1, knob2));
			float mark1 = (1.0 - smoothstep(0.004, 0.008, abs(bp.x - px - 0.012))) * step(abs(bp.y + 0.62 + 0.02), 0.03) * knob1;
			pl = mix(pl, vec3(0.9, 0.85, 0.7), mark1);
			vec2 gq = abs(bp - vec2(px, 0.30)) - vec2(0.055, 0.24);
			float grille = 1.0 - smoothstep(0.0, 0.006, max(gq.x, gq.y));
			float slits = step(0.5, fract(bp.y * 46.0));
			pl = mix(pl, mix(vec3(0.07), vec3(0.2, 0.19, 0.17), slits), grille);
			float led = 1.0 - smoothstep(0.012, 0.016, distance(bp, vec2(px, 0.80)));
			pl = mix(pl, vec3(1.0, 0.18, 0.15) * (0.7 + 0.3 * sin(TIME * 3.0)), led);
			vec2 sq = abs(bp - vec2(px, 0.88)) - vec2(0.05, 0.015);
			float label = 1.0 - smoothstep(0.0, 0.004, max(sq.x, sq.y));
			pl = mix(pl, vec3(0.78, 0.72, 0.5), label * 0.8);
			col = mix(col, pl, bmask * body_e);
		}
		col = mix(col, bezel_col, to_bezel);
		COLOR = vec4(col, 1.0);
	} else {
		float edge = pow(distance(uv, vec2(0.5)) * 1.4, 2.0);
		float spike = step(0.985, hash(vec2(floor(TIME * 6.0), 3.0))) * glitch;
		float band = step(0.96, hash(vec2(floor(uv.y * 40.0), floor(TIME * 8.0)))) * spike;
		vec2 off = vec2(aberration * (0.4 + edge * 2.0) + band * 0.01, 0.0);
		float r = texture(screen_tex, uv + off).r;
		float g = texture(screen_tex, uv).g;
		float b = texture(screen_tex, uv - off).b;
		vec3 c = vec3(r, g, b);
		float l = dot(c, vec3(0.299, 0.587, 0.114));
		c = mix(vec3(l), c, saturation);
		c = pow(c, vec3(darken)) * tint;
		c += (hash(SCREEN_UV * vec2(1280.0, 720.0) + TIME) - 0.5) * 0.025;
		c *= 1.0 - scan_e * (0.5 - 0.5 * cos(uv.y * scan_lines * 6.2831853));
		c *= 1.0 + flicker * sin(TIME * 314.159) * k;
		float ph = mod(TIME, roll_period) / roll_sec;
		if (ph < 1.0) {
			c += roll_e * 0.05 * smoothstep(0.12, 0.0, abs(uv.y - ph));
		}
		c += glare_e * clamp(0.7 - (pos.x * 0.5 + pos.y * 0.5 + 0.5), 0.0, 1.0);
		float t = clamp(power, 0.0, 1.0);
		float pw = clamp(t * 3.0, 0.0, 1.0);
		float pv = clamp((t - 0.3333333) * 2.25, 0.0, 1.0);
		float e = 0.004;
		float half_w = mix(0.0, 0.5 + e, pw);
		float half_h = mix(0.015, 0.5 + e, pv);
		float dx = abs(uv.x - 0.5);
		float dy = abs(uv.y - 0.5);
		float wy = 1.0 - smoothstep(half_h - e, half_h, dy);
		float wx = 1.0 - smoothstep(half_w - e, half_w, dx);
		c *= wx * wy * (1.0 + (1.0 - pw) * wy * 1.5 + 1.3 * pv * (1.0 - pv) * 4.0);
		float snow = hash(uv * vec2(913.0, 517.0) + floor(TIME * 42.0) * vec2(7.0, 13.0));
		c = mix(c, vec3(snow), clamp(power_noise, 0.0, 1.0) * 0.85 * mix(0.2, 1.0, wx * wy));
		c *= mix(1.0, smoothstep(0.0, 0.006, -sdf), kf);
		COLOR = vec4(c, 1.0);
	}
}
