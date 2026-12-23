extends Control
var world=preload("res://forest.gd").new()
var hud=preload("res://hud.gd").new()
var camera=Camera3D.new()
var view=SubViewport.new()
var hero
var player=Vector3.ZERO
var yaw=0.
var pitch=.28
func _ready():
 var container=SubViewportContainer.new()
 add_child(container)
 container.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
 container.anchor_bottom=.6
 container.mouse_filter=Control.MOUSE_FILTER_IGNORE
 container.stretch=true
 container.add_child(view)
 view.render_target_update_mode=SubViewport.UPDATE_ALWAYS
 view.add_child(world)
 world.setup()
 world.add_child(camera)
 camera.current=true
 camera.fov=59.
 camera.near=.042
 camera.far=56.
 init_game()
var snd=preload("res://sound.gd").new()
var hp=100
var xp=0
var stamina=100.
var sound=true
var sprint=false
var mode="game"
var notice=""
var timer=0.
var line=0
var stage=0
var count=0
var sage
var altar
var seeds=[]
var berries=[]
var enemies=[]
var glider
var highlight
var shadow
var attack_time=0.
var lock=0.
var invul=0.
var v_y=0.
var ground=true
var velocity=Vector3.ZERO
var foot=0.
var combo=0
var age=0.
var glide=false
var nudge=0.
var story=[
 "Veloluni ! La brume a emprisonné le cœur de Bramor, notre gardien. Seules trois graines de lumière peuvent l’apaiser.",
 "La première brille près des maisons. Franchis le pont pour la deuxième, puis remonte jusqu’à l’arche. Approche-toi et touche Agir.",
 "Face aux ronces, utilise Attaque. Saute quand le cercle rouge se resserre. En l’air, touche encore Saut pour planer."
]
var title="L’Éveil des Racines"
const UP=Vector3.UP
const SAVE="user://racines_v1.cfg"
var testing=false
var snap=false
var checkpoint=Vector3.ZERO
var guiding=false
var last_enemy=-1
var next_hint=false
var combat_hint=false
func init_game():
 testing="--test" in OS.get_cmdline_user_args()
 snap="--snap" in OS.get_cmdline_user_args()
 add_child(snd)
 hero=world.prop("Veloluni",world.at(0.,0.),1.,PI,"Idle_Breathing")
 preload("res://outfit.gd").new().dress(hero)
 glider=preload("res://glider.gd").new()
 hero.add_child(glider)
 glider.visible=false
 sage=world.prop("P001",world.at(1.02,6.65),.68,-.25,"Idle")
 world.block(sage.position,.245,1.3)
 altar=world.at(world.path(79.),79.)
 for a in [[1.82,19.5],[-6.25,31.9],[world.path(49.),49.]]:
  var p=world.at(a[0],a[1])
  var obj=world.prop("A036",p+UP*.6,1.24)
  world.glint(Vector3.ZERO,Vector2.ONE*1.52,"70ffcf",.67,false,obj)
  seeds.append({"pos":p,"node":obj,"ring":ring(p,.58,"6be6b2")})
 for a in [[1.1,14.],[.63,27.],[-5.74,30.],[-.3,40.5],[1.,58.],[-2.25,67.],[2.65,74.]]:
  var p=world.at(a[0],a[1])
  var ob=world.prop("A034",p,1.77)
  world.glint(Vector3.ZERO,Vector2.ONE*.56,"ff98cb",.43,false,ob)
  berries.append({"p":p,"node":ob})
 for a in [[.55,17.4],[-1.28,30.],[1.5,43.],[-.23,70.]]:
  var boss=a[1]>60.
  var p=world.at(a[0],a[1])
  var mob=world.prop("B001" if boss else "X001",p,.59 if boss else .51,0.,"Idle_Guardian" if boss else "Idle")
  var warn=ring(p,2.24 if boss else 1.24,"ff543b")
  enemies.append({"obj":mob,"home":p,"boss":boss,"hp":100,"time":.1,"wind":0.,"ring":warn,"stun":0.,"hit":0.})
 highlight=world.prop("A026",Vector3.ZERO,.71)
 world.glint(Vector3.ZERO,Vector2.ONE*1.35,"ffe187",.87,false,highlight)
 var diamond=highlight.find_children("*","MeshInstance3D",true,false)[0]
 diamond.material_override=world.flat("ffdf70",true)
 shadow=blob()
 add_child(hud)
 hud.action.connect(action)
 hud.camera_drag.connect(look)
 set_process_input(true)
 get_tree().auto_accept_quit=false
 reset(not testing and not snap)
 if snap: shot()

