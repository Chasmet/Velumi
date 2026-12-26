shader_type spatial;
render_mode cull_disabled, diffuse_lambert;
uniform sampler2D ripples : repeat_enable,filter_linear_mipmap;
varying vec3 wp;
void vertex(){
 wp=VERTEX;
 VERTEX.y+=sin(wp.x*6.0+wp.z*5.0-TIME*3.0)*.008;
}
void fragment(){
 vec2 flow=vec2(0.,-TIME*.17);
 vec2 p=wp.xz*vec2(.71,1.3)+flow;
 vec3 a=texture(ripples,p*.26).rgb;
 float b=texture(ripples,p*.46+flow*.47+a.r*.08).r;
 float blur=clamp(fwidth(b)*.6,0.,.08);
 float light=smoothstep(.55-blur,.69+blur,b);
 float crest=a.r+b*.18;
 float foam_blur=clamp(fwidth(crest)*.6,0.,.08);
 float foam=smoothstep(.57-foam_blur,.74+foam_blur,crest)*smoothstep(.2,.52,abs(UV.x-.5));
 NORMAL_MAP=vec3(.38+b*.24,.34+a.r*.32,1.);
 float fres=pow(1.-clamp(dot(NORMAL,VIEW),.0,1.),3.);
 ALBEDO=mix(vec3(.033,.22,.215),vec3(.54,.78,.72),fres*.76+light*.23+foam*.6);
 EMISSION=vec3(.015,.05,.058)+vec3(.6,.81,.78)*foam+vec3(.52,.46,.32)*light*light;
 METALLIC=.26;
 ROUGHNESS=.26;
 SPECULAR=.60;
}

