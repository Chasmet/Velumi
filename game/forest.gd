extends Node3D
## La vallée est décrite en mètres. t avance vers le nord, soit -Z.
var chapter:=1
var zone
var rng:=RandomNumberGenerator.new()
var blockers:Array[Vector4]=[]
var mats:Array[ShaderMaterial]=[]
var noises:ImageTexture
var ambient:Environment
var sun:DirectionalLight3D
var wings=[]
var motes:MultiMeshInstance3D
var cache:Dictionary={}
var clock:=0.

var fronds=[]
var rocks=[]
var trunks=[]
var crowns=[]
var tufts=[]

const UP=Vector3.UP


const BASED="res://nature/"
func r(a,b):
 return rng.randf_range(a,b)
func path(t):
 if zone: return zone.path(t)
 return 1.65*sin(t*.169)-.45*sin(t*.38)
func brook(t):
 return -3.32+.77*cos(.31*t)+.64*sin(.122*t)
func ridge(t):
 if zone: return zone.ridge(t)
 return .62*smoothstep(3.,10.,t)+.48*smoothstep(16.,21.,t)+3.9*smoothstep(34.,50.,t)-4.5*smoothstep(51.,61.,t)+.55*smoothstep(72.,79.,t)
func depth(x,t):
 if zone: return zone.depth(x,t)
 return maxf(0.,ridge(t)-.265-floor_y(x,t))
func ground(x,t):
 if zone: return zone.ground(x,t)
 var u=absf(x-brook(t))
 var side=absf(x-path(t))
 var rough=sin(.91*x+.6*t)*.045+sin(.97*t-.23*x)*.06+sin(2.46*x+2.35*t)*.017
 var bank=smoothstep(.57,1.58,u)
 var slope=smoothstep(1.6,6.0,side)*(.52+.3*sin(t*.58+x))+smoothstep(6.5,12.,absf(x))*(3.+1.2*sin(t*.39+x))
 if t>28 and t<36: slope*=smoothstep(.0,4.,absf(t-32.))
 return ridge(t)+lerpf(-.5,rough+slope,bank)
func floor_y(x,t):
 if chapter==1 and absf(t-32.)<.89 and x>-5.92 and x<-.55: return maxf(ground(x,t),ridge(t)+.15)
 return ground(x,t)
func at(x,t,dy=0.):
 return Vector3(x,floor_y(x,t)+dy,-t)
func block(p,rad,h=3.0):
 blockers.append(Vector4(p.x,p.z,rad,p.y+h))
func resolve(p:Vector3,rad:float)->Vector3:
 for b in blockers:
  if absf(p.z-b.y)>b.z+rad or p.y>b.w: continue
  var v=Vector2(p.x-b.x,p.z-b.y)
  if v.length_squared()<pow(rad+b.z,2):
   v=v.normalized()*(b.z+rad)
   p.x=b.x+v.x
   p.z=b.y+v.y
 p.x=clampf(p.x,-8.6,8.6)
 p.z=clampf(p.z,-83.,4.)
 return p
func geom(mesh,mat,p=Vector3.ZERO,parent=self):
 var m=MeshInstance3D.new()
 m.mesh=mesh
 m.material_override=mat
 parent.add_child(m)
 m.position=p
 return m
func flat(c,light=false):
 var m=StandardMaterial3D.new()
 m.albedo_color=Color(c)
 m.roughness=.91
 if light: m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
 return m
func prop(code,p,k=1.,yaw=0.,clip="",dist=33.):
 if not cache.has(code): cache[code]=load("res://assets/"+code+".glb")
 var obj=cache[code].instantiate()
 add_child(obj)
 obj.position=p
 obj.scale*=k
 obj.rotation.y=yaw
 for m in obj.find_children("*","MeshInstance3D",true,false):
  m.visibility_range_end=dist
  m.visibility_range_end_margin=1.
 var a=obj.find_children("*","AnimationPlayer",true,false)
 if a.size():
  obj.set_meta("anim",a[0])
  if clip!="": play(obj,clip)
 return obj
