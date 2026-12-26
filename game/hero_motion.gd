extends SkeletonModifier3D
## Additive acting for Veloluni. All motion remains on the original skeleton,
## and physics/input always keep priority over idle poses.
const GESTURES=["scan","listen","stretch","satchel","hands","dust","sky","relax"]
const DURATION={"scan":3.25,"listen":2.25,"stretch":2.85,"satchel":2.4,"hands":2.7,"dust":2.25,"sky":2.45,"relax":2.65,"recover":2.6,"cold":2.7,"alert":1.5,"sit":4.2}
const BONES=["Spine","Chest","Neck","Head","Satchel","Shoulder_L","Shoulder_R","UpperArm_L","UpperArm_R","Forearm_L","Forearm_R","Hand_L","Hand_R","Ear_L","Ear_R"]
var rng:=RandomNumberGenerator.new()
var anim:AnimationPlayer
var actor:Node3D
var bones:Dictionary={}
var pose:Dictionary={}
var target:Dictionary={}
var bag:Array=[]
var previous:=""
var gesture:=""
var progress:=0.
var delay:=2.2
var idle_time:=0.
var clock:=0.
var mirror:=1.
var fatigue:=0.
var speed:=0.
var bend:=0.
var impact:=0.
var inspect_time:=0.
var danger:=false
var in_dialogue:=false
var nod_timer:=0.
var motion_rate:=1.
var gait:="Idle_Breathing"
var serial:=0
var rested:=false
var sample_count:=0

func setup(rig:Skeleton3D,hero:Node3D,seed_value:int=0)->void:
 actor=hero
 anim=hero.get_meta("anim")
 if seed_value==0: rng.randomize()
 else: rng.seed=seed_value
 for key in BONES:
  bones[key]=rig.find_bone(key)
  pose[key]=Vector3.ZERO
  target[key]=Vector3.ZERO
 reset()
 
func reset()->void:
 gesture=""
 previous=""
 progress=0.
 delay=rng.randf_range(1.7,2.9)
 idle_time=0.
 fatigue=0.
 speed=0.
 bend=0.
 impact=0.
 danger=false
 inspect_time=0.
 in_dialogue=false
 nod_timer=0.
 motion_rate=1.
 gait="Idle_Breathing"
 rested=false
 bag.clear()
 for k in BONES:
  pose[k]=Vector3.ZERO
  target[k]=Vector3.ZERO

func select_regular()->String:
 if bag.is_empty():
  bag=GESTURES.duplicate()
  for i in range(bag.size()-1,0,-1):
   var j:=rng.randi_range(0,i)
   var tmp=bag[i]
   bag[i]=bag[j]
   bag[j]=tmp
  if bag.back()==previous:
   var swap=bag[0]
   bag[0]=bag[-1]
   bag[-1]=swap
 var choice:String=bag.pop_back()
 return choice

func begin(name:String)->void:
 gesture=name
 previous=name
 progress=0.
 serial+=1
 mirror=-1. if rng.randf()<.5 else 1.
 if name=="sit":
  rested=true
  play("Sit_Rest",false,1.)

func play(clip:String,loop:bool=true,rate:float=1.)->void:
 if not anim.has_animation(clip): return
 if anim.current_animation!=clip or not anim.is_playing():
  anim.get_animation(clip).loop_mode=Animation.LOOP_LINEAR if loop else Animation.LOOP_NONE
  # Preserve the stride phase across locomotion clips through the crossfade.
  var old:=anim.current_animation
  var phase:=0.
  var was_moving:=old in ["Walk","Walk_Cautious","Run","Sprint"] and clip in ["Walk","Walk_Cautious","Run","Sprint"]
  if was_moving: phase=anim.current_animation_position/maxf(.001,anim.current_animation_length)
  anim.play(clip,.19)
  if was_moving:
   anim.seek(fposmod(phase,1.)*anim.get_animation(clip).length,false)
 anim.speed_scale=rate

func step_interval()->float:
 if gait in ["Walk","Walk_Cautious","Run","Sprint"] and anim.has_animation(gait):
  return clampf(anim.get_animation(gait).length/(2.*maxf(.50,motion_rate)),.17,.64)
 return .315

