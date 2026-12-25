extends SkeletonModifier3D
## Two-segment leg solve using the animated knee as a pole. Only planted feet
## receive small terrain-height corrections; airborne/swimming clips stay intact.
var world: Node3D
var actor: Node3D
var legs: Array[Vector3i]=[]
var plant_enabled:=false
func setup(w:Node3D,h:Node3D,skeleton:Skeleton3D)->void:
 world=w
 actor=h
 for side in ["L","R"]:
  var chain:=Vector3i(skeleton.find_bone("Thigh_"+side),skeleton.find_bone("Shin_"+side),skeleton.find_bone("Foot_"+side))
  if mini(chain.x,mini(chain.y,chain.z))>=0: legs.append(chain)
 influence=.85

func _process_modification()->void:
 if not plant_enabled or not is_instance_valid(world) or not is_instance_valid(actor): return
 var s:=get_skeleton()
 if not s: return
 for chain in legs:
  solve(s,chain)

func solve(s:Skeleton3D,chain:Vector3i)->void:
 var thigh:=s.get_bone_global_pose(chain.x)
 var shin:=s.get_bone_global_pose(chain.y)
 var ankle:=s.get_bone_global_pose(chain.z)
 var ankle_world:=s.global_transform*ankle.origin
 var lift:=ankle_world.y-actor.global_position.y
 var weight:=1.-smoothstep(.048,.105,lift)
 if weight<.005: return
 var floor_height:float=world.floor_y(ankle_world.x,-ankle_world.z)
 # Floor remains consistent when standing on a native platform.
 if actor.global_position.y>world.floor_y(actor.global_position.x,-actor.global_position.z)+.09:
  floor_height=actor.global_position.y
 var correction:=clampf(floor_height+.038-ankle_world.y,-.034,.045)*weight
 if absf(correction)<.0008: return
 var wanted:=s.global_transform.affine_inverse()*(ankle_world+Vector3.UP*correction)
 var v:=wanted-thigh.origin
 var l1:=thigh.origin.distance_to(shin.origin)
 var l2:=shin.origin.distance_to(ankle.origin)
 if minf(l1,l2)<.0001 or v.length()<.0001: return
 var axis:=v.normalized()
 var dist:=clampf(v.length(),absf(l1-l2)+.0001,l1+l2-.0001)
 var along:=(l1*l1-l2*l2+dist*dist)/(2.*dist)
 var side:=(shin.origin-thigh.origin)-axis*axis.dot(shin.origin-thigh.origin)
 if side.length_squared()<.000001: side=Vector3.FORWARD-axis*axis.dot(Vector3.FORWARD)
 if side.length_squared()<.000001: return
 var knee:=thigh.origin+axis*along+side.normalized()*sqrt(maxf(0.,l1*l1-along*along))
 var target:=thigh.origin+axis*dist
 var a:=(shin.origin-thigh.origin).normalized()
 var b:=(knee-thigh.origin).normalized()
 thigh.basis=Basis(Quaternion(a,b))*thigh.basis
 s.set_bone_global_pose(chain.x,thigh)
 s.force_update_bone_children_transforms(chain.x)
 var knee_pose:=s.get_bone_global_pose(chain.y)
 var foot_pose:=s.get_bone_global_pose(chain.z)
 var c:=(foot_pose.origin-knee_pose.origin).normalized()
 var d:=(target-knee_pose.origin).normalized()
 if c.length_squared()>.99 and d.length_squared()>.99:
  knee_pose.basis=Basis(Quaternion(c,d))*knee_pose.basis
  s.set_bone_global_pose(chain.y,knee_pose)
  s.force_update_bone_children_transforms(chain.y)
  var planted:=s.get_bone_global_pose(chain.z)
  planted.basis=ankle.basis
  s.set_bone_global_pose(chain.z,planted)
