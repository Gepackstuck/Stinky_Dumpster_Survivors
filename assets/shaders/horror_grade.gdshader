shader_type canvas_item;
// Цветокоррекция ужаса для ВСЕГО кадра: приглушённые цвета, ржавый оттенок, плотные тени, лёгкое дрожание
// и хроматическая «дрожь» по краям. Кадр показывается на экранах корпуса телевизора (текстура body_tex),
// вне корпуса рисуется комната.

uniform sampler2D screen_tex : hint_screen_texture, filter_linear;   // живой кадр всего вьюпорта
uniform sampler2D body_tex : filter_nearest;                         // корпус ТВ, вырезы под экраны прозрачные
uniform sampler2D frozen_tex : filter_linear;                        // замороженный кадр боя
uniform bool use_frozen = false;
uniform float saturation = 1.0;
uniform float darken = 1.0;
uniform vec3 tint = vec3(1.02, 1.0, 0.96);
uniform float aberration = 0.0005;
uniform float glitch = 0.25;
uniform float crt_flat = 1.0;
uniform float frame_flat = 1.0;
uniform float barrel = 0.0;
uniform float scan = 0.0;
uniform float scan_lines = 270.0;
uniform float roll = 0.0;
uniform float roll_period = 12.0;
uniform float roll_sec = 2.5;
uniform float flicker = 0.0;
uniform float glare = 0.0;
uniform float barrel_gain_flat = 1.0;
uniform sampler2D room_tex;
uniform bool use_room = false;
uniform float room_margin = 1.2;
uniform float room_aspect = 3.5556;
uniform float power = 1.0;
uniform float power_noise = 0.0;
uniform float tune = 0.0;
uniform vec2 body_size = vec2(2036.0, 928.0);
uniform vec4 rect_main = vec4(48.0, 48.0, 1360.0, 764.0);
uniform vec4 rect_top = vec4(1464.0, 56.0, 360.0, 204.0);
uniform vec4 rect_bottom = vec4(1464.0, 332.0, 360.0, 204.0);
uniform vec4 view_rect = vec4(0.0, 0.0, 2036.0, 928.0);
uniform int live_target = 0;      // 0 большой экран, 1 верхний монитор, 2 нижний монитор
uniform float barrel_free = 0.55;
uniform float barrel_gain = 2.4;
uniform float monitor_idle = 1.0;
uniform sampler2D mon_top_tex : filter_nearest;
uniform sampler2D mon_bottom_tex : filter_nearest;
uniform sampler2D scale_tex : filter_nearest;
uniform vec4 rect_scale = vec4(824.0, 852.0, 584.0, 40.0);
uniform bool use_scale = false;
uniform float mon_active = 0.0;
uniform sampler2D frozen_ui_tex : filter_linear;
uniform bool use_frozen_ui = false;
uniform vec4 frozen_ui_view = vec4(0.0, 0.0, 2036.0, 928.0);
uniform float monitor_fade = 1.0; // 1 - на неживых мониторах анимированный снег
uniform vec2 jelly = vec2(0.0);
uniform float jelly_monitor = 0.008;

vec2 shifted(vec2 lp) {
	return clamp(lp - jelly * jelly_monitor, vec2(0.0), vec2(1.0));
}

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453);
}

vec2 ab_offset(vec2 uv) {
	float edge = pow(distance(uv, vec2(0.5)) * 1.4, 2.0);
	float spike = step(0.985, hash(vec2(floor(TIME * 6.0), 3.0))) * glitch;
	float band = 0.0;
	if (spike > 0.0) {
		band = step(0.96, hash(vec2(floor(uv.y * 40.0), floor(TIME * 8.0)))) * spike;
	}
	return vec2(aberration * (0.4 + edge * 2.0) + band * 0.01, 0.0);
}

vec3 grade_common(vec3 c, vec2 uv, vec2 pos, vec2 sc) {
	float k = 1.0 - crt_flat;
	float scan_e = scan * k;
	float roll_e = roll * k;
	float glare_e = glare * k;
	float l = dot(c, vec3(0.299, 0.587, 0.114));
	c = mix(vec3(l), c, saturation);
	if (darken != 1.0) {
		c = pow(c, vec3(darken)) * tint;
	} else {
		c *= tint;
	}
	c += (hash(sc * vec2(1280.0, 720.0) + TIME) - 0.5) * 0.025;
	c *= 1.0 - scan_e * (0.5 - 0.5 * cos(uv.y * scan_lines * 6.2831853));
	c *= 1.0 + flicker * sin(TIME * 314.159) * k;
	float ph = mod(TIME, roll_period) / roll_sec;
	if (ph < 1.0) {
		c += roll_e * 0.05 * smoothstep(0.12, 0.0, abs(uv.y - ph));
	}
	c += glare_e * clamp(0.7 - (pos.x * 0.5 + pos.y * 0.5 + 0.5), 0.0, 1.0);
	float window = 1.0;
	if (power < 0.999) {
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
		window = wx * wy;
		c *= window * (1.0 + (1.0 - pw) * wy * 1.5 + 1.3 * pv * (1.0 - pv) * 4.0);
	}
	float snow_amt = clamp(power_noise, 0.0, 1.0);
	if (snow_amt > 0.0) {
		float snow = hash(uv * vec2(913.0, 517.0) + floor(TIME * 42.0) * vec2(7.0, 13.0));
		c = mix(c, vec3(snow), snow_amt * 0.85 * mix(0.2, 1.0, window));
	}
	return c;
}

