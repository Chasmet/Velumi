extends RefCounted
## Régions 2 à 10. Les gués et le vide sont calculés sur la même surface
## que la géométrie, pour éviter tout décalage entre l'image et le jeu.
var w
var ch
var cfg
var cliff
var floor_mat
var animal=[]
var weather
var lamp
const UP=Vector3.UP
# Sol, berges, falaise, ciel bas et haut, lumière directe, énergie, lumière diffuse, intensité, brume, étendue, lueur
const CLIMATES={
 2:["c4b585","51734c","5c746f","b9e8e8","3d9ab8","ffefd2",1.82,"b5e0ed",.67,"93bbc4",38.,"69faff"],
 3:["b3a078","82964e","615d62","ffedb9","4988bf","ffcf88",2.32,"d2deff",.61,"c3d6e5",48.,"ffe594"],
 4:["626084","282849","302143","262244","080d24","9fc7ff",.72,"9896f5",.65,"302756",27.,"62e8ff"],
 5:["edbd73","cd7744","ae5133","ffdc9a","5789bf","ffdb97",2.18,"ffedc5",.59,"edb685",46.,"ffde71"],
 6:["8cb6d5","d9ebf7","425676","d8eaff","6691c0","ffe9de",1.56,"c9e6ff",.76,"b7cde0",34.,"8feaff"],
 7:["65965e","234c3e","163939","63948d","132d50","afe8c2",.83,"78bbbf",.61,"295654",23.,"aaff51"],
 8:["6e5553","382433","37252c","e55827","250d29","ff8a43",1.87,"d599b2",.57,"a0402a",34.,"ff761f"],
 9:["cfb486","77ae87","607181","ffdabf","8079cf","ffe0a2",1.99,"dfd4ff",.72,"e5c4db",47.,"ffedaf"],
 10:["69568d","193853","293354","201a52","060622","a9c5ff",1.04,"9aa6ff",.68,"392b6d",38.,"71ffe0"]
}
func path(t):
 var bend=1.86*sin(t*(.127+.009*ch))+.63*sin(t*.338)*cos(ch*.77)
 if ch==3: bend=2.34*sin(.19*t)-.39*sin(.43*t)
 if ch==5: bend=-2.56*sin(.127*t)*cos(.083*t)
 if ch==7: bend=1.74*sin(.23*t)-.92*sin(.138*t)
 if ch==9: bend=2.15*sin(t*.142)*sin(t*.19)
 if ch==10: bend=sin(.166*t)*2.18*cos(.26*t)
 return w.trace(t,bend)
func ridge(t):
 if ch in [2,7]: return 0.
 var a=clampf(t,-4.,118.)
 return base_ridge(a)+w.relief(a)
func base_ridge(a):
 match ch:
  3: return .165*a+1.12*sin(.22*a)-.41*sin(.43*a)
  4: return -2.7*smoothstep(0.,19.,a)+1.2*sin(.144*a)
  5: return 1.36*sin(.185*a)-.35*sin(.54*a)
  6: return .114*a-.5*sin(.3*a)+1.43*sin(.14*a)
  8: return .068*a+1.1*sin(.22*a)
  9: return .082*a+.94*sin(.18*a)
  10: return 3.*smoothstep(11.,32.,a)-2.*smoothstep(36.,49.,a)+.6*sin(.235*a)
 return 0.
func ground(x,t):
 return shape(x,t,absf(x-path(t)),ridge(t))
