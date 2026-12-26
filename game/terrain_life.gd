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
# Keep chronological order for eviction, and a dense slot array for drawing.
# Entries are shared, so a deletion only ever needs to move one GPU slot.
var slots: Array[Dictionary] = []
var trace_material: ShaderMaterial
var clock := 0.0
var next_expiry := INF
var last_contact_count := 0
const PLANT_RADIUS := .86
const BAND_WIDTH := 2.0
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
 trace_material=ShaderMaterial.new()
 trace_material.shader=preload("res://nature/traces.gdshader")
 node.material_override=trace_material
 node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 node.extra_cull_margin=2.
 add_child(node)
 active_contacts.resize(CONTACTS)
 dust=CPUParticles3D.new()
 dust.emitting=false
 dust.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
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
 foliage.append({"node":node,"basis":node.basis,"tilt":Vector2.ZERO,"target":Vector2.ZERO,"active":false})
 var band:=floori(node.position.z/BAND_WIDTH)
 if not plants_by_band.has(band): plants_by_band[band]=[]
 plants_by_band[band].append(id)

func stamp(p: Vector3, direction: Vector3, left: bool, wet: bool, animal: bool=false) -> void:
 if direction.length_squared()<.0001: return
 var forward:=Vector3(direction.x,0.,direction.z).normalized()
 if forward.length_squared()<.001: return
 var right:=Vector3(-forward.z,0.,forward.x)
 var at:=p+right*(.067 if left else -.067)
 var t:=-at.z
 var chap:int=world.chapter
 var y:float
 var normal:=Vector3.UP
 var color:=Color(.16,.095,.047,.80)
 var life:=100.0 if chap==5 or chap==6 or chap==7 else 68.0
 if wet:
  if chap==8: return
  y=0.0 if chap==2 or chap==7 else float(world.ridge(t))-.265
  life=1.1
  at=p
  color=Color.WHITE
 else:
  y=world.walk_height(at,p.y,.16)
  if y<=world.floor_y(at.x,t)+.10:
   normal=Vector3(
    float(world.floor_y(at.x-.075,t)-world.floor_y(at.x+.075,t)),.15,
    float(world.floor_y(at.x,t+.075)-world.floor_y(at.x,t-.075))).normalized()
  match chap:
   6: color=Color(.44,.55,.69,.88)
   5: color=Color(.44,.26,.12,.87)
   2,7: color=Color(.095,.12,.068,.86)
   3,4,8,9,10: color=Color(.14,.125,.12,.66)
 at.y=y+.026
 forward=(forward-normal*normal.dot(forward)).normalized()
 right=forward.cross(normal).normalized()
 var width:=.115
 var length:=.215
 if animal: width=.085; length=.10
 if wet: width=.82; length=.82
 var xf:=Transform3D(Basis(right*width,normal,-forward*length),at)
 # Reuse the oldest slot at capacity without reuploading the other marks.
 var idx:=slots.size()
 if idx>=CAPACITY: idx=marks.pop_front().slot
 var custom:=Color(life,1.0 if left else 0.0,1.0 if animal else 0.0,fmod(clock,128.))
 var mark:Dictionary={"xf":xf,"color":color,"left":left,"life":life,"wet":wet,"animal":animal,
  "slot":idx,"custom":custom,"expires":clock+life}
 next_expiry=minf(next_expiry,clock+life)
 marks.append(mark)
 if idx==slots.size():
  slots.append(mark)
  batch.visible_instance_count=slots.size()
 else:
  slots[idx]=mark
 _upload(mark)
 if not animal and is_inside_tree() and (wet or chap in [1,5,6,7,9]):
  dust.position=at+Vector3.UP*.025
  dust.color=Color(.72,.86,.92,.72) if wet else color.lightened(.38)
  dust.restart()
  dust.emitting=true

func _upload(mark:Dictionary) -> void:
 var idx:int=mark.slot
 batch.set_instance_transform(idx,mark.xf)
 batch.set_instance_color(idx,mark.color)
 batch.set_instance_custom_data(idx,mark.custom)

