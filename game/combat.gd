extends RefCounted
## Physical movement stays in main.move_axis so parries and sidesteps use the
## same decks, slopes and capsule as the rest of the game.
const SIDESTEP=.245
const PARRY=.34
const AREA=0
const VOLLEY=1
const RUSH=2
var g
var cooldown:=0.
var dodge_time:=0.
var direction:=Vector3.ZERO
var parry:=0.
var counter:=0.
var reflected:Dictionary={}
var alert_sound:=0.
var noisy_at:=Vector3.ZERO
var ray:=PhysicsRayQueryParameters3D.new()

func setup(game):
 g=game
 ray.collision_mask=2|8
 ray.hit_back_faces=true

func reset():
 cooldown=0.
 dodge_time=0.
 direction=Vector3.ZERO
 parry=0.
 counter=0.
 reflected={}
 alert_sound=0.
 for e in g.enemies:
  e.alert=0.
  e.memory=e.home
  e.plan_time=0.
  e.detour=Vector3.ZERO
  e.side=0.
  e.side_time=0.
  e.pattern=e.role
  e.rage=false
  e.cycle=0
  e.echo=false
  e.charge_time=0.
  e.sight_time=0.
  e.clear=false
  e.ring.scale=Vector3.ONE
  hide_warning(e)

func tick(dt:float):
 cooldown=maxf(0.,cooldown-dt)
 parry=maxf(0.,parry-dt)
 counter=maxf(0.,counter-dt)
 alert_sound=maxf(0.,alert_sound-dt)
 if counter<=0. and not reflected.is_empty(): reflected={}
 if not g.ground or not g.world.exploration.active.is_empty():
  parry=0.
  dodge_time=0.
 elif dodge_time>0.:
  dodge_time=maxf(0.,dodge_time-dt)
  if dodge_time==0.: g.velocity=Vector3.ZERO

func haptic(ms:int):
 if g.vibration and not g.testing and OS.get_name()=="Android":
  Input.vibrate_handheld(ms)

func label()->String:
 return "Esquive" if g.controls().length()>.24 else "Parade"

func defend()->void:
 if cooldown>0. or not g.ground or not g.world.exploration.active.is_empty(): return
 if g.lock>0. and (g.attack_time<=0. or g.attack_time>.22): return
 var axis:Vector2=g.controls()
 var moving:=axis.length()>.24
 var cost:=12. if moving else 8.
 if g.stamina<cost:
  g.say("Reprends ton souffle",.7)
  return
 cooldown=.69
 g.stamina-=cost
 g.attack_time=0.
 g.velocity=Vector3.ZERO
 if moving:
  direction=Vector3(axis.x,0.,axis.y).normalized().rotated(Vector3.UP,g.yaw)
  dodge_time=SIDESTEP
  g.invul=maxf(g.invul,.29)
  g.lock=.29
  g.hero.rotation.y=atan2(-direction.z,direction.x)
  g.world.play(g.hero,"Dodge_Side",false,2.1)
  g.snd.fx("swing")
  haptic(15)
 else:
  parry=PARRY
  g.lock=PARRY
  if g.last_enemy>=0 and g.last_enemy<g.enemies.size():
   var threat:Vector3=g.enemies[g.last_enemy].obj.position-g.player
   g.hero.rotation.y=atan2(threat.x,threat.z)
  g.world.play(g.hero,"Guard",false,1.8)
  g.pulse(g.player+Vector3.UP*.15,"66e4ff",1.14)

func dodging()->bool:
 return dodge_time>0.

func dodge_velocity()->Vector3:
 return direction*(4.4+3.1*sin(PI*dodge_time/SIDESTEP))

func block(e:Dictionary)->bool:
 if parry<=0. or not g.ground or e.is_empty(): return false
 parry=0.
 cooldown=.29
 counter=1.15
 reflected=e if e.pattern==VOLLEY else {}
 g.lock=0.
 g.invul=maxf(g.invul,.34)
 g.stamina=minf(100.,g.stamina+9.)
 e.dash=0.
 e.echo=false
 e.stun=maxf(e.stun,.67 if e.boss else .96)
 e.time=maxf(e.time,1.1)
 g.world.play(e.obj,e.data.hurt,false,1.24)
 g.pulse(g.player+Vector3.UP*.2,"fbffe1",1.9)
 g.fx.burst(g.world,g.player+Vector3.UP*.48,Color("98ffec"),14)
 g.snd.fx("collect")
 haptic(36)
 g.say("Parade réussie · Attaque !",1.)
 return true

