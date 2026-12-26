shader_type spatial;
render_mode cull_disabled, diffuse_lambert;
uniform sampler2D flow_map : repeat_enable, filter_linear_mipmap;
varying vec3 local;
void vertex() {
 local=VERTEX;
}
void fragment() {
 // In model space, the sheet falls along -Y and feeds a pool opening along +Z.
 float pool=1.-smoothstep(.10,.29,local.y);
 vec2 p=vec2(local.x,mix(local.y,-local.z,pool));
 float streak=texture(flow_map,p*vec2(.72,.12)+vec2(.01*TIME,.20*TIME)).r;
 float wave=texture(flow_map,p*vec2(.34,.32)+vec2(-.017*TIME,.39*TIME)+streak*.13).r;
 float impact=1.-smoothstep(.04,.65,abs(local.y-.14)+max(local.z-1.08,0.));
 float crest_level=.62*streak+.38*wave+.2*impact;
 float blur=clamp(fwidth(crest_level)*.6,0.,.10);
 float foam=smoothstep(.57-blur,.76+blur,crest_level);
 float edge=1.-clamp(dot(NORMAL,VIEW),0.,1.);
 vec3 clear=mix(vec3(.012,.19,.205),vec3(.18,.63,.61),smoothstep(.28,.65,streak+.1*edge));
 vec3 crest=vec3(.78,.96,.93);
 ALBEDO=mix(clear,crest,foam);
 EMISSION=clear*.24+crest*(foam*.45+.07*impact);
 ROUGHNESS=.29+foam*.41;
 SPECULAR=.52;
}
