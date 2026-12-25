extends Node3D
## Bounded, surface-aligned footprints and water ripples. One instanced draw.
const CAPACITY = 192
const CONTACTS = 8
var world: Node3D
var batch: MultiMesh
var dust:CPUParticles3D
var marks: Array[Dictionary] = []
var pressure: Array[Vector4] = []
var last_trail := Vector3(999.,999.,999.)
var ticks := 0.0
var next_stamp := 0.0
var foliage: Array[Dictionary] = []
var plants_by_band: Dictionary = {}
var touched_plants: Array[int] = []
var active_contacts := PackedVector4Array()

func setup(owner_world: Node3D) -> void:
 world=owner_world
 batch=MultiMesh.new()
 batch.transform_format=MultiMesh.TRANSFORM_3D
 batch.use_colors=true
 batch.use_custom_data=true
 var plane:=PlaneMesh.new()
 plane.size=Vector2.ONE
 batch.mesh=plane
 batch.instance_count=CAPACITY
 batch.visible_instance_count=0
 var node:=MultiMeshInstance3D.new()
 node.multimesh=batch
 var mat:=ShaderMaterial.new()
 mat.shader=preload("res://nature/traces.gdshader")
 node.material_override=mat
 node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 node.extra_cull_margin=2.
 add_child(node)
 active_contacts.resize(CONTACTS)
 dust=CPUParticles3D.new()
 dust.emitting=false
 dust.one_shot=true
 dust.amount=7
 dust.lifetime=.42
 dust.explosiveness=1.
 dust.local_coords=false
 dust.direction=Vector3.UP
 dust.spread=52.
 dust.initial_velocity_min=.20
 dust.initial_velocity_max=.65
 dust.gravity=Vector3(0.,-1.6,0.)
 dust.scale_amount_min=.5
 dust.scale_amount_max=1.2
 dust.emission_shape=CPUParticles3D.EMISSION_SHAPE_SPHERE
 dust.emission_sphere_radius=.06
 var dot_mesh:=SphereMesh.new()
 dot_mesh.radius=.013
 dot_mesh.height=.026
 dot_mesh.radial_segments=5
 dot_mesh.rings=2
 var dust_mat:=StandardMaterial3D.new()
 dust_mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
 dust_mat.vertex_color_use_as_albedo=true
 dust_mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
 dot_mesh.material=dust_mat
 dust.mesh=dot_mesh
 var fade:=Gradient.new()
 fade.colors=PackedColorArray([Color(1.,1.,1.,.75),Color(1.,1.,1.,0.)])
 dust.color_ramp=fade
 add_child(dust)

func register_plant(node: Node3D) -> void:
 var id:=foliage.size()
 foliage.append({"node":node,"basis":node.basis,"tilt":Vector2.ZERO})
 var band:=floori(node.position.z/5.)
 if not plants_by_band.has(band): plants_by_band[band]=[]
 plants_by_band[band].append(id)

func stamp(p: Vector3, direction: Vector3, left: bool, wet: bool, animal: bool=false) -> void:
 if direction.length_squared()<.0001: return
 var forward:=Vector3(direction.x,0.,direction.z).normalized()
 if forward.length_squared()<.001: return
 var right:=Vector3(-forward.z,0.,forward.x)
 var at:=p+right*(.067 if left else -.067)
 var t:=-at.z
 var y:float=world.walk_height(at,p.y,.16)
 var normal:=Vector3(
  float(world.floor_y(at.x-.075,t)-world.floor_y(at.x+.075,t)),.15,
  float(world.floor_y(at.x,t+.075)-world.floor_y(at.x,t-.075))).normalized()
 if y>world.floor_y(at.x,t)+.10: normal=Vector3.UP
 var chap:int=world.chapter
 var color:=Color(.16,.095,.047,.80)
 if chap==6: color=Color(.44,.55,.69,.88)
 elif chap==5: color=Color(.44,.26,.12,.87)
 elif chap in [2,7]: color=Color(.095,.12,.068,.86)
 elif chap in [3,4,8,9,10]: color=Color(.14,.125,.12,.66)
 var life:=100.0 if chap in [5,6,7] else 68.0
 if wet:
  if chap==8: return
  y=0.0 if chap in [2,7] else float(world.ridge(t))-.265
  normal=Vector3.UP
  life=1.1
  at=p
  color=Color.WHITE
 at.y=y+.026
 forward=(forward-normal*normal.dot(forward)).normalized()
 right=forward.cross(normal).normalized()
 var width:=.115
 var length:=.215
 if animal: width=.085; length=.10
 if wet: width=.82; length=.82
 var xf:=Transform3D(Basis(right*width,normal,-forward*length),at)
 # A fixed cap bounds memory even when walking for hours.
 if marks.size()>=CAPACITY: marks.pop_front()
 marks.append({"xf":xf,"color":color,"left":left,"age":0.0,"life":life,"wet":wet,"animal":animal})
 refresh_marks()
 if not animal and is_inside_tree() and (wet or chap in [1,5,6,7,9]):
  dust.position=at+Vector3.UP*.025
  dust.color=Color(.72,.86,.92,.72) if wet else color.lightened(.38)
  dust.restart()
  dust.emitting=true

