extends Node3D
## La vallée est décrite en mètres. t avance vers le nord, soit -Z.
var chapter:=1
var sector:=1
var decorating:=false
var distant=[]
var stops=[]
var roamers=[]
var lod_z:=INF
var profile:=0
var atmosphere:=0
# Aube, brumes, vent, automne, orage calme, zénith, soir bleu, nuit.
const SKY_TINT=["ffeac4","b2d8e6","d3edff","ffb578","9fadc9","fff4cf","ff9287","8486ed"]
const FOG_TINT=["dec29e","9dcbce","95b3cb","dc9473","75879c","e9d8b1","a578a4","393e74"]
const EXPOSURE=[1.,.72,.92,.88,.59,1.08,.76,.53]
const FOG_SPAN=[1.,.69,.99,.92,.76,1.12,.88,.78]
const SUN_ANGLE=[144.,68.,218.,152.,101.,207.,-119.,45.]
const SUN_DOWN=[42.,37.,56.,29.,47.,67.,21.,46.]
const WEATHER_SCALE=[1.,.84,1.46,.65,1.63,.37,.73,.92]
var zone
var rng:=RandomNumberGenerator.new()
var blockers:Array[Vector4]=[]
var local_blocks:Dictionary={}
var mats:Array[ShaderMaterial]=[]
static var _shared_noise:ImageTexture
var noises:ImageTexture
var ambient:Environment
var sun:DirectionalLight3D
var wings=[]
var motes:MultiMeshInstance3D
var cache:Dictionary={}
var clock:=0.
var climate=preload("res://climate.gd").new()
var surface_life=preload("res://terrain_life.gd").new()
var solidity=preload("res://solidity.gd").new()
var exploration=preload("res://exploration.gd").new()
var moving_actors:Array=[]
var quality:=1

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
 return trace(t,1.65*sin(t*.169)-.45*sin(t*.38))
func trace(t,base):
 # Le profil modifie la géométrie du sentier, pas seulement la décoration.
 var p=base
 var f=t*(1.+.027*chapter)
 match profile:
  1: p=-2.56*sin(f*.117)+.26*base
  2: p=1.64*sin(.238*f)+1.02*sin(.087*f)
  3: p=-.66*base+1.41*sin(f*.147)
  4: p=2.72*sin(.126*f)*sin(.132*f)-1.04*sin(.172*f)
  5: p=-2.22*sin(f*.126)-.64*sin(f*.32)
  6: p=-1.52*sin(.216*f)*cos(.083*f)-.63*base
  7: p=(1.+1.72*sin(f*.069))*sin(f*.178)
 return p*(1.-smoothstep(111.,119.,t))
func relief(t):
 var f=clampf(t,-5.,118.)
 match profile:
  1: return 1.57*sin(f*.16)-1.08*sin(.09*f)
  2: return .048*f+.71*sin(f*.235)
  3: return 2.64*smoothstep(9.,29.,f)-4.21*smoothstep(58.,81.,f)+2.16*smoothstep(94.,109.,f)
  4: return -.061*f+.63*sin(f*.186)
  5: return 1.22*sin(.137*f)-.49*sin(.32*f)
  6: return 3.*smoothstep(10.,26.,f)-3.4*smoothstep(34.,52.,f)+3.6*smoothstep(79.,100.,f)
  7: return -.64*sin(f*.22)+.04*f
 return 0.
func brook(t):
 var x=-3.32+.77*cos(.31*t)+.64*sin(.122*t)
 if sector>1: x=(1. if sector%2==0 else -1.)*(3.74+.84*cos(.21*t+sector))+.52*path(t)
 return lerpf(x,8.35*signf(x),smoothstep(108.,119.,t))
func ridge(t):
 if zone: return zone.ridge(t)
 var h=.62*smoothstep(3.,10.,t)+.48*smoothstep(16.,21.,t)+3.9*smoothstep(34.,50.,t)-4.5*smoothstep(51.,61.,t)+.55*smoothstep(72.,79.,t)
 return h+relief(t)+1.52*sin((t-82.)*.184)*smoothstep(79.,91.,t)*(1.-smoothstep(101.,118.,t))
func depth(x,t):
 if zone: return zone.depth(x,t)
 return maxf(0.,ridge(t)-.265-floor_y(x,t))
func ground(x,t):
 if zone: return zone.ground(x,t)
 return grove_height(x,t,path(t),ridge(t),brook(t))
func grove_height(x,t,mid,h,stream):
 var u=absf(x-stream)
 var side=absf(x-mid)
 var rough=sin(.91*x+.6*t)*.045+sin(.97*t-.23*x)*.06+sin(2.46*x+2.35*t)*.017
 var bank=smoothstep(.57,1.58,u)
 var slope=smoothstep(1.6,6.0,side)*(.52+.3*sin(t*.58+x))+smoothstep(6.5,12.,absf(x))*(3.+1.2*sin(t*.39+x))
 if sector==1 and t>28 and t<36: slope*=smoothstep(.0,4.,absf(t-32.))
 var arena=smoothstep(110.,119.,t)*(1.-smoothstep(5.8,7.6,side))
 return h+lerpf(-.5,rough*(1.-arena*.83)+slope*(1.-arena),bank)
