extends Control
const L=preload("res://play/localization.gd")
var adventure=preload("res://adventure.gd").new()
var vibration=true
var combat=preload("res://combat.gd").new()
var world=preload("res://forest.gd").new()
var hud=preload("res://hud.gd").new()
var camera=Camera3D.new()
var view=SubViewport.new()
var hero
var hero_motion
var player=Vector3.ZERO
var yaw=0.
var pitch=.28
var scene_output:=TextureRect.new()
func _ready():
 # The scene follows the physical screen size; the HUD keeps its layout.
 physics_interpolation_mode=Node.PHYSICS_INTERPOLATION_MODE_OFF
 add_child(scene_output)
 scene_output.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
 scene_output.anchor_bottom=.6
 scene_output.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
 scene_output.stretch_mode=TextureRect.STRETCH_SCALE
 scene_output.mouse_filter=Control.MOUSE_FILTER_IGNORE
 scene_output.texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR
 var resolve:=ShaderMaterial.new()
 resolve.shader=preload("res://nature/scene_aa.gdshader")
 scene_output.material=resolve
 add_child(view)
 scene_output.texture=view.get_texture()
 view.render_target_update_mode=SubViewport.UPDATE_ALWAYS
 view.add_child(world)
 world.setup()
 world.add_child(camera)
 camera.current=true
 camera.physics_interpolation_mode=Node.PHYSICS_INTERPOLATION_MODE_ON
 camera.fov=59.
 camera.near=.042
 camera.far=56.
 combat.setup(self)
 init_game()
 load_graphics()
 scene_output.resized.connect(resize_scene)
 get_viewport().size_changed.connect(resize_scene)
 resize_scene.call_deferred()
var snd=preload("res://sound.gd").new()
var hp=100
var xp=0
var stamina=100.
var sound=true
var audio_generation=0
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
var left_foot=false
var quality=1
var combo=0
var age=0.
var glide=false
var nudge=0.
const Cast=preload("res://cast.gd")
const Lands=preload("res://chronicle.gd").AREAS
const UP=Vector3.UP
var SAVE="user://racines_v1.cfg"
var slots=["Nouvelle partie","Nouvelle partie","Nouvelle partie"]
var resume_slot=1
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
 L.initialize(testing or snap)
 if not testing:
  var audio_prefs=ConfigFile.new()
  if audio_prefs.load("user://velumi_audio.cfg")==OK:
   sound=audio_prefs.get_value("audio","enabled",true)
   audio_generation=audio_prefs.get_value("audio","generation",1)
 add_child(snd)
 snd.toggle(sound)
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
 var helper=JavaClassWrapper.wrap("com.sync30.velumi.preview49.UpdateInstaller")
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
 resume_slot=1
 var newest=-1
 for i in 3:
  var cfg=ConfigFile.new()
  slots[i]=L.t("Nouvelle partie")
  if not testing and cfg.load(save_name(i+1))==OK:
   var ch=clampi(cfg.get_value("game","chapter",1),1,10)
   var sec=clampi(cfg.get_value("game","sector",8 if cfg.get_value("game","stage",0)>=2 else 1),1,8)
   slots[i]=L.t("Chapitre %d · Secteur %d/8")%[ch,sec]
   if ch==10 and cfg.get_value("game","stage",0)==4: slots[i]=L.t("Épilogue  ·  Elyr sauvé")
   var changed=FileAccess.get_modified_time(save_name(i+1))
   if changed>newest or (changed==newest and slot==i+1):
    newest=changed
    resume_slot=i+1
const Tales=preload("res://dialogues.gd").TALES
var fx=preload("res://fx.gd").new()
var sector=1
var sector_name=""
var task_names=[]
var kinds=[]
var chests=[]
var points=0
var skills=[0,0,0]
var blessing=0
var tactic=0
var elapsed=0.
var best_times={}
var next_ch=1
var next_sec=1
var loading=0.
var route=[]
var saved_kills=0
var loot=0
var narrative=""
var talents_awarded=0
func enter_region(ch,restore=false,keep=false,sec=1):
 snd.stop_speech()
 var fresh=not keep and not restore
 var time:float=world.climate.time if keep else 0.
 if ch!=chapter or sec!=sector:
  world.remove_child(camera)
  view.remove_child(world)
  world.free()
  chapter=ch
  sector=sec
  world=preload("res://forest.gd").new()
  world.chapter=chapter
  world.sector=sector
  view.add_child(world)
  world.setup()
  world.add_child(camera)
  camera.current=true
  build_cast()
  apply_graphics()
 world.climate.set_time(time)
 if fresh:
  adventure.clear_progress()
  var prefs=ConfigFile.new()
  sound=prefs.get_value("audio","enabled",true) if not testing and prefs.load("user://velumi_audio.cfg")==OK else true
  skills=[0,0,0]
  xp=0
  points=0
  resources=0
  blessing=0
  tactic=0
  best_times={}
  loot=0
  saved_kills=0
  talents_awarded=0
 if keep and sec==1:
  blessing=0
  tactic=0
 reset(restore)
 if keep: persist()
 if mode=="game" and restore: say("Partie reprise",1.3)
 ui()
func travel(ch,sec):
 next_ch=ch
 next_sec=sec
 mode="transition"
 loading=.42
 hud.stick=Vector2.ZERO
 ui()
func select_slot(number):
 slot=number
 SAVE=save_name(slot)
 var cfg=ConfigFile.new()
 var exists=not testing and cfg.load(SAVE)==OK
 var ch=clampi(cfg.get_value("game","chapter",1),1,10)
 var sec=clampi(cfg.get_value("game","sector",8 if cfg.get_value("game","stage",0)>=2 else 1),1,8)
 if exists and cfg.get_value("game","format",1)==1 and not FileAccess.file_exists(SAVE+".v2.bak"):
  if DirAccess.copy_absolute(ProjectSettings.globalize_path(SAVE),ProjectSettings.globalize_path(SAVE+".v2.bak"))!=OK:
   say("Sauvegarde de sécurité impossible. Vérifie l’espace libre.")
   return
 enter_region(ch,exists,false,sec)
 if not exists: persist()
func task_type():
 if stage==1 and count<3: return kinds[count]
 return ""
func has_boss():
 return sector in [4,8]
func bridge():
 return chapter==1 and sector==1
func prepare_chapter_story():
 var land=Lands[chapter-1]
 title=L.t(land[0])
 ending=L.t(land[4])
 guide=Cast.GUIDES[chapter-1] if sector in [1,3,5,7] else Cast.ALLIES[chapter-1]
 guardian=Cast.MINIS[chapter-1] if sector==4 else Cast.BOSSES[chapter-1]
 foe=Cast.FOES[chapter-1]
 var element=land[8]
 if sector==1:
  sector_name=L.t("Le sentier des ")+L.t(element)
  story=[land[1],land[2],land[3]]
  task_names=land[5]
  kinds=land[6]
  return
 var tale=Tales[chapter-1][sector-2]
 sector_name=L.t(tale[0])
 story=[tale[1],tale[2]]
 var local=["jump","dive","fly","hit2","take","jump","jump","hit3","fly","hit3"][chapter-1]
 match sector:
  2:
   story.append("Frappe deux fois le lien qui me retient. Je te suivrai. La sentinelle bloque encore le passage vers le refuge.")
   task_names=["Brise les liens","Vaincs la sentinelle","Rejoins le refuge"]
   kinds=["hit2","guard","escort"]
  3:
   story.append("Pour le reste de cette région, préfères-tu des frappes plus fortes ou une protection contre les coups ?")
   task_names=["Éveille le prisme","Accorde le second","Scelle le dernier"]
   kinds=["hit2",local if chapter%2==0 else "hit3","hit3" if chapter%2==0 else "hit2"]
  4:
   story.append("Récupère la clé du guet. Une fois les deux sceaux ouverts, "+guardian.name+" viendra à ta rencontre.")
   task_names=["Trouve la clé","Force le premier sceau",L.t("Éveille ")+guardian.name]
   kinds=["key","guard",local]
  5:
   story.append("Pour cette traversée, je peux masquer tes pas ou doubler l’expérience gagnée au combat. À toi de choisir.")
   update_orders()
  6:
   story.append("Dès que tu pars, le temps compte. Atteins les trois repères en moins de 50 secondes pour le bonus. Tu peux aussi aller à ton rythme.")
   task_names=["Plane dans l’anneau","Saute vers la balise","Passe la ligne en vol"]
   kinds=["fly","jump","fly"]
  7:
   story.append("Neutralise les patrouilles aux trois postes. Une fois chaque poste dégagé, utilise Agir pour allumer son feu.")
   task_names=["Délivre l’avant-poste","Défends la tour","Libère le dernier feu"]
   kinds=["guard","guard","guard"]
  8:
   story.append("Libère les trois verrous. Saute quand le cercle rouge se resserre. Garde des baies pour le combat contre "+guardian.name+".")
   task_names=["Dissipe la brume","Brise le verrou","Ouvre le sanctuaire"]
   kinds=[local,"guard","hit3" if chapter%2==1 else "fly"]
