shader_type spatial;
render_mode unshaded, cull_disabled;
uniform int sign_id = 0;
uniform vec3 ink : source_color;
uniform vec3 gold : source_color = vec3(.90,.73,.38);
uniform vec3 night : source_color = vec3(.045,.15,.13);
float edge(float d, float aa) {
 return 1.0-smoothstep(-aa,aa,d);
}
void fragment() {
 vec2 p=2.0*UV-1.0;
 p.y=-p.y;
 float r=length(p);
 float aa=max(fwidth(r),.004);
 float a=atan(p.y,p.x+.00001);
 if(r>1.0) discard;
 float rim=min(abs(r-.94)-.036,abs(r-.76)-.018);
 rim=min(rim,abs(r-.85)-.025*cos(a*24.0));
 vec3 base=mix(night*(1.7-r*.78),gold*(.81+.22*p.y),edge(rim,aa));
 float rune;
 if(sign_id==0) {
  rune=min(r-.275,max(.35-r,r-(.455+.12*cos(8.0*a))));
 }else if(sign_id==1) {
  vec2 q=mat2(vec2(.8,-.6),vec2(.6,.8))*p;
  float leaf=length(vec2(abs(q.x)+.39,q.y))-.685;
  float stem=max(abs(q.x)-.026,abs(q.y+.23)-.423);
  rune=min(stem,max(leaf,-abs(q.x)+.061));
 }else{
  rune=max(length(p+vec2(.06,.0))-.504,.423-length(p-vec2(.138,.129)));
  rune=min(rune,abs(p.x-.33)+abs(p.y-.20)-.141);
 }
 ALBEDO=mix(base,ink*(.92+.08*sin(2.4*TIME+float(sign_id))),edge(rune,aa));
}
