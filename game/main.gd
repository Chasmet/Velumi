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
const Cast=preload("res://cast.gd")
const Lands=preload("res://chronicle.gd").AREAS
const UP=Vector3.UP
var SAVE="user://racines_v1.cfg"
var slots=["Nouvelle partie","Nouvelle partie","Nouvelle partie"]
var slot=1
var chapter=1
var title=""
var story=[]
var ending=""
var guide
var guardian
var foe
var resources=0
var crafted=0
var hits=0
var difficulty=1
var phase=1
var trials=[false,false,false,false]
var played=false
var previous_menu="home"
var region_light=1.97
var dive_time=0.
var lava_clock=0.
var updates
var extra_flight=0.
var flight_records=0
var last_solid=Vector3.ZERO
var waiting_install=""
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
 add_child(hud)
 hud.action.connect(action)
 hud.camera_drag.connect(look)
 set_process_input(true)
 get_tree().auto_accept_quit=false
 if ResourceLoader.exists("res://updates.gd"):
  updates=load("res://updates.gd").new()
  updates.install_requested.connect(install)
  add_child(updates)
 read_slots()
 build_cast()
 reset(false)
 if not snap: mode="home"
 ui()
 if snap: shot()
func install(absolute_path):
 if OS.get_name()!="Android" or not Engine.has_singleton("AndroidRuntime"):
  updates.set_install_status("L’installation est réservée à Android.")
  return
 var helper=JavaClassWrapper.wrap("com.sync30.velumi.preview.UpdateInstaller")
 if not helper:
  updates.set_install_status("Installateur Android introuvable.")
  return
 var result=str(helper.install(Engine.get_singleton("AndroidRuntime").getActivity(),absolute_path))
 if result=="PERMISSION_REQUIRED": waiting_install=absolute_path
 var messages={"INSTALL_REQUESTED":"Confirme la mise à jour dans l’installateur Android.","PERMISSION_REQUIRED":"Autorise VELUMI à installer les mises à jour puis reviens ici.","INVALID_FILE":"Fichier de mise à jour invalide.","INVALID_PACKAGE":"Cette APK ne correspond pas à VELUMI.","INVALID_SIGNATURE":"Signature différente. Installation annulée.","NOT_NEWER":"Cette version est déjà installée."}
 updates.set_install_status(messages.get(result,"Installation indisponible sur cet appareil."))
func save_name(i):
 return "user://racines_v1.cfg" if i==1 else "user://elyr_%d.cfg"%i
func read_slots():
 for i in 3:
  var cfg=ConfigFile.new()
  slots[i]="Nouvelle partie"
  if not testing and cfg.load(save_name(i+1))==OK:
   var ch=clampi(cfg.get_value("game","chapter",1),1,10)
   slots[i]="%02d  ·  %s"%[ch,Lands[ch-1][0]]
   if ch==10 and cfg.get_value("game","stage",0)==4: slots[i]="Épilogue  ·  Elyr sauvé"
func enter_region(ch,restore=false,keep=false):
 var old_xp=xp
 var old_stock=resources
 if chapter!=ch:
  world.remove_child(camera)
  view.remove_child(world)
  world.free()
  seeds.clear()
  berries.clear()
  enemies.clear()
  chapter=ch
  world=preload("res://forest.gd").new()
  world.chapter=chapter
  view.add_child(world)
  world.setup()
  world.add_child(camera)
  camera.current=true
  build_cast()
 reset(restore)
 if keep:
  xp=old_xp
  resources=old_stock
  persist()
 say("Chapitre %d  ·  %s"%[chapter,title],1.7)
 ui()
func select_slot(number):
 slot=number
 SAVE=save_name(slot)
 var cfg=ConfigFile.new()
 var exists=not testing and cfg.load(SAVE)==OK
 var ch=clampi(cfg.get_value("game","chapter",1),1,10)
 enter_region(ch,exists)
 if not exists: persist()
func task_type():
 if stage==1 and count<3: return Lands[chapter-1][6][count]
 return ""