func ring(p,r,color):
 var m=TorusMesh.new()
 m.inner_radius=r-.023
 m.outer_radius=r+.023
 m.ring_segments=5
 m.rings=52
 var obj=world.geom(m,world.flat(color,true),p+UP*.06)
 obj.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 obj.visible=false
 return obj
func blob():
 var plane=PlaneMesh.new()
 plane.size=Vector2(.86,.74)
 var shader=Shader.new()
 shader.code="shader_type spatial;render_mode unshaded,blend_mix,depth_draw_never,cull_disabled;void fragment(){ ALBEDO=vec3(.012,.008,.003); ALPHA=.76*(1.-smoothstep(.07,.49,distance(UV,vec2(.5)))); }"
 var mat=ShaderMaterial.new()
 mat.shader=shader
 var o=world.geom(plane,mat)
 o.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 return o
func reset(restore):
 stage=0
 count=0
 xp=0
 checkpoint=world.at(0.,0.)
 mode="game"
 var cfg=ConfigFile.new()
 next_hint=false
 combat_hint=false
 world.sun.light_energy=1.97
 timer=0.
 if restore and cfg.load(SAVE)==OK and cfg.get_value("game","format",0)==1:
  sound=cfg.get_value("game","sound",true)
  stage=clampi(cfg.get_value("game","stage",0),0,4)
  count=clampi(cfg.get_value("game","seeds",0),0,3)
  checkpoint=cfg.get_value("game","checkpoint",checkpoint)
  xp=cfg.get_value("game","xp",0)
  if stage==1 and count==3: stage=2
  if stage==4:
   mode="victory"
   world.sun.light_energy=2.65
  say("Partie reprise",1.3)
 for i in enemies.size():
  var e=enemies[i]
  e.hp=int(cfg.get_value("game","mob"+str(i),0 if (e.boss and stage>=3) or (not e.boss and i<count) else 100))
  e.obj.visible=e.hp>0
  e.obj.position=e.home
  e.ring.visible=false
  e.stun=0.
  e.time=.45
  e.wind=0.
 for i in berries.size(): berries[i].node.visible=cfg.get_value("game","berry"+str(i),true)
 for i in seeds.size():
  seeds[i].node.visible=i>=count
  seeds[i].ring.visible=false
 snd.toggle(sound)
 respawn()
 if restore: hp=clampi(cfg.get_value("game","hp",100),1,100)
 if stage>0: point_at_goal()
 if stage==4:
  hero.rotation.y=yaw
  world.play(hero,"Celebrate")
 update_camera(.1,true)
 ui()
func respawn():
 player=checkpoint
 hero.position=player
 yaw=0.
 pitch=.227
 hp=100
 stamina=100.
 sprint=false
 glider.visible=false
 glide=false
 ground=true
 velocity=Vector3.ZERO
 v_y=0.
 lock=0.
 attack_time=0.
 invul=1.
 hero.rotation.y=PI
 for e in enemies:
  e.obj.position=e.home
  e.wind=0.
  if e.hp>0: world.play(e.obj,"Idle_Guardian" if e.boss else "Idle")
  e.ring.visible=false
  e.time=.7
 world.play(hero,"Idle_Breathing")
func persist(manual=false):
 if testing or snap: return
 var cfg=ConfigFile.new()
 var cp=player if manual and ground else checkpoint
 var fields={"format":1,"checkpoint":cp,"hp":hp if manual else 100,"xp":xp,"stage":stage,"seeds":count,"sound":sound}
 for i in enemies.size(): fields["mob"+str(i)]=enemies[i].hp
 for i in berries.size(): fields["berry"+str(i)]=berries[i].node.visible
 for k in fields: cfg.set_value("game",k,fields[k])
 var ok=cfg.save(SAVE)==OK
 if manual:
  say("Partie sauvegardée" if ok else "Échec de la sauvegarde",2.)
  if ok: snd.fx("save")
