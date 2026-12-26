shader_type spatial;
render_mode cull_disabled,diffuse_lambert;
uniform sampler2D noise_tex:repeat_enable,filter_linear_mipmap;
uniform int zone;
uniform vec3 rim : source_color=vec3(.76,.85,.92);
uniform vec3 sky_light : source_color=vec3(.44,.67,.85);
uniform float wind=1.;
varying vec3 wp;
void vertex(){
 wp=VERTEX;
 VERTEX.y+=sin(wp.x*5.0+wp.z*3.0-TIME*2.0)*.009*wind;
}
void fragment(){
 vec2 coord=wp.xz*vec2(.12,.31);
 float a=texture(noise_tex,coord+vec2(TIME*.01,TIME*.056)).r;
 float b=texture(noise_tex,coord*1.77+vec2(a*.11,-TIME*.05)).r;
 float blur=clamp(fwidth(b)*.6,0.,.08);
 float ridge=smoothstep(.56-blur,.7+blur,b);
 float crest=a+b*.08;
 float foam_blur=clamp(fwidth(crest)*.6,0.,.08);
 float foam=smoothstep(.53-foam_blur,.69+foam_blur,crest)*(1.-smoothstep(.0,.33,COLOR.r));
 float fres=pow(1.-clamp(dot(NORMAL,VIEW),0.,1.),2.);
 NORMAL_MAP=vec3(.3+.32*a,.34+.34*b,1.);
 if(zone==8){
  float fire=smoothstep(.38,.60,a+b*.11);
  ALBEDO=vec3(.1,.015,.01);
  EMISSION=mix(vec3(.48,.015,.0),vec3(2.9,.26,.01),fire)+vec3(2.,.88,.07)*(foam+ridge)*fire;
 }else{
  vec3 low=zone==2?vec3(.012,.19,.27):vec3(.018,.04,.055);
  vec3 high=zone==2?vec3(.22,.77,.71):vec3(.21,.49,.32);
  ALBEDO=mix(low,high,fres*.78+ridge*.31+foam*.47);
  float sky_height=clamp(dot(NORMAL,VIEW)+(a+b-1.)*.39*wind,0.,1.);
  vec3 sky_reflection=mix(rim,sky_light,smoothstep(.02,.78,sky_height));
  EMISSION=high*(foam*.6+ridge*.19+.08)+sky_reflection*(.08+.53*fres);
 }
 METALLIC=.19;
 ROUGHNESS=.29;
 SPECULAR=.55;
}

