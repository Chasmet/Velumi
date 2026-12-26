shader_type sky;
uniform vec3 horizon : source_color;
uniform vec3 zenith : source_color;
uniform sampler2D weather : repeat_enable,filter_linear_mipmap;
uniform int zone;
uniform int hour;
float hash(vec2 p){
 return fract(sin(dot(p,vec2(27.471,47.941)))*43758.543);
}
void sky(){
 vec3 d=EYEDIR;
 float h=max(d.y,0.);
 if(AT_CUBEMAP_PASS){
  // Radiance is unused by this game's lighting. Keep this pass inexpensive.
  COLOR=mix(horizon,zenith,smoothstep(.0,.89,h));
 }else{
 vec2 u=d.xz/(abs(d.y)+.11);
 vec3 c=mix(horizon,zenith,smoothstep(.0,.89,pow(h,.61)));
 float clouds=texture(weather,u*.082+vec2(TIME*.002,0.)).r;
 if(zone==10 || hour==7){
  vec2 p=d.xy*122.+d.zy*39.;
  float star=smoothstep(.931,.98,hash(floor(p)))*(1.-smoothstep(.018,.135,length(fract(p)-vec2(.5))));
  c+=vec3(.82,.92,1.)*star*2.8;
  float axis=d.x*3.+d.z*2.;
  float band=h-.24-sin(axis*1.9+TIME*.13)*.11;
  float rays=.4+.36*sin(axis*37.+clouds*3.)+.24*cos(axis*95.);
  c+=mix(vec3(.06,.68,.44),vec3(.34,.068,.59),smoothstep(.0,.21,band))*exp(-abs(band)*8.)*(.54+.46*rays);
 }else{
  c=mix(c,horizon,.50*smoothstep(.46,.69,clouds));
 }
 float sun=distance(d,normalize(vec3(.37*sin(float(hour)*1.46),.23+.14*sin(float(hour)*2.1),-1.)));
 if(zone!=4 && zone!=7){
  vec3 tint=(zone==10 || hour==7)?vec3(.67,.89,1.):vec3(1.,.78,.44);
  c+=tint*(1.9*(1.-smoothstep(.062,.065,sun))+.86*exp(-sun*7.));
 }
 COLOR=c;
 }
}

