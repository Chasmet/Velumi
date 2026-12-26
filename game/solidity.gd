extends Node3D
## Static blockers are separate from trigger volumes and walkable surfaces.
const SOLID_LAYER=2
const DECK_LAYER=4
var world: Node3D
var queries: Dictionary={}
var deck_ray:=PhysicsRayQueryParameters3D.new()
var mesh_shapes: Dictionary={}
var deck_sites: Array[Vector3]=[]
var native_motion:=true
var chamber:=Vector3.INF
func setup(owner_world:Node3D) -> void:
 world=owner_world

func collider(shape: Shape3D, xf: Transform3D, layer: int) -> void:
 var body:=StaticBody3D.new()
 body.collision_layer=layer
 body.collision_mask=0
 var node:=CollisionShape3D.new()
 node.shape=shape
 body.add_child(node)
 add_child(body)
 body.transform=xf

func cylinder(p:Vector3, radius:float, height:float) -> void:
 if absf(p.x)>10.5 or p.z>5. or p.z< -150.: return
 var shape:=CylinderShape3D.new()
 shape.height=maxf(height,.10)
 shape.radius=maxf(radius,.04)
 collider(shape,Transform3D(Basis.IDENTITY,p+Vector3.UP*shape.height*.5),SOLID_LAYER)

func deck_box(p:Vector3,size:Vector3) -> void:
 var shape:=BoxShape3D.new()
 shape.size=size
 collider(shape,Transform3D(Basis.IDENTITY,p),DECK_LAYER)
 deck_sites.append(p)

func prop(node:Node3D,code:String) -> void:
 if absf(node.position.x)>10.5 or node.position.z>5. or node.position.z< -150.: return
 var walkable:=code in ["E003","E015","E016","E017","E023","E026","E029","E031"]
 var number:=int(code.substr(1)) if code.length()==4 else 0
 var rigid:bool=(code.begins_with("E") and number>0 and number<35 and not walkable) or code in ["A001","A002","A003","A045","A046","A047"]
 if not rigid and not walkable: return
 if walkable: deck_sites.append(node.position)
 for child in node.find_children("*","MeshInstance3D",true,false):
  var m:=child as MeshInstance3D
  if not m.mesh or m.get_aabb().size.length_squared()<.0001: continue
  var key:=m.mesh.get_rid()
  if not mesh_shapes.has(key):
   # Preserve arches and gaps: static concave shapes follow the rendered triangles.
   mesh_shapes[key]=m.mesh.create_trimesh_shape()
  var shape:Shape3D=mesh_shapes[key]
  if not shape: continue
  var xf:=global_transform.affine_inverse()*m.global_transform
  collider(shape,xf,DECK_LAYER if walkable else SOLID_LAYER)

func motion_query(radius:float)->PhysicsShapeQueryParameters3D:
 if not queries.has(radius):
  var c:=CapsuleShape3D.new()
  c.radius=radius
  c.height=maxf(radius*2.,.84)
  var q:=PhysicsShapeQueryParameters3D.new()
  q.shape=c
  q.margin=.008
  q.collision_mask=SOLID_LAYER
  q.collide_with_areas=false
  queries[radius]=q
 return queries[radius]

func safe_fraction(origin:Vector3,motion:Vector3,radius:float,mask:int=SOLID_LAYER)->float:
 if not native_motion or not is_inside_tree() or motion.length_squared()<.0000001: return 1.
 var state:=get_world_3d().direct_space_state
 if not state: return 1.
 var q:=motion_query(radius)
 q.transform=Transform3D(Basis.IDENTITY,origin+Vector3.UP*(maxf(radius,.42)+.065))
 q.motion=motion
 q.collision_mask=mask
 var hits:=state.cast_motion(q)
 var f:float=hits[0] if hits.size()>=2 else 1.
 # The legacy capsules/cylinders keep their tested pathing behaviour.
 # Precision architectural collision uses an independent native layer,
 # leaving a contact skin to prevent repeated motion casts tunnelling.
 if origin.distance_squared_to(chamber)<17. or world.exploration.reserved(origin,.90) or world.exploration.reserved(origin+motion,.90):
  q.collision_mask=8
  var structure:=state.cast_motion(q)
  if structure.size()>=2 and structure[0]<.9999:
   f=minf(f,maxf(0.,structure[0]-.024/maxf(.025,motion.length())))
 return f

func vertical_fraction(origin:Vector3,dy:float,radius:float)->float:
 return safe_fraction(origin,Vector3.UP*dy,radius,SOLID_LAYER|DECK_LAYER)

func slide(origin:Vector3,target:Vector3,radius:float)->Vector3:
 var motion:=target-origin
 motion.y=0.
 var f:=safe_fraction(origin,motion,radius)
 var safe:=origin+motion*f
 if f<.999:
  # Recover movement along a wall instead of sticking to its surface.
  var remaining:=motion*(1.-f)
  var x:=Vector3(remaining.x,0.,0.)
  var z:=Vector3(0.,0.,remaining.z)
  if absf(remaining.x)>absf(remaining.z):
   safe+=x*safe_fraction(safe,x,radius)
   safe+=z*safe_fraction(safe,z,radius)
  else:
   safe+=z*safe_fraction(safe,z,radius)
   safe+=x*safe_fraction(safe,x,radius)
 safe.y=target.y
 return safe

func walk_height(p:Vector3,previous_y:float,step_height:float)->float:
 var floor_value:float=world.floor_y(p.x,-p.z)
 if not native_motion or not is_inside_tree(): return floor_value
 var near:=false
 for site in deck_sites:
  if absf(site.x-p.x)<7. and absf(site.z-p.z)<7.:
   near=true
   break
 if not near: return floor_value
 var upper:=maxf(previous_y+step_height,floor_value+.03)
 deck_ray.from=Vector3(p.x,upper,p.z)
 deck_ray.to=Vector3(p.x,floor_value-.10,p.z)
 deck_ray.collision_mask=DECK_LAYER
 var hit:=get_world_3d().direct_space_state.intersect_ray(deck_ray)
 if not hit.is_empty() and hit.normal.y>.42:
  return maxf(floor_value,hit.position.y)
 return floor_value