func set_offset(key:String,x:float,y:float,z:float,weight:float=1.)->void:
 target[key]+=Vector3(x,y,z)*weight

func finish_pose(dt:float)->void:
 var blend:=1.-exp(-dt*12.)
 for key in BONES: pose[key]=pose[key].lerp(target[key],blend)

func clear_target()->void:
 for key in BONES: target[key]=Vector3.ZERO

func cancel_idle()->void:
 if not gesture.is_empty():
  gesture=""
  delay=rng.randf_range(2.2,4.4)
 progress=0.
 idle_time=0.
 rested=false
 in_dialogue=false

func interrupt(dt:float)->void:
 cancel_idle()
 clear_target()
 finish_pose(dt)

func idle_context(g,dt:float)->void:
 inspect_time-=dt
 if inspect_time>0.: return
 inspect_time=.28
 danger=false
 for e in g.enemies:
  if e.hp>0 and (not e.boss or g.stage==2) and e.obj.position.distance_squared_to(g.player)<12.25:
   danger=true
   break

func drive(g,axis:Vector2,travel:float,yaw_delta:float,wet:bool,landed:bool,dt:float)->void:
 clock+=dt
 in_dialogue=false
 speed=lerpf(speed,clampf(travel/maxf(.001,dt),0.,5.5),1.-exp(-dt*14.))
 bend=lerpf(bend,clampf(yaw_delta/maxf(.001,dt)*.027,-.17,.17),1.-exp(-dt*10.))
 impact=move_toward(impact,0.,dt*5.8)
 if landed: impact=1.
 if g.sprint and speed>3.1: fatigue=minf(1.,fatigue+dt*.16)
 elif g.stamina<40.: fatigue=maxf(fatigue,(40.-g.stamina)/55.)
 else: fatigue=maxf(0.,fatigue-dt*.043)
 if g.lock>0. or g.attack_time>0. or not g.ground or g.glide or not g.world.exploration.active.is_empty() or g.world.exploration.traversal.special_pose():
  interrupt(dt)
  if g.glide and g.lock<=0.: play("Carry")
  elif not g.ground and g.lock<=0. and g.world.exploration.active.is_empty() and not g.world.exploration.traversal.special_pose():
   if anim.current_animation!="Jump": play("Jump",false,1.10)
  return
 if wet and g.chapter==2:
  interrupt(dt)
  play("Swim",true,clampf(speed/1.35,.48,1.28))
  return
 var moving:=(axis.length()>.12 and speed>.12) or speed>.38
 if moving:
  cancel_idle()
  var next:="Walk"
  if g.sprint and speed>2.65: next="Sprint"
  elif speed>1.24 or (gait=="Run" and speed>1.08): next="Run"
  elif speed<.58: next="Walk_Cautious"
  gait=next
  var desired:float=clampf(speed/{"Walk_Cautious":.65,"Walk":1.05,"Run":2.25,"Sprint":4.1}[gait],.50,1.40)
  motion_rate=lerpf(motion_rate,desired,1.-exp(-dt*10.))
  play(gait,true,motion_rate)
  clear_target()
  var wind:=clampf(speed/4.35,0.,1.)
  set_offset("Spine",-.045*wind,0.,-bend*.48)
  set_offset("Chest",-.04*wind,0.,-bend*.55)
  set_offset("Head",.035*wind,bend*.35,bend*.42)
  set_offset("Satchel",.035*sin(clock*7.7)*wind,0.,bend*.66)
  set_offset("Ear_L",-.06*wind,.03*bend,.025*sin(clock*9.4)*wind)
  set_offset("Ear_R",-.06*wind,-.03*bend,-.025*sin(clock*8.6)*wind)
  if impact>0.:
   set_offset("Spine",.14*impact,0.,0.)
   set_offset("Head",-.08*impact,0.,0.)
  finish_pose(dt)
  return
 gait="Idle_Breathing"
 motion_rate=1.
 idle_context(g,dt)
 # An active combat alert takes priority over leisurely idle acting.
 if axis.length()>.12 or speed>.38:
  interrupt(dt)
  play(gait)
  return
 idle_time+=dt
 if landed and axis.length()<.10:
  interrupt(dt)
  play("Land",false,1.65)
  delay=.40
  return
 if anim.current_animation=="Land" and impact>.0:
  clear_target()
  finish_pose(dt)
  return
 if danger and not gesture.is_empty() and gesture not in ["alert","listen"]:
  gesture=""
  delay=.12
 if gesture.is_empty():
  delay-=dt
  if delay<=0.:
   if danger:
    begin("alert" if previous!="alert" else "listen")
   elif fatigue>.52 and previous!="recover":
    begin("recover")
    fatigue*=.3
   elif g.chapter==6 and previous!="cold" and rng.randf()<.53: begin("cold")
   elif idle_time>26. and not rested and not wet and not g.world.exploration.reserved(g.player,.35) and g.world.depth(g.player.x,-g.player.z)<.08 and absf(g.world.floor_y(g.player.x+.26,-g.player.z)-g.world.floor_y(g.player.x-.26,-g.player.z))<.10 and absf(g.world.floor_y(g.player.x,-g.player.z+.26)-g.world.floor_y(g.player.x,-g.player.z-.26))<.10:
    begin("sit")
   else: begin(select_regular())
 if gesture=="sit":
  # Full rest clip is explicitly non-looping. Movement, actions, and threats
  # immediately cancel it. The game capsule stays standing for safe collisions.
  progress+=dt
  clear_target()
  if progress>=DURATION.sit:
   gesture=""
   delay=rng.randf_range(2.6,4.8)
  finish_pose(dt)
  return
 play(gait,true,1.+.045*sin(clock*.81))
 clear_target()
 var calm:=.55 if danger else 1.
 var breath:=sin(clock*1.63+.32*sin(clock*.41))
 set_offset("Spine",.015*breath,.019*sin(clock*.67),.027*sin(clock*.53),calm)
 set_offset("Chest",-.022*breath,0.,.019*sin(clock*.53+.4),calm)
 set_offset("Head",.028*sin(clock*.93),.075*sin(clock*.61)+.027*sin(clock*1.37),-.044*sin(clock*.53),calm)
 set_offset("Ear_L",.021*sin(clock*1.6),0.,.05*sin(clock*2.7))
 set_offset("Ear_R",.021*sin(clock*1.8+.7),0.,-.047*sin(clock*2.5+.6))
 if not gesture.is_empty():
  progress+=dt
  var duration:float=DURATION[gesture]
  var t:=clampf(progress/duration,0.,1.)
  var w:=smoothstep(0.,.25,t)*(1.-smoothstep(.72,1.,t))
  acting(gesture,t,w)
  if t>=1.:
   gesture=""
   delay=rng.randf_range(1.7,4.1) if not danger else rng.randf_range(.8,2.)
 finish_pose(dt)

