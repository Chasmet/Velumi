shader_type canvas_item;
render_mode unshaded;
// Edge-directed subpixel resolve, confined to the rendered 3D scene.
uniform float strength : hint_range(0.0,1.0) = 0.78;
float luminance(vec3 c) { return dot(c,vec3(.299,.587,.114)); }
void fragment(){
 vec2 uv=UV;
 vec2 px=TEXTURE_PIXEL_SIZE;
 vec2 margin=px*.5;
 vec3 m=texture(TEXTURE,uv).rgb;
 vec3 nw=texture(TEXTURE,clamp(uv+vec2(-1.,-1.)*px,margin,1.-margin)).rgb;
 vec3 ne=texture(TEXTURE,clamp(uv+vec2(1.,-1.)*px,margin,1.-margin)).rgb;
 vec3 sw=texture(TEXTURE,clamp(uv+vec2(-1.,1.)*px,margin,1.-margin)).rgb;
 vec3 se=texture(TEXTURE,clamp(uv+vec2(1.,1.)*px,margin,1.-margin)).rgb;
 float l=luminance(m), a=luminance(nw), b=luminance(ne), c=luminance(sw), d=luminance(se);
 float lo=min(l,min(min(a,b),min(c,d)));
 float hi=max(l,max(max(a,b),max(c,d)));
 vec3 out_color=m;
 // Preserve texture and text-like detail in regions without a strong edge.
 if (hi-lo>max(.024,hi*.105)) {
  vec2 dir=vec2(-((a+b)-(c+d)),(a+c)-(b+d));
  float reduce=max((a+b+c+d)*.03125,.0078);
  dir=clamp(dir/(min(abs(dir.x),abs(dir.y))+reduce),vec2(-5.),vec2(5.))*px;
  vec3 inner=.5*(texture(TEXTURE,clamp(uv-dir*.1667,margin,1.-margin)).rgb+
                  texture(TEXTURE,clamp(uv+dir*.1667,margin,1.-margin)).rgb);
  vec3 outer=inner*.5+.25*(texture(TEXTURE,clamp(uv-dir*.5,margin,1.-margin)).rgb+
                            texture(TEXTURE,clamp(uv+dir*.5,margin,1.-margin)).rgb);
  float q=luminance(outer);
  vec3 filtered=(q<lo || q>hi)?inner:outer;
  out_color=mix(m,filtered,strength);
 }
 COLOR=vec4(out_color,1.);
}
