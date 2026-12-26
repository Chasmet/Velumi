shader_type sky;
uniform vec3 horizon : source_color;
uniform vec3 zenith : source_color;
uniform sampler2D weather : repeat_enable,filter_linear_mipmap;
uniform int zone;
uniform float night=0.;
uniform float cover=0.;
uniform vec3 source=vec3(.3,.4,-.8);
float hash(vec2 p){
 return fract(sin(dot(p,vec2(27.471,47.941)))*43758.543);
}
void sky(){
 vec3 d=EYEDIR;
 float h=max(d.y,0.);
 vec3 c=mix(horizon,zenith,smoothstep(.0,.89,pow(h,.61)));
 if(!AT_CUBEMAP_PASS){
  vec2 u=d.xz/(abs(d.y)+.11);
  float clouds=texture(weather,u*.082+vec2(TIME*.002,0.)).r;
  float mask=smoothstep(.46-cover*.26,.69-cover*.20,clouds);
  float stars=zone==10 ? 1. : night;
  if(stars>.01){
   vec2 p=d.xy*122.+d.zy*39.;
   float star=smoothstep(.931,.98,hash(floor(p)))*(1.-smoothstep(.018,.135,length(fract(p)-vec2(.5))));
   c+=vec3(.82,.92,1.)*star*2.8*stars;
   if(zone==6 || zone==10 || zone==9){
    float axis=d.x*3.+d.z*2.;
    float band=h-.24-sin(axis*1.9+TIME*.13)*.11;
    float rays=.4+.36*sin(axis*37.+clouds*3.)+.24*cos(axis*95.);
    c+=mix(vec3(.06,.68,.44),vec3(.34,.068,.59),smoothstep(.0,.21,band))*exp(-abs(band)*8.)*(.54+.46*rays)*stars;
   }
  }
  if(zone!=4 && zone!=7){
   float sun=distance(d,source);
   vec3 tint=mix(vec3(1.,.78,.44),vec3(.67,.89,1.),stars);
   c+=tint*(1.9*(1.-smoothstep(.055,.062,sun))+.86*exp(-sun*7.));
  }
  c=mix(c,horizon,mask*(.46+.47*cover));
 }
 COLOR=c;
}