func floor_y(x,t):
 if chapter==1 and sector==1 and absf(t-32.)<.89 and x>-5.92 and x<-.55: return maxf(ground(x,t),ridge(t)+.15)
 return ground(x,t)
func at(x,t,dy=0.):
 return Vector3(x,floor_y(x,t)+dy,-t)
func free_site(x,t,rad):
 if decorating and exploration.reserved(Vector3(x,0.,-t),rad): return false
 if t>=118.-rad and absf(x)<5.56+rad: return false
 if chapter==1 and sector==1 and absf(t-32.)<rad+1.14 and x<0.: return false
 if absf(x-path(t))>2.+2.*rad: return true
 for n in 9:
  var dt=(rad+.24)*(n*.25-1.)
  if absf(x-path(t+dt))<1.09+sqrt(maxf(0.,(rad+.24)*(rad+.24)-dt*dt)): return false
 return true
func block(p,rad,h=3.0):
 if decorating and not free_site(p.x,-p.z,rad): return
 var item=Vector4(p.x,p.z,rad,p.y+h)
 blockers.append(item)
 solidity.cylinder(p,rad,h)
 # Le rayon de recherche couvre aussi la caméra du planeur et ses marges.
 for band in range(floori((p.z-rad-6.)/7.),floori((p.z+rad+6.)/7.)+1):
  if not local_blocks.has(band): local_blocks[band]=[]
  local_blocks[band].append(item)
func nearby(z):
 return local_blocks.get(floori(z/7.),[])
func resolve(p:Vector3,rad:float)->Vector3:
 for b in nearby(p.z):
  if absf(p.z-b.y)>b.z+rad or p.y>b.w: continue
  var v=Vector2(p.x-b.x,p.z-b.y)
  if v.length_squared()<(rad+b.z)*(rad+b.z):
   v=v.normalized()*(b.z+rad)
   p.x=b.x+v.x
   p.z=b.y+v.y
 p.x=clampf(p.x,-8.6,8.6)
 p.z=clampf(p.z,-149.,4.)
 return p
func sweep(origin:Vector3,target:Vector3,rad:float)->Vector3:
 # Bounded steps catch obstacles even during a sprint, jump or knockback.
 var distance:=Vector2(target.x-origin.x,target.z-origin.z).length()
 var steps:=clampi(ceili(distance/maxf(.08,rad*.55)),1,64)
 var p:=origin
 var stride:=(target-origin)/steps
 for i in steps:
  var target_step:=origin.lerp(target,float(i+1)/steps)
  # Advance using remaining delta rather than re-entering the same blocker.
  var wanted:=p+stride
  wanted.y=target_step.y
  wanted=solidity.slide(p,wanted,rad)
  var resolved:=resolve(wanted,rad)
  if resolved==p and origin.y==target.y: break
  p=resolved
 return p
func navigate(origin:Vector3,target:Vector3,rad:float)->Vector3:
 var direct:=sweep(origin,target,rad)
 var motion:=target-origin
 motion.y=0.
 if motion.length_squared()<.0001 or (direct-origin).dot(motion)>motion.length_squared()*.40: return direct
 # Try both tangents if a rigid obstacle blocks the direct path.
 var side:=Vector3(-motion.z,0.,motion.x)
 var a:=sweep(origin,origin+side*.85+motion*.35,rad)
 var b:=sweep(origin,origin-side*.85+motion*.35,rad)
 return a if a.distance_to(target)<b.distance_to(target) else b
func walk_height(p:Vector3,y:float,step_height:float=.36)->float:
 return solidity.walk_height(p,y,step_height)
func footfall(p:Vector3,d:Vector3,left:bool,wet:bool,animal:bool=false):
 surface_life.stamp(p,d,left,wet,animal)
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
 if decorating and (code.begins_with("E") or code.begins_with("V") or code=="A007") and exploration.reserved(p,1.48 if code.begins_with("E") else .35):
  var empty:=Node3D.new()
  add_child(empty)
  empty.position=p
  return empty
 if not cache.has(code): cache[code]=load("res://assets/"+code+".glb")
 var obj=cache[code].instantiate()
 add_child(obj)
 obj.position=p
 obj.scale*=k
 if code.begins_with("P") or code.begins_with("X") or code.begins_with("B") or code in ["F034","F043","F044"]:
  climate.casters.append([obj,1.56 if code.begins_with("B") else (.60 if code.begins_with("F") else .83)])
 obj.rotation.y=yaw
 for m in obj.find_children("*","MeshInstance3D",true,false):
  m.visibility_range_end=dist
  m.visibility_range_end_margin=1.
  if code=="Veloluni": m.lod_bias=2.
  for surface in m.mesh.get_surface_count():
   var material=m.get_active_material(surface)
   if material is BaseMaterial3D and material.albedo_texture:
    material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
  if code=="E019" and m.mesh.get_surface_count()==2:
   var falls:=ShaderMaterial.new()
   falls.shader=preload("res://nature/falls.gdshader")
   falls.set_shader_parameter("flow_map",noises)
   m.set_surface_override_material(1,falls)
  if decorating:
   m.lod_bias=.72
   if dist<17.: m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 if decorating or code in ["A001","A002","A003","A045","A046","A047"]:
  solidity.prop(obj,code)
  exploration.register_imported(obj,code)
  if code in ["V009","V010","V011","V012","V013","V014","V015","V017","V018","V019","V021","V022","V023","V024","V025","V026","V027","V028","V029","V031","V032","V034"]:
   surface_life.register_plant(obj)
 var a=obj.find_children("*","AnimationPlayer",true,false)
 if a.size():
  obj.set_meta("anim",a[0])
  if clip!="": play(obj,clip)
  if decorating:
   distant.append([a[0],p.z,dist+1.5])
   a[0].active=absf(p.z)<dist+1.5
 return obj