vec3 grade_screen(vec2 uv, vec2 pos, vec2 sc) {
	vec2 off = ab_offset(uv);
	float r = texture(screen_tex, uv + off).r;
	float g = texture(screen_tex, uv).g;
	float b = texture(screen_tex, uv - off).b;
	return grade_common(vec3(r, g, b), uv, pos, sc);
}

vec3 grade_frozen(vec2 uv, vec2 pos, vec2 sc) {
	vec2 off = ab_offset(uv);
	float r = texture(frozen_tex, uv + off).r;
	float g = texture(frozen_tex, uv).g;
	float b = texture(frozen_tex, uv - off).b;
	return grade_common(vec3(r, g, b), uv, pos, sc);
}

vec3 room_color(vec2 sc, float aspect) {
	float fit = max(1.0, (body_size.x / body_size.y) / aspect);
	vec2 room_uv = vec2(0.5 + (sc.x - 0.5) * aspect * fit / (room_margin * room_aspect), 0.5 + (sc.y - 0.5) * fit / room_margin);
	return use_room ? texture(room_tex, room_uv).rgb : mix(vec3(0.10, 0.095, 0.085), vec3(0.04, 0.04, 0.035), sc.y);
}

vec3 snow_color(vec2 lp) {
	float flick = 0.7 + 0.3 * sin(TIME * 17.0);
	float n = hash(lp * vec2(913.0, 517.0) + floor(TIME * 30.0) * vec2(7.0, 13.0));
	return vec3(n) * monitor_idle * 0.55 * flick + vec3(0.03, 0.04, 0.06);
}

vec2 frozen_uv(vec4 view, vec2 bpv, float W, float H) {
	float va = view.z / view.w;
	float vs = (W / H > va) ? (H / view.w) : (W / view.z);
	vec2 voff = (vec2(W, H) - view.zw * vs) * 0.5;
	return (voff + (bpv - view.xy) * vs) / vec2(W, H);
}

vec3 tune_color(vec2 lp) {
	vec2 cell = floor(lp * vec2(373.0, 210.0));
	float noise = fract(sin(dot(cell + fract(TIME * 7.3), vec2(12.9898, 78.233))) * 43758.5453);
	float band = smoothstep(0.09, 0.0, abs(fract(lp.y * 1.4 + TIME * 1.9) - 0.5));
	return vec3(0.025 + noise * 0.15 + band * noise * 0.34);
}

vec3 monitor_color(vec2 lp, vec2 bp, bool live, float W, float H, float wide, vec2 sc, int which) {
	if (!live) {
		if (mon_active > 0.5) {
			vec3 m = which == 1 ? texture(mon_top_tex, lp).rgb : texture(mon_bottom_tex, lp).rgb;
			m *= 0.82 + 0.18 * sin(lp.y * 540.0);
			float n = hash(lp * vec2(913.0, 517.0) + floor(TIME * 30.0) * vec2(7.0, 13.0));
			return m * (0.94 + 0.06 * n);
		}
		return snow_color(lp);
	}
	float t = monitor_fade;
	vec3 c;
	if (use_frozen_ui) {
		c = texture(frozen_ui_tex, frozen_uv(frozen_ui_view, bp, W, H)).rgb;
	} else {
		vec2 pos = vec2((lp.x - 0.5) * 2.0, (lp.y - 0.5) * 2.0);
		pos.x /= wide;
		c = grade_screen(pos * 0.5 + 0.5, pos, sc);
	}
	float vy = abs(lp.y - 0.5) * 2.0;
	float h = max(t, 0.015);
	float inside = 1.0 - smoothstep(h - 0.02, h, vy);
	c *= inside * (1.0 + (1.0 - t) * 1.2);
	float n = hash(lp * vec2(913.0, 517.0) + floor(TIME * 40.0) * vec2(7.0, 13.0));
	c = mix(c, vec3(n), (1.0 - t) * 0.35 * inside);
	return c;
}

vec3 monitor_bulged(vec2 lp, vec2 bp, bool live, float W, float H, float wide, vec2 sc, int which) {
	vec2 q = (lp - 0.5) * 2.0;
	float bulge = barrel * barrel_gain;
	float f = (1.0 + bulge * dot(q, q)) / (1.0 + bulge);
	vec2 bq = abs(q * f);
	float inside_edge = 1.0 - smoothstep(0.97, 1.0, max(bq.x, bq.y));
	return monitor_color(q * f * 0.5 + 0.5, bp, live, W, H, wide, sc, which) * inside_edge;
}

