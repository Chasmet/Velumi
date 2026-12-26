extends SceneTree
var failures:=0
var g
const L=preload("res://play/localization.gd")
func _initialize(): call_deferred("run")
func check(ok:bool,msg:String):
 if not ok:
  failures+=1
  printerr("FAIL: ",msg)
 else: print("OK: ",msg)
func place(p:Vector3):
 g.player=p
 g.hero.position=p
 g.velocity=Vector3.ZERO
 g.ground=true
 g.v_y=0.
 g.stamina=100.
 g.world.exploration.reset()
 g.hero.reset_physics_interpolation()
func run():
 g=load("res://main.tscn").instantiate()
 root.add_child(g)
 g.set_physics_process(false)
 g.testing=true
 g.mode="game"
 await physics_frame
 await physics_frame
 var ex=g.world.exploration
 print("SITE COUNT ",ex.sites.size()," / ",ex.climbs.size()," loot=",ex.loot_points.size())
 var new_sites=ex.climbs.filter(func(c):return not c.has("source"))
 check(new_sites.size()==2,"First sector procedural ladder + rock")
 for c in new_sites:
  print("SITE ",c)
  var p:Vector3=c.anchor+c.front*.38
  p.y=g.world.floor_y(p.x,-p.z)
  place(p)
  g.yaw=atan2(c.front.x,c.front.z)
  g.move_axis(Vector2(0,-1),1./60.)
  check(not ex.active.is_empty(),c.kind+" automatic directional grab")
  if ex.active.is_empty(): g.action("interact")
  check(not ex.active.is_empty(),c.kind+" grab via action")
  var start:Vector3=g.player
  for i in 200:
   if ex.active.is_empty(): break
   g.move_axis(Vector2(0,-1),1./60.)
  check(ex.active.is_empty() and g.ground and g.player.y>start.y+1.,c.kind+" reaches summit through climb")
  check(g.world.walk_height(g.player,g.player.y) > start.y+1.,c.kind+" summit native deck")
  var top:Vector3=g.player
  ex.cooldown=0.
  g.action("interact")
  check(not ex.active.is_empty(),c.kind+" summit descent")
  for i in 20: g.move_axis(Vector2(0,1),1./60.)
  check(g.player.y<top.y+.1,c.kind+" controlled descent")
  g.action("jump")
  check(ex.active.is_empty() and not g.ground,c.kind+" jump releases grip")
  for i in 100: g.move_axis(Vector2.ZERO,1./60.)
  check(g.ground,c.kind+" gravity lands")
 var house:Dictionary=ex.sites.filter(func(s):return s.kind=="house")[0]
 var entry:Vector3=ex.point(house,Vector3(0,0,1.72))
 var inside:Vector3=ex.point(house,Vector3(0,0,.15))
 entry.y=g.world.floor_y(entry.x,-entry.z)
 place(entry)
 var toward:Vector3=(inside-entry).normalized()
 g.yaw=atan2(-toward.x,-toward.z)
 for i in 44: g.move_axis(Vector2(0,-1),1./60.)
 print("HOUSE ENTRY ",g.player," expected ",inside)
 var local:Vector3=ex.basis(house).transposed()*(g.player-house.p)
 check(absf(local.x)<1.17 and absf(local.z)<1.11,"Walk through actual doorway")
 # Exact collision check across a wall and through the aperture.
 var center:Vector3=ex.point(house,Vector3(0,.04,0))
 var outside:Vector3=ex.point(house,Vector3(2.2,.04,0))
 var blocked:Vector3=g.world.sweep(center,outside,.19)
 check(blocked.distance_to(center)<1.20,"House side wall catches native capsule")
 var roof_fraction:float=g.world.solidity.vertical_fraction(center,2.,.19)
 check(roof_fraction<.9,"Roof underside blocks jump")
 var item:Dictionary=g.chests.filter(func(c):return c.has("kind") and c.kind=="house")[0]
 var before_xp:int=g.xp
 var before_loot:int=g.loot
 place(ex.point(house,Vector3(0,.025,-.30)))
 g.action("interact")
 check(not item.node.visible and g.xp==before_xp+35 and g.loot==before_loot+1,"House object grants reward")
 g.action("interact")
 check(g.loot==before_loot+1,"Collected object cannot be farmed")
 # Verify old save compatibility and persistence of newly collected items.
 g.testing=false
 g.SAVE="user://exploration_test.cfg"
 g.persist(true)
 g.reset(true)
 check(not item.node.visible and g.loot==before_loot+1,"House reward persists after reloading")
 g.testing=true
 # Placement QA across all 80 sectors, without allocating a full scene.
 var totals:Dictionary={}
 for ch in range(1,11):
  var houses=0
  var rocks=0
  for sec in range(1,9):
   var w=preload("res://forest.gd").new()
   w.chapter=ch
   w.sector=sec
   w.profile=(sec-1+3*(ch-1))%8
   if ch>1:
    w.zone=preload("res://biomes.gd").new()
    w.zone.w=w
    w.zone.ch=ch
   w.exploration.plan(w)
   for site in w.exploration.sites:
    if site.kind=="house": houses+=1
    else: rocks+=1
   w.exploration.free()
   w.surface_life.free()
   w.solidity.free()
   w.free()
  totals[ch]=[houses,rocks]
  check(houses>0 and rocks>0,"Chapter %d accessible sites"%ch)
 print("PLACEMENT ",totals)
 # Existing Play localization, all 720 imported Ogg resources and spoken lines.
 L.initialize(true)
 var num=0
 var untranslated=0
 var bad_audio=0
 for ch in range(1,11):
  for sec in range(1,9):
   g.chapter=ch
   g.sector=sec
   g.prepare_chapter_story()
   for i in 3:
    var fr=g.localized_speech(i,"fr")
    for lang in L.LANGS:
     var path="res://play/voices/%s/c%02d_s%02d_l%02d.ogg"%[lang,ch,sec,i+1]
     var stream=load(path)
     if not stream is AudioStream or stream.get_length()<=0.: bad_audio+=1
     if lang!="fr" and g.localized_speech(i,lang)==fr: untranslated+=1
     num+=1
 check(num==720 and bad_audio==0,"720 playable voice assets")
 check(untranslated==0,"All 240 dialogue lines translated in English and Spanish")
 g.chapter=1
 g.sector=1
 g.prepare_chapter_story()
 for lang in L.LANGS:
  g.snd.speak(lang,1,1,0)
  check(g.snd._speech.stream!=null and g.snd._forest.volume_db< -10.,lang+" voice and music ducking")
  g.snd.stop_speech()
 g.snd.shutdown()
 print("EXPLORATION QA: ",failures," failures")
 quit(0 if failures==0 else 1)
