shader_type spatial;
render_mode cull_disabled, diffuse_lambert;
uniform sampler2D rock : source_color, repeat_enable,filter_linear_mipmap_anisotropic;
uniform sampler2D detail : hint_normal,repeat_enable,filter_linear_mipmap_anisotropic;
uniform sampler2D noise_tex : repeat_enable,filter_linear_mipmap;
uniform vec3 path_color:source_color;
uniform vec3 side_color:source_color;
uniform int zone;
uniform bool cliff=false;
uniform vec3 rim : source_color=vec3(.76,.85,.92);
uniform float wetness=0.;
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
  float phase=wp.x*16.+wp.z*5.+grain*9.;
  float ripple=sin(phase)*(1.-smoothstep(.75,3.14159,fwidth(phase)));
  strength=mix(.88,1.14,grain)+.063*ripple;
 }
 if(zone==6 || zone==3){
  float snow=smoothstep(.44,.9,slope+grain*.32);
  if(!cliff && zone==6) snow=max(snow,.77);
  if(zone==6 || cliff) c=mix(c,vec3(.86,.95,1.),snow);
  strength=mix(strength,.83+.27*grain,snow);
 }
 if(zone==8){
  float aa=clamp(fwidth(grain)*.6,0.,.07);
  float fire=(1.-smoothstep(max(0.,.002-aa),.021+aa,abs(grain-.62)))*.021/(.021+aa);
  EMISSION=vec3(2.,.18,.01)*fire*f*(.65+.35*sin(TIME*2.+wp.z));
 }
 if(zone==10 || zone==4){
  float aa=clamp(fwidth(grain)*.6,0.,.07);
  float line=(1.-smoothstep(.0,.017+aa,abs(grain-.53)))*.017/(.017+aa)*smoothstep(.47,.95,f);
  EMISSION=(zone==10?vec3(.08,.57,.53):vec3(.08,.21,.56))*line*.63;
 }
 if(zone==2 || zone==5 || zone==6 || zone==9) strength*=.76;
 float film=wetness*smoothstep(.62,.95,slope)*smoothstep(.24,.70,grain);
 ALBEDO=c*strength*mix(.68,1.12,shade)*(1.-.21*film);
 vec3 surface_normal=texture(detail,uv).rgb;
 NORMAL_MAP=surface_normal;
 float footprint=max(length(dFdx(uv)),length(dFdy(uv)))*float(textureSize(detail,0).x);
 float detail_fade=1.-smoothstep(2.,8.,footprint);
 float depth_scale=(zone==5 || zone==6)?.13:.65;
 NORMAL_MAP_DEPTH=depth_scale*mix(.38,1.,detail_fade);
 vec2 relief=surface_normal.xy-.5;
 ALBEDO*=1.-min(.24,dot(relief,relief)*2.1)*depth_scale*detail_fade;
 ROUGHNESS=(zone==6&&!cliff)?.26:.86-.50*film;
 SPECULAR=.27+.21*film;
 if(zone!=8 && zone!=4 && zone!=10){
  float grazing=1.-clamp(dot(NORMAL,VIEW),0.,1.);
  EMISSION=rim*(film*.19*grazing*grazing);
 }
}

