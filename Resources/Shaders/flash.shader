shader_type canvas_item;
// White hit-flash used by enemies, bosses and breakables.
uniform float flash : hint_range(0.0, 1.0) = 0.0;
uniform vec4 flash_color : hint_color = vec4(1.0, 1.0, 1.0, 1.0);

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	COLOR = vec4(mix(c.rgb, flash_color.rgb, flash), c.a);
}