func play(obj,clip,loop=true,rate=1.):
 var a=obj.get_meta("anim")
 if a.current_animation==clip and loop:
  if absf(a.speed_scale-rate)>.004: a.speed_scale=rate
  return
 if a.has_animation(clip):
  a.get_animation(clip).loop_mode=Animation.LOOP_LINEAR if loop else Animation.LOOP_NONE
  a.speed_scale=rate
  a.play(clip,.115,1.)
func setup():
 add_child(solidity)
 add_child(exploration)
 solidity.setup(self)
 add_child(surface_life)
 surface_life.setup(self)
 decorating=true
 profile=(sector-1+3*(chapter-1))%8
 atmosphere=(sector-1+chapter*2-2)%8
 stops=[13.+profile*1.14,42.-profile*.88,76.+profile*.71,101.-profile*.65]
 if chapter==1 and sector==1: stops=[91.,109.]
 if chapter==9: stops=[16.,47.72,79.53,95.43]
 rng.seed=289501+(sector-1)*8324
 # All sectors share the same seamless cloud field.
 if _shared_noise==null:
  var f=FastNoiseLite.new()
  f.frequency=.047
  f.fractal_octaves=4
  f.seed=257
  var im=f.get_seamless_image(256,256,false,false,1.)
  im.generate_mipmaps()
  _shared_noise=ImageTexture.create_from_image(im)
 noises=_shared_noise
 for i in 4:
  var m=ShaderMaterial.new()
  m.shader=load(BASED+"forest.gdshader")
  var name_tex=["forest_ground_04","mossy_rock","bark_brown_02","forest_ground_04"][i]
  m.set_shader_parameter("base_tex",load(BASED+name_tex+".jpg"))
  m.set_shader_parameter("moss",load(BASED+"rocky_terrain_02.jpg"))
  m.set_shader_parameter("detail",load(BASED+name_tex+"_nor.jpg"))
  m.set_shader_parameter("clouds",noises)
  m.set_shader_parameter("kind",i)
  var leaf_tints=["ffffff","9fdcc9","b1dcff","ffa33e","96b6a7","ece767","fd907c","86a9ff"]
  m.set_shader_parameter("foliage",Color(leaf_tints[atmosphere]))
  m.set_shader_parameter("wind",WEATHER_SCALE[atmosphere])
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
 ambient.fog_sun_scatter=.42
 ambient.fog_depth_begin=3.4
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
 else:
  exploration.plan(self)
  apply_atmosphere()
  var sky:=Sky.new()
  sky.radiance_size=Sky.RADIANCE_SIZE_32
  var canopy:=ShaderMaterial.new()
  canopy.shader=preload("res://nature/horizon.gdshader")
  canopy.set_shader_parameter("zenith",Color("679cc1").lerp(ambient.fog_light_color,.21))
  canopy.set_shader_parameter("horizon",ambient.background_color)
  canopy.set_shader_parameter("zone",1)
  canopy.set_shader_parameter("weather",noises)
  sky.sky_material=canopy
  ambient.sky=sky
  ambient.background_mode=Environment.BG_SKY
  ambient.fog_sky_affect=.26
  ambient.reflected_light_source=Environment.REFLECTION_SOURCE_DISABLED
  terrain()
  flora()
  ruins()
  ambience()
 camps()
 creatures()
 exploration.build()
 if sector==8:
  prop("E028",at(0.,145.,-.15),1.27)
  glint(at(0.,145.,1.61),Vector2.ONE*4.,Color("ffd678") if not zone else Color(zone.cfg[11]),.76)
 decorating=false
 climate.setup(self)
func set_graphics_quality(level:int):
 quality=level
 for node in find_children("*","GeometryInstance3D",true,false):
  var g=node as GeometryInstance3D
  if g.visibility_range_end<=0.: continue
  if not g.has_meta("base_lod"): g.set_meta("base_lod",g.visibility_range_end)
  g.visibility_range_end=float(g.get_meta("base_lod"))*[.88,1.05,1.23][level]
  if g is MultiMeshInstance3D and g.material_override==mats[3]:
   g.lod_bias=[.66,1.,1.18][level]
 climate.set_quality(level)
 lod_z=INF
 sun.shadow_opacity=[.65,.76,.83][level]
