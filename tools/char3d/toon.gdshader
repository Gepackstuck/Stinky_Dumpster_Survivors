shader_type spatial;
render_mode unshaded, cull_back;

uniform vec3 base : source_color = vec3(1.0);
uniform vec3 stripe : source_color = vec3(1.0);
uniform float stripes = 0.0;
uniform float dots = 0.0;
instance uniform float flash = 0.0;
uniform float glow = 0.0;

varying vec3 local;
varying vec3 facing;

void vertex() {
	local = VERTEX;
	facing = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

float hash(vec3 p) {
	return fract(sin(dot(p, vec3(12.9, 78.2, 37.7))) * 43758.5453);
}

void fragment() {
	vec3 paint = base;
	if (stripes > 0.0 && fract(atan(local.x, local.z) / 6.2831853 * stripes) < 0.34) {
		paint = stripe;
	}
	if (dots > 0.0 && hash(floor(local * dots)) > 0.9) {
		paint = stripe;
	}
	float lit = dot(normalize(facing), normalize(vec3(-0.45, 0.75, 0.55)));
	float checker = mod(floor(FRAGCOORD.x) + floor(FRAGCOORD.y), 2.0);
	vec3 shaded = paint;
	if (lit < -0.05) {
		shaded = paint * vec3(0.3, 0.24, 0.42);
	} else if (lit < 0.3) {
		shaded = checker < 0.5 ? paint * vec3(0.36, 0.28, 0.48) : paint * 0.86;
	} else if (lit > 0.86) {
		shaded = mix(paint, vec3(1.0, 0.95, 0.8), 0.28);
	}
	float rim = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	shaded += vec3(0.55, 0.2, 0.9) * smoothstep(0.72, 0.9, rim) * step(facing.x, 0.2) * 0.35;
	ALBEDO = mix(mix(shaded, base * 1.3, glow), vec3(1.0), flash);
}