func build_cast():
 region_light=world.sun.light_energy
 snd.region(chapter)
 var land=Lands[chapter-1]
 title=land[0]
 story=[land[1],land[2],land[3]]
 ending=land[4]
 guide=Cast.GUIDES[chapter-1]
 guardian=Cast.BOSSES[chapter-1]
 foe=Cast.FOES[chapter-1]
 hero=world.prop("Veloluni",world.at(0.,0.),1.,PI,"Idle_Breathing")
 preload("res://outfit.gd").new().dress(hero)
 glider=preload("res://glider.gd").new()
 hero.add_child(glider)
 glider.visible=false
 sage=world.prop(guide.code,world.at(1.02 if chapter==1 else world.path(6.65)+.59,6.65),guide.size,-.25,guide.idle)
 world.block(sage.position,.245,1.3)
 altar=world.at(world.path(79.),79.)
 var points=[]
 if chapter==1: points=[[1.82,19.5],[-6.25,31.9],[world.path(49.),49.]]
 else:
  world.block(altar,.86,2.4)
  for t in land[7]: points.append([world.path(t)+.37*cos(t),t])
 for a in points:
  var p=world.at(a[0],a[1])
  var obj=world.prop("A036" if chapter in [1,7] else "A026",p+UP*.6,1.24)
  if land[6][seeds.size()]=="fly":
   var hoop=ring(p,1.21,"ffca5b")
   hoop.rotation.x=PI*.5
   hoop.position.y=p.y+1.23
   hoop.visible=true
   obj.set_meta("gate",hoop)
  world.glint(Vector3.ZERO,Vector2.ONE*1.52,"70ffcf",.67,false,obj)
  seeds.append({"pos":p,"node":obj,"ring":ring(p,.58,"6be6b2")})
 var places=[[1.1,14.],[.63,27.],[-5.74,30.],[-.3,40.5],[1.,58.],[-2.25,67.],[2.65,74.]]
 if chapter>1:
  places=[]
  for t in [10.,21.,28.,40.,55.,62.,74.]: places.append([world.path(t)+(1.12 if int(t)%2==0 else -.87),t])
 for a in places:
  var p=world.at(a[0],a[1])
  var ob=world.prop("A034",p,1.77)
  world.glint(Vector3.ZERO,Vector2.ONE*.56,"ff98cb",.43,false,ob)
  berries.append({"p":p,"node":ob})
 var patrol=[[.55,17.4],[-1.28,30.],[1.5,43.],[-.23,70.]]
 if chapter>1: patrol=[[world.path(14.),14.],[world.path(33.),33.],[world.path(49.),49.],[0.,70.]]
 for a in patrol:
  var boss=a[1]>60.
  var p=world.at(a[0],a[1])
  var species=guardian if boss else foe
  var mob=world.prop(species.code,p,species.size,0.,species.idle)
  var warn=ring(p,boss_range() if boss else 1.24,"ff543b")
  enemies.append({"obj":mob,"home":p,"boss":boss,"hp":100,"time":.1,"wind":0.,"ring":warn,"stun":0.,"hit":0.})
 highlight=world.prop("A026",Vector3.ZERO,.71)
 world.glint(Vector3.ZERO,Vector2.ONE*1.35,"ffe187",.87,false,highlight)
 var diamond=highlight.find_children("*","MeshInstance3D",true,false)[0]
 diamond.material_override=world.flat("ffdf70",true)
 shadow=blob()
func boss_range():
 return 2.24 if chapter==1 else 2.96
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
 world.sun.light_energy=region_light
 timer=0.
 trials=[false,false,false,false]
 crafted=0
 phase=1
 resources=0
 hits=0
 flight_records=0
 guiding=false
 last_enemy=-1
 if restore and cfg.load(SAVE)==OK and cfg.get_value("game","format",0)==1:
  sound=cfg.get_value("game","sound",true)
  stage=clampi(cfg.get_value("game","stage",0),0,4)
  count=clampi(cfg.get_value("game","seeds",0),0,3)
  checkpoint=cfg.get_value("game","checkpoint",checkpoint)
  xp=cfg.get_value("game","xp",0)
  crafted=cfg.get_value("game","crafted",0)
  resources=cfg.get_value("game","resources",0)
  phase=cfg.get_value("game","phase",1)
  flight_records=cfg.get_value("game","flight_records",0)
  trials=cfg.get_value("game","trials",trials)
  if stage==1 and count==3: stage=2
  if stage==4:
   mode="victory"
   world.sun.light_energy=region_light*1.22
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
  if seeds[i].node.has_meta("gate"): seeds[i].node.get_meta("gate").visible=i>=count
 snd.toggle(sound)
 respawn()
 if restore: hp=clampi(cfg.get_value("game","hp",100),1,100)
 if stage>0: point_at_goal()
 if stage==4:
  hero.rotation.y=yaw
  highlight.visible=false
  world.play(hero,"Celebrate")
 update_camera(.1,true)
 ui()
