extends RefCounted
## Same solar clock across sectors. Lighting curves are evaluated at low
## frequency. No additional render target, dynamic cubemap or post-process.
const DAY:=300.
const MOON:=Color("accafb")
const DUSK:=Color("ffb485")
const RAIN_AREAS=[1,2,3,7,9]
var world:Node3D
var time:=0.
var night:=0.
var wetness:=0.
var storm:=0.
var gust:=1.
var next_sky:=0.
var fog_color:Color
var base_fog:float
var base_ambient:Color
var base_light:Color
var base_energy:float
var start_energy:float
var start_light:Color
var angle:Vector3
var last_sun:Color
var last_energy:float
var sky:ShaderMaterial
var horizon:Color
var zenith:Color
var water:ShaderMaterial
var rain:MultiMeshInstance3D
var rays:ShaderMaterial
var halos:Array[ShaderMaterial]=[]
var shafts:Array[MultiMeshInstance3D]=[]
var contacts:MultiMesh
var floor_materials:Array[ShaderMaterial]=[]
var citizens:Array[Dictionary]=[]
var casters:Array[Array]=[]
var lamp:OmniLight3D
var quality:=1

func setup(w:Node3D)->void:
 world=w
 var env:Environment=w.ambient
 fog_color=env.fog_light_color
 base_fog=env.fog_depth_end
 base_ambient=env.ambient_light_color
 base_light=w.sun.light_color
 base_energy=w.sun.light_energy
 start_light=base_light
 start_energy=base_energy
 angle=w.sun.rotation_degrees
 last_sun=base_light
 last_energy=base_energy
 sky=env.sky.sky_material
 horizon=sky.get_shader_parameter("horizon")
 zenith=sky.get_shader_parameter("zenith")
 floor_materials.append_array(w.mats)
 if w.zone: floor_materials.append_array([w.zone.floor_mat,w.zone.cliff])
 _precipitation()
 _shadows()
 _villagers()
 for site in w.exploration.sites:
  if site.kind!="house": continue
  lamp=OmniLight3D.new()
  lamp.light_color=Color("ffb766")
  lamp.omni_range=3.3
  lamp.light_energy=0.
  lamp.visible=false
  lamp.position=w.exploration.point(site,Vector3(-.92,1.05,1.53))
  w.add_child(lamp)
  break
 set_time(0.)

func _precipitation()->void:
 # Snow, cinders, sand and drifting seeds retain their regional identity.
 # Replace the permanent rain of the tidal coast with one moving front.
 if world.chapter not in RAIN_AREAS: return
 if world.chapter==2:
  rain=world.zone.weather
 else:
  var rng:=RandomNumberGenerator.new()
  rng.seed=791+world.chapter
  var mm:=MultiMesh.new()
  mm.transform_format=MultiMesh.TRANSFORM_3D
  var drop:=BoxMesh.new()
  drop.size=Vector3(.007,.15,.007)
  mm.mesh=drop
  mm.instance_count=420
  for i in mm.instance_count:
   var p:=Vector3(rng.randf_range(-7.,7.),rng.randf_range(-3.,6.),rng.randf_range(-9.,4.))
   mm.set_instance_transform(i,Transform3D(Basis(Vector3.BACK,-.14).scaled(Vector3.ONE*rng.randf_range(.43,1.)),p))
  rain=MultiMeshInstance3D.new()
  rain.multimesh=mm
  rain.custom_aabb=AABB(Vector3(-12.,-7.,-14.),Vector3(24.,17.,28.))
  rain.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
  var mat:=ShaderMaterial.new()
  mat.shader=preload("res://nature/drift.gdshader")
  mat.set_shader_parameter("speed",Vector3(-1.1,-7.8,0.))
  rain.material_override=mat
  world.add_child(rain)
 for site in world.exploration.sites:
  if site.kind=="house":
   rain.material_override.set_shader_parameter("roof",Vector4(site.p.x,site.p.y+1.83,site.p.z,1.))

func _shadows()->void:
 # One instanced draw for soft slope-aligned near-field contact shadows.
 contacts=MultiMesh.new()
 contacts.transform_format=MultiMesh.TRANSFORM_3D
 var tile:=PlaneMesh.new()
 tile.size=Vector2.ONE
 contacts.mesh=tile
 contacts.instance_count=8
 contacts.visible_instance_count=0
 var node:=MultiMeshInstance3D.new()
 node.multimesh=contacts
 var mat:=ShaderMaterial.new()
 mat.shader=preload("res://nature/contact.gdshader")
 node.material_override=mat
 node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 node.extra_cull_margin=1.
 world.add_child(node)

