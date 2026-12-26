shader_type spatial;
render_mode diffuse_lambert;
uniform sampler2D grain_map : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
varying vec3 board;
varying float seed;
void vertex(){
 board=VERTEX;
 seed=fract(float(INSTANCE_ID)*.61803);
}
void fragment(){
 vec2 uv=board.xz*vec2(2.4,.33)+vec2(seed,.73*seed);
 float grain=texture(grain_map,uv).r;
 float edge=min(.17-abs(board.x),.89-abs(board.z));
 float aa=clamp(fwidth(edge)*.5,.001,.025);
 float groove=smoothstep(-aa,.017+aa,edge);
 float rim=smoothstep(.002-aa,.012+aa,edge)*(1.-smoothstep(.012-aa,.026+aa,edge));
 float r=length(vec2(board.x,abs(board.z)-.735));
 float na=clamp(fwidth(r)*.5,.001,.035);
 float nail=(1.-smoothstep(.019-na,.024+na,r))*.024/(.024+na);
 vec3 wood=mix(vec3(.14,.060,.024),vec3(.61,.32,.115),min(.96,grain*3.4+.22*seed));
 ALBEDO=mix(wood*(.55+.45*groove+.17*rim),vec3(.13,.105,.07),nail);
 ROUGHNESS=.86-.46*nail;
 METALLIC=nail*.6;
}
