shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_mix;
varying vec4 stamp;
void vertex() {
 stamp = INSTANCE_CUSTOM;
}
void fragment() {
 vec2 uv = UV - vec2(.5);
 float age = stamp.a;
 float heel = 1.0-smoothstep(.86,1.0,length((uv-vec2(0.,.24))/vec2(.34,.20)));
 float toe = 1.0-smoothstep(.90,1.0,length((uv+vec2(.045*stamp.g,.12))/vec2(.42,.34)));
 float sole = max(heel,toe);
 float tread = .55+.45*smoothstep(.18,.36,abs(fract(UV.y*8.0+abs(uv.x)*1.7)-.5));
 if(stamp.b>.5){
  sole=1.-smoothstep(.77,1.,length((uv-vec2(0.,.11))/vec2(.30,.24)));
  for(int i=0;i<4;i++){
   vec2 toe_center=vec2((float(i)-1.5)*.24,-.17-.10*(1.-abs(float(i)-1.5)/1.5));
   sole=max(sole,1.-smoothstep(.75,1.,length((uv-toe_center)/vec2(.115,.145))));
  }
  tread=1.;
 }
 float grain = .82+.18*fract(sin(dot(floor(UV*vec2(45.,65.)),vec2(12.9898,78.233)))*43758.5453);
 float ring = 1.0-smoothstep(.025,.075,abs(length(uv)-mix(.08,.44,age)));
 if(stamp.r > .5){
  ALBEDO=vec3(.72,.86,.89);
  ALPHA=ring*(1.0-age)*.55;
 }else{
  ALBEDO=COLOR.rgb;
  ALPHA=sole*tread*grain*COLOR.a*(1.0-smoothstep(.70,1.0,age));
 }
}