func _villagers()->void:
 var cast=preload("res://cast.gd")
 for i in world.stops.size():
  var t:float=world.stops[i]
  var side:float=world.camp_side(i)
  for offset in [-1.6,1.6,2.4,-2.4]:
   var z:float=t+offset
   var x:float=world.path(z)+side*1.52
   var pos:Vector3=world.at(x,z)
   if world.depth(x,z)>.10 or world.exploration.reserved(pos,.41): continue
   if world.resolve(pos,.36).distance_to(pos)>.02: continue
   var type:Dictionary=cast.ALLIES[(world.chapter+world.sector+i*3)%10]
   var obj:Node3D=world.prop(type.code,pos,type.size*.89,-side*PI*.5,"Work",13.)
   var anim:AnimationPlayer=obj.get_meta("anim")
   anim.active=absf(z)<15.
   world.distant.append([anim,pos.z,15.])
   citizens.append({"home":pos,"obj":obj,"side":side,"offset":offset,"phase":float(i)*4.3,"greeted":false,"until":0.})
   break

func reset_light()->void:
 base_light=start_light
 base_energy=start_energy
 last_sun=world.sun.light_color
 last_energy=world.sun.light_energy
 _lighting()

func set_time(seconds:float)->void:
 time=maxf(0.,seconds) if is_finite(seconds) else 0.
 _lighting()

func set_quality(level:int)->void:
 quality=level
 for node in shafts: node.visible=quality>0
 _lighting()

func _lighting()->void:
 var w=world
 var ch:int=w.chapter
 var env:Environment=w.ambient
 # Horizon crosses after 150 s, full moon between 180 and 260 s.
 var arc:=fposmod(time,DAY)*TAU/DAY
 var elevation:=sin(arc)
 night=1.-smoothstep(-.55,.09,elevation)
 var twilight:=1.-smoothstep(.0,.44,absf(elevation))
 var front:=sin(time*.071+w.atmosphere*1.7-.85)+.32*sin(time*.27+w.sector)
 storm=smoothstep(.15,1.22,front)
 if ch==2: storm=.14+.86*storm
 if ch==4: storm=0.
 gust=(.72+.57*storm+.19*sin(time*1.2)+.087*sin(time*.47))*clampf(w.WEATHER_SCALE[w.atmosphere],.68,1.21)
 var residual:=smoothstep(.04,1.1,sin((time-8.)*.071+w.atmosphere*1.7-.85))
 wetness=maxf(storm,residual*.87) if rain else 0.
 var sky_weight:=.38 if ch in [4,8] else (.62 if ch in [7,10] else 1.)
 var mist:=storm*(.19 if ch==8 else .35)
 var ambient:=base_ambient.lerp(Color("99b8fc"),night*sky_weight*.65).lerp(Color("acc2d1"),mist*.55)
 var fog:=fog_color.lerp(DUSK,twilight*.28*sky_weight).lerp(Color("475c8a"),night*.85*sky_weight)
 fog=fog.lerp(Color("8ba3b0").darkened(night*.52),mist*sky_weight)
 env.ambient_light_color=ambient
 env.fog_light_color=fog
 env.fog_depth_end=base_fog*[.88,1.,1.16][quality]*(1.-mist*.66)
 env.fog_depth_begin=3.4-mist*2.
 # Story beats and bosses can set a different key colour or brightness.
 if not w.sun.light_color.is_equal_approx(last_sun): base_light=w.sun.light_color
 if not is_equal_approx(w.sun.light_energy,last_energy): base_energy=w.sun.light_energy
 var light:=base_light.lerp(DUSK,twilight*.32*sky_weight).lerp(MOON,night*.78*sky_weight)
 w.sun.light_color=light
 w.sun.light_energy=maxf(.32,base_energy*(1.-mist*.69)*(1.-night*.53*sky_weight))
 last_sun=w.sun.light_color
 last_energy=w.sun.light_energy
 w.sun.rotation_degrees=angle+Vector3((12.-18.*absf(elevation))*sky_weight,cos(arc)*28.*sky_weight,0.)
 var rim:=horizon.lerp(DUSK,twilight*.5*sky_weight).lerp(Color("475284"),night*.91*sky_weight).lerp(fog,mist)
 var top:=zenith.lerp(Color("162652"),night*.97*sky_weight).lerp(fog,mist)
 sky.set_shader_parameter("horizon",rim)
 sky.set_shader_parameter("zenith",top)
 sky.set_shader_parameter("night",night)
 sky.set_shader_parameter("cover",storm)
 sky.set_shader_parameter("source",w.sun.global_basis.z)
 if water:
  water.set_shader_parameter("rim",rim)
  water.set_shader_parameter("sky_light",top)
  water.set_shader_parameter("wind",gust)
 for mat in floor_materials:
  mat.set_shader_parameter("wetness",wetness)
  mat.set_shader_parameter("rim",rim)
 w.mats[3].set_shader_parameter("wind",gust)
 if rays:
  rays.set_shader_parameter("tint",light)
  rays.set_shader_parameter("power",(.13 if quality==2 else .098)*(1.-.86*storm)*(1.-.77*night))
 for i in halos.size():
  halos[i].set_shader_parameter("tint",light)
  halos[i].set_shader_parameter("power",(.51 if i==0 else .19)*(1.-storm*.83)*(1.-night*.88))
 if lamp:
  lamp.light_energy=.24+night*1.38+storm*.45
 if rain:
  rain.material_override.set_shader_parameter("tint",rim.lerp(Color("c3d6e0"),.54))
  rain.multimesh.visible_instance_count=roundi(rain.multimesh.instance_count*storm*[.36,.71,1.][quality])
  rain.visible=rain.multimesh.visible_instance_count>0
 if w.zone and ch!=2:
  var mm:MultiMesh=w.zone.weather.multimesh
  mm.visible_instance_count=roundi(mm.instance_count*(.36+storm*.64)*[.5,.83,1.][quality])
 if w.motes:
  w.motes.multimesh.visible_instance_count=roundi(w.motes.multimesh.instance_count*(1.-storm*.83)*[.51,.82,1.][quality])
 next_sky=time+.15