void fragment() {
	float W = 1.0 / SCREEN_PIXEL_SIZE.x;
	float H = 1.0 / SCREEN_PIXEL_SIZE.y;
	float aspect = SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x;
	vec2 fp = SCREEN_UV / SCREEN_PIXEL_SIZE;
	float win_aspect = W / H;
	float wide = max(win_aspect / (16.0 / 9.0), 1.0);
	float barrel_e = barrel * (1.0 - crt_flat);
	vec3 col;

	if (frame_flat >= 0.5) {
		vec2 pos = (SCREEN_UV - 0.5) * 2.0;
		col = grade_screen(SCREEN_UV, pos, SCREEN_UV);
	} else {
		float view_aspect = view_rect.z / view_rect.w;
		float vs = (win_aspect > view_aspect) ? (H / view_rect.w) : (W / view_rect.z);
		vec2 view_px = vec2(view_rect.z * vs, view_rect.w * vs);
		vec2 view_off = vec2((W - view_px.x) * 0.5, (H - view_px.y) * 0.5);
		vec2 bp = view_rect.xy + (fp - view_off) / vs;

		if (bp.x < 0.0 || bp.x > body_size.x || bp.y < 0.0 || bp.y > body_size.y) {
			col = room_color(SCREEN_UV, aspect);
		} else {
			vec4 body = texture(body_tex, bp / body_size);
			if (body.a >= 0.5) {
				col = body.rgb;
				if (use_scale && bp.x >= rect_scale.x && bp.x < rect_scale.x + rect_scale.z && bp.y >= rect_scale.y && bp.y < rect_scale.y + rect_scale.w) {
					col = texture(scale_tex, (bp - rect_scale.xy) / rect_scale.zw).rgb;
				}
			} else if (bp.x >= rect_main.x && bp.x <= rect_main.x + rect_main.z && bp.y >= rect_main.y && bp.y <= rect_main.y + rect_main.w) {
				vec2 lp = vec2((bp.x - rect_main.x) / rect_main.z, (bp.y - rect_main.y) / rect_main.w);
				vec2 pos = vec2((lp.x - 0.5) * 2.0, (lp.y - 0.5) * 2.0);
				pos.x /= wide;
				if (live_target == 0) {
					vec2 q = vec2((lp.x - 0.5) * 2.0, (lp.y - 0.5) * 2.0);
					float bulge = barrel * mix(barrel_gain, barrel_gain_flat, crt_flat);
					float f = (1.0 + bulge * dot(q, q)) / (1.0 + bulge);
					pos *= f;
					vec2 bq = abs(q * f);
					float inside_edge = 1.0 - smoothstep(0.985, 1.0, max(bq.x, bq.y));
					vec2 tuv = pos * 0.5 + 0.5;
					if (tune > 0.0) {
						col = mix(grade_screen(tuv, pos, SCREEN_UV), tune_color(tuv), tune) * inside_edge;
					} else {
						col = grade_screen(tuv, pos, SCREEN_UV) * inside_edge;
					}
				} else if (use_frozen) {
					col = texture(frozen_tex, frozen_uv(vec4(0.0, 0.0, body_size), bp, W, H)).rgb * 0.5;
					float pb = step(abs(lp.y - 0.5), 0.09) * (step(abs(lp.x - 0.47), 0.012) + step(abs(lp.x - 0.53), 0.012));
					col = mix(col, vec3(1.0, 0.95, 0.6), pb * (0.55 + 0.45 * sin(TIME * 4.0)));
				} else {
					col = vec3(0.0);
				}
			} else if (bp.x >= rect_top.x && bp.x <= rect_top.x + rect_top.z && bp.y >= rect_top.y && bp.y <= rect_top.y + rect_top.w) {
				vec2 lp = vec2((bp.x - rect_top.x) / rect_top.z, (bp.y - rect_top.y) / rect_top.w);
				col = monitor_bulged(shifted(lp), bp, live_target == 1, W, H, wide, SCREEN_UV, 1);
			} else if (bp.x >= rect_bottom.x && bp.x <= rect_bottom.x + rect_bottom.z && bp.y >= rect_bottom.y && bp.y <= rect_bottom.y + rect_bottom.w) {
				vec2 lp = vec2((bp.x - rect_bottom.x) / rect_bottom.z, (bp.y - rect_bottom.y) / rect_bottom.w);
				col = monitor_bulged(shifted(lp), bp, live_target == 2, W, H, wide, SCREEN_UV, 2);
			} else {
				col = room_color(SCREEN_UV, aspect);
			}
		}
	}
	COLOR = vec4(col, 1.0);
}