func counter_bonus(e:Dictionary)->int:
 if counter<=0.: return 0
 counter=0.
 reflected={}
 g.fx.beam(g.world,g.player+Vector3.UP*.47,e.obj.position+Vector3.UP*.5,Color("82ffe1"))
 g.say("Riposte !",.65)
 haptic(22)
 return 17 if e.boss else 30

func noise():
 alert_sound=.25
 noisy_at=g.player

func sight(p:Vector3,q:Vector3)->bool:
 if p.distance_squared_to(q)<.0025: return true
 ray.from=p+Vector3.UP*.57
 ray.to=q+Vector3.UP*.57
 return g.world.get_world_3d().direct_space_state.intersect_ray(ray).is_empty()

# A visible target alerts close neighbours once. Relayed information contains
# the last known point, never a live player position through a wall.
func sense(e:Dictionary,d:float,dt:float)->bool:
 var a:Vector3=e.obj.position
 var distance:float=g.horizontal(g.player,e.home)
 var quiet:bool=g.sector==5 and g.tactic==1 and g.attack_time<=0.
 e.alert=maxf(0.,e.alert-dt)
 if distance>(12. if e.boss else 9.2):
  e.alert=0.
  return false
 e.sight_time-=dt
 if e.sight_time<=0.:
  e.sight_time=.145
  e.clear=sight(a,g.player)
 var sprinting:bool=g.ground and g.sprint and g.velocity.length_squared()>4.
 var sight_range:=12. if e.boss else (1.85 if quiet else 6.4)
 var seen:bool=e.clear and d<sight_range and distance<sight_range
 var heard:bool=alert_sound>0. and g.horizontal(a,noisy_at)<8.6
 if seen or heard or (sprinting and not quiet and d<7.75):
  var newly:bool=e.alert<=0.
  e.alert=2.7
  e.memory=noisy_at if heard and not seen else g.player
  if newly and not e.boss and not quiet:
   for ally in g.enemies:
    if ally.hp<=0 or ally.boss or ally.obj==e.obj or ally.alert>0.: continue
    var close:bool=g.horizontal(a,ally.obj.position)<4.8
    if close or (e.post>=0 and ally.post==e.post):
     ally.memory=e.memory
     ally.alert=1.9
     ally.time=maxf(ally.time,.35)
 return e.alert>0.

func may_attack(e:Dictionary,d:float)->bool:
 if not e.clear or g.horizontal(e.memory,g.player)>1.3: return false
 if e.boss: return true
 # Stagger nearby attackers instead of stacking wind-ups on the same frame.
 for ally in g.enemies:
  if ally.hp<=0 or ally.obj==e.obj or ally.wind<=0.: continue
  if ally.charge_time-ally.wind<.30 and g.horizontal(e.obj.position,ally.obj.position)<5.: return false
 return d<6.4