func _notification(what):
 if what==NOTIFICATION_WM_GO_BACK_REQUEST or what==NOTIFICATION_WM_CLOSE_REQUEST:
  if what==NOTIFICATION_WM_CLOSE_REQUEST:
   if mode=="game" or mode=="pause": persist(true)
   snd.shutdown()
   await get_tree().create_timer(.12).timeout
   get_tree().quit()
  elif mode=="game": action("pause")
  elif mode in ["pause","bag","map"]: action("resume")
 elif what==NOTIFICATION_APPLICATION_PAUSED and mode=="game" and hero:
  persist(true)
  action("pause")
func _input(e):
 if not e is InputEventKey or not e.pressed or e.echo: return
 var k=e.keycode
 if k==KEY_ESCAPE:
  action("pause" if mode=="game" else "resume")
 elif mode=="dialogue" and k in [KEY_SPACE,KEY_E,KEY_ENTER]: action("continue")
 elif k==KEY_ENTER and mode in ["dead","victory"]: action("retry" if mode=="dead" else "restart")
 elif k in [KEY_M,KEY_B,KEY_I] and mode in ["map","bag"]: action("resume")
 else:
  var bindings={KEY_E:"interact",KEY_F:"attack",KEY_J:"attack",KEY_SPACE:"jump",KEY_C:"center",KEY_M:"map",KEY_B:"bag",KEY_I:"bag",KEY_P:"pause",KEY_SHIFT:"sprint"}
  if bindings.has(k): action(bindings[k])
func look(delta):
 if mode!="game": return
 yaw-=delta.x*.005
 pitch=clampf(pitch+delta.y*.0035,-.05,.82)
func say(msg,duration=2.):
 notice=msg
 timer=duration
func goal():
 if stage==0: return sage.position
 if stage==1: return seeds[count].pos
 if stage==2: return enemies.back().obj.position
 return altar
func waypoint():
 if stage==1 and count==1 and -player.z<30.7 and player.x> -3.1:
  return world.at(-1.21,32.)
 if stage==1 and count==2 and player.x< -2.35 and -player.z<34.:
  return world.at(-1.22,32.)
 return goal()
func point_at_goal():
 var d=waypoint()-player
 if d.length()>.3:
  yaw=atan2(-d.x,-d.z)
  pitch=.227
  update_camera(0.,true)
func action(id):
 if mode!="game":
  match id:
   "resume":
    if mode in ["bag","pause","map"]:
     mode="game"
     timer=0.
   "audio":
    sound=not sound
    snd.toggle(sound)
    persist(true)
   "save": persist(true)
   "retry":
    if mode=="dead":
     mode="game"
     respawn()
     point_at_goal()
     say("Retour au dernier refuge")
   "restart":
    if mode in ["pause","victory"]:
     reset(false)
     say("Une nouvelle aventure commence")
     persist()
   "continue":
    if mode=="dialogue":
     line+=1
     snd.fx("talk")
     if line==story.size():
      stage=1
      mode="game"
      xp=15
      checkpoint=player
      persist()
      world.play(sage,"Idle")
      point_at_goal()
      say("Suis le losange doré",1.45)
  ui()
  return
 match id:
  "map","bag","pause":
   mode=id
   timer=0.
  "sprint":
   sprint=not sprint
   if sprint and stamina<9.: sprint=false
  "center": point_at_goal()
  "interact": interact()
  "jump":
   if ground and stamina>=7.:
    v_y=5.1
    stamina-=7.
    ground=false
    world.play(hero,"Jump",false,1.14)
    snd.fx("jump")
   elif not ground and stamina>0.:
    glide=not glide
    glider.visible=glide
    if glide: snd.fx("collect")
  "attack":
   if attack_time<=0. and stamina>=5. and lock<=0.: strike()
   elif stamina<5.: say("Reprends ton souffle",.7)
 ui()