func _advance_marks(dt:float) -> void:
 if marks.is_empty(): return
 clock+=dt
 # The shader derives age from the birth time. Wrap after 128 s for mobile
 # float precision. The longest print lasts 100 s, never a full wrap.
 trace_material.set_shader_parameter(&"mark_clock",fmod(clock,128.))
 if clock<next_expiry: return
 next_expiry=INF
 for i in range(marks.size()-1,-1,-1):
  var m:Dictionary=marks[i]
  var expiry:float=m.expires
  if expiry>clock:
   next_expiry=minf(next_expiry,expiry)
   continue
  var idx:int=m.slot
  var tail:Dictionary=slots.pop_back()
  if idx<slots.size():
   tail.slot=idx
   slots[idx]=tail
   _upload(tail)
  marks.remove_at(i)
 batch.visible_instance_count=slots.size()

func update_actors(actors: Array, dt: float) -> void:
 _advance_marks(dt)
 if actors.is_empty(): return
 var hero_pos:Vector3=actors[0]
 next_stamp+=dt
 if next_stamp>=.11:
  next_stamp=0.
  var moved:=last_trail.distance_squared_to(hero_pos)
  if moved>.27*.27:
   if moved>4.0: pressure.clear()
   pressure.push_front(Vector4(hero_pos.x,hero_pos.y,hero_pos.z,.8))
   last_trail=hero_pos
   if pressure.size()>5: pressure.pop_back()
 var dirty:=not pressure.is_empty()
 for i in range(pressure.size()-1,-1,-1):
  pressure[i].w=maxf(0.,pressure[i].w-dt*.72)
  if pressure[i].w<=0.: pressure.remove_at(i)
 var idx:=0
 for a in actors:
  if idx>=3: break
  var p:Vector3=a
  var contact:=Vector4(p.x,p.y,p.z,1.)
  if active_contacts[idx]!=contact:
   active_contacts[idx]=contact
   dirty=true
  idx+=1
 for v in pressure:
  if idx>=CONTACTS: break
  active_contacts[idx]=v
  idx+=1
 if idx!=last_contact_count:
  for i in range(idx,last_contact_count): active_contacts[i]=Vector4.ZERO
  last_contact_count=idx
  dirty=true
 if dirty: world.mats[3].set_shader_parameter(&"contacts",active_contacts)
 if foliage.is_empty(): return
 # Accumulate forces only inside each actor's contact radius. Untouched GLB
 # roots keep their basis and never invalidate the transforms of their meshes.
 for a in actors:
  var p:Vector3=a
  var start:=floori((p.z-PLANT_RADIUS)/BAND_WIDTH)
  var end:=floori((p.z+PLANT_RADIUS)/BAND_WIDTH)
  for b in range(start,end+1):
   if not plants_by_band.has(b): continue
   for id in plants_by_band[b]:
    var entry:Dictionary=foliage[id]
    var plant:Node3D=entry.node
    if not is_instance_valid(plant): continue
    var delta:=plant.position-p
    if absf(delta.y)>=1.2: continue
    var d:=Vector2(delta.x,delta.z)
    var d2:=d.length_squared()
    if d2>=PLANT_RADIUS*PLANT_RADIUS: continue
    var dist:=sqrt(d2)
    var n:=d/dist if dist>.01 else Vector2.RIGHT
    entry.target+=Vector2(n.y,-n.x)*(.46*(1.-dist/PLANT_RADIUS))
    if not entry.active:
     entry.active=true
     touched_plants.append(id)
 if touched_plants.is_empty(): return
 var push:=1.-exp(-dt*13.)
 var recovery:=1.-exp(-dt*3.2)
 for i in range(touched_plants.size()-1,-1,-1):
  var entry:Dictionary=foliage[touched_plants[i]]
  var plant:Node3D=entry.node
  if not is_instance_valid(plant):
   touched_plants.remove_at(i)
   continue
  var target:Vector2=entry.target
  entry.target=Vector2.ZERO
  var old:Vector2=entry.tilt
  var tilt:=old.lerp(target.limit_length(.52),push if target.length_squared()>.001 else recovery)
  if target==Vector2.ZERO and tilt.length_squared()<.000001:
   tilt=Vector2.ZERO
   entry.active=false
   touched_plants.remove_at(i)
  if tilt==old: continue
  entry.tilt=tilt
  plant.basis=Basis(Vector3.RIGHT,tilt.x)*Basis(Vector3.BACK,tilt.y)*entry.basis if tilt!=Vector2.ZERO else entry.basis
