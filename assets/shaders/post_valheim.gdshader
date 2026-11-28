shader_type canvas_item;
// Постобработка мира в духе Valheim: цветовая градация (холодные тени, тёплые огни, токсичный тон), bloom ярких мест,
// размытие вне фокуса по краям (tilt-shift), лучи света, ползущий туман, виньетка, хроматика и зерно. Интерфейс не трогает (слой ниже HUD).
// quality: 0 - только градация и виньетка, 1 - + bloom и туман, 2 - + размытие по краям и лучи.

uniform sampler2D screen_tex : hint_screen_texture, filter_linear;   // без мипмапов
uniform int quality = 2;
uniform vec3 shadow_tint : source_color = vec3(0.55, 0.48, 1.0);     // тени уходят в холодный фиолет
uniform vec3 light_tint : source_color = vec3(1.0, 0.86, 0.55);      // света тёплые
uniform vec3 toxic_tint : source_color = vec3(0.78, 1.0, 0.55);      // общий ядовитый налёт
uniform float saturation = 1.18;
uniform float contrast = 1.08;
uniform float bloom_strength = 0.38;
uniform float bloom_threshold = 0.78;
uniform float blur_edge = 2.4;                                        // сила размытия вне фокуса (уровень mip)
uniform float focus_radius = 0.30;
uniform float vignette = 0.5;
uniform float grain = 0.035;
uniform float fog = 0.12;
uniform float aberration = 0.0012;
uniform float rays = 0.10;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

float luma(vec3 c) {
	return dot(c, vec3(0.299, 0.587, 0.114));
}

void fragment() {
	vec2 uv = SCREEN_UV;
	vec2 c = uv - vec2(0.5);
	float r = length(c * vec2(1.0, 0.75));
	vec2 off = c * aberration * (0.4 + r * 3.0);
	float blur = 0.0;
	if (quality >= 2) {
		blur = smoothstep(focus_radius, 0.62, r);
	}
	vec3 col;
	col.r = texture(screen_tex, uv + off).r;
	col.g = texture(screen_tex, uv).g;
	col.b = texture(screen_tex, uv - off).b;
	if (blur > 0.01) {   // размытие по краям: 4 выборки по кресту, радиус растёт к краю
		float k = blur * 0.0045;
		vec3 s = texture(screen_tex, uv + vec2(k, 0.0)).rgb + texture(screen_tex, uv - vec2(k, 0.0)).rgb + texture(screen_tex, uv + vec2(0.0, k * 1.78)).rgb + texture(screen_tex, uv - vec2(0.0, k * 1.78)).rgb;
		col = mix(col, (col + s) / 5.0, clamp(blur * 1.2, 0.0, 1.0));
	}

	if (quality >= 1) {
		vec3 b = vec3(0.0);
		for (int i = 0; i < 4; i++) {
			float a = float(i) * 1.570796 + 0.785398;
			vec2 d = vec2(cos(a), sin(a) * 1.78);
			vec3 s1 = texture(screen_tex, uv + d * 0.010).rgb;
			vec3 s2 = texture(screen_tex, uv + d * 0.030).rgb;
			b += max(s1 - bloom_threshold, 0.0) * 0.6 + max(s2 - bloom_threshold, 0.0) * 0.9;
		}
		col += (b / 4.0) * bloom_strength * vec3(1.0, 0.95, 0.85);
	}

	float l = luma(col);
	vec3 grade = mix(shadow_tint, light_tint, smoothstep(0.08, 0.7, l));
	col = col * mix(vec3(1.0), grade * 1.12, 0.55);
	col = mix(col, col * toxic_tint, 0.22);
	col = mix(vec3(luma(col)), col, saturation);
	col = (col - 0.5) * contrast + 0.5;

	if (quality >= 2) {
		float ray = noise(vec2((uv.x + uv.y * 0.55) * 9.0, TIME * 0.05)) * noise(vec2((uv.x - uv.y * 0.4) * 4.0, TIME * 0.03 + 4.0));
		ray = smoothstep(0.18, 0.7, ray) * (1.0 - uv.y) * rays;
		col += ray * vec3(0.75, 1.0, 0.55);
	}
	if (quality >= 1) {
		float n = noise(uv * vec2(5.0, 3.0) + vec2(TIME * 0.03, TIME * 0.011)) * 0.6 + noise(uv * vec2(11.0, 7.0) - vec2(TIME * 0.02, 0.0)) * 0.4;
		float f = smoothstep(0.45, 0.9, n) * fog * (0.3 + r * 2.0);
		col = mix(col, vec3(0.32, 0.38, 0.28), f);
	}
	float v = smoothstep(0.32, 0.95, r) * vignette;
	col *= 1.0 - v;
	col += (hash(uv * 900.0 + fract(TIME) * 37.0) - 0.5) * grain;
	COLOR = vec4(max(col, 0.0), 1.0);
}