func play(obj,clip,loop=true,rate=1.):
 var a=obj.get_meta("anim")
 if a.current_animation==clip and loop: return
 if a.has_animation(clip):
  a.get_animation(clip).loop_mode=Animation.LOOP_LINEAR if loop else Animation.LOOP_NONE
  a.play(clip,.115,rate)
func setup():
 rng.seed=289501
 var f=FastNoiseLite.new()
 f.frequency=.047
 f.fractal_octaves=4
 f.seed=257
 var im=f.get_seamless_image(256,256,false,false,1.)
 im.generate_mipmaps()
 noises=ImageTexture.create_from_image(im)
 for i in 4:
  var m=ShaderMaterial.new()
  m.shader=load(BASED+"forest.gdshader")
  var name_tex=["forest_ground_04","mossy_rock","bark_brown_02","forest_ground_04"][i]
  m.set_shader_parameter("base_tex",load(BASED+name_tex+".jpg"))
  m.set_shader_parameter("moss",load(BASED+"rocky_terrain_02.jpg"))
  m.set_shader_parameter("detail",load(BASED+name_tex+"_nor.jpg"))
  m.set_shader_parameter("clouds",noises)
  m.set_shader_parameter("kind",i)
  mats.append(m)
 ambient=Environment.new()
 ambient.background_mode=Environment.BG_COLOR
 ambient.background_color=Color("f9e3ae")
 ambient.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
 ambient.ambient_light_color=Color("bfdaea")
 ambient.ambient_light_energy=.62
 ambient.fog_enabled=true
 ambient.fog_mode=Environment.FOG_MODE_DEPTH
 ambient.fog_light_color=Color("abbec0")
 ambient.fog_sun_scatter=.53
 ambient.fog_depth_begin=2.1
 ambient.fog_depth_end=38.
 ambient.fog_depth_curve=1.4
 ambient.fog_density=1.
 ambient.tonemap_mode=Environment.TONE_MAPPER_FILMIC
 ambient.tonemap_exposure=1.18
 ambient.tonemap_white=4.0
 var env=WorldEnvironment.new()
 env.environment=ambient
 add_child(env)
 sun=DirectionalLight3D.new()
 sun.light_color=Color("ffdfa3")
 sun.light_energy=1.97
 sun.rotation_degrees=Vector3(-42.,144.,0.)
 sun.shadow_enabled=true
 sun.directional_shadow_max_distance=18.
 sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
 sun.shadow_opacity=.74
 sun.shadow_normal_bias=1.1
 add_child(sun)
 if chapter>1:
  zone=preload("res://biomes.gd").new()
  zone.setup(self,chapter)
  return
 terrain()
 flora()
 ruins()
 ambience()

func terrain():
 var river=ShaderMaterial.new()
 river.shader=load(BASED+"water.gdshader")
 river.set_shader_parameter("ripples",noises)
 for wet in [false,true]:
  var st=SurfaceTool.new()
  st.begin(Mesh.PRIMITIVE_TRIANGLES)
  var w=8 if wet else 116
  for j in 441:
   var t=j*.25-14.
   for i in w+1:
    var x=brook(t)+(i-4.)*.29 if wet else i*.25-14.5
    var u=absf(x-path(t))
    var edge=minf(u,absf(t-32.)+maxf(0.,absf(x+3.)-3.))
    var side=smoothstep(.46,1.31,edge+sin(3.*t+x)*.1+r(-.16,.16))
    if t>64: side*=smoothstep(2.,5.,absf(x))*0.74+.24
    st.set_uv(Vector2(i/8.,t*.6) if wet else Vector2(x,-t)*.48)
    st.set_color(Color(side,1.,1.))
    st.add_vertex(Vector3(x,ridge(t)-.265 if wet else ground(x,t),-t))
    if i and j:
     var a=j*(w+1)+i
     for k in [a-w-2,a-1,a,a-w-2,a,a-w-1]: st.add_index(k)
  st.generate_normals()
  st.generate_tangents()
  var m=geom(st.commit(),river if wet else mats[0])
  m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func glint(p,sz,tint,power,ray=false,parent=self):
 var q=QuadMesh.new()
 q.size=sz
 var m=ShaderMaterial.new()
 m.shader=load(BASED+"light.gdshader")
 m.set_shader_parameter("shaft",ray)
 m.set_shader_parameter("tint",Color(tint))
 m.set_shader_parameter("power",power)
 var obj=geom(q,m,p,parent)
 obj.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 obj.visibility_range_end=25.
 return obj
