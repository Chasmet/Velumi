extends RefCounted
## Local interactions share the hero's normal sweep and terrain heights.
## Decorations are added after the seeded environment, leaving its RNG intact.
var w:Node3D
var items:Array[Dictionary]=[]
var splinters:Array[Dictionary]=[]
var drawer:Dictionary={}
var door:Dictionary={}
var crouched:=false
var swimming:=false
var diving:=false
var sliding:=false
var pushing:=false
var vault:Dictionary={}
var slip:=Vector3.ZERO
var breath:=0.
var float_y:=-.25
var door_delay:=0.
var bark:Material
var lumber:Material
var gold:Material
const UP=Vector3.UP

func build(world:Node3D)->void:
 w=world
 var ex=w.exploration
 bark=ex.trim
 lumber=ex.wood
 gold=ex.light
 for site in ex.sites:
  if site.kind=="house": furnish(site)
 for pair in [["crate",6],["log",16],["branch",26],["stone",48]]:
  var p:=find_site(pair[1])
  if p!=Vector3.INF: make_prop(pair[0],p)

func find_site(start:int)->Vector3:
 # Keep both the central route and the reverse crossing of the bridge clear.
 for i in 106:
  var t:=float(5+(start-5+i)%106)
  if (t>=39. and t<=48.) or (w.chapter==1 and w.sector==1 and t>27. and t<37.): continue
  if w.in_camp(t,-1.): continue
  for offset in [2.26,2.58,2.94,3.46,4.12,4.67]:
   var p:Vector3=w.at(w.path(t)-offset,t)
   if p.x< -7.3 or w.exploration.reserved(p,1.18) or w.depth(p.x,t)>.06: continue
   var ok:=true
   for c in w.exploration.climbs:
    if c.anchor.distance_to(p)<2.33: ok=false
   for item in items:
    if item.node.position.distance_to(p)<2.87: ok=false
   for b in w.nearby(p.z):
    if Vector2(p.x-b.x,p.z-b.y).length()<b.z+.97: ok=false
   if not ok: continue
   for d in [Vector3.LEFT,Vector3.RIGHT,Vector3.BACK,Vector3.FORWARD]:
    var q:Vector3=p+d*.9
    if w.path(-q.z)-q.x<1.23 or absf(w.floor_y(q.x,-q.z)-p.y)>.34 or w.depth(q.x,-q.z)>.15:
     ok=false
     break
   if ok: return p
 return Vector3.INF

func child(parent:Node3D,p:Vector3)->Node3D:
 var o:=Node3D.new()
 parent.add_child(o)
 o.position=p
 return o

func part(parent:Node3D,p:Vector3,size:Vector3,m:Material,round_piece:=false)->MeshInstance3D:
 var shape:Mesh
 if round_piece:
  var cylinder:=CylinderMesh.new()
  cylinder.radial_segments=9
  cylinder.rings=1
  cylinder.top_radius=size.x*.45
  cylinder.bottom_radius=size.x*.5
  cylinder.height=size.y
  shape=cylinder
 else:
  var box:=BoxMesh.new()
  box.size=size
  shape=box
 var o:MeshInstance3D=w.geom(shape,m,p,parent)
 o.visibility_range_end=21.
 o.visibility_range_end_margin=1.5
 return o

func furnish(s:Dictionary)->void:
 var base:=child(w.exploration,s.p)
 base.basis=w.exploration.basis(s)
 var hinge:=child(base,Vector3(-.54,0,1.24))
 part(hinge,Vector3(.54,.65,0),Vector3(1.07,1.28,.057),lumber)
 for y in [.18,1.10]:
  part(hinge,Vector3(.54,y,.05),Vector3(1.05,.10,.045),bark)
 part(hinge,Vector3(.54,.65,.05),Vector3(1.27,.09,.045),bark).rotation.z=.73
 part(hinge,Vector3(.91,.59,.073),Vector3(.086,.08,.08),gold)
 door={"node":hinge,"site":s,"open":false}
 var tray:=child(base,Vector3(-.86,.29,-.74))
 part(tray,Vector3(0,0,.26),Vector3(.54,.14,.056),lumber)
 part(tray,Vector3(0,-.045,.04),Vector3(.50,.04,.45),bark)
 for side in [-.24,.24]:
  part(tray,Vector3(side,0,.04),Vector3(.04,.12,.43),lumber)
 part(tray,Vector3(0,0,.31),Vector3(.12,.05,.05),gold)
 drawer={"node":tray,"site":s,"open":false}

