extends SceneTree
# Test isolé avec vraies sauvegardes. Ne jamais le lancer avec --test.
# XDG_DATA_HOME="$PWD/work/qa-velumi" godot --headless --path game --script res://tests/recovery.gd
var g
var failures=0
var saved=[]

func _initialize():
 var data_home=OS.get_environment("XDG_DATA_HOME").simplify_path()
 var user_dir=ProjectSettings.globalize_path("user://").simplify_path()
 if not data_home.ends_with("/qa-velumi") or not user_dir.begins_with(data_home+"/"):
  printerr("Choisir un dossier XDG_DATA_HOME temporaire finissant par /qa-velumi")
  quit(2)
  return
 if "--test" in OS.get_cmdline_user_args() or "--snap" in OS.get_cmdline_user_args():
  printerr("Les sauvegardes sont désactivées en mode test ou capture")
  quit(2)
  return
 g=load("res://main.tscn").instantiate()
 root.add_child(g)
 call_deferred("run")

func check(ok,message):
 if not ok:
  printerr("RECOVERY FAIL ",message," slot ",g.slot," mode ",g.mode)
  failures+=1

func save_fixture(number):
 g.action("slot"+str(number))
 if g.mode=="game": g.action("pause")
 g.action("restart")
 check(g.mode=="game" and g.chapter==1 and g.slot==number,"Nouvelle partie")
 g.action("pause")
 var at=g.player
 for i in 8: g.step(.2)
 check(g.player==at,"Pause")
 if g.sound!=(number==2): g.action("audio")
 g.stage=1
 g.count=(number+1)%3
 g.xp=89+(number-1)*37
 g.hp=68-(number-1)*6
 g.resources=number+2
 g.enemies[number-1].hp=0
 g.berries[number].node.visible=false
 g.player=[g.world.at(-4.2,32.),g.world.at(1.,8.),g.world.at(1.,21.)][number-1]
 saved.append({"player":g.player,"xp":g.xp,"hp":g.hp,"count":g.count,"resources":g.resources})
 g.action("save")
 check(FileAccess.file_exists(g.save_name(number)),"Fichier absent")
 g.action("home")
 check(g.mode=="home" and g.slots[number-1]!="Nouvelle partie","Affichage de la partie")

func restore_fixture(number):
 var s=saved[number-1]
 g.action("slot"+str(number))
 check(g.mode=="game" and g.chapter==1 and g.slot==number,"Reprise depuis l'accueil")
 check(g.stage==1 and g.count==s.count and g.hp==s.hp and g.xp==s.xp,"Progression")
 check(g.sound==(number==2) and g.resources==s.resources,"Son et ressources")
 check(not g.berries[number].node.visible and not g.enemies[number-1].obj.visible,"Ennemis et baies")
 check(g.player.distance_to(s.player)<.001 and g.checkpoint.distance_to(s.player)<.001,"Refuge")
 if number==2:
  g.action("bag")
  g.action("craft")
  check(g.hp==100 and g.resources==s.resources-2 and g.crafted==1,"Soin")
  g.action("craft")
  check(g.resources==s.resources-2 and g.crafted==1,"Aucune dépense à vie pleine")
  g.action("resume")
 if number!=1:
  g.action("pause")
  g.action("home")

func run():
 await process_frame
 g.set_physics_process(false)
 check(g.mode=="home","Accueil initial")
 for number in [1,2,3]: save_fixture(number)
 for number in [3,2,1]: restore_fixture(number)
 if failures==0: print("SAVE RELOAD OK 3/3 & CRAFT OK")
 g.enter_region(1,false,true,8)
 g.hp=1
 g.stage=2
 g.count=3
 g.player=g.world.at(.01,132.05)
 g.invul=0.
 for j in 220:
  g.step(1./60.)
  if g.mode=="dead": break
 check(g.mode=="dead","Défaite face au gardien")
 g.action("retry")
 check(g.mode=="game" and g.hp==100 and g.player==g.checkpoint,"Retour au refuge")
 if failures==0: print("DEFEAT RETRY OK")
 g.enter_region(3,false,true,3)
 g.points=2
 g.action("bag")
 g.action("skills")
 g.action("upgrade1")
 g.action("bag")
 g.action("resume")
 g.player=g.sage.position
 g.action("interact")
 for i in 2: g.action("continue")
 g.action("choose_b")
 g.player=g.chests[0].p
 g.action("interact")
 g.action("pause")
 g.action("home")
 g.action("slot1")
 check(g.chapter==3 and g.sector==3 and g.blessing==2,"Choix")
 check(g.points==1 and g.skills[1]==1,"Talents")
 check(g.loot==1 and not g.chests[0].node.visible,"Coffre")
 if not failures: print("SKILLS CHOICE LOOT RELOAD OK")
 for i in [1,2,3]:
  var cfg=ConfigFile.new()
  var stage=[1,2,4][i-1]
  var fields={"chapter":[5,8,10][i-1],"format":1,"stage":stage,"seeds":2 if i==1 else 3,"xp":392*i,"hp":72,"resources":7,"sound":true,"checkpoint":Vector3(1.,0.,-37.),"mob3":45 if stage<4 else 0}
  for k in fields: cfg.set_value("game",k,fields[k])
  var path=g.save_name(i)
  cfg.save(path)
  var hashcode=FileAccess.get_sha256(path)
  g.select_slot(i)
  check(g.chapter==fields.chapter and g.stage==stage and g.xp==392*i and g.hp==72 and g.resources==7,"Reprise de la 0.2.0")
  check(g.sector==(1 if i==1 else 8),"Secteur affecté")
  if i==2: check(g.enemies.back().hp==roundi(g.enemies.back().maxhp*.45),"Vie du boss")
  if i==3: check(g.mode=="victory","Épilogue")
  g.persist(true)
  check(FileAccess.get_sha256(path+".v2.bak")==hashcode,"Copie de sécurité d’origine")
  var copy=ConfigFile.new()
  check(copy.load(path)==OK and copy.get_value("game","format",0)==2,"Conversion")
  g.select_slot(i)
  check(g.stage==stage and g.chapter==fields.chapter and g.xp==fields.xp,"Relecture après conversion")
 if not failures: print("MIGRATION V2 TO V3 AND BACKUP 3/3 OK")
 g.snd.shutdown()
 for i in 10:
  OS.delay_msec(20)
  await process_frame
 quit(2 if failures else 0)