func respawn():
 player=checkpoint
 last_solid=checkpoint
 dive_time=0.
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
  if e.hp>0: world.play(e.obj,guardian.idle if e.boss else foe.idle)
  e.ring.visible=false
  e.time=.7
 world.play(hero,"Idle_Breathing")
func persist(manual=false):
 if testing or snap: return
 var cfg=ConfigFile.new()
 var cp=player if manual and ground else checkpoint
 var fields={"chapter":chapter,"resources":resources,"trials":trials,"crafted":crafted,"phase":phase,"flight_records":flight_records,"format":1,"checkpoint":cp,"hp":hp if manual else 100,"xp":xp,"stage":stage,"seeds":count,"sound":sound}
 for i in enemies.size(): fields["mob"+str(i)]=enemies[i].hp
 for i in berries.size(): fields["berry"+str(i)]=berries[i].node.visible
 for k in fields: cfg.set_value("game",k,fields[k])
 var ok=cfg.save(SAVE)==OK
 if ok and manual: checkpoint=cp
 if manual:
  say("Partie sauvegardée" if ok else "Échec de la sauvegarde",2.)
  if ok: snd.fx("save")
func _notification(what):
 if what==NOTIFICATION_APPLICATION_RESUMED and not waiting_install.is_empty():
  waiting_install=""
  if updates: updates.set_install_status("Touche Installer pour poursuivre après autorisation.")
 if what==NOTIFICATION_WM_GO_BACK_REQUEST or what==NOTIFICATION_WM_CLOSE_REQUEST:
  if what==NOTIFICATION_WM_CLOSE_REQUEST:
   if mode=="game" or mode=="pause": persist(true)
   snd.shutdown()
   await get_tree().create_timer(.12).timeout
   get_tree().quit()
  elif mode=="settings": action("back_settings")
  elif mode=="credits": action("home")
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
 if chapter==1 and stage==1 and count==1 and -player.z<30.7 and player.x> -3.1:
  return world.at(-1.21,32.)
 if chapter==1 and stage==1 and count==2 and player.x< -2.35 and -player.z<34.:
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
   "home":
    if mode=="pause": persist(true)
    read_slots()
    mode="home"
   "slot1","slot2","slot3":
    if mode=="home": select_slot(int(id.right(1)))
   "credits": mode="credits"
   "difficulty": difficulty=(difficulty+1)%3
   "next":
    if mode=="victory" and chapter<10: enter_region(chapter+1,false,true)
   "craft":
    if mode=="bag" and hp<100 and resources>=2:
     resources-=2
     hp=mini(100,hp+45)
     crafted+=1
     snd.fx("collect")
     say("Élixir préparé  ·  +45 vie")
   "settings":
    previous_menu=mode
    mode="settings"
   "back_settings": mode=previous_menu
   "toggle_update","check_update","install_update","cancel_update":
    if updates: updates.act(id)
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
     enter_region(1,false)
     say("Une nouvelle aventure commence")
     persist()
   "continue":
    if mode=="dialogue":
     line+=1
     snd.fx("talk")
     if line==story.size():
      stage=1
      mode="game"
      xp+=15
      checkpoint=player
      persist()
      world.play(sage,guide.idle)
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
  world.play(sage,guide.talk)
  world.play(hero,"Wave",false)
  line=0
  mode="dialogue"
  snd.fx("talk")
 elif stage==1:
  var kind=task_type()
  if kind=="dive":
   if world.depth(player.x,-player.z)<.25:
    say("Entre dans le bassin pour plonger")
    return
   dive_time=1.12
  if kind=="guard" and enemies[1].hp>0:
   say("Bats la sentinelle du col")
   return
  if kind.begins_with("hit") and hits<int(kind.right(1)):
   say("Frappe le cristal  ·  %d/%d"%[hits,int(kind.right(1))])
   return
  if kind=="fly" and not glide:
   say("Saute, puis touche Planer près de l’anneau")
   return
  if kind=="jump" and ground:
   say("Saute sous la fleur puis touche Agir")
   return
  var seed=seeds[count]
  if seed.node.has_meta("gate"): seed.node.get_meta("gate").visible=false
  hits=0
  seed.node.visible=false
  seed.ring.visible=false
  pulse(seed.pos,"a2ffdc",1.6)
  world.play(hero,"Swim" if kind=="dive" else "Pick_Up",false)
  lock=.66
  snd.fx("collect")
  xp+=25
  hp=mini(hp+18,100)
  count+=1
  if count==3: stage=2
  checkpoint=world.at(player.x,-player.z)
  persist()
  say("Épreuve réussie  •  %d / 3"%count,1.35)
  point_at_goal()
 elif stage==2: say("Frappe %s pour briser la brume"%guardian.name)
 elif stage==3:
  stage=4
  xp+=40
  mode="victory"
  hero.rotation.y=yaw
  highlight.visible=false
  world.play(hero,"Celebrate")
  snd.fx("win")
  world.sun.light_energy=region_light*1.22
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
 if task_type().begins_with("hit") and horizontal(goal(),player)<2.24:
  hits+=1
  pulse(goal()+UP*.4,"c6fbff",1.24)
  snd.fx("collect")
  if hits>=int(task_type().right(1)): interact()
  else: say("Résonance  ·  %d / %s"%[hits,task_type().right(1)],.65)
 var closest=2.88
 var target=null
 for e in enemies:
  var d=horizontal(player,e.obj.position)
  if e.hp>0 and absf(player.y-e.obj.position.y)<(2.35 if e.boss else 1.3) and d<closest and d<(boss_range()-.1 if e.boss else 1.49) and (not e.boss or stage==2):
   closest=d
   target=e
 if target:
  var delta=target.obj.position-player
  hero.rotation.y=atan2(delta.x,delta.z)
  var power=((13 if not combo else 10) if target.boss else (39 if not combo else 33))
  if chapter>1: power+=mini(5,floori(xp/400.))
  if target.boss and chapter==5 and target.obj.position.y<world.floor_y(target.obj.position.x,-target.obj.position.z)-.2:
   say("Attends que Sablune ressorte",.5)
   return
  target.hp=maxi(0,target.hp-roundi(power*[1.45,1.,.79][difficulty]))
  if not target.hp and target.boss and chapter==10 and phase<3:
   phase+=1
   target.hp=100
   target.wind=0.
   target.ring.visible=false
   target.obj.position=target.home+Vector3((1. if phase==2 else -1.)*1.6,0.,0.)
   target.stun=.85
   hp=mini(100,hp+40)
   stamina=100.
   world.play(target.obj,guardian.hurt,false)
   world.sun.light_color=Color("f1acff") if phase==2 else Color("ffc954")
   point_at_goal()
   say("Umbrelith  ·  Forme %d / 3"%phase,1.35)
   persist()
   return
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
    say("%s est libre ! Rejoins l’autel."%guardian.name)
    snd.fx("collect")
    point_at_goal()
    persist()
   else: say("%s  •  +12 XP"%foe.name,1.)
  elif not target.boss and target.wind<=0.:
   target.stun=.22
   world.play(target.obj,foe.hurt,false,1.4)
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
  var reach=boss_range() if e.boss else 1.24
  var leash=10.4 if e.boss else 6.
  var in_range=horizontal(player,e.home)<leash
  if e.boss and in_range: last_enemy=i
  e.time=maxf(0.,e.time-dt)
  e.stun=maxf(0.,e.stun-dt)
  e.hit=maxf(0.,e.hit-dt)
  var limit=(1.03 if chapter==1 else 1.54) if e.boss else .52
  if e.boss and chapter==5 and e.wind<=0.:
   a.position.y=world.floor_y(a.position.x,-a.position.z)-maxf(0.,sin(age*2.35)-.5)*1.3
  if d<limit and d>.01 and player.y<a.position.y+1.:
   var sep=(limit-d)*delta.normalized()
   player+=sep
  if e.stun>0.: continue
  if e.wind>0.:
   if e.boss and chapter in [3,9] and e.wind>.39: a.position+=delta.normalized()*.76*dt
   e.wind-=dt
   e.ring.visible=true
   e.ring.position=a.position+UP*.104
   e.ring.scale=Vector3.ONE*(1.+.26*e.wind)
   if e.wind<=0.:
    e.ring.visible=false
    world.play(a,guardian.attack if e.boss else foe.attack,false,1.8)
    pulse(a.position+UP*.09,"ff7755",reach/.56)
    e.time=(1.66-.18*(phase-1)) if e.boss else 1.35
    if e.boss and chapter in [4,8] and not e.get("echo",false):
     e.time=.03
     e.echo=true
    else: e.echo=false
    if e.boss and chapter in [3,7,9] and d<reach and ground:
     player=world.resolve(player+delta.normalized()*1.04,.2)
    e.stun=.56
    if d<reach and invul<=0. and player.y-world.floor_y(player.x,-player.z)<.34:
     hp=maxi(0,hp-roundi((26 if e.boss else 13)*[.5,1.,1.32][difficulty]))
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
   e.wind=(.84 if chapter in [3,9] else 1.04) if e.boss else .77
   if e.boss and chapter==5: a.position.y=world.floor_y(a.position.x,-a.position.z)
   world.play(a,guardian.anticipate if e.boss else foe.anticipate,false,.88)
  elif dv.length()>(reach*.67 if in_range else .18):
   var next=a.position+dv.normalized()*(1.22 if e.boss else 1.46)*dt
   a.position=world.at(next.x,-next.z)
   world.play(a,guardian.walk if e.boss else foe.walk)
  else: world.play(a,guardian.idle if e.boss else foe.idle)