func make_prop(kind:String,p:Vector3)->void:
 var o:=child(w.exploration,p)
 var item:={"start":p,"kind":kind,"node":o,"v":Vector3.ZERO,"fall":0.,"hp":2,"radius":.31}
 match kind:
  "crate":
   part(o,UP*.29,Vector3(.57,.58,.57),lumber)
   for h in [.07,.52]:
    part(o,UP*h,Vector3(.61,.10,.61),bark)
   for side in [-.29,.29]:
    part(o,Vector3(0,.29,side),Vector3(.68,.07,.043),bark).rotation.z=.78
    part(o,Vector3(side,.29,0),Vector3(.043,.07,.68),bark).rotation.x=.78
   part(o,Vector3(0,.60,0),Vector3(.12,.036,.12),gold)
   item.radius=.37
  "stone":
   var stone:MeshInstance3D=w.geom(w.stone(),w.exploration.grip_mat,UP*.256,o)
   stone.scale=Vector3.ONE*.32
   stone.visibility_range_end=23.
   item.rolling=stone
  "log":
   part(o,UP*.21,Vector3(.48,1.49,.48),bark,true).rotation.z=PI*.5
   for x in [-.75,.75]:
    part(o,Vector3(x,.21,0),Vector3(.37,.027,.37),lumber,true).rotation.z=PI*.5
   part(o,Vector3(-.41,.39,0),Vector3(.13,.25,.13),bark,true).rotation.z=.54
  "branch":
   var trunk:Vector3=w.at(p.x-.84,-p.z)
   var h:float=p.y+.96-trunk.y
   part(o,trunk-p+UP*(h*.5-.07),Vector3(.29,h+.24,.29),bark,true)
   w.block(trunk,.14,h+.2)
   part(o,UP*.876,Vector3(.205,1.89,.205),bark,true).rotation.z=-1.60
   for s in [-.66,.59]:
    part(o,Vector3(s,1.,0),Vector3(.10,.39,.10),lumber,true).rotation.z=-.42
    var leaves:MeshInstance3D=w.geom(w.green(1),w.mats[3],Vector3(s,1.2,0),o)
    leaves.scale=Vector3(.37,.29,.45)
    leaves.visibility_range_end=15.
 items.append(item)

func restore_sector()->void:
 # Reload a slot in the same sector without leaking the previous slot's props.
 for item in items:
  item.node.position=item.start
  item.node.visible=true
  item.v=Vector3.ZERO
  item.fall=0.
  item.hp=2
  if item.has("rolling"): item.rolling.basis=Basis.IDENTITY
 for piece in splinters: piece.node.queue_free()
 splinters.clear()
 if not door.is_empty():
  door.open=false
  door.node.rotation.y=0.
  drawer.open=false
  drawer.node.position.z=-.74
 for plant in w.surface_life.foliage:
  plant.node.visible=true

func reset()->void:
 vault={}
 slip=Vector3.ZERO
 sliding=false
 crouched=false
 swimming=false
 diving=false
 pushing=false
 breath=0.
 float_y=-.25
 door_delay=0.

func local(p:Vector3)->Vector3:
 return w.exploration.basis(door.site).transposed()*(p-door.site.p)

func fixture(p:Vector3)->Dictionary:
 if door.is_empty() or absf(p.z-door.site.p.z)>2.35: return {}
 var q:=local(p)
 if q.y<-.50 or q.y>.66: return {}
 if absf(q.x)<.49 and absf(q.z-1.24)<.86: return door
 if absf(q.x+.86)<.47 and q.z>-.56 and q.z<.26: return drawer
 return {}

func button_label(p:Vector3)->String:
 var f:=fixture(p)
 if not f.is_empty(): return "Fermer" if f.open else "Ouvrir"
 if swimming: return "Remonter" if diving else "Plonger"
 return "Agir"

func prompt(p:Vector3)->String:
 var f:=fixture(p)
 if not f.is_empty(): return "Porte · Ouvrir ou fermer" if f==door else "Tiroir · Ouvrir ou fermer"
 if swimming: return "Plongée · Agir pour remonter" if diving else "Nage · Agir pour plonger"
 if sliding: return "Glissade · Dirige ta descente"
 for item in items:
  if not item.node.visible or item.node.position.distance_squared_to(p)>1.28: continue
  match item.kind:
   "log": return "Avance pour franchir le tronc"
   "branch": return "Baisse la tête · Passage automatique"
   "crate": return "Pousse la caisse ou frappe pour la briser"
   "stone": return "Avance pour pousser la pierre"
 return ""

