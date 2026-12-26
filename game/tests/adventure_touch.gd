extends SceneTree
# Portrait controller tests. Simulates screen gestures through the viewport.
var g
var failures:=0
var out=OS.get_environment("VELUMI_CAPTURE")
const L=preload("res://play/localization.gd")
func _initialize(): call_deferred("run")
func check(v:bool,msg:String):
 if not v:
  printerr("FAIL: ",msg)
  failures+=1
 else: print("OK: ",msg)
func shot(name:String):
 for i in 2: await RenderingServer.frame_post_draw
 if out!="": root.get_texture().get_image().save_png(out+"/"+name+".png")
func tap(id:String,mode:String):
 var h=g.hud
 if not h._buttons.has(id):
  check(false,"missing "+id)
  return
 var region=h._buttons[id]
 var p=h._origin+(region.get_center() if region is Rect2 else region[0])*h._zoom
 for down in [true,false]:
  var e=InputEventScreenTouch.new()
  e.index=4
  e.position=p
  e.pressed=down
  root.push_input(e,true)
 await RenderingServer.frame_post_draw
 check(g.mode==mode,id+" -> "+mode)
func pose(pos:Vector3):
 g.player=pos
 g.hero.position=pos
 g.hero.rotation.y=PI*.5
 g.yaw=-PI*.5
 g.hero.reset_physics_interpolation()
 g.update_camera(0.,true)
 g.ui()
func run():
 g=load("res://main.tscn").instantiate()
 root.add_child(g)
 g.set_physics_process(false)
 g.action("slot1")
 var a=g.adventure
 await physics_frame
 await physics_frame
 g.world.living(g.player,.01)
 await shot("01-start")
 await tap("bag","bag")
 await shot("02-journal")
 await tap("equipment","equipment")
 await shot("03-gear")
 await tap("bag","bag")
 await tap("resume","game")
 await tap("map","map")
 await shot("04-map")
 await tap("resume","game")
 await tap("pause","pause")
 await tap("settings","settings")
 await tap("vibration","settings")
 check(not g.vibration,"toggle off")
 await shot("05-settings")
 await tap("back_settings","pause")
 await tap("resume","game")
 a.coins=20
 pose(a.trader.position+Vector3.LEFT*1.04)
 await shot("06-trader")
 await tap("interact","trade")
 await shot("07-shop")
 await tap("buy1","trade")
 check(a.ranks[1]==1 and a.coins==8,"purchase via touch")
 await tap("resume","game")
 g.world.climate.set_time(76.)
 pose(a.cave+Vector3.LEFT*2.52)
 g.world.living(g.player,.016)
 await shot("08-cave")
 await tap("interact","seal")
 await shot("09-runes")
 for lang in ["es","en"]:
  L.language=lang
  g.ui()
  await shot("09-runes-"+lang)
 L.language="fr"
 for i in 3:
  await tap("rune"+str(a.key(i)),"seal" if i<2 else "game")
 await physics_frame
 await shot("10-open")
 for i in 58: g.move_axis(Vector2.UP,1./60.)
 pose(g.player)
 await shot("11-inside")
 await tap("interact","game")
 check(not a.treasure.visible,"take treasure")
 g.snd.shutdown()
 print("TOUCH ADVENTURE: ",failures," failures")
 quit(1 if failures else 0)
