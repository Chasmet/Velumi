shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled;
void fragment() {
 vec2 uv=UV-.5;
 float r=dot(uv,uv);
 ALBEDO=vec3(.012,.008,.015);
 ALPHA=.48*(1.-smoothstep(.001,.20,r))*(1.-smoothstep(.01,.24,r));
}