func interact():
 if horizontal(goal(),player)>2.24:
  point_at_goal()
  say("Rapproche-toi du repère doré",1.35)
  return
 if stage==0:
  sage.rotation.y=atan2(player.x-sage.position.x,player.z-sage.position.z)
  world.play(sage,"Talk")
  world.play(hero,"Wave",false)
  line=0
  mode="dialogue"
  snd.fx("talk")
 elif stage==1:
  var seed=seeds[count]
  seed.node.visible=false
  seed.ring.visible=false
  pulse(seed.pos,"a2ffdc",1.6)
  world.play(hero,"Pick_Up",false)
  lock=.66
  snd.fx("collect")
  xp+=25
  hp=mini(hp+18,100)
  count+=1
  if count==3: stage=2
  checkpoint=world.at(player.x,-player.z)
  persist()
  say("Graine de lumière  •  %d / 3"%count,1.6)
  point_at_goal()
 elif stage==2: say("Frappe Bramor pour briser la brume")
 elif stage==3:
  stage=4
  mode="victory"
  hero.rotation.y=yaw
  world.play(hero,"Celebrate")
  snd.fx("win")
  world.sun.light_energy=2.65
  persist()
func horizontal(a,b):
 return Vector2(a.x-b.x,a.z-b.z).length()
func pulse(p,hue,k):
 var obj=ring(p,.56,hue)
 obj.visible=true
 obj.scale=Vector3.ONE*.2
 var tw=create_tween()
 tw.tween_property(obj,"scale",Vector3(k,.12,k),.31).set_trans(Tween.TRANS_SINE)
 tw.tween_callback(obj.queue_free)
func strike():
 combo=(combo+1)%3
 attack_time=.39 if combo else .49
 lock=attack_time-.04
 stamina-=5.
 glide=false
 glider.visible=false
 world.play(hero,["Kick","Punch_Left","Punch_Right"][combo],false,1.58)
 snd.fx("swing")
 var closest=2.1
 var target=null
 for e in enemies:
  var d=horizontal(player,e.obj.position)
  if e.hp>0 and absf(player.y-e.obj.position.y)<(2.35 if e.boss else 1.3) and d<closest and d<(2.1 if e.boss else 1.49) and (not e.boss or stage==2):
   closest=d
   target=e
 if target:
  var delta=target.obj.position-player
  hero.rotation.y=atan2(delta.x,delta.z)
  target.hp=maxi(target.hp-((13 if not combo else 10) if target.boss else (39 if not combo else 33)),0)
  target.hit=.16
  snd.fx("hit")
  pulse(target.obj.position+UP*.44,"ffdb7b",1.3)
  if not target.hp:
   target.ring.visible=false
   target.obj.visible=false
   target.wind=0.
   xp+=50 if target.boss else 12
   hp=mini(100,hp+12)
   if target.boss:
    stage=3
    checkpoint=world.at(player.x,-player.z)
    say("Bramor est libre ! Rejoins l’autel.")
    snd.fx("collect")
    point_at_goal()
    persist()
   else: say("Roncegriffe vaincu  •  +12 XP",1.)
  elif not target.boss and target.wind<=0.:
   target.stun=.22
   world.play(target.obj,"Hit_Reaction",false,1.4)
 var arc=ring(player+UP*.26,.56,"abffe3" if target else "fce19d")
 arc.mesh.ring_segments=4
 arc.visible=true
 arc.rotation.z=.29 if combo==1 else -.26
 arc.scale=Vector3.ONE*.48
 var tw=create_tween()
 tw.tween_property(arc,"scale",Vector3(1.7,.1,1.7),.17)
 tw.tween_callback(arc.queue_free)