func localized_speech(index:int,locale:String="")->String:
 var source:String=story[clampi(index,0,story.size()-1)]
 if index==2 and sector==4:
  return L.t("Récupère la clé du guet. Une fois les deux sceaux ouverts, ",locale)+guardian.name+L.t(" viendra à ta rencontre.",locale)
 if index==2 and sector==8:
  return L.t("Libère les trois verrous. Saute quand le cercle rouge se resserre. Garde des baies pour le combat contre ",locale)+guardian.name+"."
 return L.t(source,locale)
func play_speech():
 if mode=="dialogue" and line<story.size(): snd.speak(L.voice_language,chapter,sector,line)
 else: snd.stop_speech()
func update_orders():
 if tactic==2:
  task_names=["Défie les éclaireurs","Brise leur bannière","Défie la garde"]
  kinds=["guard","hit3","guard"]
 else:
  task_names=["Dérobe le message","Vole la clé","Dépose le secret"]
  kinds=["letter","key","take"]
var faces:Array=[]
func expression(actor,target,speaker):
 var rigs=actor.find_children("*","Skeleton3D",true,false)
 if rigs.is_empty(): return
 var face=preload("res://expression.gd").new()
 rigs[0].add_child(face)
 face.setup(rigs[0],target,snd,speaker)
 faces.append(face)
func build_cast():
 seeds.clear()
 berries.clear()
 enemies.clear()
 chests.clear()
 route.clear()
 region_light=world.climate.base_energy
 snd.region(chapter)
 prepare_chapter_story()
 hero=world.prop("Veloluni",world.at(0.,0.),1.,PI,"Idle_Breathing")
 hero.physics_interpolation_mode=Node.PHYSICS_INTERPOLATION_MODE_ON
 preload("res://outfit.gd").new().dress(hero)
 var rigs=hero.find_children("*","Skeleton3D",true,false)
 if not rigs.is_empty():
  hero_motion=preload("res://hero_motion.gd").new()
  rigs[0].add_child(hero_motion)
  hero_motion.setup(rigs[0],hero,12345 if testing else 0)
  var ik=preload("res://foot_ik.gd").new()
  rigs[0].add_child(ik)
  ik.setup(world,hero,rigs[0])
  hero.set_meta("foot_ik",ik)
 glider=preload("res://glider.gd").new()
 hero.add_child(glider)
 glider.visible=false
 sage=world.prop(guide.code,world.at(1.02 if bridge() else world.path(6.65)+.59,6.65),guide.size,-.25,guide.idle)
 Cast.align_body(sage,guide.code)
 faces.clear()
 expression(sage,hero,true)
 if sector!=2: world.block(sage.position,.245,1.3)
 altar=world.at(0.,145.)
 if sector==8:
  world.block(altar,.86,2.4)
 else:
  for side in [-1,1]:
   world.prop("A007",altar+Vector3(side*1.41,.03,0.),2.3)
   world.glint(altar+Vector3(side*1.41,.6,0.),Vector2.ONE*1.8,"ffc971",.7)
  for rad in [1.32,1.42]:
   var gate=ring(altar,rad,"62e5cb" if rad<1.4 else "fce3a2")
   gate.rotation.x=PI*.5
   gate.position.y+=1.02
   gate.visible=true
  world.glint(altar+UP*1.1,Vector2.ONE*3.25,"69ffec",.47)
 var ts=[25.,68.,107.]
 if bridge(): ts=[19.5,32.,107.]
 elif chapter==5 and sector==1: ts=[48.,25.,107.]
 elif chapter!=2:
  ts=[[25.,68.,107.],[17.,54.,112.],[28.,63.,99.],[36.,72.,101.],[22.,59.,109.],[31.,71.,113.],[25.,68.,107.],[26.,61.,103.]][sector-1]
 for i in 3:
  var t=ts[i]
  var p=world.at(world.path(t)+.37*cos(t),t)
  if bridge() and i<2: p=world.at(1.82,19.5) if i==0 else world.at(-5.84,32.)
  var item={"letter":"A018","key":"A023","guard":"A007","hit2":"A027","hit3":"A027","jump":"A036"}.get(kinds[i],"A036" if chapter in [1,7] else "A026")
  var obj=world.prop(item,p+UP*.6,1.24 if item!="A023" else 2.3)
  if kinds[i]=="fly":
   var hoop=ring(p,1.21,"ffca5b")
   hoop.rotation.x=PI*.5
   hoop.position.y=p.y+1.23
   hoop.visible=true
   obj.set_meta("gate",hoop)
  world.glint(Vector3.ZERO,Vector2.ONE*1.52,"70ffcf",.67,false,obj)
  seeds.append({"pos":p,"node":obj,"ring":ring(p,.58,"6be6b2")})
 for t in [10.,21.,38.,48.,64.,77.,88.,99.,115.,125.,139.]:
  var p=world.at(world.path(t)+(.67 if int(t)%2==0 else -.72),t)
  var ob=world.prop("A034",p,1.77)
  world.glint(Vector3.ZERO,Vector2.ONE*.56,"ff98cb",.43,false,ob)
  berries.append({"p":p,"node":ob})
 for t in [41.+(chapter+sector)%6,90.+(chapter+sector*2)%6]:
  var side=-1. if t<60. else 1.
  var p=world.at(world.path(t)+side*1.65,t)
  p=world.resolve(p,.51)
  p=world.at(p.x,-p.z)
  var ob=world.prop("A001",p,1.6,-side*.82)
  world.glint(UP*.57,Vector2.ONE*1.5,"ffd363",.64,false,ob)
  chests.append({"p":p,"node":ob})
 for site in world.exploration.loot_points:
  var p:Vector3=site.p
  var ob=world.prop("A026" if site.kind!="house" else "A018",p+UP*.19,.92)
  world.glint(UP*.20,Vector2.ONE*.85,"ffd363",.55,false,ob)
  chests.append({"p":p,"node":ob,"kind":site.kind,"site":site.site})
 for t in range(0,146,3): route.append(map_uv(world.at(world.path(t),t)))
 for i in 3:
  var t=ts[i]
  if bridge() and i==1: t=36.
  var home=world.at(world.path(t)-.44,t+.44)
  spawn_enemy(home,i,false)
  if sector==7 or (sector>=4 and i==1):
   spawn_enemy(world.at(world.path(t)+.73,t+1.7),i,false,1)
 for t in ([13.,44.,81.,122.] if sector!=1 else [14.,47.,86.,120.]):
  if chapter==5 and sector==1 and t==47.: continue
  spawn_enemy(world.at(world.path(t)+.32,t),-1,false,2)
 if has_boss(): spawn_enemy(world.at(0.,133.),-1,true)
 highlight=world.prop("A026",Vector3.ZERO,.71)
 world.glint(Vector3.ZERO,Vector2.ONE*1.35,"ffe187",.87,false,highlight)
 var diamond=highlight.find_children("*","MeshInstance3D",true,false)[0]
 diamond.material_override=world.flat("ffdf70",true)
 shadow=blob()
 adventure.build(self)