func shape(x,t,u,a):
 var rough=.039*sin(x*2.7+t*.47)+.044*cos(t*1.04-x*.68)+.016*sin(t*2.1+x*2.33)
 var border=smoothstep(1.48,6.8,u)
 var bastion=smoothstep(110.,118.,t)*(1.-smoothstep(5.89,8.25,u))
 rough*=1.-.84*bastion
 var side=border*(1.-bastion)
 var k=sin(x*.75+t*.41+w.profile*.76)+.55*cos(t*.62-x*.34+w.sector)
 match ch:
  2,7:
   var inlet=1.-smoothstep(1.65+.14*w.profile,5.1+.17*w.profile,minf(absf(t-25.),minf(absf(t-68.),absf(t-107.))))
   var bank=smoothstep(1.12,3.8,u+.54*sin(t*.55+x*.37+w.sector))
   var level=maxf(inlet,bank)*(1.-bastion)
   return (rough+.16)*(1.-level)-(.68 if ch==2 else .25)*level+side*maxf(0.,k-.68)*.83*(1.-inlet)
  3: return a+rough+side*(k*.88-.66)-smoothstep(6.6,10.6,u)*8.4
  4: return a+rough+side*(1.9+.95*k)+smoothstep(6.,10.,u)*4.
  5: return a+rough*.36+side*(2.5+1.71*k)+smoothstep(8.,14.,u)*2.5
  6: return a+.22*rough+side*(1.42+.85*k)+smoothstep(6.,12.,u)*3.76
  8:
   var channel=smoothstep(1.58,2.77,u+.24*k)*(1.-smoothstep(4.32,6.1,u+.56*k))
   return a+rough+side*(1.53+k)-channel*(1.-bastion)*2.38
  9:
   var radius=1.62+3.73*pow(.5+.5*cos(.395*t),1.37)
   radius=lerpf(radius,6.8,smoothstep(110.,118.,t))
   return a+rough*.64+.13*k*side-10.4*smoothstep(radius,radius+1.67,u)
 return a+rough+side*(.66+.4*k)+1.56*smoothstep(7.,11.,u)
func depth(x,t):
 match ch:
  2,7: return maxf(0.,-ground(x,t))
  8: return maxf(0.,ridge(t)-.27-ground(x,t))
  9: return maxf(0.,ridge(t)-.3-ground(x,t))
 return 0.
func setup(world,id):
 w=world
 ch=id
 cfg=CLIMATES[id]
 w.exploration.plan(w)
 w.rng.seed=12399+ch*329+1777*w.sector
 w.ambient.ambient_light_color=Color(cfg[7])
 w.ambient.ambient_light_energy=cfg[8]*(.77 if ch in [2,3,5,6,9] else 1.)
 w.ambient.fog_light_color=Color(cfg[9])
 w.ambient.fog_depth_end=cfg[10]
 w.ambient.fog_depth_begin=3.
 w.ambient.fog_sky_affect=.07
 w.ambient.fog_sun_scatter=.06
 w.sun.light_color=Color(cfg[5])
 w.sun.light_energy=cfg[6]*(.72 if ch in [2,3,5,6,9] else 1.)
 w.sun.rotation_degrees=Vector3(-37.-float(ch%3)*8.,128.+ch*3.,0.)
 w.apply_atmosphere()
 var sky=Sky.new()
 # Ambient lighting is a fixed color and sky reflections are disabled. Keep
 # the background animated without forcing a 256-pixel radiance cubemap.
 sky.process_mode=Sky.PROCESS_MODE_INCREMENTAL
 sky.radiance_size=Sky.RADIANCE_SIZE_32
 var s=ShaderMaterial.new()
 s.shader=load("res://nature/horizon.gdshader")
 var tone=Color(w.FOG_TINT[w.atmosphere])
 var amount=.22 if ch in [4,7,8,10] else (.82 if w.atmosphere==7 else .39)
 if ch==9: w.sun.light_energy*=.78
 s.set_shader_parameter("horizon",Color(cfg[3]).lerp(tone,amount))
 s.set_shader_parameter("zenith",Color(cfg[4]).lerp(tone,amount*.79))
 s.set_shader_parameter("hour",w.atmosphere)
 s.set_shader_parameter("weather",w.noises)
 s.set_shader_parameter("zone",id)
 sky.sky_material=s
 w.ambient.sky=sky
 w.ambient.background_mode=Environment.BG_SKY
 w.ambient.reflected_light_source=Environment.REFLECTION_SOURCE_DISABLED
 floor_mat=surface(false)
 cliff=surface(true)
 landscape(false)
 if ch in [2,7,8]: landscape(true)
 geology()
 landmarks()
 wildlife()
 climate()