func interact(g)->bool:
 var f:=fixture(g.player)
 if not f.is_empty():
  if f==door:
   if f.open and absf(local(g.player).z-1.24)<.24: return true
   door_delay=.58
  f.open=not f.open
  w.play(g.hero,"Interact",false,1.3)
  g.lock=.29
  g.snd.fx("hit")
  return true
 if swimming:
  if diving:
   g.dive_time=0.
   diving=false
   return true
  if g.horizontal(g.goal(),g.player)<=2.24 or g.chest_in_reach(): return false
  if g.stamina>5.:
   g.dive_time=2.55
   breath=0.
   diving=true
   w.footfall(g.player,Vector3.BACK,true,true)
   g.snd.footstep(2,true)
  return true
 return false

func jump(g)->bool:
 if diving:
  diving=false
  g.dive_time=0.
  return true
 return crouched or not vault.is_empty()

func strike(g)->void:
 for o in items:
  if not o.node.visible: continue
  var v:Vector3=o.node.position-g.player
  if absf(v.y)>.76 or v.length()>1.21: continue
  if o.kind=="crate":
   o.hp-=1
   if o.hp<=0:
    o.node.visible=false
    fragments(o.node.position+UP*.34,bark,8)
    g.snd.fx("hit")
    continue
  if o.kind in ["crate","stone"]:
   o.v=Vector3(v.x,0.,v.z).normalized()*(2.5 if o.kind=="crate" else 1.52)
   o.fall=1.6
   g.snd.fx("hit")
 # Only small registered living plant meshes are cut. The terrain grass shader
 # and static trees retain their original bend/collision behaviour.
 var life=w.surface_life
 var band:=floori(g.player.z/life.BAND_WIDTH)
 for b in range(band-1,band+2):
  for id in life.plants_by_band.get(b,[]):
   var plant:Node3D=life.foliage[id].node
   if plant.visible and plant.position.distance_squared_to(g.player)<1.17:
    plant.visible=false
    fragments(plant.position+UP*.29,w.exploration.roof,5)
    return

func fragments(p:Vector3,mat:Material,n:int)->void:
 for i in n:
  if splinters.size()>=24: break
  var piece:=part(w.exploration,p,Vector3(.076,.032,.17),mat)
  var impulse:=Vector3.RIGHT.rotated(UP,TAU*i/n)*(.76+i*.07)+UP*(1.15+.24*(i%4))
  splinters.append({"node":piece,"v":impulse,"age":0.})

func dynamics(dt:float)->void:
 for i in range(splinters.size()-1,-1,-1):
  var o:=splinters[i]
  o.age+=dt
  if o.age>1.8:
   o.node.queue_free()
   splinters.remove_at(i)
   continue
  var p:Vector3=o.node.position
  o.v.y-=dt*10.4
  p+=o.v*dt
  var y:float=w.floor_y(p.x,-p.z)+.032
  if p.y<y:
   p.y=y
   o.v*=.48
   o.v.y=absf(o.v.y)*.65
  o.node.position=p
  o.node.rotation.y+=dt*o.v.length()*2.2
  o.node.scale=Vector3.ONE*(1.-smoothstep(1.2,1.8,o.age))
 for o in items:
  if o.node.visible and (o.v.length_squared()>.0001 or absf(o.fall)>.01):
   push(o,o.v*dt,dt)
   o.v=o.v.move_toward(Vector3.ZERO,dt*(3.3 if o.kind=="stone" else 6.))

func push(o:Dictionary,motion:Vector3,dt:float)->void:
 var p:Vector3=o.node.position
 var q:Vector3=w.sweep(p,p+motion,o.radius)
 var h:float=w.walk_height(q,p.y,.16)
 if h-p.y>.19 or w.path(-q.z)-q.x<1.49 or w.exploration.reserved(q,o.radius):
  q=p
  h=w.walk_height(p,p.y,.16)
  o.v=Vector3.ZERO
 for other in items:
  if other==o or not other.node.visible: continue
  if other.node.position.distance_to(q)<float(o.radius)+other.radius:
   q=p
   h=w.walk_height(p,p.y,.16)
   o.v=Vector3.ZERO
   break
 if p.y>h+.001 or o.fall>0.:
  o.fall-=13.8*dt
  q.y=maxf(h,p.y+o.fall*dt)
  if q.y<=h: o.fall=0.
 else:
  q.y=h
  o.fall=0.
 if o.kind=="stone" and q!=p:
  var axis:Vector3=UP.cross(q-p)
  if axis.length_squared()>.000001: o.rolling.rotate(axis.normalized(),axis.length()/o.radius)
 o.node.position=q