func apply_atmosphere():
 if atmosphere==0: return
 var shade=Color(FOG_TINT[atmosphere])
 var cold=chapter in [4,7,8,10]
 var amount=.22 if cold else (.68 if atmosphere==7 else .47)
 ambient.fog_light_color=ambient.fog_light_color.lerp(shade,amount)
 ambient.ambient_light_color=ambient.ambient_light_color.lerp(shade,amount*.58)
 ambient.background_color=ambient.background_color.lerp(shade,amount)
 ambient.fog_depth_end*=FOG_SPAN[atmosphere]
 sun.light_color=sun.light_color.lerp(Color(SKY_TINT[atmosphere]),amount)
 sun.light_energy*=lerpf(1.,EXPOSURE[atmosphere],.58 if cold else .91)
 sun.rotation_degrees=Vector3(-SUN_DOWN[atmosphere],SUN_ANGLE[atmosphere],0.)
 if atmosphere in [4,7]:
  ambient.ambient_light_energy*=1.13
  ambient.fog_sun_scatter*=.32

func terrain():
 var river=ShaderMaterial.new()
 climate.water=river
 river.shader=load(BASED+"water.gdshader")
 river.set_shader_parameter("ripples",noises)
 for wet in [false,true]:
  for part in 7:
   var st=start()
   var width=8 if wet else 116
   for j in 97:
    var t=(part*96+j)*.25-10.
    var mid=path(t)
    var h=ridge(t)
    var stream=brook(t)
    for i in width+1:
     var x=stream+(i-4.)*.29 if wet else i*.25-14.5
     var u=absf(x-mid)
     var edge=minf(u,absf(t-32.)+maxf(0.,absf(x+3.)-3.)) if sector==1 else u
     var side=smoothstep(.46,1.31,edge+sin(3.*t+x)*.1+.14*sin(x*18.+t*57.))
     if t>114: side*=lerpf(1.,smoothstep(2.,5.,absf(x))*.74+.24,smoothstep(114.,120.,t))
     st.set_uv(Vector2(i/8.,t*.6) if wet else Vector2(x,-t)*.48)
     st.set_color(Color(side,1.,1.))
     st.add_vertex(Vector3(x,h-.265 if wet else grove_height(x,t,mid,h,stream),-t))
     if i and j:
      var a=j*(width+1)+i
      for k in [a-width-2,a-1,a,a-width-2,a,a-width-1]: st.add_index(k)
   land_piece(st,river if wet else mats[0])
 if sector==1:
  # Conserve le tirage d'origine du groupe d'arbres de l'entrée.
  var initial=RandomNumberGenerator.new()
  initial.seed=289501
  for i in 55566: initial.randf()
  rng.state=initial.state
func land_piece(st,material):
 st.generate_normals()
 st.generate_tangents()
 var m=geom(st.commit(),material)
 m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 m.visibility_range_end=ambient.fog_depth_end+16.
 m.visibility_range_end_margin=3.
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
 return node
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
 # Éviter les motifs de cinq lobes sur une section à cinq côtés.
 var lobes=5. if n>5 else 2.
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
   var amp=1.+.113*sin(lobes*theta+phase+i*.21)+.05*cos(theta*3.+phase+.43*i)
   var pt=pts[i]+(v*cos(theta)+w*sin(theta))*radii[i]*amp
   row.append([pt,Vector2(float(j)/n*maxf(1.,radii[0]*2.7),-leng*.55),Color(.88+.12*sin(lobes*theta),clampf(1.-pt.y*.955,.01,1.),.2)])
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
 # Même nombre de racines, branches et tirages pour préserver le décor généré.
 var st=start()
 tube(st,[Vector3(0,-.7,0),Vector3.ZERO,Vector3(0,.55,0),Vector3(.1,1.3,0),Vector3(.2,3.,.1),Vector3(.01,5.,.3),Vector3(-.25,8.,.3),Vector3(-.45,12.,.9)],[1.35,1.16,.85,.67,.61,.52,.36,.15],14)
 for i in 9:
  var dir=Vector3.RIGHT.rotated(UP,i*.698+r(-.25,.25))
  var s=dir.cross(UP)*r(-.6,.6)
  tube(st,[dir*.33+UP*r(.6,1.7),dir*.78+UP*.34,dir*1.35+s*.61+UP*.09,dir*r(1.95,2.7)+s*1.4-UP*.24],[.31,.33,.20,.048],5)
 for i in 8:
  var p=UP*r(3.4,8.)+Vector3(.02,0,.24)
  var d=Vector3.RIGHT.rotated(UP,i*2.4)
  tube(st,[p,p+d*1.45+UP*.94,p+d*3.+UP*r(2.,2.8)],[.31,.18,.02],5)
 return finish(st)