func surface(wall):
 var m=ShaderMaterial.new()
 m.shader=load("res://nature/region.gdshader")
 m.set_shader_parameter("rock",load("res://nature/rocky_terrain_02.jpg"))
 m.set_shader_parameter("detail",load("res://nature/mossy_rock_nor.jpg"))
 m.set_shader_parameter("noise_tex",w.noises)
 m.set_shader_parameter("zone",ch)
 m.set_shader_parameter("path_color",Color(cfg[0]))
 m.set_shader_parameter("side_color",Color(cfg[2] if wall else cfg[1]))
 m.set_shader_parameter("cliff",wall)
 return m
func landscape(liquid):
 var m=floor_mat
 if liquid:
  m=ShaderMaterial.new()
  m.shader=load("res://nature/lagoon.gdshader")
  m.set_shader_parameter("noise_tex",w.noises)
  m.set_shader_parameter("zone",ch)
 # Sept tronçons de 24 m. L'eau a un maillage indépendant à demi-résolution.
 var n=48 if liquid else 96
 var steps=40 if liquid else 80
 for part in 7:
  var st=w.start()
  for j in steps+1:
   var t=part*24.-10.+j*24./steps
   var center=path(t)
   var h=ridge(t)
   for i in n+1:
    var x=(i-n*.5)*28.8/n
    var u=absf(x-center)
    var edge=smoothstep(.57,1.53,u+.16*sin(2.*t+x)+.13*sin(23.*x+41.*t))
    var y=shape(x,t,u,h)
    if liquid:
     var top=h-.27 if ch==8 else 0.
     edge=clampf(top-y,0.,1.)
     y=top
    st.set_color(Color(edge,1.,1.))
    st.set_uv(Vector2(x,-t)*.4)
    st.add_vertex(Vector3(x,y,-t))
    if i and j:
     var a=j*(n+1)+i
     for v in [a-n-2,a-1,a,a-n-2,a,a-n-1]: st.add_index(v)
  w.land_piece(st,m)
func shard(tip):
 var st=w.start()
 for j in 6:
  var d=Vector3.RIGHT.rotated(UP,j*TAU/6.)
  var f=Vector3.RIGHT.rotated(UP,(j+1)*TAU/6.)
  var top=UP+Vector3.RIGHT*.11
  var a=top*.77+d*.84
  var b=top*.77+f*.84
  if not tip:
   a=top+d*.90
   b=top+f*.90
  for p in [d,a,b,d,b,f,a,top,b]:
   st.set_uv(Vector2(p.x+p.z,p.y))
   st.set_color(Color(1.,1.,1.))
   st.add_vertex(p)
 st.generate_normals()
 st.generate_tangents()
 return st.commit()