func acting(name:String,t:float,w:float)->void:
 var side:=mirror
 var pulse:=sin(TAU*t*2.4)
 var arm:="L" if side<0. else "R"
 var sgn:=-1. if arm=="L" else 1.
 match name:
  "scan":
   var sweep:=cos(t*TAU)*side
   set_offset("Head",-.035,.62*sweep,-.065*sweep,w)
   set_offset("Neck",0.,.19*sweep,0.,w)
   set_offset("Chest",0.,.16*sweep,-.025*sweep,w)
   set_offset("Ear_L",0.,.14*sweep,.13,w)
   set_offset("Ear_R",0.,.14*sweep,-.13,w)
  "listen","alert":
   set_offset("Spine",-.055,side*.075,-side*.055,w)
   set_offset("Neck",-.035,.16*side,side*.08,w)
   set_offset("Head",.12,.34*side,side*.19,w)
   set_offset("Ear_L",.04*sin(t*16.),side*.18,.22+.08*pulse,w)
   set_offset("Ear_R",.04*cos(t*15.),side*.18,-.22+.08*pulse,w)
   if name=="alert":
    set_offset("UpperArm_L",-.28,0.,-.18,w)
    set_offset("UpperArm_R",-.28,0.,.18,w)
  "stretch":
   set_offset("Spine",-.17,0.,0.,w)
   set_offset("Chest",-.08,.09*side,0.,w)
   set_offset("Head",-.23,-.12*side,0.,w)
   for suffix in ["L","R"]:
    var sign_:=-1. if suffix=="L" else 1.
    set_offset("UpperArm_"+suffix,-1.13,0.,sign_*.49,w)
    set_offset("Forearm_"+suffix,-.43,sign_*.10,sign_*.12,w)
    set_offset("Hand_"+suffix,.16,0.,0.,w)
  "satchel":
   set_offset("Spine",.14,.20,.07,w)
   set_offset("Chest",.09,.21,0.,w)
   set_offset("Head",.30,.33,-.06,w)
   set_offset("UpperArm_R",.43,.05,-.27,w)
   set_offset("Forearm_R",.43,-.29,.08,w)
   set_offset("Hand_R",-.06,0.,.09*sin(t*17.),w)
   set_offset("Satchel",.02,.08*sin(t*12.),.032,w)
  "hands","cold":
   var shake:=.065*pulse if name=="cold" else .029*pulse
   set_offset("Spine",.17,0.,shake,w)
   set_offset("Head",.37,.09*side,0.,w)
   set_offset("UpperArm_L",-.54,0.,.50,w)
   set_offset("UpperArm_R",-.54,0.,-.50,w)
   set_offset("Forearm_L",-.91+.09*pulse,.12,.30,w)
   set_offset("Forearm_R",-.91-.09*pulse,-.12,-.30,w)
   set_offset("Hand_L",shake*2.,.08,0.,w)
   set_offset("Hand_R",-shake*2.,-.08,0.,w)
  "dust":
   set_offset("Chest",.10,.15*side,.04*side,w)
   set_offset("Head",.23,.28*side,.07*side,w)
   set_offset("UpperArm_"+arm,-.46,0.,-sgn*.59,w)
   set_offset("Forearm_"+arm,-.72+.24*pulse,sgn*.22,-sgn*.12,w)
   set_offset("Hand_"+arm,.16*pulse,0.,0.,w)
  "sky":
   set_offset("Spine",-.08,0.,0.,w)
   set_offset("Head",-.45,.22*side,-.07*side,w)
   set_offset("Neck",-.12,.10*side,0.,w)
   set_offset("UpperArm_"+arm,-.92,0.,sgn*.24,w)
   set_offset("Forearm_"+arm,-.72,0.,-sgn*.32,w)
   set_offset("Hand_"+arm,.24,0.,0.,w)
  "relax","recover":
   var more:=1.6 if name=="recover" else 1.
   set_offset("Spine",(.18+.06*sin(t*TAU*1.4))*more,0.,.09*side,w)
   set_offset("Chest",.08*more,0.,-.05*side,w)
   set_offset("Head",.16*more,-.12*side,-.09*side,w)
   for suffix in ["L","R"]:
    var sign_:=-1. if suffix=="L" else 1.
    set_offset("UpperArm_"+suffix,-.20,0.,-.13*sign_,w)
    set_offset("Forearm_"+suffix,-.22,0.,.08*sign_,w)