func controls():
 var v=hud.stick
 if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_Z) or Input.is_key_pressed(KEY_UP): v.y-=1.
 if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN): v.y+=1.
 if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT): v.x+=1.
 if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_Q) or Input.is_key_pressed(KEY_LEFT): v.x-=1.
 return v.limit_length(1.)
func move_axis(axis,dt):
 var d=Vector3(axis.x,0.,axis.y).rotated(UP,yaw)
 var depth=world.depth(player.x,-player.z)
 var wet=(chapter==1 and player.y<world.ridge(-player.z)-.22) or (chapter in [2,7] and depth>.17)
 lava_clock=maxf(0.,lava_clock-dt)
 dive_time=maxf(0.,dive_time-dt)
 if ground and not wet and depth<.1: last_solid=player
 if chapter in [8,9] and depth>(.26 if chapter==8 else 1.2) and ground and lava_clock<=0.:
  hp=maxi(0,hp-(12 if chapter==8 else 18))
  player=last_solid.lerp(world.at(world.path(-last_solid.z),-last_solid.z),.59)
  lava_clock=1.3
  velocity=Vector3.ZERO
  snd.fx("hurt")
  say("Attention à la lave" if chapter==8 else "Retour sur la corniche",1.)
  if not hp:
   mode="dead"
   return
 var fast=(sprint and stamina>0. and axis.length()>.1)
 var top=4.35 if fast else 2.45
 if glide: top=4.93
 if wet and ground: top*=.44 if chapter==7 else .64
 if chapter==5 and fast: stamina=maxf(0.,stamina-5.8*dt)
 if dive_time>0.: top*=.16
 if attack_time>0.: top*=.31
 velocity=velocity.move_toward(d*top,dt*(6.8 if ground and chapter==6 else (21. if ground else 13.)))
 if glide or fast: stamina=maxf(0.,stamina-dt*(5. if glide else 10.))
 elif attack_time<=0.: stamina=minf(100.,stamina+dt*15.3)
 if stamina<=.01:
  sprint=false
  glide=false
  glider.visible=false
 var next=world.resolve(player+velocity*dt,.19)
 if chapter==2 and wet and ground and d.length()>.08:
  next.x+=sin(age*1.64)*.42*dt
 var base=world.floor_y(next.x,-next.z)
 if chapter==2 and dive_time<=0.: base=maxf(base,-.25)
 if ground:
  next.y=base
  if velocity.length()>.25:
   foot-=dt
   if foot<=0.:
    snd.fx("step")
    foot=.22 if fast else .315
 else:
  v_y-=dt*(4.4 if glide else 14.6)
  if glide:
   if chapter in [3,9] and next.y<base+1.23 and depth<1.: v_y=maxf(.61,v_y)
   else: v_y=maxf(-.69,v_y)
   extra_flight+=dt*velocity.length()
   if extra_flight>4.: flight_records=1
  else: extra_flight=0.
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
   if chapter==2 and wet: act="Swim"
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
  if mode=="dead":
   ui()
   return
  if task_type()=="fly" and glide and horizontal(player,goal())<1.6: interact()
  if task_type()=="jump" and not ground and horizontal(player,goal())<1.35: interact()
  foes(dt)
  hero.position=player
  for berry in berries:
   if berry.node.visible and horizontal(player,berry.p)<.81 and absf(berry.p.y-player.y)<1.25:
    resources+=1
    berry.node.visible=false
    snd.fx("collect")
    say("Baie de lune  ·  Soin dans le journal",1.2)
  var scores=progress()
  for i in 4:
   if not trials[i] and scores[i]>=[4,3,1,1][i]:
    trials[i]=true
    xp+=15
    say("Quête annexe terminée  ·  +15 XP",1.3)
  if player.z< -12. and not combat_hint and chapter==1:
   say("Attaque à courte portée  •  saute pour esquiver",2.5)
   combat_hint=true
  if chapter==1 and stage==2 and player.z< -50. and not next_hint:
   say("Deux touches sur Saut pour planer",2.8)
   next_hint=true
  if stage==0 and player.z< -9.: say("Touche Vue pour retrouver "+guide.name,.42)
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
 elif mode in ["victory","dialogue","home","settings","credits"]:
  world.living(player,dt)
  highlight.visible=false
 ui()