func refresh_marks() -> void:
 for i in marks.size():
  var m:Dictionary=marks[i]
  batch.set_instance_transform(i,m.xf)
  batch.set_instance_color(i,m.color)
  batch.set_instance_custom_data(i,Color(1.0 if m.wet else 0.0,1.0 if m.left else 0.0,1.0 if m.animal else 0.0,clampf(m.age/m.life,0.,1.)))
 batch.visible_instance_count=marks.size()

func update_actors(actors: Array, dt: float) -> void:
 if actors.is_empty(): return
 var hero_pos:Vector3=actors[0]
 ticks+=dt
 next_stamp+=dt
 if next_stamp>=.11:
  next_stamp=0.
  if last_trail.distance_to(hero_pos)>.27:
   if last_trail.distance_to(hero_pos)>2.0: pressure.clear()
   pressure.push_front(Vector4(hero_pos.x,hero_pos.y,hero_pos.z,.8))
   last_trail=hero_pos
   if pressure.size()>5: pressure.pop_back()
 for i in range(pressure.size()-1,-1,-1):
  pressure[i].w=maxf(0.,pressure[i].w-dt*.72)
  if pressure[i].w<=0.: pressure.remove_at(i)
 var idx:=0
 for a in actors:
  if idx>=3: break
  var p:Vector3=a
  active_contacts[idx]=Vector4(p.x,p.y,p.z,1.)
  idx+=1
 for v in pressure:
  if idx>=CONTACTS: break
  active_contacts[idx]=v
  idx+=1
 while idx<CONTACTS:
  active_contacts[idx]=Vector4.ZERO
  idx+=1
 world.mats[3].set_shader_parameter("contacts",active_contacts)
 # Imported flexible GLBs respond via spring-like whole-plant bending.
 var candidates:Dictionary={}
 for a in actors:
  var p:Vector3=a
  var band:=floori(p.z/5.)
  for b in range(band-1,band+2):
   for j in plants_by_band.get(b,[]): candidates[j]=true
 for j in touched_plants: candidates[j]=true
 touched_plants.clear()
 for id in candidates.keys():
  var entry:Dictionary=foliage[id]
  var plant:Node3D=entry.node
  if not is_instance_valid(plant): continue
  var target:=Vector2.ZERO
  for a in actors:
   var p:Vector3=a
   var delta:=plant.position-p
   var d:=Vector2(delta.x,delta.z)
   var dist:=d.length()
   if dist<.86 and absf(delta.y)<1.2:
    var n:=d.normalized() if dist>.01 else Vector2.RIGHT
    target+=Vector2(n.y,-n.x)*(.46*(1.-dist/.86))
  var old:Vector2=entry.tilt
  var tilt:=old.lerp(target.limit_length(.52),1.-exp(-dt*(13. if target.length_squared()>.001 else 3.2)))
  entry.tilt=tilt
  foliage[id]=entry
  plant.basis=Basis(Vector3.RIGHT,tilt.x)*Basis(Vector3.BACK,tilt.y)*entry.basis
  if tilt.length_squared()>.00001: touched_plants.append(id)
 # Expire old footprints in small intervals; no allocation per render frame.
 if ticks>=.12:
  for i in range(marks.size()-1,-1,-1):
   marks[i].age+=ticks
   if marks[i].age>=marks[i].life: marks.remove_at(i)
  refresh_marks()
  ticks=0.
