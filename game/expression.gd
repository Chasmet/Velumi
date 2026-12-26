extends SkeletonModifier3D
## Small additive motions on the existing rig. Godot restores animated bone
## poses after the modifier pass, so movement does not accumulate.
var listener:Node3D
var sound:Node
var jaw:=-1
var head:=-1
var ears:Array[int]=[]
var speaker:=false
var talking:=false
var mouth:=0.
var gaze:=0.
var clock:=0.

func setup(s:Skeleton3D,target:Node3D,audio:Node,guide:bool)->void:
 listener=target
 sound=audio
 speaker=guide
 head=s.find_bone("Head")
 jaw=s.find_bone("Jaw")
 for side in ["L","R"]: ears.append(s.find_bone("Ear_"+side))
 influence=.85

func turn(s:Skeleton3D,id:int,axis:Vector3,angle:float)->void:
 if id>=0 and absf(angle)>.0001:
  s.set_bone_pose_rotation(id,(s.get_bone_pose_rotation(id)*Quaternion(axis,angle)).normalized())

func _process_modification()->void:
 var s=get_skeleton()
 if not s or not is_instance_valid(listener): return
 var dt:=minf(get_process_delta_time(),.06)
 clock+=dt
 var d:Vector3=s.global_transform.affine_inverse()*listener.global_position
 var yaw:=0.
 if d.length_squared()<36. and absf(d.z)+absf(d.x)>.04:
  yaw=clampf(atan2(d.x,maxf(.16,d.z)),-.34,.34) if talking or d.z>.0 else .0
 gaze=lerpf(gaze,yaw,1.-exp(-dt*7.))
 turn(s,head,Vector3.UP,gaze)
 if speaker:
  var envelope:float=sound.speech_level() if talking else 0.
  mouth=lerpf(mouth,envelope,1.-exp(-dt*(26. if envelope>mouth else 16.)))
  turn(s,jaw,Vector3.RIGHT,mouth*.21)
  turn(s,head,Vector3.RIGHT,mouth*.039*sin(clock*5.7))
 for i in 2:
  var t:=fposmod(clock+float(i)*.087,3.8)
  if t<.34: turn(s,ears[i],Vector3.FORWARD,sin(t*TAU/.34)*.109*(1.-t/.34)*(1. if i else -1.))