func stone():
 const SIDES=10
 const BANDS=4
 var st=start()
 var prev=[]
 for i in BANDS+1:
  var y=-PI*.5+i*PI/BANDS
  var row=[]
  for j in SIDES+1:
   var ang=(j%SIDES)*TAU/SIDES
   var u=float(j)/SIDES
   var p:Vector3
   if i==0 or i==BANDS:
    p=UP*(-.89 if i==0 else .84)
    u+=(.5 if i==0 else -.5)/SIDES
   else:
    p=Vector3(cos(y)*cos(ang),sin(y),cos(y)*sin(ang))
    p*=1.+.12*sin(3.*ang+y*2.)+.07*sin(5.*ang+y*4.)
    p.y=clampf(p.y,-.89,.84)+.05*sin(p.x*4.+p.z*3.)
   row.append([p,Vector2(u,1.-float(i)/BANDS)*1.7,Color(.86+.13*p.y,.7,.5)])
  if i:
   # Une seule face par secteur aux pôles, sans triangles plats ni ouverture.
   for j in SIDES:
    var face=[]
    if i<BANDS: face.append_array([prev[j],row[j+1],row[j]])
    if i>1: face.append_array([prev[j],prev[j+1],row[j+1]])
    for c in face:
     st.set_uv(c[1])
     st.set_color(c[2])
     st.add_vertex(c[0])
  prev=row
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
 # Retain all close-up leaves. Reuse their vertex data at distance, selecting
 # evenly spaced fronds and preserving the stems and all nearby flowers.
 st.index()
 var full:ArrayMesh=st.commit()
 if kind==2: return full
 var arrays:=full.surface_get_arrays(0)
 var indices:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
 var mid:=PackedInt32Array()
 var far:=PackedInt32Array()
 for i in range(0,indices.size(),6):
  var leaf_id:=floori(i/6.)
  var stem:bool=kind==3 and leaf_id%3==0
  var rank:=floori(leaf_id/3.) if kind==3 else leaf_id
  if stem or rank%3!=1: mid.append_array(indices.slice(i,i+6))
  if stem or rank%3==0: far.append_array(indices.slice(i,i+6))
 var mesh:=ArrayMesh.new()
 var error:float=.007 if kind==1 else .010
 mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays,[],{error:mid,error*2.15:far})
 return mesh
func flora():
 var blooms=[]
 for j in 170:
  for s in [-1.,1.]:
   var t=j-10.+r(-.45,.45)
   var x=s*r(7.7,13.3)
   if j%3==0 and absf(t-32.)>1.8: x=r(3.2,6.6) if s>0 else r(-7.3,-5.7)
   var k=r(.59,1.57)
   var p=at(x,t,-.16)
   if not free_site(x,t,k*.76): continue
   if absf(x-path(t))<7.2 and in_camp(t,signf(x-path(t))): continue
   if sector>1 and j%5==1 and absf(x)<8.6:
    prop("V005",p,k*.82,r(0.,TAU),"Breeze",23.)
    block(p,k*.42,5.)
    continue
   trunks.append(xf(p,Vector3.ONE*k,r(0.,TAU)))
   block(p,k*.76,12.)
   for b in 3:
    crowns.append(xf(p+Vector3(r(-2.,2.),r(4.5,7.3)*k,r(-2.,2.)),Vector3(r(1.35,2.9),r(.7,1.92),r(1.7,2.6)),r(0.,6.)))
 for pair in [[2.78,1.6,1.28],[-4.7,2.,1.38],[3.56,6.4,1.33],[-5.8,9.,1.09],[-2.2,8.5,.74],[-3.4,15.,.74],[4.4,25.,1.35],[-1.9,39.,.86],[2.65,60.,.87]]:
  if not free_site(pair[0],pair[1],.74*pair[2]): continue
  var p=at(pair[0],pair[1])
  trunks.append(xf(p,Vector3.ONE*pair[2],r(0.,TAU)))
  block(p,.74*pair[2],12.)
  for b in 7: crowns.append(xf(p+Vector3(r(-2.,2.),r(4.,6.),r(-1.5,1.5)),Vector3(1.6,1.,1.45),r(0.,TAU)))
 for i in 7370:
  var t=r(-6.,155.)
  var x=r(-9.,9.)
  var gap=absf(path(t)-x)
  var u=absf(x-brook(t))
  if u<.95 or (sector==1 and absf(t-32.)<1.1 and x<0.): continue
  var p=at(x,t,-.032)
  if exploration.reserved(p,.12): continue
  if gap<1.03 or (t>117. and absf(x)<5.86):
   if i%2: rocks.append(xf(p,Vector3(r(.03,.145),r(.03,.065),r(.04,.13)),r(0.,TAU)))
   continue
  var k=r(.42,1.46)
  tufts.append(xf(p,Vector3.ONE*k,r(0.,TAU)))
  if i%6==0: fronds.append(xf(p,Vector3.ONE*k,r(0.,TAU)))
  if i%12==0 or (t<6. and i%3==0): blooms.append(xf(p,Vector3.ONE*k,r(0.,TAU)))
  if i%7==0 or u<1.36:
   var rad=clampf(gap*.22,.15,1.15)*r(.23,1.33)
   if gap<1.5 or absf(x)<6.: rad=minf(rad,maxf(.08,minf(.59,gap-.99)))
   if rad>.26 and in_camp(t,signf(x-path(t))): rad=.19
   rocks.append(xf(p,Vector3(rad,rad*r(.55,1.1),rad*r(.8,1.5)),r(0.,TAU)))
   if rad>.47: block(p,rad*.66,rad*.79)
 for i in 126:
  var t=r(-2.,144.)
  var x=brook(t)+r(-1.,1.)
  rocks.append(xf(at(x,t),Vector3(r(.1,.45),r(.17,.48),r(.15,.46)),r(0.,TAU)))
 scatter(tree(),mats[2],trunks,33.)
 scatter(stone(),mats[1],rocks,21.)
 scatter(green(1),mats[3],crowns,23.,false)
 scatter(green(0),mats[3],tufts,12.,false)
 scatter(green(2),mats[3],blooms,12.,false)
 scatter(green(3),mats[3],fronds,13.,false)
