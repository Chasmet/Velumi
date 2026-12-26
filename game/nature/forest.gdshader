shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_schlick_ggx;
uniform sampler2D base_tex : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D moss : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D detail : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D clouds : repeat_enable, filter_linear_mipmap;
uniform int kind = 0;
uniform vec3 foliage:source_color=vec3(1.);
uniform float wind=1.;
uniform vec4 contacts[8];
uniform vec3 rim : source_color=vec3(.76,.85,.92);
uniform float wetness=0.;
varying vec3 wp;
varying float up;
void vertex(){
 wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
 up = (MODEL_NORMAL_MATRIX*NORMAL).y;
 if (kind==3) {
  VERTEX.x += (sin(TIME*1.65+wp.z+wp.x)*0.034+cos(TIME*2.7+wp.z*2.0)*.013)*UV.y*wind;
  // Contacts are in world coordinates, so all instanced foliage bends coherently.
  vec3 bend=vec3(0.);
  if (contacts[0].w>0. && abs(wp.z-contacts[0].z)<6. && abs(wp.y-contacts[0].y)<2.5) {
   for(int i=0;i<8;i++){
    if(contacts[i].w<=0.) break;
    vec2 away=wp.xz-contacts[i].xz;
    float d2=dot(away,away);
    if(d2>=.6724) continue;
    float dist=sqrt(d2);
    float h=abs(wp.y-contacts[i].y);
    float force=(1.-smoothstep(.10,.82,dist))*(1.-smoothstep(.85,1.65,h))*contacts[i].w;
    vec2 dir=away/max(.07,dist);
    bend+=vec3(dir.x*.19,-.12,dir.y*.19)*force;
   }
   bend=clamp(bend,vec3(-.25,-.19,-.25),vec3(.25,.0,.25));
   // Procedural leaves use orthogonal axes with nonuniform scaling.
   mat3 axes=mat3(MODEL_MATRIX);
   vec3 norm2=vec3(dot(axes[0],axes[0]),dot(axes[1],axes[1]),dot(axes[2],axes[2]));
   VERTEX+=(bend*axes)/max(norm2,vec3(.000001))*pow(UV.y,1.25);
  }
 }
}
void fragment(){
 vec2 proj=wp.xz*0.095 + wp.y*vec2(-.037,.044);
 float scatter=texture(clouds,proj+TIME*.0015).r;
 float shadow=smoothstep(.43,.64,scatter);
 vec3 c=COLOR.rgb;
 float film=0.;
 if (kind!=3){
  vec3 b=texture(base_tex,UV).rgb;
  vec3 m=texture(moss,wp.xz*.41+wp.y*.23).rgb;
  vec3 n=texture(detail,UV).rgb;
  float noise=texture(clouds,wp.xz*.32+wp.y*.12).r;
  float lichen=0.0;
  if (kind==0){
   lichen=smoothstep(.12,.83,c.r*1.17+(noise-.5)*1.6);
   b*=vec3(.84,.80,.77)*(.67+noise*.59);
  } else if (kind==1){
   lichen=smoothstep(.78,1.27,up*.55+noise+c.g*.25);
   b*=vec3(.38,.41,.42)*c.r;
  } else {
   lichen=smoothstep(.63,1.05,noise+c.g*.67);
   b*=vec3(.58,.55,.50)*c.r;
  }
  // Small depressions retain more rain than steep faces. Reuse the noise
  // already sampled for lichen to avoid another full-screen texture lookup.
  film=wetness*smoothstep(.58,.98,up)*smoothstep(.15,.63,noise);
  c=mix(b,m*vec3(.85,1.19,.73),lichen)*(1.-.24*film);
  NORMAL_MAP=n;
  // Normal maps fade gradually when a texel spans less than a screen pixel.
  float footprint=max(length(dFdx(UV)),length(dFdy(UV)))*float(textureSize(detail,0).x);
  float detail_fade=1.-smoothstep(2.,9.,footprint);
  NORMAL_MAP_DEPTH=.78*mix(.32,1.,detail_fade)*(1.-film*.42);
  // Fine-grain occlusion from deviations in the already filtered mineral normal.
  vec2 relief=n.xy-.5;
  c*=1.-min(.21,dot(relief,relief)*1.8)*detail_fade;
 } else {
  c*=mix(0.56,1.29,UV.y)*foliage;
  if (!FRONT_FACING){ NORMAL=-NORMAL; }
 }
 ALBEDO=c*mix(vec3(.48,.58,.68),vec3(1.38,1.30,1.04),shadow);
 ROUGHNESS=.89-.52*film;
 SPECULAR=.15+.26*film;
 float grazing=1.-clamp(dot(NORMAL,VIEW),0.,1.);
 EMISSION=rim*(film*.17*grazing*grazing);
}