func tick(player:Vector3,dt:float)->void:
 time+=dt
 if time>=next_sky: _lighting()
 if rain and rain.visible and world.chapter!=2:
  rain.position=player
  rain.material_override.set_shader_parameter("origin",player)
 if lamp: lamp.visible=quality>0 and (night>.12 or storm>.5) and player.distance_squared_to(lamp.position)<64.
 for a in citizens:
  if absf(a.home.z-player.z)>15.: continue
  var obj:Node3D=a.obj
  var direction:=player-obj.position
  var cycle:=fposmod(time+a.phase,21.)
  var greeting:=direction.length_squared()<5.
  if greeting and not a.greeted: a.until=time+2.2
  a.greeted=greeting
  var clip:="Work"
  var heading:float=-a.side*PI*.5
  if greeting:
   heading=atan2(direction.x,direction.z)
   clip="Wave" if time<a.until else "Idle"
  else:
   var rest:=night>.67 or storm>.81
   if rest: clip="Rest"
   elif cycle>17.: clip="Look_Around"
   var destination:Vector3=a.home
   if not rest and cycle>=7. and cycle<12.:
    var t:float=-a.home.z+signf(a.offset)*1.15
    destination=world.at(world.path(t)+a.side*1.52,t)
    if world.depth(destination.x,t)>.1 or world.exploration.reserved(destination,.3): destination=a.home
   var prev:=obj.position
   destination.y=prev.y
   if prev.distance_squared_to(destination)>.01:
    var target:Vector3=world.sweep(prev,prev.move_toward(destination,dt*.63),.19)
    target.y=world.walk_height(target,prev.y)
    if prev.distance_squared_to(target)>.000001 and absf(target.y-prev.y)<.2 and world.depth(target.x,-target.z)<.12:
     obj.position=target
     heading=atan2(target.x-prev.x,target.z-prev.z)
     clip="Walk"
  obj.rotation.y=lerp_angle(obj.rotation.y,heading,1.-exp(-dt*6.))
  world.play(obj,clip)
 _ground_shadows(player)

func _ground_shadows(player:Vector3)->void:
 var count:=0
 if quality>0:
  var max_dist_sq:=30. if quality==1 else 72.
  for entry in casters:
   if not is_instance_valid(entry[0]): continue
   var node:Node3D=entry[0]
   var p:=node.position
   if not node.visible or p.distance_squared_to(player)>max_dist_sq: continue
   var z:=-p.z
   var floor_y:float=world.floor_y(p.x,z)
   if absf(p.y-floor_y)>.19 or world.depth(p.x,z)>.045: continue
   var slope_x:float=(world.floor_y(p.x+.14,z)-floor_y)/.14
   var slope_z:float=(world.floor_y(p.x,z-.14)-floor_y)/.14
   var size:float=entry[1]
   var basis:=Basis(Vector3(1.,slope_x,0.)*size,Vector3.UP,Vector3(0.,slope_z,1.)*size)
   p.y=floor_y+.021
   contacts.set_instance_transform(count,Transform3D(basis,p))
   count+=1
   if count==contacts.instance_count: break
 contacts.visible_instance_count=count
