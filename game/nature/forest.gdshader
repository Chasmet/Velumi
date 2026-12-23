shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_schlick_ggx;
uniform sampler2D base_tex : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D moss : source_color, repeat_enable, filter_linear_mipmap;
uniform sampler2D detail : hint_normal, repeat_enable, filter_linear_mipmap;
uniform sampler2D clouds : repeat_enable, filter_linear_mipmap;
uniform int kind = 0;
uniform vec3 foliage:source_color=vec3(1.);
uniform float wind=1.;
varying vec3 wp;
varying float up;
void vertex(){
 wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
 up = (MODEL_NORMAL_MATRIX*NORMAL).y;
 if (kind==3) {
  VERTEX.x += (sin(TIME*1.65+wp.z+wp.x)*0.024+cos(TIME*2.7+wp.z*2.0)*.009)*UV.y*wind;
 }
}
void fragment(){
 vec2 proj=wp.xz*0.095 + wp.y*vec2(-.037,.044);
 float scatter=texture(clouds,proj+TIME*.0015).r;
 float shadow=smoothstep(.43,.64,scatter);
 vec3 c=COLOR.rgb;
 if (kind!=3){
  vec3 b=texture(base_tex,UV).rgb;
  vec3 m=texture(moss,wp.xz*.41+wp.y*.23).rgb;
  vec3 n=texture(detail,UV).rgb;
  float noise=texture(clouds,wp.xz*.32+wp.y*.12).r;
  float lichen=0.0;
  if (kind==0){
   lichen=smoothstep(.12,.83,c.r*1.17+(noise-.5)*1.6);
   b*=vec3(.84,.80,.77)*(.67+noise*.59);
  } else if (kind==1){
   lichen=smoothstep(.78,1.27,up*.55+noise+c.g*.25);
   b*=vec3(.38,.41,.42)*c.r;
  } else {
   lichen=smoothstep(.63,1.05,noise+c.g*.67);
   b*=vec3(.58,.55,.50)*c.r;
  }
  c=mix(b,m*vec3(.85,1.19,.73),lichen);
  NORMAL_MAP=n;
  NORMAL_MAP_DEPTH=0.78;
 } else {
  c*=mix(0.56,1.29,UV.y)*foliage;
  if (!FRONT_FACING){ NORMAL=-NORMAL; }
 }
 ALBEDO=c*mix(vec3(.48,.58,.68),vec3(1.38,1.30,1.04),shadow);
 ROUGHNESS=.89;
 SPECULAR=.15;
}
