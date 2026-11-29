shader_type canvas_item;
// Заливка спрайта цветом на время попадания (amount 0..1) + тонкая светлая обводка вокруг силуэта,
// чтобы персонажи и враги выделялись на земле. Кадры листа имеют 1 px прозрачного поля — обводка не обрезается.

uniform vec4 flash_color : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform float amount : hint_range(0.0, 1.0) = 0.0;
uniform vec4 outline_color : source_color = vec4(1.0, 1.0, 1.0, 0.8);
uniform float volume : hint_range(0.0, 1.0) = 0.0;   // объём: свет с верха-лева, тень снизу-справа, тёмный внутренний контур (HD-существа)
instance uniform float hue_shift = 0.0;
instance uniform float sat_mul = 1.0;
instance uniform float val_mul = 1.0;

vec3 rgb2hsv(vec3 c) {
	vec4 K = vec4(0.0, -1.0 / 3.0, 2.0 / 3.0, -1.0);
	vec4 p = mix(vec4(c.bg, K.wz), vec4(c.gb, K.xy), step(c.b, c.g));
	vec4 q = mix(vec4(p.xyw, c.r), vec4(c.r, p.yzx), step(p.x, c.r));
	float d = q.x - min(q.w, q.y);
	float e = 1.0e-10;
	return vec3(abs(q.z + (q.w - q.y) / (6.0 * d + e)), d / (q.x + e), q.x);
}

vec3 hsv2rgb(vec3 c) {
	vec4 K = vec4(1.0, 2.0 / 3.0, 1.0 / 3.0, 3.0);
	vec3 p = abs(fract(c.xxx + K.xyz) * 6.0 - K.www);
	return c.z * mix(K.xxx, clamp(p - K.xxx, 0.0, 1.0), c.y);
}

void fragment() {
	vec4 base = texture(TEXTURE, UV) * COLOR;
	vec2 px = TEXTURE_PIXEL_SIZE;
	float around = max(max(texture(TEXTURE, UV + vec2(px.x, 0.0)).a, texture(TEXTURE, UV - vec2(px.x, 0.0)).a),
			max(texture(TEXTURE, UV + vec2(0.0, px.y)).a, texture(TEXTURE, UV - vec2(0.0, px.y)).a));
	if (base.a < 0.1 && around > 0.1) {
		COLOR = outline_color;
	} else {
		vec3 rgb = base.rgb;
		if (hue_shift != 0.0 || sat_mul != 1.0 || val_mul != 1.0) {
			vec3 hsv = rgb2hsv(rgb);
			if (hsv.y > 0.12) {
				hsv.x = fract(hsv.x + hue_shift);
				if (hue_shift != 0.0 && hsv.x > 0.2 && hsv.x < 0.42) {
					hsv.x = 0.5 + (hsv.x - 0.2) * 0.4;
				}
			}
			hsv.y = clamp(hsv.y * sat_mul, 0.0, 1.0);
			hsv.z = clamp(hsv.z * val_mul, 0.0, 1.0);
			rgb = hsv2rgb(hsv);
		}
		if (volume > 0.0) {
			float up = texture(TEXTURE, UV + vec2(0.0, -px.y * 2.0)).a;
			float up2 = texture(TEXTURE, UV + vec2(0.0, -px.y * 4.0)).a;
			float dn = texture(TEXTURE, UV + vec2(0.0, px.y * 2.0)).a;
			float dn2 = texture(TEXTURE, UV + vec2(0.0, px.y * 4.0)).a;
			float lf = texture(TEXTURE, UV + vec2(-px.x * 2.0, 0.0)).a;
			float rt = texture(TEXTURE, UV + vec2(px.x * 2.0, 0.0)).a;
			float light = (1.0 - up) * 0.30 + (1.0 - up2) * 0.12 + (1.0 - lf) * 0.16;
			float dark = (1.0 - dn) * 0.34 + (1.0 - dn2) * 0.14 + (1.0 - rt) * 0.18;
			rgb = rgb * (1.0 + (light - dark) * volume);
			rgb += vec3(0.10, 0.08, 0.04) * (1.0 - up) * (1.0 - lf) * volume;
		}
		COLOR = vec4(mix(rgb, flash_color.rgb, amount), base.a);
	}
}