func spawn_enemy(p,post,boss=false,variant=0):
 var i=enemies.size()
 var species=foe
 if (i+sector)%3!=1:
  species=Cast.EXTRA[(chapter*3+sector+(i%3)*5)%Cast.EXTRA.size()]
 if boss: species=guardian
 var mob=world.prop(species.code,p,species.size,0.,species.idle,32.)
 Cast.align_body(mob,species.code)
 if mob.has_meta("anim"):
  world.distant.append([mob.get_meta("anim"),p.z,33.])
  mob.get_meta("anim").active=absf(p.z)<33.
 var role=0 if boss else ((i+sector+variant)%3 if chapter>1 or sector>1 else (1 if i==2 else 0))
 var warn=ring(p,boss_range() if boss else (1.38 if role==1 else 1.24),"ff543b")
 var health=(114+chapter*6 if sector==4 else 136+chapter*7) if boss else 70+chapter*3+(14 if variant==1 else 0)
 enemies.append({"obj":mob,"home":p,"data":species,"post":post,"role":role,"boss":boss,"maxhp":health,"hp":health,"time":.1,"wind":0.,"ring":warn,"stun":0.,"hit":0.,"aim":p,"dash":0.,"dir":Vector3.ZERO})
func boss_range():
 return 2.24 if chapter==1 or sector==4 else 2.96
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
 checkpoint=world.at(0.,0.)
 mode="game"
 var cfg=ConfigFile.new()
 next_hint=false
 combat_hint=false
 world.climate.reset_light()
 timer=0.
 elapsed=0.
 trials=[false,false,false,false]
 crafted=0
 phase=1
 hits=0
 flight_records=0
 extra_flight=0.
 guiding=false
 last_enemy=-1
 line=0
 lava_clock=0.
 nudge=0.
 combo=0
 var legacy=false
 if restore and cfg.load(SAVE)==OK:
  adventure.read(cfg)
  world.climate.set_time(cfg.get_value("game","sun_time",0.))
  legacy=cfg.get_value("game","format",1)==1
  var audio_prefs=ConfigFile.new()
  # A global preference in Settings supersedes the older slot overrides.
  sound=cfg.get_value("game","sound",true)
  if cfg.get_value("game","audio_generation",0)<audio_generation and audio_prefs.load("user://velumi_audio.cfg")==OK:
   sound=audio_prefs.get_value("audio","enabled",true)
  stage=clampi(cfg.get_value("game","stage",0),0,4)
  count=clampi(cfg.get_value("game","seeds",0),0,3)
  xp=cfg.get_value("game","xp",0)
  crafted=cfg.get_value("game","crafted",0)
  resources=cfg.get_value("game","resources",0)
  phase=cfg.get_value("game","phase",1)
  flight_records=cfg.get_value("game","flight_records",0)
  trials=cfg.get_value("game","trials",trials)
  points=cfg.get_value("game","points",mini(15,chapter-1))
  skills=cfg.get_value("game","skills",[0,0,0])
  talents_awarded=cfg.get_value("game","awards",points)
  best_times=cfg.get_value("game","best",{})
  blessing=cfg.get_value("game","blessing",0)
  tactic=cfg.get_value("game","tactic",0)
  elapsed=cfg.get_value("game","elapsed",0.)
  saved_kills=cfg.get_value("game","kills",0)
  loot=cfg.get_value("game","loot",0)
  hits=cfg.get_value("game","hits",0)
  if stage==1 and count>=3: stage=2 if has_boss() else 3
  if legacy:
   if stage>=2:
    var t=122. if stage==2 else 142.
    checkpoint=world.at(world.path(t),t)
   elif stage==1:
    checkpoint=world.at(world.path(8.),8.) if count==0 else seeds[count-1].pos
  else:
   checkpoint=cfg.get_value("game","checkpoint",checkpoint)
   if cfg.get_value("game","exploration_v",0)==0: checkpoint=world.exploration.migrate_checkpoint(checkpoint)
  if stage==4:
   mode="victory"
   world.sun.light_energy=region_light*1.22
 adventure.refresh()
 world.exploration.traversal.restore_sector()
 if restore and not cfg.has_section("adventure"):
  # A 0.5.4 checkpoint can coincide with a new wall or the trader.
  var offset=checkpoint-adventure.cave
  if absf(offset.x)<2.06 and absf(offset.z)<2.19:
   checkpoint=world.at(1.70,-checkpoint.z)
  if checkpoint.distance_to(adventure.trader.position)<.49:
   checkpoint=world.at(world.path(-checkpoint.z),-checkpoint.z)
 if sector==5: update_orders()
 for i in enemies.size():
  var e=enemies[i]
  var initial=0 if (stage>=3 and e.boss) or (e.post>=0 and e.post<count) else e.maxhp
  if legacy:
   var idx=3 if e.boss else e.post
   e.hp=roundi(e.maxhp*clampf(cfg.get_value("game","mob"+str(idx),100 if initial else 0)/100.,0.,1.)) if idx>=0 else initial
   if e.boss and stage==2: e.hp=maxi(e.hp,1)
  else: e.hp=int(cfg.get_value("game","mob"+str(i),initial))
  e.obj.visible=e.hp>0
  e.obj.get_meta("anim").active=e.hp>0 and absf(checkpoint.z-e.home.z)<33.
  if e.has("fall_tween") and e.fall_tween.is_valid(): e.fall_tween.kill()
  e.obj.rotation.z=0.
  e.obj.position=e.home
  e.ring.visible=false
  e.stun=0.
  e.time=.45
  e.wind=0.
  e.dash=0.
 for i in berries.size(): berries[i].node.visible=cfg.get_value("game","berry"+str(i),true)
 for i in chests.size(): chests[i].node.visible=cfg.get_value("game","chest"+str(i),true)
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
 hero.reset_physics_interpolation()
 update_camera(.1,true)
 ui()
func escorting():
 return sector==2 and stage==1 and count>=1
func set_guide():
 if escorting():
  sage.position=world.at(player.x+.79,-player.z-.78)
 elif sector==2 and stage>=3:
  sage.position=seeds[2].pos+Vector3.RIGHT
 else:
  sage.position=world.at(1.02 if bridge() else world.path(6.65)+.59,6.65)
 sage.rotation.y=-.25
 world.play(sage,guide.idle)
func escort(dt):
 if not escorting(): return
 var offset=player-sage.position
 offset.y=0.
 var length=offset.length()
 if length>6.:
  set_guide()
 elif length>1.45:
  var ahead=sage.position+offset.normalized()*minf(length-1.42,dt*(3.28 if length<2.8 else 5.34))
  ahead=world.navigate(sage.position,ahead,.19)
  sage.position=world.at(ahead.x,-ahead.z)
  sage.rotation.y=lerp_angle(sage.rotation.y,atan2(offset.x,offset.z),minf(1.,dt*7.))
  world.play(sage,guide.walk)
 else: world.play(sage,guide.idle)
func respawn():
 combat.reset()
 world.exploration.reset()
 snd.stop_speech()
 player=checkpoint
 set_guide()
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
  if e.has("fall_tween") and e.fall_tween.is_valid(): e.fall_tween.kill()
  e.obj.rotation.z=0.
  e.obj.position=e.home
  e.obj.visible=e.hp>0
  e.wind=0.
  e.dash=0.
  e.echo=false
  e.stun=0.
  if e.hp>0: world.play(e.obj,e.data.idle)
  e.ring.visible=false
  e.time=.7
 hero_motion.reset()
 world.play(hero,"Idle_Breathing")
 hero.reset_physics_interpolation()