func ruins():
 for t in ([10.,46.,76.,105.] if sector==1 else [16.+profile,81.+profile*1.73]):
  var x=path(t)
  var k=1.48 if t<70 else 1.82
  var p=at(x,t,-.18)
  prop("E011",p,k)
  for s in [-1.,1.]:
   block(p+Vector3.RIGHT*s*1.42*k,.43*k,3.8)
   prop("A007",p+Vector3.RIGHT*s*1.24*k+UP*1.6+Vector3.BACK*.55,.69)
   glint(p+Vector3.RIGHT*s*1.24*k+UP*1.86+Vector3.BACK*.69,Vector2.ONE*1.25,"ffc55c",.62)
   var post=at(path(t-2.31)+s*2.35,t-2.31,-.23)
   prop("E013",post,r(.7,1.12),s*.32)
   block(post,.37)
 if sector==1:
  for a in [[4.8,13.],[-5.7,23.],[5.3,36.],[4.6,61.],[-6.3,72.],[4.7,75.]]:
   prop("E012",at(a[0],a[1],-.28),1.3,-1.23)
   block(at(a[0],a[1]),1.)
  for t in [17.,23.,28.]:
   prop("E020",at(5.4,t,-.32),1.36,-1.17)
   block(at(5.4,t),2.17)
  for t in [5.,18.,39.,43.,65.,69.,72.,80.]:
   prop("E014",at(6.6,t,-.41),1.52,PI/2.)
  prop("E019",at(-5.96,34.,-.16),1.1,1.1)
  block(at(-5.96,34.),1.3)
  var boards=BoxMesh.new()
  boards.size=Vector3(.34,.18,1.78)
  var wood:=ShaderMaterial.new()
  wood.shader=preload("res://nature/boards.gdshader")
  wood.set_shader_parameter("grain_map",load(BASED+"bark_brown_02.jpg"))
  var deck:Array[Transform3D]=[]
  for i in 15:
   deck.append(Transform3D(Basis(Vector3.RIGHT,r(-.03,.03)),Vector3(-5.8+i*.36,ridge(32.)+.065,-32.)))
  batch(boards,wood,deck,43.)
  solidity.deck_box(Vector3(-3.28,ridge(32.)+.065,-32.),Vector3(5.4,.18,1.78))
 for i in 34:
  var t=r(0.,116.)
  var x=path(t)+(1. if i%2 else -1.)*r(1.41,2.13)
  prop(["V009","V022","V028"][i%3],at(x,t,-.05),r(.7,1.25),r(0.,TAU),"Breeze",10.)
 prop("V022",at(-1.07,-.32),.68,.7,"Breeze",9.)
 prop("V009",at(1.28,-.38),1.15,.42,"Breeze",12.)
 prop("F044",at(1.82,4.),.48,-1.26,"Investigate",13.)
 for j in 11:
  var home=at(path(2.+j*11.),2.+j*11.,.92)
  wings.append([prop("I006" if j%2==0 else "I003",home,1.04,0.,"Flight",9.),home])
func ambience():
 var shaft_material:=ShaderMaterial.new()
 shaft_material.shader=preload("res://nature/light.gdshader")
 shaft_material.set_shader_parameter("shaft",true)
 climate.rays=shaft_material
 var shaft_mesh:=QuadMesh.new()
 shaft_mesh.size=Vector2.ONE
 for t in [4.,11.,22.,33.,42.,53.,63.,74.,81.,95.,103.,116.,126.,138.,146.]:
  var beams=[]
  for j in (2 if t>115. else 5):
   var p=Vector3(path(t)+r(-1.,4.),ridge(t)+4.,-t+r(-1.3,1.2))
   var width=r(.47,2.4)
   var length=11.+r(.065,.19)*16.
   beams.append(Transform3D(Basis(Vector3.BACK,-.61).scaled_local(Vector3(width,length,1.)),p))
  climate.shafts.append(batch(shaft_mesh,shaft_material,beams,19.,false))
  var halo=glint(at(path(t)+2.5,t,6.1),Vector2.ONE*13.,"ffd490" if atmosphere==0 else SKY_TINT[atmosphere],.21 if t>115. else .55)
  var group:=1 if t>115. else 0
  if climate.halos.size()>group:
   halo.material_override=climate.halos[group]
  else:
   climate.halos.append(halo.material_override)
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
 var drift:=ShaderMaterial.new()
 drift.shader=preload("res://nature/drift.gdshader")
 drift.set_shader_parameter("tint",Color("fff3a7"))
 drift.set_shader_parameter("speed",Vector3(.06,.095,.03))
 motes.material_override=drift
 motes.custom_aabb=AABB(Vector3(-12.,-7.,-14.),Vector3(24.,17.,28.))
 motes.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 add_child(motes)
