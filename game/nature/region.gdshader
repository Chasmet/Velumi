shader_type spatial;
render_mode cull_disabled, diffuse_lambert;
uniform sampler2D rock : source_color, repeat_enable,filter_linear_mipmap;
uniform sampler2D detail : hint_normal,repeat_enable,filter_linear_mipmap;
uniform sampler2D noise_tex : repeat_enable,filter_linear_mipmap;
uniform vec3 path_color:source_color;
uniform vec3 side_color:source_color;
uniform int zone;
uniform bool cliff=false;
varying vec3 wp;
varying float slope;
void vertex(){
 wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 slope=(MODEL_NORMAL_MATRIX*NORMAL).y;
}
void fragment(){
 vec2 uv=wp.xz*0.36+wp.y*vec2(.13,-.29);
 float grain=texture(noise_tex,uv*.55).r;
 float shade=smoothstep(.32,.68,texture(noise_tex,uv*.13+TIME*.0029).r);
 float lumin=dot(texture(rock,uv).rgb,vec3(.3,.5,.2));
 float f=cliff?1.:smoothstep(.15,.83,COLOR.r+.8*(grain-.5));
 vec3 c=mix(path_color,side_color,f);
 float strength=.59+min(lumin*2.7,.73);
 if(zone==5){
  float ripple=sin(wp.x*16.+wp.z*5.+grain*9.);
  strength=mix(.88,1.14,grain)+.063*ripple;
 }
 if(zone==6 || zone==3){
  float snow=smoothstep(.44,.9,slope+grain*.32);
  if(!cliff && zone==6) snow=max(snow,.77);
  if(zone==6 || cliff) c=mix(c,vec3(.86,.95,1.),snow);
  strength=mix(strength,.83+.27*grain,snow);
 }
 if(zone==8){
  float fire=1.-smoothstep(.002,.021,abs(grain-.62));
  EMISSION=vec3(2.,.18,.01)*fire*f*(.65+.35*sin(TIME*2.+wp.z));
 }
 if(zone==10 || zone==4){
  float line=(1.-smoothstep(.0,.017,abs(grain-.53)))*smoothstep(.47,.95,f);
  EMISSION=(zone==10?vec3(.08,.57,.53):vec3(.08,.21,.56))*line*.63;
 }
 if(zone==2 || zone==5 || zone==6 || zone==9) strength*=.76;
 ALBEDO=c*strength*mix(.68,1.12,shade);
 NORMAL_MAP=texture(detail,uv).rgb;
 NORMAL_MAP_DEPTH=(zone==5 || zone==6)?.13:.65;
 ROUGHNESS=(zone==6&&!cliff)?.26:.86;
 SPECULAR=.27;
}