func geology():
 var rocks=[]
 var peaks=[]
 var needles=[]
 var shards=[]
 var trees=[]
 var foliage=[]
 var grass=[]
 var flowers=[]
 var crystal=w.flat(cfg[11])
 crystal.cull_mode=BaseMaterial3D.CULL_DISABLED
 crystal.emission_enabled=true
 crystal.emission=Color(cfg[11])
 crystal.emission_energy_multiplier=.51
 crystal.metallic=.48
 crystal.roughness=.21
 var outcrop=w.stone()
 var column=shard(false)
 var spike=shard(true)
 for side in [-1.,1.]:
  for j in 75:
   var t=j*2.25-9.+w.r(-.71,.71)
   var x=side*w.r(11.9,22.4)
   var base=ridge(t)
   var p=Vector3(x,base-3.,-t)
   var yaw=w.r(0.,TAU)
   if ch==9:
    var h=w.r(-4.,5.3)
    p.y=base+h
    var sz=w.r(1.7,4.7)
    rocks.append(w.xf(p,Vector3(sz,sz*.42,sz*.77),yaw))
    peaks.append(w.xf(p-UP*sz*.97,Vector3(sz*.7,sz,sz*.68),yaw))
    if j%3==0: w.prop("E020",p+UP*sz*.27,.73,yaw,"",33.)
    continue
   if ch==4:
    rocks.append(w.xf(Vector3(w.r(-2.,2.),base+10.,-t),Vector3(10.,w.r(2.2,3.8),6.),yaw))
    peaks.append(w.xf(Vector3(w.r(-5.,5.),base+7.86,-t),Vector3(.23,-w.r(1.,3.55),.28),yaw))
   if ch in [3,6]:
    peaks.append(w.xf(p-UP*3.,Vector3(w.r(3.,7.),w.r(7.,20.),w.r(3.,7.)),yaw))
   elif ch==5:
    rocks.append(w.xf(p,Vector3(w.r(4.,8.),w.r(5.,10.),6.),yaw))
   elif ch in [4,8,10]:
    needles.append(w.xf(p,Vector3(3.4,w.r(7.,18.),3.8),yaw))
   else:
    trees.append(w.xf(w.at(side*w.r(8.7,12.4),t,-.36),Vector3.ONE*w.r(.74,1.49),yaw))
  for j in 53:
   var t=j*3.1-5.+w.r(-.5,.5)
   var x=path(t)+side*w.r(3.83,6.83)
   if t>115.: x=side*w.r(7.5,9.1)
   if absf(t-53.)<4. and w.profile%3==1: continue
   if w.in_camp(t,side): continue
   if w.profile in [3,5] and j%4==0: x+=side*1.26
   var yaw=w.r(0.,TAU)
   var p=w.at(x,t,-.16)
   var k=w.r(.63,1.37)
   if ch in [2,7,10]:
    if j%4==0 and ch!=10:
     w.prop("V006",p,.83,yaw,"Breeze",19.)
    else:
     trees.append(w.xf(p,Vector3.ONE*k,yaw))
    for b in 4:
     foliage.append(w.xf(p+Vector3(w.r(-1.,1.),w.r(4.5,6.5)*k,w.r(-1.3,1.3)),Vector3(2.4,1.2,2.4),yaw))
    w.block(p,k*.73,9.)
   if ch in [3,6] and (j%3 or ch==6):
    if j%3==1:
     w.prop("V004",p,k*.71,yaw,"Wind_Gust" if ch==3 else "Breeze",19.)
     w.block(p,k*.42,5.)
     continue
    for h in 5:
     var sz=(1.06-h*.159)*k
     peaks.append(w.xf(p+UP*(h*.78*k),Vector3(sz,k*2.,sz),yaw))
    w.block(p,k*.53,5.)
   if ch in [4,8]:
    for q in 5:
     var b=p+Vector3(side*q*.67,-1.,w.r(-1.2,1.2))
     needles.append(w.xf(b,Vector3(k,w.r(3.,6.4)+q*.87,k),yaw))
    w.block(p,k,7.)
   if ch==5 and j%4==0:
    for q in 4:
     rocks.append(w.xf(p+UP*q*.84,Vector3(1.77-q*.23,.76,1.5),yaw+q*.17))
    w.block(p,1.44,4.)
   if ch in [4,7,8,10] and j%2==0:
    var loc=w.at(path(t)+side*(6.76 if t>116. else w.r(2.58,3.47)),t,-.16)
    if ch==8: loc.y=ridge(t)-.44
    for q in 6:
     var size=w.r(.33,1.83)
     var tr=w.xf(loc+Vector3(w.r(-.34,.34),0.,w.r(-.54,.54)),Vector3(.18,size,.21),w.r(0.,TAU))
     tr.basis=Basis(Vector3.BACK,w.r(-.51,.51))*tr.basis
     shards.append(tr)
    w.glint(loc+UP,Vector2.ONE*3.2,cfg[11],.61)
 for i in 4580:
  var t=w.r(-6.,155.)
  var x=w.r(-8.,8.)
  var gap=absf(x-path(t))
  if (t>117. and gap<5.9) or depth(x,t)>.19: continue
  var p=w.at(x,t,-.025)
  var yaw=w.r(0.,TAU)
  var k=w.r(.53,1.76)
  if i%4==0:
   var a=w.r(.06,.27)*k if gap>1.45 else w.r(.025,.083)
   rocks.append(w.xf(p,Vector3(a,a*.61,a*1.14),yaw))
  if gap<1.12 or ch in [4,8] or (ch in [5,6] and i%7): continue
  grass.append(w.xf(p,Vector3(k,k*(1.9 if ch==3 else 1.),k),yaw))
  if i%6==0 and ch not in [5,6]: flowers.append(w.xf(p,Vector3.ONE*k,yaw))
 w.scatter(outcrop,cliff,rocks,40.)
 w.scatter(column,cliff,needles,39.)
 w.scatter(spike,crystal,shards,21.)
 if ch in [3,6]:
  # Les montagnes occupent l'horizon, les conifères le premier plan.
  var pines=peaks.filter(func(tr): return absf(tr.origin.x)<10.)
  peaks=peaks.filter(func(tr): return absf(tr.origin.x)>=10.)
  var pine_mat=w.flat("507076" if ch==6 else "416451")
  pine_mat.cull_mode=BaseMaterial3D.CULL_DISABLED
  w.scatter(spike,pine_mat,pines,23.)
 w.scatter(spike,cliff,peaks,46.)
 if trees: w.scatter(w.tree(),w.mats[2],trees,29.)
 w.scatter(w.green(1),w.mats[3],foliage,21.,false)
 w.scatter(w.green(0),w.mats[3],grass,14.,false)
 w.scatter(w.green(2),w.mats[3],flowers,12.,false)