func living(p,dt):
 clock+=dt
 climate.tick(p,dt)
 var actors:Array=[p]
 for a in moving_actors:
  if actors.size()>=3: break
  if p.distance_to(a)<5.: actors.append(a)
 for animal in roamers:
  if actors.size()>=3: break
  if animal[0].visible and p.distance_to(animal[0].position)<4.: actors.append(animal[0].position)
 surface_life.update_actors(actors,dt)
 if absf(lod_z-p.z)>1.65:
  lod_z=p.z
  var animation_scale:float=[.90,1.05,1.23][quality]
  for entry in distant:
   entry[0].active=absf(p.z-entry[1])<entry[2]*animation_scale
 for animal in roamers:
  if absf(p.z+animal[1])>18. or animal[6]>clock: continue
  var phase=clock*animal[4]+animal[1]
  var t=animal[1]+1.54*sin(phase)
  var x=path(t)+animal[2]*(animal[3]+.36*cos(phase))
  var obj=animal[0]
  var prev:Vector3=obj.position
  var state:Dictionary=animal[9]
  var away:=prev-Vector3(p)
  away.y=0.
  var wanted:Vector3=at(x,t)
  if animal[5]:
   # Keep swimmers submerged. Lobes of shore oscillate with the profile.
   for i in 5:
    if depth(wanted.x,t)>.14: break
    wanted.x+=animal[2]*.31
   obj.visible=depth(wanted.x,t)>.14
   var dive:=away.length_squared()<1.8
   play(obj,"Dive" if dive else "Swim",true,state.rate)
   wanted.y=-minf(.41 if dive else .16,maxf(.08,depth(wanted.x,t)-.04))
  else:
   if away.length_squared()<1.48 and absf(p.y-prev.y)<1.25:
    state.flee=clock+.86
    state.dir=away.normalized() if away.length_squared()>.001 else Vector3.RIGHT*animal[2]
   var fleeing:bool=clock<state.flee
   var rest:bool=climate.night>.7 or climate.storm>.93
   if not fleeing and (rest or fposmod(clock+animal[1],11.)<2.8):
    play(obj,state.rest if rest else state.graze,true,state.rate)
    continue
   if fleeing: wanted=prev+state.dir*1.14
   play(obj,"Run" if fleeing else "Walk",true,state.rate)
   # The scripted patrol target can be metres away after culling or a blocked turn.
   # Only cast the distance this animal can actually walk during the current tick.
   wanted.y=prev.y
   var target:=prev.move_toward(wanted,minf((2.72 if fleeing else 1.65)*dt,.12))
   if depth(target.x,-target.z)>.17 or absf(target.z+animal[1])>4.5:
    state.flee=0.
    play(obj,state.graze)
    animal[6]=clock+.15
    continue
   wanted=sweep(prev,target,.14)
   if prev.distance_squared_to(wanted)<.000001 and target.distance_squared_to(prev)>.000025:
    play(obj,state.graze)
    animal[6]=clock+.5
    continue
   wanted.y=walk_height(wanted,prev.y)
  obj.position=wanted
  if not animal[5]:
   animal[7]+=prev.distance_to(wanted)
   if animal[7]>=.39:
    animal[7]=0.
    animal[8]=not animal[8]
    footfall(wanted,wanted-prev,animal[8],false,true)
  var direction:=wanted-prev
  if direction.length_squared()>.000001:
   obj.rotation.y=lerp_angle(obj.rotation.y,atan2(direction.x,direction.z),1.-exp(-dt*9.))

 if zone:
  zone.living(p,dt)
  return
 motes.position=p
 motes.material_override.set_shader_parameter(&"origin",p)
 for pair in wings:
  var a=pair[0]
  var b=pair[1]
  if absf(p.z-b.z)>15.: continue
  var t=clock*1.45+b.z
  a.position=b+Vector3(1.16*sin(t),.27*sin(2.4*t),.68*cos(t))
  a.rotation.y=t+PI*.5
  a.rotation.z=.21*cos(1.46*t)
# Les haltes ont chacune une composition, des silhouettes et une fonction.
# Les coordonnées s'expriment en mètres le long du passage.
const LAYOUTS=[
 [["E020",0.,4.7,1.],["E021",5.,4.3,.96],["E024",2.4,2.77,.84]],
 [["E027",0.,4.43,1.08],["E024",-3.,2.83,1.],["E024",3.,2.83,1.]],
 [["E012",-2.8,4.32,.93],["E033",.3,3.8,1.12],["E013",3.1,2.9,1.35]],
 [["E034",0.,4.92,1.04],["E025",3.5,3.25,.84],["E022",6.4,4.73,.91]],
 [["E014",0.,4.67,1.31],["E013",-3.63,3.12,1.42],["E013",3.62,3.18,1.39]],
 [["E022",0.,4.53,1.],["E024",-2.5,2.74,.81],["E021",-5.1,4.63,.88]],
 [["E011",0.,4.48,1.11],["E033",3.32,3.16,1.02],["E033",-3.32,3.16,1.02]],
 [["E027",-3.21,4.3,.95],["E027",3.21,4.3,.95],["E025",0.,3.34,1.27]]
]
func in_camp(t,side):
 if exploration.reserve_side(t,side): return true
 for j in stops.size():
  if absf(t-stops[j])<6.4 and side==camp_side(j): return true
 return false
