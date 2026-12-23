shader_type spatial;
render_mode unshaded,blend_add,depth_draw_never,cull_disabled,fog_disabled;
uniform bool shaft=false;
uniform vec3 tint:source_color=vec3(1.,.88,.59);
uniform float power=0.12;
void fragment(){
 float r=distance(UV,vec2(.5))*2.;
 float radial=pow(max(1.-r,0.),2.75);
 float band=1.-smoothstep(.0,.48,abs(UV.x-.5));
 float ray=band*band*smoothstep(.02,.31,UV.y)*smoothstep(.01,.56,1.-UV.y);
 ALBEDO=tint;
 ALPHA=(shaft?ray:radial)*power;
}