func batch(mesh,mat,list,dist,sh=true):
 if list.is_empty(): return
 var mm=MultiMesh.new()
 mm.transform_format=MultiMesh.TRANSFORM_3D
 mm.mesh=mesh
 mm.instance_count=list.size()
 for i in list.size(): mm.set_instance_transform(i,list[i])
 var node=MultiMeshInstance3D.new()
 node.multimesh=mm
 node.material_override=mat
 node.visibility_range_end=dist
 node.visibility_range_end_margin=2.
 if not sh: node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 add_child(node)
func xf(p,k,yaw):
 return Transform3D(Basis(UP,yaw).scaled_local(k),p)
func scatter(mesh,mat,arr,dist,sh=true):
 var groups={}
 for item in arr:
  var a=floori(item.origin.z/7.)
  if not groups.has(a): groups[a]=[]
  groups[a].append(item)
 for group in groups.values(): batch(mesh,mat,group,dist,sh)
func start():
 var st=SurfaceTool.new()
 st.begin(Mesh.PRIMITIVE_TRIANGLES)
 return st
func tube(st,pts,radii,n=10):
 var rows=[]
 var phase=r(0.,6.)
 var leng=0.
 var v=Vector3.RIGHT
 for i in pts.size():
  if i: leng+=pts[i].distance_to(pts[i-1])
  var a:Vector3=(pts[mini(i+1,pts.size()-1)]-pts[maxi(0,i-1)]).normalized()
  if absf(a.dot(v))>.98: v=Vector3.FORWARD
  var w=a.cross(v).normalized()
  v=w.cross(a)
  var row=[]
  for j in n+1:
   var theta=float(j)/n*TAU
   var amp=1.+.113*sin(5.*theta+phase+i*.21)+.05*cos(theta*3.+phase+.43*i)
   var pt=pts[i]+(v*cos(theta)+w*sin(theta))*radii[i]*amp
   row.append([pt,Vector2(float(j)/n*maxf(1.,radii[0]*2.7),-leng*.55),Color(.88+.12*sin(5.*theta),clampf(1.-pt.y*.955,.01,1.),.2)])
  rows.append(row)
  if not i: continue
  for j in n:
   for c in [rows[i-1][j],row[j],row[j+1],rows[i-1][j],row[j+1],rows[i-1][j+1]]:
    st.set_uv(c[1])
    st.set_color(c[2])
    st.add_vertex(c[0])
func finish(st):
 st.index()
 st.generate_normals()
 st.generate_tangents()
 return st.commit()
func tree():
 var st=start()
 tube(st,[Vector3(0,-.7,0),Vector3.ZERO,Vector3(0,.55,0),Vector3(.1,1.3,0),Vector3(.2,3.,.1),Vector3(.01,5.,.3),Vector3(-.25,8.,.3),Vector3(-.45,12.,.9)],[1.35,1.16,.85,.67,.61,.52,.36,.15],17)
 for i in 9:
  var dir=Vector3.RIGHT.rotated(UP,i*.698+r(-.25,.25))
  var s=dir.cross(UP)*r(-.6,.6)
  tube(st,[dir*.33+UP*r(.6,1.7),dir*.78+UP*.34,dir*1.25+s*.5+UP*.11,dir*1.68+s-UP*.025,dir*r(1.95,2.7)+s*1.4-UP*.24],[.31,.33,.213,.13,.048],7)
 for i in 8:
  var p=UP*r(3.4,8.)+Vector3(.02,0,.24)
  var d=Vector3.RIGHT.rotated(UP,i*2.4)
  tube(st,[p,p+d*.69+UP*.55,p+d*1.45+UP*.94,p+d*2.24+UP*1.55,p+d*3.+UP*r(2.,2.8)],[.31,.26,.18,.12,.02],8)
 return finish(st)