func camp_side(j):
 return 1. if (j+profile)%2==0 else -1.
func camps():
 for j in stops.size():
  var t=stops[j]
  var side=camp_side(j)
  var group=(profile+j*3+chapter-1)%8
  if chapter in [2,7] and j%2==0: group=1
  if chapter in [4,8] and j%2: group=4
  for item in LAYOUTS[group]:
   var z=t+item[1]
   var offset=item[2]
   if chapter==9 and absf(item[1])>2.8: continue
   if chapter==8: offset+=1.83
   var x=path(t)+side*offset
   var gap=side*(x-path(z))
   if gap<offset-.82: x=path(z)+side*(offset-.48)
   var k=item[3]
   var base=at(x,z,-.19)
   if chapter in [2,7]: base.y=-.09
   if chapter==9: base.y=ridge(z)-.17
   if chapter==8 and depth(x,z)>.25: continue
   var yaw=side*(-1.45+r(-.18,.18))
   prop(item[0],base,k,yaw,"",29.)
   var radius=.43 if item[0] in ["E013","E024","E025"] else 1.22*k
   if item[0]!="E027": block(base,radius,3.16*k)
  var x=path(t)+side*2.15
  var foot=at(x,t,-.06)
  if chapter in [2,7]: foot.y=.02
  if chapter==8: foot.y=ridge(t)
  if depth(x,t)<.1 or chapter in [2,7]:
   prop("A007",foot,.89,side,"",21.)
   glint(foot+UP*.5,Vector2.ONE*1.75,"ffb457",.86)
  if chapter in [1,2,3,7,10] and j%2==0:
   var p=at(path(t)-side*4.54,t,-.21)
   prop("V005",p,.86,t,"Wind_Gust" if atmosphere in [2,4] else "Breeze",22.)
   block(p,.63,6.)
 # Les deux lignes de repères bordent l'arène sans réduire sa surface libre.
 for side in [-1.,1.]:
  for j in 3:
   var t=120.+j*11.
   var p=at(side*6.43,t,-.23)
   var k=r(.85,1.23)
   prop("E013" if j!=1 else "E033",p,k,side*-PI*.5,"",32.)
   block(p,.48,3.*k)
   glint(p+UP*(2.14*k),Vector2.ONE*2.53,Color("ffe881") if not zone else Color(zone.cfg[11]),.72)
 # Le fond du vallon masque la limite technique, même à proximité de la sortie.
 var far_mat=mats[1] if not zone else zone.cliff
 var cliffs=[]
 for j in 11:
  var x=float(j-5)*2.76
  var h=(2.91+absf(x)*.39)*r(.74,1.37)
  var p=Vector3(x,ridge(118.)-.67,-155.+r(-.88,.81))
  cliffs.append(xf(p,Vector3(r(2.4,4.2),h,r(2.21,3.54)),r(0.,TAU)))
  if j%2==0 and chapter in [1,2,3,6,7,9,10]:
   var treecode="V004" if chapter in [3,6,9] else ("V006" if chapter in [2,7] else "V005")
   prop(treecode,p+UP*(h*.59),.78,j*1.78,"",28.)
 batch(stone(),far_mat,cliffs,35.)
 if sector==8:
  prop("E011",at(0.,151.,-.31),1.87,0.,"",36.)
  for side in [-1.,1.]:
   glint(at(2.57*side,149.,2.15),Vector2.ONE*3.47,Color("ffcc75") if not zone else Color(zone.cfg[11]),.72)
func creatures():
 for j in 5:
  var t=9.+j*24.+r(-1.,1.)
  var side=-1. if (j+profile)%2 else 1.
  var swimming=chapter in [2,7]
  var code="F035" if swimming else ["F044","F043","F034"][(j+chapter+sector)%3]
  var radius=3.68 if swimming else 2.21
  if in_camp(t,side): side*=-1.
  if chapter in [8,9]: continue
  var point=at(path(t)+side*radius,t)
  if swimming: point.y=-.16
  var agent=prop(code,point,.51 if not swimming else .69,0.,"Swim" if swimming else "Walk",16.)
  agent.get_meta("anim").speed_scale=r(.69,1.17)
  var state={"flee":0.,"dir":Vector3.ZERO,"rate":agent.get_meta("anim").speed_scale,
   "rest":{"F043":"Rest","F044":"Sleep","F034":"Curl"}.get(code,"Idle"),
   "graze":{"F043":"Forage","F044":"Investigate","F034":"Sniff"}.get(code,"Idle")}
  roamers.append([agent,t,side,radius,r(.39,.75),swimming,0.,0.,false,state])