func landmarks():
 var codes={2:"E026",3:"E027",4:"E032",5:"E012",6:"E021",7:"E019",8:"E014",9:"E027",10:"E011"}
 for j in 7:
  var t=5.+16.78*j+w.r(-1.8,1.8)
  var side=-1. if (j+w.profile)%2 else 1.
  if ch==9:
   t=roundf(t/15.9)*15.9
   if j in [1,3,5,6]: side=-1. if j%3==0 else 1.
  if w.in_camp(t,side): continue
  var x=path(t)+side*(4.56 if ch==4 else 4.12)
  var p=w.at(x,t,-.18)
  if ch in [2,7]: p.y=-.54
  if ch==8: p.y=ridge(t)-.4
  w.prop(codes[ch],p,1.02,-side*1.14)
  if codes[ch] not in ["E026","E023","E016","E015","E017","E029","E031","E027"]: w.block(p,1.26,4.)
 for j in 28:
  var t=2.2+3.89*j
  var side=-1. if (j+w.profile)%2 else 1.
  var x=path(t)+side*w.r(1.73,2.52)
  var p=w.at(x,t,-.02)
  match ch:
   2,7:
    w.prop("V019",p,.76,side,"Breeze",15.)
    var q=Vector3(path(t)+side*3.1,.018,-t)
    if depth(q.x,t)>.1: w.prop("V027",q,1.04,t,"Breeze",16.)
    if ch==7: w.prop("V029",w.at(path(t)-side*1.35,t),1.42,t,"Breeze",13.)
   3,6,9:
    if j%2==0: w.prop("V022",p,.96,side,"Wind_Gust",12.)
    if j%3==0 and depth(x,t)<.05:
     w.prop("A007",p+UP*.04,.84)
     w.glint(p+UP*.46,Vector2.ONE*1.53,"ffca61",.89)
   5: w.prop("V033",p,w.r(.8,1.7),t,"Breeze",15.)
   4,10: w.prop("V029",p,1.27,t,"Breeze",13.)
   8: w.glint(p+UP*.44,Vector2.ONE*3.33,cfg[11],.74)
 if ch in [3,5,8,9,10]:
  for t in [10.,34.,57.,76.,94.,112.]:
   for side in [-1.,1.]:
    var x=path(t)+side*(2.18 if t<115. else 5.34)
    if depth(x,t)>.95: continue
    var p=w.at(x,t,-.17)
    w.prop("E013",p,1.18,side*.4)
    w.block(p,.35)
    w.glint(p+UP*2.3,Vector2.ONE*2.63,cfg[11],.82)