func stone():
 var st=start()
 var ring=[]
 for i in 7:
  var y=-PI*.496+i*PI*.992/6.
  var row=[]
  for j in 11:
   var ang=j*TAU/10.
   var p=Vector3(cos(y)*cos(ang),sin(y),cos(y)*sin(ang))
   p*=1.+.12*sin(3.*ang+y*2.)+.07*sin(5.*ang+y*4.)
   p.y=clampf(p.y,-.89,.84)+.05*sin(p.x*4.+p.z*3.)
   row.append([p,Vector2(float(j)/10.,1.-float(i)/6.)*1.7,Color(.86+.13*p.y,.7,.5)])
  ring.append(row)
  if i:
   for j in 10:
    for c in [ring[i-1][j],row[j+1],row[j],ring[i-1][j],ring[i-1][j+1],row[j+1]]:
     st.set_uv(c[1])
     st.set_color(c[2])
     st.add_vertex(c[0])
 return finish(st)
func leaf(st,p,d,w,c):
 var n=d.cross(w).normalized()
 if n.y<0.: n=-n
 for k in [p,p+d*.44+w,p+d,p,p+d,p+d*.44-w]:
  st.set_normal((n+UP*.69).normalized())
  st.set_uv(Vector2(.5,0. if k==p else (1. if k==p+d else .68)))
  st.set_color(c)
  st.add_vertex(k)
func green(kind):
 var st=start()
 if kind==0:
  for i in 22:
   var d=Vector3.FORWARD.rotated(UP,r(0.,TAU))
   var p=d*r(.003,.22)
   leaf(st,p,UP*r(.087,.3)+d*r(.05,.24),d.cross(UP)*r(.007,.023),Color("54852a").lerp(Color("acc357"),r(0.,.66)))
 elif kind==1:
  for i in 208:
   var p=Vector3(r(-1.,1.),r(-.44,.44),r(-1.,1.))
   var d=Vector3.FORWARD.rotated(UP,r(0.,TAU))
   leaf(st,p,d*r(.15,.43)-UP*r(.021,.23),d.cross(UP)*r(.03,.095),Color("244525").lerp(Color("96af35"),r(0.,.93)))
 elif kind==2:
  for i in 6:
   var p=Vector3(r(-.13,.13),r(.09,.27),r(-.13,.13))
   leaf(st,Vector3.ZERO,p,Vector3.RIGHT*.009,Color("486524"))
   for j in 5:
    var d=Vector3.FORWARD.rotated(UP,j*TAU/5.)
    leaf(st,p,d*.042+UP*.023,d.cross(UP)*.024,Color("679eff").lerp(Color("e5eef9"),r(0.,.53)))
   leaf(st,p+UP*.01,UP*.019,Vector3.RIGHT*.017,Color("ffd573"))
 else:
  for i in 9:
   var d=Vector3.RIGHT.rotated(UP,r(-.25,.26)+i*.698)
   var w=d.cross(UP)
   var l=r(.38,.72)
   var ht=r(.12,.32)
   for j in 9:
    var t=(j+1)*.1
    var p=d*l*t+UP*(ht*t+.12*sin(3.3*t))
    var end=d*l*(t+.1)+UP*(ht*(t+.1)+.12*sin(3.3*(t+.1)))
    leaf(st,p,end-p,w*.012,Color("7e9c3d"))
    for s in [-1,1]:
     leaf(st,p,d*.083+w*s*(.029+.082*sin(3.3*t))+UP*.03,d*.037,Color("3d7b34").lerp(Color("92b448"),t*.7))
 return st.commit()