func step(g,d:Vector3,dt:float)->bool:
 dynamics(dt)
 pushing=false
 if not door.is_empty():
  door_delay=maxf(0.,door_delay-dt)
  var q:=local(g.player)
  if absf(q.x)<.53 and absf(q.z-1.24)<.86 and absf(q.y)<.65 and door_delay<=0. and d.dot(door.site.front)*(1.24-q.z)>.01:
   door.open=true
  door.node.rotation.y=move_toward(door.node.rotation.y,1.56 if door.open else 0.,dt*7.9)
  drawer.node.position.z=move_toward(drawer.node.position.z,-.5 if drawer.open else -.74,dt*.81)
 if not w.exploration.active.is_empty():
  if diving: g.dive_time=0.
  swimming=false
  diving=false
  crouched=false
  sliding=false
  return false
 if not vault.is_empty(): return vault_step(g,dt)
 crouched=false
 for o in items:
  if o.kind not in ["log","branch"]: continue
  var v:Vector3=g.player-o.node.position
  if absf(v.x)>.86 or absf(v.z)>.66 or absf(v.y)>.49: continue
  if o.kind=="branch":
   crouched=g.ground
   if crouched:
    g.velocity=g.velocity.limit_length(1.05)
    g.sprint=false
  elif g.ground and g.lock<=0. and d.z*v.z<-.035 and absf(d.z)>.29:
   var dest:Vector3=g.player
   dest.z=o.node.position.z+signf(d.z)*.61
   var safe:Vector3=w.sweep(g.player,dest,.19)
   if safe.distance_squared_to(dest)>.005: continue
   dest.y=w.walk_height(dest,g.player.y,.24)
   if absf(dest.y-g.player.y)>.46: continue
   return begin_vault(g,dest,.69,dt)
 # Native low outcrops in the forest use the same height and radius that
 # produced their cylinder. Check the raised path and landing before takeoff.
 if w.chapter==1 and g.ground and g.lock<=0. and d.length_squared()>.19:
  if w.sector==1 and absf(g.player.z+32.)<3.2: return false
  if absf(g.player.x-w.path(-g.player.z))<=1.3 or w.exploration.reserved(g.player,.65): return false
  for b in w.nearby(g.player.z):
   if b.z>.46 or b.z<.29 or absf(b.y-g.player.z)>1. or absf(b.x-g.player.x)>1.: continue
   var height:float=b.w-w.floor_y(b.x,-b.y)
   if height<.23 or height>.56 or b.w-g.player.y>.6: continue
   var toward:=Vector3(b.x-g.player.x,0.,b.y-g.player.z)
   var run:float=toward.length()
   if run>b.z+.36 or run<b.z+.12 or toward.normalized().dot(d.normalized())<.86: continue
   var dest:Vector3=g.player+toward.normalized()*(run+b.z+.34)
   if w.exploration.reserved(dest,.54) or not w.resolve(dest,.22).is_equal_approx(dest): continue
   dest.y=w.floor_y(dest.x,-dest.z)
   if absf(dest.y-g.player.y)>.26: continue
   var lift:float=maxf(.60,b.w-minf(g.player.y,dest.y)+.24)
   var high:Vector3=g.player+UP*lift
   if w.solidity.vertical_fraction(g.player,lift,.19)<.995: continue
   if w.sweep(high,dest+UP*lift,.19).distance_to(dest+UP*lift)>.02: continue
   return begin_vault(g,dest,lift,dt)
 return false

func begin_vault(g,dest:Vector3,lift:float,dt:float)->bool:
 vault={"from":g.player,"to":dest,"t":0.,"lift":lift}
 g.velocity=Vector3.ZERO
 g.v_y=0.
 g.ground=false
 w.play(g.hero,"Jump",false,1.4)
 g.snd.fx("jump")
 return vault_step(g,dt)

func vault_step(g,dt:float)->bool:
 vault.t=minf(1.,vault.t+dt/.48)
 var t:float=vault.t
 g.player=vault.from.lerp(vault.to,t)+UP*(4.*vault.lift*t*(1.-t))
 g.hero.position=g.player
 var direction:Vector3=vault.to-vault.from
 g.hero.rotation.y=lerp_angle(g.hero.rotation.y,atan2(direction.x,direction.z),minf(1.,dt*18.))
 g.shadow.visible=false
 if g.hero.has_meta("foot_ik"): g.hero.get_meta("foot_ik").plant_enabled=false
 if t>=1.:
  vault={}
  g.ground=true
  w.play(g.hero,"Land",false)
  g.snd.footstep(w.chapter,false)
 return true