func wildlife():
 for j in 10:
  var t=4.+j*12.23+w.r(-1.34,1.34)
  var owl=ch in [3,4,6,9,10] or ((w.profile+j)%4==2 and ch!=8)
  var code="F045" if owl else ("I003" if ch in [2,7] else "I006")
  var p=w.at(path(t),t,(2.3 if owl else .89))
  var ob=w.prop(code,p,.51 if owl else 1.14,0.,"Fly" if owl else "Flight",15.)
  animal.append([ob,p,owl,w.r(.77,1.37),w.r(.76,1.28)])
 if ch in [3,5,6,10]:
  for t in [5.,26.,45.]:
   w.prop("F043" if ch in [3,5] else "F044",w.at(path(t)-1.83,t),.73,-1.34,"Forage" if ch in [3,5] else "Investigate",14.)
func climate():
 if ch in [4,7,8,10]:
  lamp=OmniLight3D.new()
  lamp.light_color=Color(cfg[11])
  lamp.light_energy=1.63 if ch==4 else .94
  lamp.omni_range=5.1
  w.add_child(lamp)
 var drift=Vector3(-.2,-.18,.05)
 var tint=cfg[11]
 var size=Vector3.ONE*.016
 match ch:
  2:
   drift=Vector3(-1.,-8.,0.)
   size=Vector3(.004,.086,.004)
   tint="8daeb9"
  3,9:
   drift=Vector3(3.67,-.23,-.88)
   size=Vector3(.09,.009,.009)
  5:
   drift=Vector3(-3.2,.1,.15)
   size=Vector3(.052,.009,.009)
  6:
   tint="ffffff"
   drift=Vector3(-.8,-1.4,.15)
   size=Vector3.ONE*.021
  8: drift=Vector3(.1,1.86,.13)
  7,10: drift=Vector3(.21,.32,.14)
 weather=MultiMeshInstance3D.new()
 var mm=MultiMesh.new()
 mm.mesh=SphereMesh.new()
 mm.mesh.radius=1.
 mm.mesh.height=2.
 mm.mesh.radial_segments=4
 mm.mesh.rings=1
 mm.transform_format=MultiMesh.TRANSFORM_3D
 mm.instance_count=int((435 if ch in [2,5,6] else 172)*w.WEATHER_SCALE[w.atmosphere])
 for i in mm.instance_count:
  mm.set_instance_transform(i,w.xf(Vector3(w.r(-7.,7.),w.r(-3.,6.),w.r(-9.,4.)),size*w.r(.34,1.),0.))
 weather.multimesh=mm
 weather.custom_aabb=AABB(Vector3(-12.,-7.,-14.),Vector3(24.,17.,28.))
 weather.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 var mat=ShaderMaterial.new()
 mat.shader=load("res://nature/drift.gdshader")
 mat.set_shader_parameter("tint",Color(tint))
 mat.set_shader_parameter("speed",drift*w.WEATHER_SCALE[w.atmosphere])
 weather.material_override=mat
 w.add_child(weather)
func living(p,_delta):
 weather.position=p
 weather.material_override.set_shader_parameter(&"origin",p)
 if lamp: lamp.position=p+UP*1.64+Vector3.FORWARD*.36
 for a in animal:
  if absf(p.z-a[1].z)>18.: continue
  var yaw=w.clock*(.68 if a[2] else 1.5)*a[3]+a[1].z
  var k=(2.32 if a[2] else .93)*a[4]
  a[0].position=a[1]+Vector3(k*sin(yaw),.34*cos(2.3*yaw),k*cos(yaw))
  a[0].rotation=Vector3(.11*cos(yaw),yaw+PI*.5,.25*cos(1.31*yaw))

