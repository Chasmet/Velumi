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
 if(shaft){
  float dust=.90+.10*sin(TIME*.58+UV.x*6.+UV.y*5.);
  float near_fade=smoothstep(.7,3.8,length(VERTEX));
  ALPHA=power*ray*dust*near_fade;
 }else{
  ALPHA=power*radial;
 }
}