func persist(manual=false):
 if testing or snap or mode in ["home","transition","credits","settings"]: return
 var cfg=ConfigFile.new()
 var cp=player if manual and ground else checkpoint
 var fields={"chapter":chapter,"sector":sector,"resources":resources,"trials":trials,"crafted":crafted,"phase":phase,"flight_records":flight_records,"format":2,"exploration_v":1,"checkpoint":cp,"hp":hp if manual else 100,"xp":xp,"stage":stage,"seeds":count,"sound":sound,"skills":skills,"points":points,"awards":talents_awarded,"tactic":tactic,"blessing":blessing,"best":best_times,"elapsed":elapsed,"loot":loot,"kills":saved_kills,"hits":hits}
 for i in enemies.size(): fields["mob"+str(i)]=enemies[i].hp
 for i in berries.size(): fields["berry"+str(i)]=berries[i].node.visible
 for i in chests.size(): fields["chest"+str(i)]=chests[i].node.visible
 for k in fields: cfg.set_value("game",k,fields[k])
 cfg.set_value("game","sun_time",world.climate.time)
 cfg.set_value("game","audio_generation",audio_generation)
 adventure.write(cfg)
 var ok=cfg.save(SAVE+".tmp")==OK
 if ok: ok=DirAccess.rename_absolute(ProjectSettings.globalize_path(SAVE+".tmp"),ProjectSettings.globalize_path(SAVE))==OK
 if ok and manual: checkpoint=cp
 if not ok: say("Échec de la sauvegarde",2.)
 elif manual:
  say("Partie sauvegardée",2.)
  snd.fx("save")
func _notification(what):
 if what==NOTIFICATION_APPLICATION_RESUMED and not waiting_install.is_empty():
  waiting_install=""
  if updates: updates.set_install_status("Touche Installer pour poursuivre après autorisation.")
 if what==NOTIFICATION_WM_GO_BACK_REQUEST or what==NOTIFICATION_WM_CLOSE_REQUEST:
  if what==NOTIFICATION_WM_CLOSE_REQUEST:
   if mode in ["game","pause","map","bag","skills","equipment","trade","seal"]: persist(true)
   snd.shutdown()
   await get_tree().create_timer(.12).timeout
   get_tree().quit()
  elif mode=="settings": action("back_settings")
  elif mode=="credits": action("home")
  elif mode=="game": action("pause")
  elif mode in ["pause","bag","map","skills"]: action("resume")
 elif what==NOTIFICATION_APPLICATION_PAUSED and mode=="game" and hero:
  persist(true)
  action("pause")
func _input(e):
 if not e is InputEventKey or not e.pressed or e.echo: return
 var k=e.keycode
 if k==KEY_ESCAPE:
  action("pause" if mode=="game" else "resume")
 elif mode in ["trade","seal"] and k in [KEY_1,KEY_2,KEY_3]:
  action(("buy" if mode=="trade" else "rune")+str(k-KEY_1))
 elif mode=="dialogue" and k in [KEY_1,KEY_2,KEY_SPACE,KEY_E,KEY_ENTER]: action("choose_a" if k==KEY_1 else ("choose_b" if k==KEY_2 else "continue"))
 elif k==KEY_ENTER and mode in ["dead","victory"]: action("retry" if mode=="dead" else ("next" if chapter<10 else "home"))
 elif k in [KEY_M,KEY_B,KEY_I] and mode in ["map","bag"]: action("resume")
 else:
  var bindings={KEY_E:"interact",KEY_F:"attack",KEY_J:"attack",KEY_SPACE:"jump",KEY_C:"center",KEY_M:"map",KEY_B:"bag",KEY_I:"bag",KEY_P:"pause",KEY_SHIFT:"sprint",KEY_R:"defend"}
  if bindings.has(k): action(bindings[k])
func look(delta):
 if mode!="game": return
 yaw-=delta.x*.005
 pitch=clampf(pitch+delta.y*.0035,-.05,.82)
func say(msg,duration=2.):
 notice=L.t(msg)
 timer=duration
func guard():
 if task_type()!="guard": return null
 for e in enemies:
  if e.post==count and e.hp>0: return e
 return null
func goal():
 if stage==0: return sage.position
 if stage==1:
  var sentry=guard()
  if sentry: return sentry.obj.position
  return seeds[count].pos
 if stage==2: return enemies.back().obj.position
 return altar
func waypoint():
 if bridge() and stage==1 and count==1 and -player.z<30.7 and player.x> -3.1:
  return world.at(-1.21,32.)
 if bridge() and stage==1 and count==2 and player.x< -2.35 and -player.z<34.:
  return world.at(-1.22,32.)
 return goal()
func point_at_goal():
 var d=waypoint()-player
 if absf(d.z)>9.:
  var t=-player.z-signf(d.z)*6.5
  d=world.at(world.path(t),t)-player
 if d.length()>.3:
  yaw=atan2(-d.x,-d.z)
  pitch=.227
  update_camera(0.,true)
func choices():
 if mode!="dialogue" or line!=story.size()-1: return []
 if sector==3: return ["Force  +5","Protection  20 %"]
 if sector==5: return ["Pas feutrés","Combat  ·  XP ×2"]
 return []
func speak(id):
 var choice=choices()
 if choice.size()==2:
  if id=="continue": return
  var pick=1 if id=="choose_a" else 2
  if sector==3:
   blessing=pick
   narrative="Chaque frappe gagne 5 points" if pick==1 else "Dégâts reçus réduits de 20 %"
  else:
   tactic=pick
   update_orders()
   narrative="Évite les patrouilles en restant à distance" if pick==1 else "Expérience doublée au combat"
 elif id!="continue": return
 line+=1
 snd.fx("talk")
 if line>=story.size():
  stage=1
  mode="game"
  xp+=15
  checkpoint=world.at(player.x,-player.z)
  persist()
  world.play(sage,guide.idle)
  point_at_goal()
  say(narrative if choice.size()==2 else ("Le chrono démarre !" if sector==6 else "Suis le losange doré"),2.)
 play_speech()
func chest_in_reach():
 for c in chests:
  if c.node.visible and horizontal(player,c.p)<2.06 and absf(player.y-c.p.y)<1.9 and world.exploration.can_collect(c,player): return c
 return null
func open_chest(c):
 c.node.visible=false
 adventure.coins+=6
 if c.get("kind","") in ["roof","rock"]: adventure.event(self,"summit")
 elif not c.has("kind"): adventure.event(self,"chest")
 loot+=1
 resources+=2
 xp+=35
 hp=mini(100,hp+22)
 snd.fx("save")
 fx.burst(world,c.p+UP*.5,Color("ffce79"),22)
 persist(true)
 say("Objet découvert  ·  +35 XP  ·  2 baies  ·  +22 vie" if c.has("kind") else "Coffre  ·  +35 XP  ·  2 baies  ·  +22 vie",2.)
func award():
 if talents_awarded<15:
  talents_awarded+=1
  points+=1
  say("Point de talent gagné  ·  Journal > Talents",3.1)
