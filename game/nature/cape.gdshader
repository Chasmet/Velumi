shader_type spatial;
render_mode cull_disabled, diffuse_burley;
uniform float motion=0.;
void vertex(){
 float weight=UV.x*UV.x;
 float flutter=sin(TIME*3.2+VERTEX.x*17.+VERTEX.y*8.)*.008;
 VERTEX.z-=weight*(.013+motion*.074+flutter*(1.+motion));
 VERTEX.x+=weight*sin(TIME*3.1+VERTEX.y*11.)*(.006+motion*.014);
 VERTEX.y+=weight*motion*.013;
}
void fragment(){
 ALBEDO=COLOR.rgb;
 ROUGHNESS=.84;
 SPECULAR=.24;
}