func flora():
 var blooms=[]
 for j in 100:
  for s in [-1.,1.]:
   var t=j-10.+r(-.45,.45)
   var x=s*r(7.7,13.3)
   if j%3==0 and absf(t-32.)>1.8: x=r(3.2,6.6) if s>0 else r(-7.3,-5.7)
   var k=r(.59,1.57)
   var p=at(x,t,-.16)
   if t>64 and t<82 and absf(x)<5.3: continue
   trunks.append(xf(p,Vector3.ONE*k,r(0.,TAU)))
   block(p,k*.76,12.)
   for b in 3:
    crowns.append(xf(p+Vector3(r(-2.,2.),r(4.5,7.3)*k,r(-2.,2.)),Vector3(r(1.35,2.9),r(.7,1.92),r(1.7,2.6)),r(0.,6.)))
 for pair in [[2.78,1.6,1.28],[-4.7,2.,1.38],[3.56,6.4,1.33],[-5.8,9.,1.09],[-2.2,8.5,.74],[-3.4,15.,.74],[4.4,25.,1.35],[-1.9,39.,.86],[2.65,60.,.87]]:
  var p=at(pair[0],pair[1])
  trunks.append(xf(p,Vector3.ONE*pair[2],r(0.,TAU)))
  block(p,.74*pair[2],12.)
  for b in 7: crowns.append(xf(p+Vector3(r(-2.,2.),r(4.,6.),r(-1.5,1.5)),Vector3(1.6,1.,1.45),r(0.,TAU)))
 for i in 4900:
  var t=r(-6.,90.)
  var x=r(-9.,9.)
  var gap=absf(path(t)-x)
  var u=absf(x-brook(t))
  if u<.95 or (absf(t-32.)<1.1 and x<0.): continue
  var p=at(x,t,-.032)
  if gap<.84 or (t>64. and absf(x)<3.6):
   if i%2: rocks.append(xf(p,Vector3(r(.03,.145),r(.03,.065),r(.04,.13)),r(0.,TAU)))
   continue
  var k=r(.42,1.46)
  tufts.append(xf(p,Vector3.ONE*k,r(0.,TAU)))
  if i%6==0: fronds.append(xf(p,Vector3.ONE*k,r(0.,TAU)))
  if i%12==0 or (t<6. and i%3==0): blooms.append(xf(p,Vector3.ONE*k,r(0.,TAU)))
  if i%7==0 or u<1.36:
   var rad=clampf(gap*.22,.15,1.15)*r(.23,1.33)
   if gap<1.5 or absf(x)<6.: rad=minf(rad,.59)
   rocks.append(xf(p,Vector3(rad,rad*r(.55,1.1),rad*r(.8,1.5)),r(0.,TAU)))
   if rad>.47: block(p,rad*.66,rad*.79)
 for i in 80:
  var t=r(-2.,84.)
  var x=brook(t)+r(-1.,1.)
  rocks.append(xf(at(x,t),Vector3(r(.1,.45),r(.17,.48),r(.15,.46)),r(0.,TAU)))
 scatter(tree(),mats[2],trunks,33.)
 scatter(stone(),mats[1],rocks,21.)
 scatter(green(1),mats[3],crowns,23.,false)
 scatter(green(0),mats[3],tufts,12.,false)
 scatter(green(2),mats[3],blooms,12.,false)
 scatter(green(3),mats[3],fronds,13.,false)