func action(id):
 if mode!="game":
  if mode in ["equipment","trade","seal"] or id=="equipment":
   adventure.command(self,id)
   ui()
   return
  match id:
   "skills":
    if mode=="bag": mode="skills"
   "bag":
    if mode=="skills": mode="bag"
   "upgrade0","upgrade1","upgrade2":
    var index=int(id.right(1))
    if mode=="skills" and points>0 and skills[index]<5:
     skills[index]+=1
     points-=1
     snd.fx("collect")
     persist(true)
   "home":
    if mode=="pause": persist(true)
    read_slots()
    mode="home"
   "continue_saved":
    if mode=="home": select_slot(resume_slot)
   "slot1","slot2","slot3":
    if mode=="home": select_slot(int(id.right(1)))
   "credits": mode="credits"
   "difficulty": difficulty=(difficulty+1)%3
   "difficulty_prev": difficulty=(difficulty+2)%3
   "next":
    if mode=="victory" and chapter<10: travel(chapter+1,1)
   "craft":
    if mode=="bag" and hp<100 and resources>=2:
     resources-=2
     hp=mini(100,hp+45)
     crafted+=1
     adventure.event(self,"craft")
     snd.fx("collect")
     say("Élixir préparé  ·  +45 vie")
   "settings":
    previous_menu=mode
    mode="settings"
   "back_settings": mode=previous_menu
   "language":
    if mode=="settings":
     L.cycle()
     prepare_chapter_story()
     read_slots()
   "voice_language":
    if mode=="settings": L.cycle(true)
   "vibration":
    if mode=="settings":
     vibration=not vibration
     if vibration: combat.haptic(32)
     save_options()
   "graphics":
    quality=(quality+1)%3
    apply_graphics()
    view.render_target_update_mode=SubViewport.UPDATE_ONCE
    save_options()
   "toggle_update","check_update","install_update","cancel_update":
    if updates: updates.act(id)
   "resume":
    if mode in ["bag","pause","map","skills"]:
     mode="game"
     timer=0.
   "audio":
    sound=not sound
    snd.toggle(sound)
    if not testing and mode=="settings":
     audio_generation+=1
     var audio_prefs=ConfigFile.new()
     audio_prefs.set_value("audio","generation",audio_generation)
     audio_prefs.set_value("audio","enabled",sound)
     audio_prefs.save("user://velumi_audio.cfg")
    persist(true)
   "save": persist(true)
   "retry":
    if mode=="dead":
     mode="game"
     respawn()
     point_at_goal()
     say("Retour au dernier refuge")
   "replay":
    if mode=="victory" and chapter==10:
     travel(1,1)
   "restart":
    if mode in ["pause","victory"]:
     enter_region(1,false)
     say("Une nouvelle aventure commence")
     persist()
   "continue","choose_a","choose_b":
    if mode=="dialogue": speak(id)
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
  "defend": combat.defend()
  "jump":
   if world.exploration.traversal.jump(self): return
   if not world.exploration.active.is_empty():
    world.exploration.release(self,true)
    world.play(hero,"Jump",false)
   elif ground and stamina>=7.:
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
 if not world.exploration.active.is_empty():
  world.exploration.toggle_auto()
  return
 var find=chest_in_reach()
 if find and find.has("kind"):
  open_chest(find)
  return
 var climb=world.exploration.candidate(player,Vector3.ZERO,true)
 if not climb.is_empty() and stamina>4.:
  world.exploration.grab(self,climb,true)
  return
 if adventure.interact(self,adventure.context(self)): return
 if world.exploration.traversal.interact(self): return
 if horizontal(goal(),player)>2.24 or (world.exploration.reserved(player) and absf(goal().y-player.y)>1.65):
  var c=chest_in_reach()
  if c:
   open_chest(c)
   return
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
  play_speech()
 elif stage==1:
  var kind=task_type()
  if kind=="dive":
   if world.depth(player.x,-player.z)<.25:
    say("Entre dans le bassin pour plonger")
    return
   dive_time=1.12
  if kind=="escort" and horizontal(sage.position,player)>3.6:
   say(L.t("Attends ")+guide.name)
   return
  if kind=="guard" and guard():
   say("Bats la sentinelle du poste")
   return
  if kind.begins_with("hit") and hits<int(kind.right(1)):
   say(L.t("Frappe le cristal  ·  %d/%d")%[hits,int(kind.right(1))])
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
  if sector==2 and count==1: set_guide()
  if count==3:
   stage=2 if has_boss() else 3
   if sector==6:
    best_times[chapter]=minf(elapsed,best_times.get(chapter,INF))
    if elapsed<=50.: xp+=80
  checkpoint=world.at(player.x,-player.z)
  persist()
  say(L.t("Épreuve réussie  •  %d / 3")%count,1.35)
  if sector==6 and count==3: say(L.t("Course  ·  %.1f s   •   Record %.1f s")%[elapsed,best_times[chapter]]+("   +80 XP" if elapsed<=50. else ""),3.)
  if sector==2 and count==1: say(guide.name+" t’accompagne jusqu’au refuge",2.4)
  if sector==2 and count==3: say(guide.name+" est à l’abri !",2.4)
  fx.burst(world,seed.pos+UP*.6,Color("98ffda"))
  point_at_goal()
 elif stage==2: say(L.t("Frappe %s pour briser la brume")%guardian.name)
 elif stage==3:
  if sector<8:
   xp+=35
   snd.fx("save")
   travel(chapter,sector+1)
   return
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
 var tw=obj.create_tween()
 tw.tween_property(obj,"scale",Vector3(k,.12,k),.31).set_trans(Tween.TRANS_SINE)
 tw.tween_callback(obj.queue_free)
func strike():
 combo=(combo+1)%3
 attack_time=.39 if combo else .49
 lock=attack_time-.04
 world.exploration.traversal.strike(self)
 combat.noise()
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
  else: say(L.t("Résonance  ·  %d / %s")%[hits,task_type().right(1)],.65)
 var closest=2.88
 var target=null
 for e in enemies:
  var d=horizontal(player,e.obj.position)
  if e.hp<=0 or (e.boss and stage!=2): continue
  if not combat.reflected.is_empty() and e.obj==combat.reflected.obj and d<6.4 and combat.sight(player,e.obj.position):
   target=e
   break
  if absf(player.y-e.obj.position.y)<(2.35 if e.boss else 1.3) and d<closest and d<(boss_range()-.1 if e.boss else 1.49) and combat.sight(player,e.obj.position):
   closest=d
   target=e
 if target:
  var delta=target.obj.position-player
  hero.rotation.y=atan2(delta.x,delta.z)
  var power=((13 if not combo else 10) if target.boss else (39 if not combo else 33))
  power+=skills[0]*2+(5 if blessing==1 else 0)+mini(5,floori(xp/1600.))
  if target.boss and sector==8 and chapter==5 and target.obj.position.y<world.floor_y(target.obj.position.x,-target.obj.position.z)-.2:
   say("Attends que Sablune ressorte",.5)
   return
  power+=adventure.attack_bonus()+combat.counter_bonus(target)
  target.hp=maxi(0,target.hp-roundi(power*[1.45,1.,.79][difficulty]))
  if not target.hp and target.boss and sector==8 and chapter==10 and phase<3:
   phase+=1
   target.hp=target.maxhp
   target.rage=false
   target.cycle=0
   target.wind=0.
   combat.hide_warning(target)
   target.dash=0.
   target.obj.position=target.home+Vector3((1. if phase==2 else -1.)*1.6,0.,0.)
   target.stun=.85
   hp=mini(100,hp+40)
   stamina=100.
   world.play(target.obj,guardian.hurt,false)
   world.sun.light_color=Color("f1acff") if phase==2 else Color("ffc954")
   point_at_goal()
   say(L.t("Umbrelith  ·  Forme %d / 3")%phase,1.35)
   persist()
   return
  target.hit=.16
  snd.fx("hit")
  pulse(target.obj.position+UP*.44,"ffdb7b",1.3)
  if not target.hp:
   combat.hide_warning(target)
   target.dash=0.
   target.wind=0.
   if testing:
    target.obj.visible=false
   else:
    # Preserve the defeat logic; short visual fall before the existing magic burst.
    var defeated:Node3D=target.obj
    var fall=defeated.create_tween()
    target["fall_tween"]=fall
    fall.tween_property(defeated,"rotation:z",-.72 if combo%2 else .72,.26).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
    fall.tween_callback(func(): defeated.visible=false)
   saved_kills+=1
   adventure.on_kill(self,target.boss)
   fx.burst(world,target.obj.position+UP*.65,Color("ffcc81"),19)
   var reward=24 if tactic==2 and sector==5 else 12
   xp+=100 if target.boss else reward
   hp=mini(100,hp+12)
   if target.boss:
    stage=3
    checkpoint=world.at(player.x,-player.z)
    say(L.t("%s est libre !")%guardian.name)
    award()
    snd.fx("collect")
    point_at_goal()
    persist()
   else: say("%s  •  +%d XP"%[target.data.name,reward],1.)
  elif not target.boss and target.wind<=0.:
   target.stun=maxf(target.stun,.22)
   world.play(target.obj,target.data.hurt,false,1.4)
 fx.slash(world,player+UP*.43,hero.rotation.y,combo,Color("abffe3" if target else "fce19d"))
