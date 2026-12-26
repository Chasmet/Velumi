extends SceneTree
var failures:=0
func _initialize():
 call_deferred("run")
func check(test:bool,what:String):
 if not test:
  failures+=1
  printerr("FAIL: ",what)
 else: print("OK: ",what)
func run():
 var capture:=OS.get_environment("VELUMI_CAPTURE")
 var camera:=Camera3D.new()
 root.add_child(camera)
 camera.current=true
 var count:=0
 for chapter in range(1,11):
  var w=preload("res://forest.gd").new()
  w.chapter=chapter
  root.add_child(w)
  w.setup()
  await physics_frame
  var c=w.climate
  var p=w.at(w.path(1.),1.)
  camera.position=p+Vector3(0.,1.62,3.)
  camera.look_at(p+Vector3.UP*.82)
  check(c.time==0. and c.night<.1,"Aube au départ du chapitre %s"%chapter)
  var power:float=w.sun.light_energy
  var zenith:Color=c.sky.get_shader_parameter("zenith")
  c.set_time(210.)
  w.living(p,.01)
  check(c.night>.97 and w.sun.light_energy<power and w.sun.light_energy>.25 and c.sky.get_shader_parameter("zenith")!=zenith,"Nuit éclairée et ciel distinct %s"%chapter)
  c.set_time(300.)
  check(c.night<.1,"Retour du jour %s"%chapter)
  w.set_graphics_quality(2)
  if c.rain:
   var strongest:=0.
   var weakest:=1.
   var max_t:=0.
   for i in range(0,100,2):
    c.set_time(float(i))
    if c.storm>strongest:
     strongest=c.storm
     max_t=float(i)
    weakest=minf(weakest,c.storm)
   c.set_time(max_t)
   check(strongest-weakest>.55 and c.rain.visible and c.wetness>.68,"Pluie, vent et sol mouillé %s"%chapter)
   var rain_count:int=c.rain.multimesh.visible_instance_count
   w.set_graphics_quality(0)
   check(c.rain.multimesh.visible_instance_count<rain_count,"Moins de particules en mode économique %s"%chapter)
  else: check(is_zero_approx(c.wetness),"Pas de pluie hors climat %s"%chapter)
  if c.water: check(c.water.get_shader_parameter("rim")==c.sky.get_shader_parameter("horizon"),"Couleur du reflet %s"%chapter)
  w.set_graphics_quality(1)
  if not c.citizens.is_empty():
   count+=c.citizens.size()
   var citizen=c.citizens[0]
   w.living(citizen.home+Vector3.RIGHT,.016)
   check(citizen.obj.get_meta("anim").current_animation=="Wave","Salutation %s"%chapter)
   c.set_time(210.)
   w.living(citizen.home+Vector3.RIGHT*3.,.016)
   check(citizen.obj.get_meta("anim").current_animation=="Rest","Repos de nuit %s"%chapter)
  if chapter==1:
   var animal=w.roamers[0]
   c.set_time(0.)
   w.living(animal[0].position+Vector3.RIGHT,.016)
   check(animal[0].get_meta("anim").current_animation=="Run","L'animal s'écarte")
   check(c.contacts.visible_instance_count>0,"Ombres de contact sur le sol")
   w.set_graphics_quality(0)
   w.living(animal[0].position+Vector3.RIGHT,.016)
   check(c.contacts.visible_instance_count==0 and not c.shafts[0].visible,"Effets facultatifs désactivés")
   w.set_graphics_quality(2)
   w.sun.light_color=Color("f1acff")
   c.set_time(80.)
   check(c.base_light.is_equal_approx(Color("f1acff")),"Couleur du boss préservée")
   c.reset_light()
   check(c.base_light.is_equal_approx(c.start_light),"Éclairage restauré hors combat")
  if not capture.is_empty() and chapter in [1,2,6,8]:
   for instant in [0.,36.,210.]:
    c.set_time(instant)
    w.living(p,.016)
    for i in 3: await RenderingServer.frame_post_draw
    root.get_texture().get_image().save_png(capture+"/climate-%02d-%03d.png"%[chapter,instant])
  w.free()
  await process_frame
 check(count>=15,"Habitants rencontrés dans les dix premières zones (%s)"%count)
 print("CLIMATE: ",failures," failures")
 quit(0 if failures==0 else 1)