func ruins():
 for t in [10.,46.,76.]:
  var x=path(t)
  var k=1.48 if t<70 else 1.82
  var p=at(x,t,-.18)
  prop("E011",p,k)
  for s in [-1.,1.]:
   block(p+Vector3.RIGHT*s*1.42*k,.43*k,3.8)
   prop("A007",p+Vector3.RIGHT*s*1.24*k+UP*1.6+Vector3.BACK*.55,.69)
   glint(p+Vector3.RIGHT*s*1.24*k+UP*1.86+Vector3.BACK*.69,Vector2.ONE*1.25,"ffc55c",.62)
   prop("E013",at(x+s*2.35,t-2.31,-.23),r(.7,1.12),s*.32)
   block(at(x+s*2.35,t-2.31),.37)
 for a in [[4.8,13.],[-5.7,23.],[5.3,36.],[4.6,61.],[-6.3,72.],[4.7,75.]]:
  prop("E012",at(a[0],a[1],-.28),1.3,-1.23)
  block(at(a[0],a[1]),1.)
 for t in [17.,23.,28.]:
  prop("E020",at(5.4,t,-.32),1.36,-1.17)
  block(at(5.4,t),2.17)
 for t in [5.,18.,39.,43.,65.,69.,72.,80.]:
  prop("E014",at(6.6,t,-.41),1.52,PI/2.)
 prop("E028",at(path(79.),79.,-.15),1.27)
 block(at(path(79.),79.),.98)
 prop("E019",at(-5.96,34.,-.16),1.1,1.1)
 block(at(-5.96,34.),1.3)
 var boards=BoxMesh.new()
 boards.size=Vector3(.34,.18,1.78)
 var wood=flat("75462a")
 wood.albedo_texture=load(BASED+"bark_brown_02.jpg")
 for i in 15:
  var ob=geom(boards,wood,Vector3(-5.8+i*.36,ridge(32.)+.065,-32.))
  ob.rotation.x=r(-.03,.03)
 for i in 22:
  var t=r(0.,76.)
  var x=path(t)+(1. if i%2 else -1.)*r(1.05,1.95)
  prop(["V009","V022","V028"][i%3],at(x,t,-.05),r(.7,1.25),r(0.,TAU),"Breeze",10.)
 prop("V022",at(-1.07,-.32),.68,.7,"Breeze",9.)
 prop("V009",at(1.28,-.38),1.15,.42,"Breeze",12.)
 prop("F044",at(1.82,4.),.48,-1.26,"Investigate",13.)
 for j in 6:
  var home=at(path(2.+j*11.),2.+j*11.,.92)
  wings.append([prop("I006" if j%2==0 else "I003",home,1.04,0.,"Flight",9.),home])
func ambience():
 for t in [4.,11.,22.,33.,42.,53.,63.,74.,81.]:
  for j in 5:
   var p=Vector3(path(t)+r(-1.,4.),ridge(t)+4.,-t+r(-1.3,1.2))
   var ray=glint(p,Vector2(r(.47,2.4),13.),"ffdf9a",r(.065,.19),true)
   ray.rotation.z=-.61
  glint(at(path(t)+2.5,t,6.1),Vector2.ONE*13.,"ffd490",.55)
 var m=SphereMesh.new()
 m.radius=.012
 m.height=.024
 m.radial_segments=6
 m.rings=2
 var mm=MultiMesh.new()
 mm.transform_format=MultiMesh.TRANSFORM_3D
 mm.mesh=m
 mm.instance_count=96
 for i in mm.instance_count:
  mm.set_instance_transform(i,xf(Vector3(r(-6.,6.),r(-2.,5.),r(-10.,3.)),Vector3.ONE*r(.38,1.),0.))
 motes=MultiMeshInstance3D.new()
 motes.multimesh=mm
 motes.material_override=flat("fff3a7",true)
 motes.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 add_child(motes)
func living(p,dt):
 clock+=dt
 if zone:
  zone.living(p,dt)
  return
 motes.position=Vector3(0.,p.y*.6,roundf(p.z/10.)*10.)+Vector3(.54*sin(.59*clock),.24*cos(clock),.3*sin(clock))
 for pair in wings:
  var a=pair[0]
  var b=pair[1]
  var t=clock*1.45+b.z
  a.position=b+Vector3(1.16*sin(t),.27*sin(2.4*t),.68*cos(t))
  a.rotation.y=t+PI*.5
  a.rotation.z=.21*cos(1.46*t)