func map_uv(p):
 return Vector2((p.x+9.)/18.,(83.+p.z)/87.)
func progress():
 var found=0
 var killed=0
 for b in berries:
  if not b.node.visible: found+=1
 for e in enemies:
  if not e.boss and e.hp<=0: killed+=1
 return [found,killed,mini(1,crafted),flight_records]
func ui():
 var delta=waypoint()-player
 var dist=horizontal(player,waypoint())
 var label="Retrouve "+guide.name
 if stage==1: label=Lands[chapter-1][5][count]
 elif stage==2: label=guardian.name+("  ·  Forme %d/3"%phase if chapter==10 else "  ·  Brise la brume") if last_enemy>=0 else "Rejoins "+guardian.name
 elif stage>=3: label="Rallume le sanctuaire"
 if waypoint()!=goal(): label="Rejoins le pont" if count==1 else "Retraverse le pont"
 if horizontal(player,goal())<=2.24 and stage!=2:
  var verbs={"fly":"Saute et plane dans l’anneau","hit2":"Attaque le cristal  ·  %d/2"%hits,"hit3":"Attaque le cristal  ·  %d/3"%hits,"jump":"Saute vers la fleur","guard":"Défends le col" if enemies[1].hp>0 else "Agir  ·  Libère le col","dive":"Agir  ·  Plonger"}
  label=["Agir  ·  Parler à "+guide.name,verbs.get(task_type(),"Agir  ·  "+label),"","Agir  ·  Libère le sanctuaire","Sanctuaire restauré"][stage]
 var a=progress()
 var optional=["%d/4 · Cueillir quatre baies de lune"%mini(a[0],4),"%d/3 · Repousser les trois sentinelles"%a[1],"%d/1 · Fabriquer un élixir de soin"%a[2],"%d/1 · Planer sur quatre mètres"%a[3]]
 var state={"hp":hp,"stamina":int(stamina),"level":1+floori(xp/100.),"xp":xp%100,"mode":mode,"speaker":guide.name,"speech":story[mini(line,2)],"essence":count,"title":title,"chapter":chapter,"player_uv":map_uv(player),"goal_uv":map_uv(waypoint()),"air":"Replier" if glide else ("Planer" if not ground else "Saut"),"boss_hp":enemies.back().hp if last_enemy>=0 and stage==2 else -1,"sound":sound,"sprint":sprint,"objective":label,"distance":dist,"angle":atan2(delta.x,-delta.z)+yaw,"toast":notice if timer>0. else ""}
 state.merge({"optional":optional,"ending":ending,"slots":slots,"difficulty":["Détente","Aventure","Expert"][difficulty],"mission":[1,2+count,5,6,6][stage],"boss":guardian.name+("  ·  %d/3"%phase if chapter==10 else ""),"resources":resources})
 if updates and mode in ["settings","home"]: state.merge(updates.state())
 hud.sync(state)
func shot():
 snd.shutdown()
 for _i in 3: await RenderingServer.frame_post_draw
 get_viewport().get_texture().get_image().save_png("/tmp/game.png")
 get_tree().quit()
