shader_type canvas_item;
// Заливка спрайта цветом на время попадания (amount 0..1) + тонкая светлая обводка вокруг силуэта,
// чтобы персонажи и враги выделялись на земле. Кадры листа имеют 1 px прозрачного поля — обводка не обрезается.

uniform vec4 flash_color : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform float amount : hint_range(0.0, 1.0) = 0.0;
uniform vec4 outline_color : source_color = vec4(1.0, 1.0, 1.0, 0.8);
uniform float volume : hint_range(0.0, 1.0) = 0.0;   // объём: свет с верха-лева, тень снизу-справа, тёмный внутренний контур (HD-существа)

void fragment() {
	vec4 base = texture(TEXTURE, UV) * COLOR;
	vec2 px = TEXTURE_PIXEL_SIZE;
	float around = max(max(texture(TEXTURE, UV + vec2(px.x, 0.0)).a, texture(TEXTURE, UV - vec2(px.x, 0.0)).a),
			max(texture(TEXTURE, UV + vec2(0.0, px.y)).a, texture(TEXTURE, UV - vec2(0.0, px.y)).a));
	if (base.a < 0.1 && around > 0.1) {
		COLOR = outline_color;
	} else {
		vec3 rgb = base.rgb;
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