func resolve(g,q:Vector3,dt:float)->Vector3:
 if not door.is_empty() and door.node.rotation.y<1.17:
  var a:=local(g.player)
  var b:=local(q)
  if absf(b.y)<.76 and absf(b.x)<.60 and absf(b.z-1.24)<.21:
   q+=door.site.front*(1.24+signf(a.z-1.24)*.21-b.z)
 for o in items:
  if not o.node.visible: continue
  var v:Vector3=q-o.node.position
  if absf(v.z)>1. or absf(v.x)>1.: continue
  if o.kind=="log":
   if v.y<.39 and absf(v.x)<.86 and absf(v.z)<.39:
    q.z=o.node.position.z+signf(g.player.z-o.node.position.z)*.39
  elif o.kind=="branch":
   if not g.ground and v.y<1. and absf(v.x)<.86 and absf(v.z)<.22:
    q.z=o.node.position.z+signf(g.player.z-o.node.position.z)*.22
  elif v.y<.56 and v.y>-.62:
   var delta:=Vector3(v.x,0.,v.z)
   var clearance:float=o.radius+.19
   if delta.length_squared()<clearance*clearance:
    var n:=delta.normalized()
    if n==Vector3.ZERO: n=Vector3.RIGHT
    var impulse:=minf(maxf(0.,-(q-g.player).dot(n)),(.89 if o.kind=="crate" else .62)*dt)
    if g.ground and impulse>.0001:
     push(o,-n*impulse,dt)
     pushing=true
    var contact:Vector3=o.node.position+n*clearance
    contact.y=q.y
    q=w.sweep(g.player,contact,.19)
 # Slope acceleration sampled off the marked trail. Retain full control near
 # the story path, bridges, climbable sites, lava channels and high voids.
 sliding=false
 if g.ground and w.chapter not in [2,7,8,9] and absf(q.x-w.path(-q.z))>2.05 and not w.exploration.reserved(q,.85) and absf(q.y-w.floor_y(q.x,-q.z))<.15:
  var downhill:=Vector3(w.floor_y(q.x-.14,-q.z)-w.floor_y(q.x+.14,-q.z),0.,w.floor_y(q.x,-q.z+.14)-w.floor_y(q.x,-q.z-.14))/.28
  if downhill.length()>.67:
   slip=slip.move_toward(downhill.limit_length(1.97),dt*4.8)
   sliding=true
 if not sliding: slip=slip.move_toward(Vector3.ZERO,dt*9.5)
 if g.ground and slip!=Vector3.ZERO: q=w.sweep(q,q+slip*dt,.19)
 return q

func finish(g,dt:float)->void:
 swimming=w.chapter==2 and g.player.y<-.12 and w.depth(g.player.x,-g.player.z)>.33 and (g.ground or g.dive_time>0.)
 if swimming:
  diving=g.dive_time>0. and g.stamina>0.
  var floor_height:float=w.floor_y(g.player.x,-g.player.z)
  if diving:
   g.stamina=maxf(0.,g.stamina-23.*dt)
   breath+=dt
   if g.stamina<.5: g.dive_time=0.
   if breath>.25:
    w.footfall(g.player,Vector3.BACK,true,true)
    breath=0.
  var target:=floor_height+.015 if diving else -.25+.025*sin(g.age*3.1)
  float_y=clampf(lerpf(float_y,target,1.-exp(-dt*11.)),floor_height,0.)
  g.player.y=float_y
  g.hero.position=g.player
  g.ground=true
  g.v_y=0.
  g.shadow.visible=false
  if g.lock<=0.: w.play(g.hero,"Swim",true,1.36 if diving else (.9 if g.velocity.length()>.15 else .48))
 else:
  if diving: g.dive_time=0.
  float_y=-.25
  diving=false
  if g.lock>0.: return
  if crouched:
   w.play(g.hero,"Sneak" if g.velocity.length()>.15 else "Crouch")
   if g.hero.has_meta("foot_ik"): g.hero.get_meta("foot_ik").plant_enabled=false
  elif pushing: w.play(g.hero,"Carry")
  elif sliding: w.play(g.hero,"Walk_Cautious",true,1.13)

func special_pose()->bool:
 return crouched or sliding or pushing