func hurt(amount,attacker:Dictionary={})->bool:
 if mode!="game" or player.y-world.floor_y(player.x,-player.z)>.39: return false
 if not attacker.is_empty() and not combat.sight(attacker.obj.position,player): return false
 if combat.block(attacker) or invul>0.: return false
 var factor=[.5,1.,1.32][difficulty]*(1.-.08*skills[2])*(.8 if blessing==2 else 1.)
 hp=maxi(0,hp-maxi(1,roundi(amount*factor)-adventure.armor()))
 invul=1.03
 nudge=.105
 snd.fx("hurt")
 combat.haptic(42)
 lock=.24
 world.play(hero,"Hurt",false,1.34)
 if not hp:
  mode="dead"
  snd.fx("over")
 return true
func foes(dt):
 last_enemy=-1
 var nearest=9.
 for i in enemies.size():
  var e=enemies[i]
  var a=e.obj
  if e.hp<=0 or (e.boss and stage!=2) or (not e.boss and stage==0): continue
  var delta=player-a.position
  delta.y=0.
  var d=delta.length()
  if d>16.:
   if e.wind>0.:
    e.wind=0.
    combat.hide_warning(e)
   e.alert=0.
   continue
  var in_range=combat.sense(e,d,dt)
  if in_range and (d<nearest or e.boss):
   last_enemy=i
   nearest=0. if e.boss else d
  e.time=maxf(0.,e.time-dt)
  e.stun=maxf(0.,e.stun-dt)
  e.hit=maxf(0.,e.hit-dt)
  combat.enrage(e)
  var limit=(1.03 if chapter==1 or sector==4 else 1.54) if e.boss else .52
  if e.boss and chapter==5 and sector==8 and e.wind<=0.:
   a.position.y=world.floor_y(a.position.x,-a.position.z)-maxf(0.,sin(age*2.35)-.5)*1.3
  if e.dash>0.:
   var dst=a.position+e.dir*minf(e.dash,dt*9.6)
   dst=world.sweep(a.position,dst,.26 if not e.boss else .48)
   a.position=world.at(dst.x,-dst.z)
   e.dash=maxf(0.,e.dash-dt*9.6)
   if horizontal(player,a.position)<1.: hurt(22 if e.boss else 17,e)
   continue
  if d<limit and d>.01 and player.y<a.position.y+1. and not combat.dodging() and world.exploration.active.is_empty():
   var sep=(limit-d)*delta.normalized()
   player=world.sweep(player,player+sep,.19)
  if e.stun>0.: continue
  if e.wind>0.:
   if e.boss and e.pattern==combat.AREA and chapter in [3,9] and e.wind>.39: a.position=world.sweep(a.position,a.position+delta.normalized()*.76*dt,.48)
   e.wind-=dt
   combat.show_warning(e)
   if e.wind<=0.:
    combat.hide_warning(e)
    var reach=combat.warning_range(e)
    world.play(a,e.data.attack,false,1.8)
    e.time=(1.66-.18*(phase-1)-(.22 if e.rage else 0.)) if e.boss else 1.55
    e.stun=.56
    if e.pattern==combat.VOLLEY:
     if combat.sight(a.position,e.aim):
      fx.beam(world,a.position+UP*.74,e.aim+UP*.24,Color("d896ff"))
      fx.burst(world,e.aim+UP*.17,Color("e587ff"))
      if horizontal(player,e.aim)<reach: hurt(21 if e.boss else 15,e)
    elif e.pattern==combat.RUSH:
     var dir=e.aim-a.position
     dir.y=0.
     e.dash=clampf(dir.length()+.46,.3,4.35)
     e.dir=dir.normalized()
    else:
     pulse(a.position+UP*.09,"ff7755",reach/.56)
     if e.boss and chapter in [4,8] and not e.echo:
      e.time=.03
      e.echo=true
     else: e.echo=false
     if d<reach and hurt(26 if e.boss else 13,e):
      if e.boss and chapter in [3,7,9] and ground:
       player=world.sweep(player,player+delta.normalized()*1.04,.2)
   continue
  var dv=(e.memory if in_range else e.home)-a.position
  dv.y=0.
  if dv.length()>.12: a.rotation.y=lerp_angle(a.rotation.y,atan2(dv.x,dv.z),minf(dt*6.,1.))
  var distance=[boss_range()*.9 if e.boss else 1.116,5.7,3.8][combat.pattern(e)]
  var ready=in_range and combat.may_attack(e,d)
  if ready and d<distance and e.time<=0.:
   combat.begin(e)
  elif dv.length()>(distance*.68 if ready else .18):
   var radius=.48 if e.boss else .26
   var speed=(1.46 if e.rage else 1.22) if e.boss else 1.58
   var next=a.position+combat.plan(e,dv,radius,dt)*speed*dt
   next=world.navigate(a.position,next,radius)
   a.position=world.at(next.x,-next.z)
   world.play(a,e.data.walk)
  else: world.play(a,e.data.idle)
func controls():
 var v=hud.stick
 if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_Z) or Input.is_key_pressed(KEY_UP): v.y-=1.
 if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN): v.y+=1.
 if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT): v.x+=1.
 if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_Q) or Input.is_key_pressed(KEY_LEFT): v.x-=1.
 return v.limit_length(1.)
func move_axis(axis,dt):
 var start:Vector3=player
 var was_ground:bool=ground
 var old_yaw:float=hero.rotation.y
 var d=Vector3(axis.x,0.,axis.y).rotated(UP,yaw)
 if world.exploration.step(self,axis,d,dt):
  hero_motion.interrupt(dt)
  return
 var depth=world.depth(player.x,-player.z)
 var on_deck:bool=player.y>world.floor_y(player.x,-player.z)+.095 and absf(world.walk_height(player,player.y,.10)-player.y)<.13
 var wet=not on_deck and ((chapter==1 and player.y<world.ridge(-player.z)-.22) or (chapter in [2,7] and depth>.17))
 lava_clock=maxf(0.,lava_clock-dt)
 dive_time=maxf(0.,dive_time-dt)
 if ground and not wet and (depth<.1 or on_deck): last_solid=player
 if chapter in [8,9] and depth>(.26 if chapter==8 else 1.2) and ground and not on_deck and lava_clock<=0.:
  hp=maxi(0,hp-(12 if chapter==8 else 18))
  player=last_solid.lerp(world.at(world.path(-last_solid.z),-last_solid.z),.59)
  hero.position=player
  hero.reset_physics_interpolation()
  update_camera(0.,true)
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
 if combat.dodging(): velocity=combat.dodge_velocity()
 else: velocity=velocity.move_toward(d*top,dt*(6.8 if ground and chapter==6 else (21. if ground else 13.)))
 if glide or fast: stamina=maxf(0.,stamina-dt*(5. if glide else adventure.sprint_cost()))
 elif attack_time<=0.: stamina=minf(100.,stamina+dt*15.3*(1.+.15*skills[1]))
 if stamina<=.01:
  sprint=false
  glide=false
  glider.visible=false
 var next=world.sweep(player,player+velocity*dt,.19)
 next=world.exploration.traversal.resolve(self,next,dt)
 if chapter==2 and wet and ground and d.length()>.08:
  next=world.sweep(next,next+Vector3.RIGHT*sin(age*1.64)*.42*dt,.19)
 var base=world.walk_height(next,player.y,.36 if ground else .06)
 if chapter==2 and dive_time<=0.: base=maxf(base,-.25)
 if ground and player.y-base>.43:
  ground=false
  v_y=0.
 if ground:
  next.y=base
  if velocity.length()>.25 and Vector2(next.x-player.x,next.z-player.z).length()>.012:
   foot-=dt
   if foot<=0.:
    snd.footstep(chapter,wet)
    left_foot=not left_foot
    world.footfall(next,next-player,left_foot,wet)
    foot=hero_motion.step_interval()
 else:
  v_y-=dt*(4.4 if glide else 14.6)
  if glide:
   if chapter in [3,9] and next.y<base+1.23 and depth<1.: v_y=maxf(.61,v_y)
   else: v_y=maxf(-.69,v_y)
   extra_flight+=dt*velocity.length()
   if extra_flight>4.: flight_records=1
  else: extra_flight=0.
  var dy:float=v_y*dt
  if dy>0.:
   var f:float=world.solidity.vertical_fraction(player,dy,.19)
   dy*=f
   if f<.999: v_y=0.
  next.y+=dy
  if next.y<=base:
   ground=true
   glider.visible=false
   glide=false
   next.y=base
   v_y=0.
   snd.footstep(chapter,wet)
   if Vector2(next.x-player.x,next.z-player.z).length()>.02:
    world.footfall(next,next-player,left_foot,wet)
 player=next
 if lock<=0.:
  if velocity.length()>.16:
   hero.rotation.y=lerp_angle(hero.rotation.y,atan2(velocity.x,velocity.z),minf(1.,dt*13.))
 var travel:=Vector2(player.x-start.x,player.z-start.z).length()
 hero_motion.drive(self,axis,travel,angle_difference(old_yaw,hero.rotation.y),wet,not was_ground and ground,dt)
 hero.position=player
 if hero.has_meta("foot_ik"):
  hero.get_meta("foot_ik").plant_enabled=ground and not wet and not testing and hero_motion.gesture!="sit"
 if hero.has_meta("cape_material"):
  hero.get_meta("cape_material").set_shader_parameter("motion",clampf(velocity.length()/4.35,0.,1.) if not glide else 1.)
 shadow.position=Vector3(player.x,base+.029,player.z)
 shadow.visible=not wet
 shadow.scale=Vector3.ONE*maxf(.42,1.-.23*(player.y-base))
 shadow.rotation.x=atan((world.ground(player.x,-player.z+.12)-world.ground(player.x,-player.z-.12))/.24)
 shadow.rotation.z=atan((world.ground(player.x+.12,-player.z)-world.ground(player.x-.12,-player.z))/.24)
 world.exploration.traversal.finish(self,dt)
