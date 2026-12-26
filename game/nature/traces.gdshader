shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_mix;
uniform highp float mark_clock = 0.0;
varying vec4 stamp;
void vertex() {
 // Lifetime, side, paw flag and birth time. Age advances while the world runs.
 highp float elapsed = mark_clock - INSTANCE_CUSTOM.a;
 if (elapsed < -0.25) { elapsed += 128.0; }
 float age = clamp(elapsed / max(INSTANCE_CUSTOM.r, 0.001), 0.0, 1.0);
 stamp = vec4(INSTANCE_CUSTOM.r < 2.0 ? 1.0 : 0.0, INSTANCE_CUSTOM.gb, age);
}
void fragment() {
 vec2 uv = UV - vec2(.5);
 float age = stamp.a;
 if(stamp.r > .5){
  float ring = 1.0-smoothstep(.025,.075,abs(length(uv)-mix(.08,.44,age)));
  ALBEDO=vec3(.72,.86,.89);
  ALPHA=ring*(1.0-age)*.55;
 }else{
  float sole;
  float tread = 1.0;
  if(stamp.b>.5){
   sole=1.-smoothstep(.77,1.,length((uv-vec2(0.,.11))/vec2(.30,.24)));
   // Mirrored pairs retain all four toe pads with two distance tests.
   vec2 folded=vec2(abs(uv.x),uv.y);
   float outer=length((folded-vec2(.36,-.17))/vec2(.115,.145));
   float inner=length((folded-vec2(.12,-.236667))/vec2(.115,.145));
   sole=max(sole,1.-smoothstep(.75,1.,min(outer,inner)));
  }else{
   float heel=1.0-smoothstep(.86,1.0,length((uv-vec2(0.,.24))/vec2(.34,.20)));
   float toe=1.0-smoothstep(.90,1.0,length((uv+vec2(.045*(2.*stamp.g-1.),.12))/vec2(.42,.34)));
   sole=max(heel,toe);
   float phase=UV.y*8.0+abs(uv.x)*1.7;
   float aa=clamp(fwidth(phase),.0,.5);
   tread=mix(.55+.45*smoothstep(.18,.36,abs(fract(phase)-.5)),.76,smoothstep(.12,.5,aa));
  }
  vec2 seed=fract(floor(UV*vec2(45.,65.))*vec2(.1031,.11369));
  seed+=dot(seed,seed.yx+19.19);
  float grain=mix(.82+.18*fract((seed.x+seed.y)*seed.x),.91,
                   smoothstep(.3,1.3,max(fwidth(UV.x)*45.,fwidth(UV.y)*65.)));
  ALBEDO=COLOR.rgb;
  ALPHA=sole*tread*grain*COLOR.a*(1.0-smoothstep(.70,1.0,age));
 }
}
