extends SceneTree
# Partie continue, depuis l'accueil jusqu'à l'épilogue.
# godot --headless --path game --fixed-fps 60 --script res://tests/campaign.gd -- --test
# Les seules entrées de jeu sont les boutons et le joystick du HUD.
const CHAPTER_LIMIT=8100
const MAX_RETRIES=2
var g
var closing=false
var tick=0
var completed=0
var entered=0
var chapter_start=0
var last_transition=0
var retries=0
var deaths=0
var last_progress=""
var launched=false
var jump_start=-1
var bridge_out=false
var bridge_back=false
var desert_return=false
var seen={}
var glides=0

func _initialize():
 g=load("res://main.tscn").instantiate()
 g.testing=true
 root.add_child(g)
 g.testing=true

func _physics_process(_dt):
 if closing: return false
 tick+=1
 if tick-last_transition>CHAPTER_LIMIT:
  fail("Délai dépassé")
  return false
 if g.mode=="home":
  if not launched:
   launched=true
   g.action("slot1")
  elif tick>240:
   fail("Retour inattendu à l'accueil")
  return false
 if not is_instance_valid(g.hero): return false
 if g.mode=="victory":
  if g.chapter!=completed: chapter_won()
  elif tick-last_transition>240: fail("Passage au chapitre suivant bloqué")
  return false
 if g.chapter!=entered:
  if g.chapter!=completed+1:
   fail("Ordre des chapitres incorrect")
   return false
  entered=g.chapter
  chapter_start=tick
  last_transition=tick
  retries=0
  last_progress=""
  print("START ",entered," ",g.title," pos ",g.player)
 if g.mode=="dead":
  if retries>=MAX_RETRIES:
   fail("Deux reprises déjà utilisées")
   return false
  retries+=1
  deaths+=1
  g.hud.stick=Vector2.ZERO
  jump_start=-1
  print("RETRY ",entered," ",retries," at ",tick)
  g.action("retry")
  return false
 if g.mode=="dialogue":
  g.hud.stick=Vector2.ZERO
  g.action("continue")
  return false
 if g.mode!="game": return false
 if tick-chapter_start>CHAPTER_LIMIT:
  fail("Temps de parcours dépassé")
  return false
 walk()
 return false

func walk():
 var p=g.goal()
 var t=-g.player.z
 var d=g.horizontal(g.player,p)
 var task=g.task_type() if g.stage==1 else ""
 var progress="%d/%d/%d/%s"%[g.chapter,g.stage,g.count,task]
 if progress!=last_progress or tick%300==0:
  if progress!=last_progress:
   jump_start=-1
   last_progress=progress
   if task!="": seen[task]=int(seen.get(task,0))+1
  print(tick," ",progress," pos ",g.player," goal ",p," hp ",g.hp," boss ",g.enemies.back().hp)
 if g.chapter==1 and g.stage==1 and absf(t-32.)<.95:
  if g.count==1 and g.player.x< -3.4: bridge_out=true
  if g.count==2 and g.player.x> -1.65: bridge_back=true
 if g.chapter==5 and g.stage==1 and g.count==1 and t<16.: desert_return=true

 # Freiner avant l'objectif et conserver de l'endurance pour l'esquive.
 if g.sprint and (d<4.2 or g.stamina<34.):
  g.action("sprint")
 elif not g.sprint and g.ground and d>6. and g.stamina>=67. and g.stage!=2:
  g.action("sprint")
 g.hud.stick=Vector2.ZERO
 if g.stage>0 and defend(): return
 if task=="guard" and g.enemies[1].hp>0 and d<4.:
  steer(g.enemies[1].obj.position)
  return

 if g.stage!=2 and d<interaction_range(task):
  match task:
   "fly","jump":
    if g.ground:
     if g.stamina>=10.:
      g.action("jump")
      if not g.ground: jump_start=tick
    elif jump_start>=0 and tick-jump_start>=10:
     if task=="fly" and not g.glide:
      g.action("jump")
      if g.glide:
       glides+=1
       print("GLIDE ",g.chapter," ",g.count," at ",tick)
     if task=="jump" or g.glide: g.action("interact")
   "hit2","hit3":
    if g.hits>=int(task.right(1)): g.action("interact")
    elif g.attack_time<=0. and g.lock<=0.: g.action("attack")
   "take","dive","guard","":
    g.action("interact")
   _: fail("Épreuve inconnue "+str(task))
  return
 steer(route(p,t))

func interaction_range(task):
 if task=="dive": return .92
 if task in ["fly","jump","hit2","hit3"]: return 1.08
 return 1.52

func route(goal,t):
 # Au premier chapitre l'aller et le retour passent par le tablier du pont.
 if g.chapter==1 and g.stage==1:
  if g.count==1 and t<31.65:
   var ahead=minf(32.,t+1.9)
   return g.world.at(g.world.path(ahead),ahead)
  if g.count==2 and g.player.x< -1.42 and t<33.2:
   return g.world.at(-.95,32.)
 # Le cadran du désert impose de redescendre vers le sud au chapitre cinq.
 var gap=-goal.z-t
 if absf(gap)>2.35:
  var ahead=t+clampf(gap,-1.85,1.85)
  return g.world.at(g.world.path(ahead),ahead)
 return goal

func steer(destination):
 var v=(destination-g.player).rotated(Vector3.UP,-g.yaw)
 g.hud.stick=Vector2(v.x,v.z).normalized()

func defend():
 var contact=false
 for e in g.enemies:
  if e.hp<=0 or (e.boss and g.stage!=2): continue
  var d=g.horizontal(g.player,e.obj.position)
  var range_limit=(1.8 if g.chapter==1 else 2.4) if e.boss else 1.2
  if d<range_limit+.55 and e.wind>0. and e.wind<=.255 and g.ground and g.stamina>=8.:
   g.action("jump")
  if d>range_limit: continue
  contact=true
 if contact and g.attack_time<=0. and g.lock<=0. and g.stamina>=5.:
  g.action("attack")
 return contact

func chapter_won():
 g.hud.stick=Vector2.ZERO
 if g.chapter!=completed+1 or g.count!=3 or g.enemies.back().hp>0:
  fail("Victoire sans les trois épreuves et le gardien")
  return
 if g.chapter==1 and not (bridge_out and bridge_back):
  fail("Passage du pont incomplet")
  return
 if g.chapter==5 and not desert_return:
  fail("Détour par la dune du sud absent")
  return
 completed=g.chapter
 last_transition=tick
 print("WIN ",completed," frames ",tick-chapter_start," hp ",g.hp," xp ",g.xp," retries ",retries)
 if completed<10:
  g.action("next")
  return
 for task in ["take","fly","jump","dive","guard","hit2","hit3"]:
  if not seen.has(task):
   fail("Épreuve manquante "+task)
   return
 if glides<1:
  fail("La voile n'a jamais été déployée")
  return
 print("CAMPAIGN OK 10/10 frames ",tick," retries ",deaths," glides ",glides," tasks ",seen)
 finish(0)

func fail(reason):
 printerr("CAMPAIGN FAIL ",reason," tick ",tick," mode ",g.mode," chapter ",g.chapter,
  " stage ",g.stage," count ",g.count," pos ",g.player," hp ",g.hp," stamina ",g.stamina)
 if not g.enemies.is_empty():
  for e in g.enemies:
   if e.hp>0: printerr("Enemy ",e.obj.position," hp ",e.hp," d ",g.horizontal(g.player,e.obj.position))
 finish(2)

func finish(code):
 closing=true
 g.snd.shutdown()
 for i in 10:
  OS.delay_msec(17)
  await process_frame
 quit(code)
