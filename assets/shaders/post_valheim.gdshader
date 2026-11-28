shader_type canvas_item;
// Постобработка мира в духе Valheim: цветовая градация (холодные тени, тёплые огни, токсичный тон), bloom ярких мест,
// размытие вне фокуса по краям, лучи света, ползущий туман, виньетка, хроматика и зерно. Интерфейс не трогает (слой ниже HUD).
// quality: 0 - только градация и виньетка, 1 - + bloom и туман, 2 - + размытие по краям и лучи.
// Дешёвый bloom: вместо 10 выборок экрана в 8 направлениях - кружок из 5 выборок вокруг пикселя, свечение мягкое и без мипмапов.
// Размытие по краям - 2 выборки по диагонали. Шум тумана, лучей и зерна берётся из текстуры (noise_tex), а не считается синусами
// в каждом пикселе кадра: та же картинка, но без ALU-цепочек на 3440x1440. Аспект берётся из размера вида.

uniform sampler2D screen_tex : hint_screen_texture, filter_linear;   // без мипмапов
uniform sampler2D noise_tex : filter_linear, repeat_enable;           // бесшовный шум (FastNoiseLite), готовит HdAtmosphere
uniform int quality = 2;
uniform vec3 shadow_tint : source_color = vec3(0.55, 0.48, 1.0);     // тени уходят в холодный фиолет
uniform vec3 light_tint : source_color = vec3(1.0, 0.86, 0.55);      // света тёплые
uniform vec3 toxic_tint : source_color = vec3(0.78, 1.0, 0.55);      // общий ядовитый налёт
uniform float saturation = 1.18;
uniform float contrast = 1.08;
uniform float bloom_strength = 0.38;
uniform float bloom_threshold = 0.78;
uniform float blur_edge = 0.006;                                      // радиус размытия вне фокуса (доля экрана)
uniform float focus_radius = 0.34;
uniform float vignette = 0.5;
uniform float grain = 0.035;
uniform float fog = 0.12;
uniform float aberration = 0.0012;
uniform float rays = 0.10;
uniform float aspect = 1.7778;

float luma(vec3 c) {
	return dot(c, vec3(0.299, 0.587, 0.114));
}

// Светлое пятно: то, что ярче порога. Две выборки по кресту (четыре луча дешевле круга) - этого хватает,
// потому что буфер шума и так мягкий, а лишние выборки экрана в 5K стоят дороже всего кадра.
vec3 bloom(vec2 uv) {
	vec2 d = vec2(0.009, 0.0055);
	vec3 b = texture(screen_tex, uv).rgb * 0.5;
	b += texture(screen_tex, uv + vec2(d.x, d.y)).rgb * 0.25;
	b += texture(screen_tex, uv - vec2(d.x, d.y)).rgb * 0.25;
	return max(b - bloom_threshold, 0.0) / max(1.0 - bloom_threshold, 0.001);
}

void fragment() {
	vec2 uv = SCREEN_UV;
	vec2 c = uv - vec2(0.5);
	vec2 cr = c * vec2(aspect, 1.0);
	float r = length(cr) * 1.12;                 // 0 в центре, ~1 у края
	vec3 col = texture(screen_tex, uv).rgb;   // одна выборка на центр экрана: в 5K это главный расход
	float blur = 0.0;
	if (quality >= 2) {
		blur = smoothstep(focus_radius, 0.68, r);   // края: хроматика и размытие только в полосе, где их видно
	}
	if (blur > 0.01) {
		vec2 off = c * aberration * (0.4 + r * 3.0);
		col.r = texture(screen_tex, uv + off).r;
		col.b = texture(screen_tex, uv - off).b;
		col = mix(col, texture(screen_tex, uv).rgb, 0.35);   // хроматику смягчаем, чтобы не мылить центр
		float k = blur * blur_edge;
		vec3 s = texture(screen_tex, uv + vec2(k, k * 0.56)).rgb + texture(screen_tex, uv - vec2(k, k * 0.56)).rgb;
		col = mix(col, (col + s) / 3.0, clamp(blur * 1.3, 0.0, 1.0));
	}

	if (quality >= 1) {
		col += bloom(uv) * bloom_strength * vec3(1.0, 0.95, 0.85);
	}

	float l = luma(col);
	vec3 grade = mix(shadow_tint, light_tint, smoothstep(0.08, 0.7, l));
	col = col * mix(vec3(1.0), grade * 1.12, 0.55);
	col = mix(col, col * toxic_tint, 0.22);
	col = mix(vec3(luma(col)), col, saturation);
	col = (col - 0.5) * contrast + 0.5;

	if (quality >= 2) {
		float ray = texture(noise_tex, vec2((uv.x + uv.y * 0.55) * 1.6, TIME * 0.012)).r * texture(noise_tex, vec2((uv.x - uv.y * 0.4) * 0.9, TIME * 0.008 + 0.5)).r;
		ray = smoothstep(0.18, 0.7, ray) * (1.0 - uv.y) * rays;
		col += ray * vec3(0.75, 1.0, 0.55);
	}
	if (quality >= 1) {
		float n = texture(noise_tex, uv * vec2(1.4, 0.85) + vec2(TIME * 0.006, TIME * 0.002)).r * 0.6
			+ texture(noise_tex, uv * vec2(3.0, 1.9) - vec2(TIME * 0.004, 0.0)).r * 0.4;
		float f = smoothstep(0.45, 0.9, n) * fog * (0.3 + r * 1.8);
		col = mix(col, vec3(0.32, 0.38, 0.28), f);
	}
	col *= 1.0 - smoothstep(0.30, 0.88, r) * vignette;
	col += (texture(noise_tex, uv * vec2(9.0, 5.0) + vec2(fract(TIME * 1.7) * 13.0)).r - 0.5) * grain;
	COLOR = vec4(max(col, 0.0), 1.0);
}