func save_options():
 if testing or snap: return
 var prefs=ConfigFile.new()
 prefs.set_value("video","quality",quality)
 prefs.set_value("controls","vibration",vibration)
 prefs.save("user://graphics.cfg")
func load_graphics():
 var prefs=ConfigFile.new()
 if not testing and prefs.load("user://graphics.cfg")==OK:
  vibration=prefs.get_value("controls","vibration",true)
  quality=clampi(int(prefs.get_value("video","quality",1)),0,2)
 apply_graphics()
# Measure sustained frame cost, never scale the controls, and keep Ultra native.
var pacing=preload("res://pacing.gd").new()
var camera_ray:=PhysicsRayQueryParameters3D.new()
func _process(delta):
 if testing: return
 if mode!="game":
  pacing.pause()
  return
 if pacing.feed(delta): view.scaling_3d_scale=pacing.scale_value
func resize_scene():
 if scene_output.size.x<1. or scene_output.size.y<1.: return
 var logical:=scene_output.size
 var screen_size:=logical*get_viewport().get_final_transform().get_scale()
 var next:Vector2i=pacing.target_size(screen_size)
 if view.size==next: return
 view.size=next
 pacing.pause()
 if mode!="game" and mode!="home": view.render_target_update_mode=SubViewport.UPDATE_ONCE
func apply_graphics():
 pacing.configure(quality)
 resize_scene()
 view.scaling_3d_scale=pacing.scale_value
 view.mesh_lod_threshold=[1.8,1.25,1.][quality]
 # Geometry AA stays on in every mode. A low-cost directional resolve also
 # treats high-contrast shader and texture edges after the 3D scene is rendered.
 view.msaa_3d=Viewport.MSAA_4X if quality==2 else Viewport.MSAA_2X
 view.screen_space_aa=Viewport.SCREEN_SPACE_AA_DISABLED
 view.texture_mipmap_bias=[.35,.20,.10][quality]
 scene_output.material.set_shader_parameter("strength",[.88,.78,.62][quality])
 camera.far=[52.,65.,79.][quality]
 world.set_graphics_quality(quality)
 world.sun.directional_shadow_max_distance=[14.,23.,31.][quality]
 world.sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if quality<2 else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
 world.sun.directional_shadow_blend_splits=true
func update_camera(dt,warp=false):
 var back=Vector3.BACK.rotated(UP,yaw)
 var aim=player+UP*.91
 var length=3.12 if not glide else 3.94
 var d=back*cos(pitch)+UP*sin(pitch)
 for b in world.nearby(aim.z):
  var delta=Vector3(b.x-aim.x,0.,b.y-aim.z)
  var along=delta.dot(back)
  if along<.1 or along>length+1.55: continue
  if b.w<aim.y+along*sin(pitch)-.13: continue
  var perp=delta.length_squared()-along*along
  var r=b.z+.19
  if perp<r*r:
   length=minf(length,maxf(.91,(along-sqrt(r*r-perp))/maxf(.46,cos(pitch))))
 # A ray prevents the camera clipping the actual solid GLB surfaces.
 if world.is_inside_tree() and not testing:
  camera_ray.from=aim
  camera_ray.to=aim+d*length
  camera_ray.collision_mask=14
  var hit=world.get_world_3d().direct_space_state.intersect_ray(camera_ray)
  if not hit.is_empty(): length=minf(length,maxf(.53,aim.distance_to(hit.position)-.16))
 var p=aim+d*length
 p.y=maxf(p.y,world.ground(p.x,-p.z)+.37)
 camera.position=p if warp else camera.position.lerp(p,1.-exp(-dt*17.))
 if nudge>0.:
  camera.position+=Vector3(sin(age*117.),cos(age*94.),0.)*nudge
  nudge=maxf(0.,nudge-dt*.72)
 if camera.position.distance_to(aim)>.03: camera.look_at(aim)
 if warp: camera.reset_physics_interpolation()
func _physics_process(dt):
 if not hero: return

 step(dt)
func step(dt):
 if mode=="transition":
  loading-=dt
  if loading<=0.: enter_region(next_ch,false,true,next_sec)
  return
 timer=maxf(0.,timer-dt)
 if mode=="game":
  age+=dt
  if stage==1: elapsed+=dt
  attack_time=maxf(0.,attack_time-dt)
  invul=maxf(0.,invul-dt)
  lock=maxf(0.,lock-dt)
  combat.tick(dt)
  var prev:Vector3=player
  move_axis(controls(),dt)
  adventure.tick(self,prev,dt)
  if mode=="dead":
   ui()
   return
  if task_type()=="fly" and glide and horizontal(player,goal())<1.6: interact()
  if task_type()=="jump" and not ground and horizontal(player,goal())<1.35: interact()
  escort(dt)
  foes(dt)
  if mode=="dead":
   ui()
   return
  hero.position=player
  for berry in berries:
   if berry.node.visible and horizontal(player,berry.p)<.81 and absf(berry.p.y-player.y)<1.25:
    resources+=1
    adventure.event(self,"berry")
    berry.node.visible=false
    snd.fx("collect")
    say("Baie de lune  ·  Soin dans le journal",1.2)
  var scores=progress()
  for i in 4:
   if not trials[i] and scores[i]>=[4,3,1,1][i]:
    trials[i]=true
    xp+=15
    say("Quête annexe terminée  ·  +15 XP",1.3)
  if player.z< -12. and not combat_hint and bridge():
   say("Parade à l’arrêt · Esquive en mouvement",2.5)
   combat_hint=true
  if bridge() and stage==1 and player.z< -50. and not next_hint:
   say("Deux touches sur Saut pour planer",2.8)
   next_hint=true
  if stage==0 and player.z< -9. and adventure.context(self)=="" and world.exploration.active.is_empty() and not world.exploration.reserved(player) and world.exploration.prompt(player).is_empty(): say(L.t("Touche Vue pour retrouver ")+guide.name,.42)
  var marker=waypoint()
  highlight.visible=stage!=2 and horizontal(marker,player)<21.
  var detour=marker!=goal()
  if guiding and not detour: point_at_goal()
  guiding=detour
  highlight.position=marker+UP*((1.855 if stage==0 else ((3.98 if sector==8 else 2.81) if stage==3 else 1.22))+.081*sin(age*2.9))
  highlight.rotation.y=age*1.35
  for i in seeds.size():
   var s=seeds[i]
   s.ring.visible=stage==1 and i==count
   s.node.position=s.pos+UP*((.34 if kinds[i]=="dive" else .62)+.086*sin(2.42*age))
   s.node.rotation.y=age
  world.moving_actors=[]
  for e in enemies:
   if e.hp>0 and e.obj.visible: world.moving_actors.append(e.obj.position)
  if escorting(): world.moving_actors.append(sage.position)
  world.living(player,dt)
  update_camera(dt)
 elif mode in ["victory","dialogue"]:
  if mode=="dialogue": hero_motion.dialogue(dt,sage.position)
  world.living(player,dt)
  highlight.visible=false
 ui()