# Short-range two-segment path search. Test alternate headings only when the
# next metre is blocked. A short directional memory prevents oscillation.
func plan(e:Dictionary,towards:Vector3,radius:float,dt:float)->Vector3:
 var a:Vector3=e.obj.position
 var desired:=towards.normalized()
 e.plan_time-=dt
 e.side_time=maxf(0.,e.side_time-dt)
 if e.plan_time<=0.:
  e.plan_time=.16
  e.detour=Vector3.ZERO
  var length:=minf(towards.length(),1.08)
  var motion:=desired*length
  var physics=g.world.solidity
  if physics.safe_fraction(a,motion,radius)<.985:
   var best:=-INF
   var selected:=0.
   for angle in [.55,-.55,1.04,-1.04,1.52,-1.52,1.98,-1.98]:
    var heading:=desired.rotated(Vector3.UP,angle)
    var step:=heading*length
    var clear:float=physics.safe_fraction(a,step,radius)
    var partial:=step*clear
    var onward:=(towards-partial).limit_length(1.35)
    var next:float=physics.safe_fraction(a+partial,onward,radius)
    var score:=clear*(1.8+desired.dot(heading))+.85*next
    if e.side_time>0. and e.side==signf(angle): score+=.58
    if score>best:
     best=score
     e.detour=heading
     selected=signf(angle)
   e.side=selected
   e.side_time=.72
 var steer:Vector3=e.detour if e.detour!=Vector3.ZERO else desired
 if not e.boss:
  for ally in g.enemies:
   if ally.hp<=0 or ally.obj==e.obj or ally.boss: continue
   var separation:Vector3=a-ally.obj.position
   separation.y=0.
   if separation.length_squared()>=.95: continue
   steer+=separation.normalized()*(.98-separation.length())*.9
   if e.role==0 and ally.role==0 and e.alert>0. and towards.length()>1.1:
    var flank:=1. if ally.home.z<a.z else -1.
    steer+=Vector3(-desired.z,0.,desired.x)*.54*flank
 return steer.normalized()

func warning_range(e:Dictionary)->float:
 if e.pattern==VOLLEY: return 1.65 if e.boss else 1.38
 if e.pattern==RUSH: return 1.
 return g.boss_range() if e.boss else 1.24

func enrage(e:Dictionary):
 if e.rage or not e.boss or e.hp*2>e.maxhp: return
 e.rage=true
 g.pulse(e.obj.position+Vector3.UP*.3,"f6a750",3.)
 g.say("Rage du gardien",1.)

func pattern(e:Dictionary)->int:
 if not e.boss: return e.role
 if e.echo or (not e.rage and g.phase==1): return AREA
 if e.cycle%2==1: return AREA
 if g.chapter==10 and g.sector==8: return RUSH if g.phase==2 else VOLLEY
 match g.chapter:
  2,5,6,7: return VOLLEY
  3,9: return RUSH
  4,8: return AREA
 return VOLLEY

func begin(e:Dictionary):
 e.pattern=pattern(e)
 e.cycle+=1
 var duration:float=[.72,.88,.66][e.pattern]
 if e.boss:
  duration=.84 if g.chapter in [3,9] else 1.04
  if e.rage: duration*=.86
  if e.pattern==RUSH: g.say("Charge !",duration)
  elif e.pattern==VOLLEY: g.say("Tir ciblé !",duration)
  elif g.chapter in [4,8] and not e.echo: g.say("Onde double !",duration)
 e.wind=duration
 e.charge_time=duration
 e.aim=g.world.at(g.player.x,-g.player.z)
 if e.boss and g.chapter==5: e.obj.position.y=g.world.floor_y(e.obj.position.x,-e.obj.position.z)
 g.world.play(e.obj,e.data.anticipate,false,.88)
 var color:Color=[Color("ff543b"),Color("e587ff"),Color("ffb637")][e.pattern]
 e.ring.material_override.albedo_color=color
 if e.pattern==RUSH:
  if not e.has("line"):
   var mesh:=BoxMesh.new()
   mesh.size=Vector3(.058,.034,1.)
   e.line=g.world.geom(mesh,g.world.flat("ffb637",true))
   e.line.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
  var delta:Vector3=e.aim-e.obj.position
  e.line.position=e.obj.position+delta*.5+Vector3.UP*.10
  e.line.rotation=Vector3(-atan2(delta.y,Vector2(delta.x,delta.z).length()),atan2(delta.x,delta.z),0.)
  e.line.scale.z=maxf(.01,delta.length())
  e.line.visible=true
 show_warning(e)

func show_warning(e:Dictionary):
 e.ring.visible=true
 e.ring.position=(e.obj.position if e.pattern==AREA else e.aim)+Vector3.UP*.104
 var initial:float=g.boss_range() if e.boss else (1.38 if e.role==VOLLEY else 1.24)
 e.ring.scale=Vector3.ONE*(1.+.26*maxf(0.,e.wind))*warning_range(e)/initial

func hide_warning(e:Dictionary):
 e.ring.visible=false
 if e.has("line"): e.line.visible=false