func foes(dt):
 last_enemy=-1
 for i in enemies.size():
  var e=enemies[i]
  var a=e.obj
  if e.hp<=0 or (e.boss and stage!=2) or (not e.boss and stage==0): continue
  var delta=player-a.position
  delta.y=0.
  var d=delta.length()
  if d>13.: continue
  var reach=2.24 if e.boss else 1.24
  var leash=10.4 if e.boss else 6.
  var in_range=horizontal(player,e.home)<leash
  if e.boss and in_range: last_enemy=i
  e.time=maxf(0.,e.time-dt)
  e.stun=maxf(0.,e.stun-dt)
  e.hit=maxf(0.,e.hit-dt)
  var limit=1.03 if e.boss else .52
  if d<limit and d>.01 and player.y<a.position.y+1.:
   var sep=(limit-d)*delta.normalized()
   player+=sep
  if e.stun>0.: continue
  if e.wind>0.:
   e.wind-=dt
   e.ring.visible=true
   e.ring.position=a.position+UP*.104
   e.ring.scale=Vector3.ONE*(1.+.26*e.wind)
   if e.wind<=0.:
    e.ring.visible=false
    world.play(a,"Root_Slam" if e.boss else "Claw_Sweep",false,1.8)
    pulse(a.position+UP*.09,"ff7755",reach/.56)
    e.time=1.66 if e.boss else 1.35
    e.stun=.56
    if d<reach and invul<=0. and player.y-world.floor_y(player.x,-player.z)<.34:
     hp=maxi(0,hp-(28 if e.boss else 15))
     invul=1.03
     nudge=.105
     snd.fx("hurt")
     lock=.24
     world.play(hero,"Hurt",false,1.34)
     if not hp:
      mode="dead"
      snd.fx("over")
      return
   continue
  var dv=delta if in_range else (e.home-a.position)
  dv.y=0.
  if dv.length()>.12: a.rotation.y=lerp_angle(a.rotation.y,atan2(dv.x,dv.z),minf(dt*6.,1.))
  if in_range and d<reach*.87 and e.time<=0.:
   e.wind=1.04 if e.boss else .77
   world.play(a,"Stagger" if e.boss else "Anticipation",false,.88)
  elif dv.length()>(reach*.67 if in_range else .18):
   var next=a.position+dv.normalized()*(1.22 if e.boss else 1.46)*dt
   a.position=world.at(next.x,-next.z)
   world.play(a,"Walk_Heavy" if e.boss else "Walk")
  else: world.play(a,"Idle_Guardian" if e.boss else "Idle")
func controls():
 var v=hud.stick
 if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_Z) or Input.is_key_pressed(KEY_UP): v.y-=1.
 if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN): v.y+=1.
 if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT): v.x+=1.
 if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_Q) or Input.is_key_pressed(KEY_LEFT): v.x-=1.
 return v.limit_length(1.)
func move_axis(axis,dt):
 var d=Vector3(axis.x,0.,axis.y).rotated(UP,yaw)
 var wet=player.y<world.ridge(-player.z)-.22
 var fast=(sprint and stamina>0. and axis.length()>.1)
 var top=4.35 if fast else 2.45
 if glide: top=4.93
 if wet and ground: top*=.64
 if attack_time>0.: top*=.31
 velocity=velocity.move_toward(d*top,dt*(21. if ground else 13.))
 if glide or fast: stamina=maxf(0.,stamina-dt*(5. if glide else 10.))
 elif attack_time<=0.: stamina=minf(100.,stamina+dt*15.3)
 if stamina<=.01:
  sprint=false
  glide=false
  glider.visible=false
 var next=world.resolve(player+velocity*dt,.19)
 var base=world.floor_y(next.x,-next.z)
 if ground:
  next.y=base
  if velocity.length()>.25:
   foot-=dt
   if foot<=0.:
    snd.fx("step")
    foot=.22 if fast else .315
 else:
  v_y-=dt*(4.4 if glide else 14.6)
  if glide: v_y=maxf(-.69,v_y)
  next.y+=v_y*dt
  if next.y<=base:
   ground=true
   glider.visible=false
   glide=false
   next.y=base
   v_y=0.
   snd.fx("step")
 player=next
 if lock<=0.:
  if velocity.length()>.16:
   hero.rotation.y=lerp_angle(hero.rotation.y,atan2(velocity.x,velocity.z),minf(1.,dt*13.))
  if ground:
   var act="Idle_Breathing"
   if d.length()>.08: act="Sprint" if fast else ("Run" if d.length()>.56 else "Walk")
   world.play(hero,act)
  elif glide: world.play(hero,"Carry")
 hero.position=player
 shadow.position=Vector3(player.x,base+.029,player.z)
 shadow.visible=not wet
 shadow.scale=Vector3.ONE*maxf(.42,1.-.23*(player.y-base))
 shadow.rotation.x=atan((world.ground(player.x,-player.z+.12)-world.ground(player.x,-player.z-.12))/.24)
 shadow.rotation.z=atan((world.ground(player.x+.12,-player.z)-world.ground(player.x-.12,-player.z))/.24)