func dialogue(dt:float,point:Vector3)->void:
 if not in_dialogue:
  interrupt(dt)
  in_dialogue=true
  nod_timer=rng.randf_range(1.3,2.)
 clock+=dt
 nod_timer-=dt
 if nod_timer<-.7: nod_timer=rng.randf_range(2.7,5.)
 if not anim.is_playing(): play("Idle_Breathing")
 clear_target()
 var aim:=actor.global_basis.inverse()*(point-actor.global_position)
 var angle:=clampf(atan2(aim.x,aim.z),-.70,.70)
 var nod:=sin(clampf(-nod_timer/.7,0.,1.)*PI)*.18 if nod_timer<0. else 0.
 set_offset("Neck",0.,angle*.24,0.)
 set_offset("Head",nod-.075,angle*.76,.033*sin(clock*1.45))
 set_offset("Ear_L",.04*sin(clock*2.5),.05,.08)
 set_offset("Ear_R",.04*sin(clock*2.3),-.05,-.08)
 finish_pose(dt)

func _process_modification()->void:
 var rig:=get_skeleton()
 if not rig: return
 sample_count+=1
 for name in BONES:
  var id:int=bones.get(name,-1)
  var v:Vector3=pose.get(name,Vector3.ZERO)
  if id>=0 and v.length_squared()>.000001:
   rig.set_bone_pose_rotation(id,(rig.get_bone_pose_rotation(id)*Quaternion.from_euler(v)).normalized())