func map_uv(p):
 return Vector2((p.x+9.)/18.,(149.+p.z)/153.)
func progress():
 var found=0
 var killed=0
 for b in berries:
  if not b.node.visible: found+=1
 for e in enemies:
  if not e.boss and e.hp<=0: killed+=1
 return [found,killed,mini(1,crafted),flight_records]
var last_screen=""
func ui():
 var marker=waypoint()
 var target=goal()
 var delta=marker-player
 var dist=horizontal(player,marker)
 var label=L.t("Retrouve ")+guide.name
 if stage==1: label=L.t(task_names[count])
 elif stage==2: label=guardian.name+(L.t("  ·  Forme %d/3")%phase if chapter==10 and sector==8 else L.t("  ·  Brise la brume")) if last_enemy>=0 else L.t("Rejoins ")+guardian.name
 elif stage>=3: label="Rallume le sanctuaire" if sector==8 else "Franchis le passage"
 if marker!=target: label=L.t("Rejoins le pont" if count==1 else "Retraverse le pont")
 if horizontal(player,target)<=2.24 and stage!=2:
  var verbs={"fly":"Saute et plane dans l’anneau","hit2":L.t("Attaque  ·  %d/2")%hits,"hit3":L.t("Attaque  ·  %d/3")%hits,"jump":"Saute vers la lueur","guard":"Attaque la sentinelle" if guard() else "Agir  ·  Libère le poste","dive":"Agir  ·  Plonger"}
  label=[L.t("Agir  ·  Parler à ")+guide.name,L.t(verbs.get(task_type(),L.t("Agir  ·  ")+L.t(label))),"",L.t("Agir  ·  ")+L.t(label),L.t("Sanctuaire restauré")][stage]
 elif chest_in_reach(): label=L.t("Agir  ·  Ouvre le coffre")
 var nearby_item=chest_in_reach()
 if nearby_item and nearby_item.has("kind"): label=L.t("Agir · Récupérer l’objet")
 var climb_prompt=world.exploration.prompt(player)
 var primary:bool=climb_prompt.begins_with("Nage ·") and (horizontal(player,target)<=2.24 or nearby_item!=null)
 var ctx=adventure.context(self)
 if not climb_prompt.is_empty() and not primary:
  label=L.t(climb_prompt)
  dist=-1.
 elif nearby_item and nearby_item.has("kind"): dist=-1.
 if ctx!="":
  label=L.t({"trade":"Atelier · Acheter un équipement","seal":"Grotte · Briser le sceau","relic":"Grotte · Prendre la relique"}[ctx])
  dist=-1.
 if stage==1 and sector==6: label+="  ·  %d s"%int(elapsed)
 var name_shown=""
 var percent=-1
 if last_enemy>=0 and last_enemy<enemies.size():
  var e=enemies[last_enemy]
  if e.hp>0:
   name_shown=e.data.name
   percent=ceili(100.*e.hp/e.maxhp)
 var state={"hp":hp,"stamina":int(stamina),"level":1+floori(xp/100.),"xp":xp%100,
  "mode":mode,"interact_label":L.t(world.exploration.button_label(player)),"air":"Lâcher" if not world.exploration.active.is_empty() else ("Replier" if glide else ("Planer" if not ground else "Saut")),
  "boss_hp":percent,"boss":name_shown,"sprint":sprint,"objective":label,"distance":dist,
  "angle":atan2(delta.x,-delta.z)+yaw,"toast":notice if timer>0. else "",
  "sector":sector,"sector_name":sector_name,"subgoal":mini(count+1,3),"points":points}
 state.defense=combat.label()
 state.ready=combat.cooldown<=0. and stamina>=(12. if state.defense=="Esquive" else 8.)
 state.counter=combat.counter>0.
 if ctx!="": state.interact_label=L.t({"trade":"Marchand","seal":"Sceau","relic":"Prendre"}[ctx])
 elif primary or (nearby_item and nearby_item.has("kind")): state.interact_label=L.t("Agir")
 if last_screen!=mode:
  last_screen=mode
  for face in faces: face.talking=mode=="dialogue"
  if mode=="home": view.render_target_update_mode=SubViewport.UPDATE_DISABLED
  elif mode in ["game","victory","dialogue"]: view.render_target_update_mode=SubViewport.UPDATE_ALWAYS
  else: view.render_target_update_mode=SubViewport.UPDATE_ONCE
 if mode=="game":
  hud.sync(state)
  return
 var a=progress()
 var optional=[L.t("%d/4 · Cueillir quatre baies de lune")%mini(a[0],4),L.t("%d/3 · Repousser trois sentinelles")%mini(a[1],3),L.t("%d/1 · Fabriquer un élixir de soin")%a[2],L.t("%d/1 · Planer sur quatre mètres")%a[3]]
 state.merge({"speaker":guide.name,"speech":localized_speech(mini(line,story.size()-1)),"essence":count,
  "title":title,"chapter":chapter,"player_uv":map_uv(player),"goal_uv":map_uv(marker),
  "sound":sound,"optional":optional,"ending":ending,"slots":slots,"resume_slot":resume_slot,
  "difficulty":["Détente","Aventure","Expert"][difficulty],"mission":[1,2+count,5,6,6][stage],
  "resources":resources,"choices":choices(),"skills":skills.duplicate(),"route":route})
 if mode=="victory":
  state.results=L.t("%d adversaires vaincus   ·   %d coffres ouverts")%[saved_kills,loot]
 if mode=="transition":
  state.chapter=next_ch
  state.sector=next_sec
  state.title=L.t(Lands[next_ch-1][0])
  state.sector_name=L.t(Tales[next_ch-1][next_sec-2][0]) if next_sec>1 else L.t("Le sentier des ")+L.t(Lands[next_ch-1][8])
 if mode=="map":
  state.opponents=[]
  state.chests=[]
  for e in enemies:
   if e.hp>0: state.opponents.append(map_uv(e.obj.position))
  for c in chests:
   if c.node.visible: state.chests.append(map_uv(c.p))
 if mode in ["equipment","trade","seal","bag","map"]: state.adventure=adventure.panel(self)
 state["vibration"]=vibration
 state["language"]=L.language
 state["voice_language"]=L.voice_language
 state["graphics"]=["Économique","Élevé","Ultra"][quality]
 if updates and mode in ["settings","home"]: state.merge(updates.state())
 hud.sync(state)
func shot():
 snd.shutdown()
 for _i in 3: await RenderingServer.frame_post_draw
 get_viewport().get_texture().get_image().save_png("/tmp/game.png")
 get_tree().quit()