func update_camera(dt,warp=false):
 var back=Vector3.BACK.rotated(UP,yaw)
 var aim=player+UP*.91
 var length=3.12 if not glide else 3.94
 var d=back*cos(pitch)+UP*sin(pitch)
 for b in world.blockers:
  var delta=Vector3(b.x-aim.x,0.,b.y-aim.z)
  var along=delta.dot(back)
  if along<.1 or along>length+1.55: continue
  if b.w<aim.y+along*sin(pitch)-.13: continue
  var perp=delta.length_squared()-along*along
  var r=b.z+.19
  if perp<r*r:
   length=minf(length,maxf(.91,(along-sqrt(r*r-perp))/maxf(.46,cos(pitch))))
 var p=aim+d*length
 p.y=maxf(p.y,world.ground(p.x,-p.z)+.37)
 camera.position=p if warp else camera.position.lerp(p,1.-exp(-dt*17.))
 if nudge>0.:
  camera.position+=Vector3(sin(age*117.),cos(age*94.),0.)*nudge
  nudge=maxf(0.,nudge-dt*.72)
 if camera.position.distance_to(aim)>.03: camera.look_at(aim)
func _physics_process(dt):
 if not hero: return

 step(dt)
func step(dt):
 timer=maxf(0.,timer-dt)
 if mode=="game":
  age+=dt
  attack_time=maxf(0.,attack_time-dt)
  invul=maxf(0.,invul-dt)
  lock=maxf(0.,lock-dt)
  move_axis(controls(),dt)
  foes(dt)
  hero.position=player
  for berry in berries:
   if hp<100 and berry.node.visible and horizontal(player,berry.p)<.81:
    hp=mini(100,hp+30)
    berry.node.visible=false
    snd.fx("collect")
    say("Baies de lune  •  soin",1.2)
  if player.z< -12. and not combat_hint:
   say("Attaque à courte portée  •  saute pour esquiver",2.5)
   combat_hint=true
  if stage==2 and player.z< -50. and not next_hint:
   say("Deux touches sur Saut pour planer",2.8)
   next_hint=true
  if stage==0 and player.z< -9.: say("Touche Vue pour retrouver Maelor",.42)
  highlight.visible=stage!=2 and horizontal(goal(),player)<21.
  if guiding and waypoint()==goal(): point_at_goal()
  guiding=waypoint()!=goal()
  highlight.position=waypoint()+UP*((1.855 if stage==0 else (3.98 if stage==3 else 1.22))+.081*sin(age*2.9))
  highlight.rotation.y=age*1.35
  for i in seeds.size():
   var s=seeds[i]
   s.ring.visible=stage==1 and i==count
   s.node.position=s.pos+UP*(.55+.086*sin(2.42*age))
   s.node.rotation.y=age
  world.living(player,dt)
  update_camera(dt)
 elif mode=="victory" or mode=="dialogue":
  world.living(player,dt)
  highlight.visible=false
 ui()
func map_uv(p):
 return Vector2((p.x+9.)/18.,(83.+p.z)/87.)
func ui():
 var delta=waypoint()-player
 var dist=horizontal(player,waypoint())
 var label="Retrouve Maelor"
 if stage==1: label=["Graine du hameau","Graine de la cascade","Graine des cimes"][count]
 elif stage==2: label="Bramor  •  Brise la brume" if last_enemy>=0 else "Rejoins Bramor"
 elif stage>=3: label="Rallume le sanctuaire"
 if waypoint()!=goal(): label="Rejoins le pont" if count==1 else "Retraverse le pont"
 if horizontal(player,goal())<=2.24 and stage!=2:
  label=["Agir  •  Parler à Maelor","Agir  •  Cueillir la graine","","Agir  •  Libérer la forêt","Forêt libérée"][stage]
 hud.sync({"hp":hp,"stamina":int(stamina),"level":1+floori(xp/100.),"xp":xp%100,"mode":mode,"speaker":"Maelor","speech":story[mini(line,2)],"essence":count,"title":title,"chapter":1,"player_uv":map_uv(player),"goal_uv":map_uv(waypoint()),"air":"Replier" if glide else ("Planer" if not ground else "Saut"),"boss_hp":enemies.back().hp if last_enemy>=0 and stage==2 else -1,"sound":sound,"sprint":sprint,"objective":label,"distance":dist,"angle":atan2(delta.x,-delta.z)+yaw,"toast":notice if timer>0. else ""})
func shot():
 snd.shutdown()
 for _i in 3: await RenderingServer.frame_post_draw
 get_viewport().get_texture().get_image().save_png("/tmp/game.png")
 get_tree().quit()
