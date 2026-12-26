extends SceneTree
# Exercise wet/dry slot relocation at capacity and through multiple shader wraps.
var failures:=0
func _initialize():
 call_deferred("run")
func check(test:bool,what:String):
 if not test:
  failures+=1
  printerr("FAIL: ",what)
func run():
 var w=preload("res://forest.gd").new()
 root.add_child(w)
 w.add_child(w.exploration)
 w.add_child(w.solidity)
 w.solidity.setup(w)
 w.add_child(w.surface_life)
 w.surface_life.setup(w)
 for i in 4:
  var m:=ShaderMaterial.new()
  m.shader=preload("res://nature/forest.gdshader")
  w.mats.append(m)
 var life=w.surface_life
 var plant:=Node3D.new()
 w.add_child(plant)
 plant.position=Vector3(0.,0.,-2.)
 var initial:=Basis(Vector3.UP,.76).scaled_local(Vector3(.83,.94,.83))
 plant.basis=initial
 life.register_plant(plant)
 life.update_actors([Vector3(.1,0.,-1.95),Vector3(-.2,0.,-2.)],.05)
 check(not plant.basis.is_equal_approx(initial),"Boundary contact across spatial bins")
 for j in 35: life.update_actors([Vector3(0.,0.,-10.)],.1)
 check(plant.basis.is_equal_approx(initial) and life.touched_plants.is_empty(),"Rest basis restored outside original bins")
 w.footfall(Vector3.ZERO,Vector3.FORWARD,true,false)
 life.update_actors([Vector3.ZERO],67.99)
 check(life.marks.size()==1,"Standard footprint lifetime")
 life.update_actors([Vector3.ZERO],.02)
 check(life.marks.is_empty(),"Normal print expiry")
 w.chapter=6
 w.footfall(Vector3.ZERO,Vector3.FORWARD,true,false)
 life.update_actors([Vector3.ZERO],99.99)
 check(life.marks.size()==1,"Snow footprint lifetime through 128-second wrap")
 life.update_actors([Vector3.ZERO],.02)
 check(life.marks.is_empty(),"Snow print expiry")
 for j in 2000:
  w.footfall(Vector3(0.,0.,-float(j%50)*.4),Vector3.FORWARD,j%2==0,j%8==0,j%5==1)
  life.update_actors([Vector3.ZERO],.139)
  if j%42==0:
   check(life.marks.size()==life.slots.size() and life.marks.size()==life.batch.visible_instance_count,"No slot holes")
   for m in life.marks:
    check(is_same(m,life.slots[m.slot]),"GPU slot follows each chronological entry")
    check(m.expires>life.clock,"No stale prints")
 life.update_actors([Vector3.ZERO],101.)
 check(life.marks.is_empty() and life.slots.is_empty() and life.batch.visible_instance_count==0,"All mixed marks expired")
 w.free()
 print("TRACE INTEGRITY: ",failures," failures")
 quit(0 if failures==0 else 1)
