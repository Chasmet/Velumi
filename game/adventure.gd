extends RefCounted
## L'atelier et les grottes restent facultatifs. Les récompenses sont enregistrées
## avec les événements du même emplacement pour éviter un double paiement.
const L=preload("res://play/localization.gd")
const Cast=preload("res://cast.gd")
const SIGNS=["Soleil","Feuille","Lune"]
const ITEMS=["Gantelets","Cuirasse","Bottes"]
const EFFECTS=["+2 dégâts par rang","−1 dégât subi par rang","−5 % de coût de course par rang"]
const QUESTS=[
 "La cueillette de Maelor · Ramasse 6 baies",
 "Les profondeurs · Nage sur 12 mètres",
 "Porté par le vent · Plane sur 15 mètres",
 "La clef des ombres · Résous deux énigmes",
 "Les réserves du désert · Ouvre 4 coffres",
 "Du givre aux sommets · Grimpe sur 5 mètres",
 "Les remèdes de Tivren · Prépare 2 soins",
 "Les braises · Repousse 10 ennemis",
 "Les vigies du ciel · Trouve 3 objets en hauteur",
 "Le dernier rempart · Vaincs les deux gardiens"]
const TARGETS=[6,12,15,2,4,5,2,10,3,2]
const EVENTS=["berry","swim","glide","puzzle","chest","climb","craft","enemy","summit","boss"]
const UP=Vector3.UP
var coins:=0
var ranks:=[0,0,0]
var records:Dictionary={}
var opened:Dictionary={}
var looted:Dictionary={}
var trader:Node3D
var cave:=Vector3.ZERO
var gate:StaticBody3D
var treasure:Node3D
var lock_id:=0
var cursor:=0
var sequence:Array=[]
var rule:=0
var trader_near:=false

func attack_bonus()->int: return 2*ranks[0]
func armor()->int: return ranks[1]
func sprint_cost()->float: return 10.-ranks[2]*.5
func price(i:int)->int: return 12+18*ranks[i]+6*ranks[i]*ranks[i]
func on_kill(g,boss:bool)->void:
 coins+=12 if boss else 2
 event(g,"boss" if boss else "enemy")

func event(g,kind:String,amount:=1.)->void:
 var ch:int=g.chapter
 if kind!=EVENTS[ch-1]: return
 var goal:int=TARGETS[ch-1]
 var old:float=records.get(ch,0.)
 if old>=goal: return
 records[ch]=minf(goal,old+amount)
 if records[ch]>=goal:
  coins+=25
  g.xp+=70
  g.snd.fx("save")
  g.say("Contrat rempli · +25 écus et +70 XP",2.5)

func clear_progress()->void:
 coins=0
 ranks=[0,0,0]
 records={}
 opened={}
 looted={}

func write(cfg:ConfigFile)->void:
 cfg.set_value("adventure","coins",coins)
 cfg.set_value("adventure","ranks",ranks)
 cfg.set_value("adventure","contracts",records)
 cfg.set_value("adventure","opened",opened)
 cfg.set_value("adventure","looted",looted)

func read(cfg:ConfigFile)->void:
 clear_progress()
 coins=maxi(0,int(cfg.get_value("adventure","coins",0)))
 var saved=cfg.get_value("adventure","ranks",[])
 if saved is Array and saved.size()==3:
  for i in 3: ranks[i]=clampi(int(saved[i]),0,5)
 records=cfg.get_value("adventure","contracts",{})
 opened=cfg.get_value("adventure","opened",{})
 looted=cfg.get_value("adventure","looted",{})

func build(g)->void:
 var w=g.world
 # Un marchand au départ, à droite du sentier, avant le premier dialogue.
 var keeper=Cast.GUIDES[(g.chapter+3)%10]
 var pos:Vector3=w.at(w.path(3.35)+1.28,3.35)
 if w.depth(pos.x,-pos.z)>.10: pos=w.at(w.path(3.35)+.99,3.35)
 pos=w.resolve(pos,.31)
 pos.y=w.floor_y(pos.x,-pos.z)
 trader=w.prop(keeper.code,pos,keeper.size,-1.7,keeper.idle,18.)
 Cast.align_body(trader,keeper.code)
 w.block(pos,.23,1.14)
 w.distant.append([trader.get_meta("anim"),pos.z,19.])
 w.glint(pos+UP*1.17,Vector2.ONE*.72,"72e5e3",.72)
 var coin=g.ring(pos,.48,"77eac9")
 coin.visible=true
 coin.visibility_range_end=16.
 trader_near=false
 lock_id=(g.chapter-1)*8+g.sector
 rule=(g.sector-1)%3
 var first:int=(g.chapter+2*g.sector)%3
 var second:int=(first+1+int((g.chapter+g.sector)%2))%3
 sequence=[first,second,3-first-second]
 build_cave(g)

func wall(w,p:Vector3,size:Vector3)->StaticBody3D:
 var body:=StaticBody3D.new()
 var shape:=BoxShape3D.new()
 shape.size=size
 var node:=CollisionShape3D.new()
 node.shape=shape
 body.collision_layer=8
 body.collision_mask=0
 body.add_child(node)
 w.solidity.add_child(body)
 body.position=p
 return body

func build_cave(g)->void:
 var w=g.world
 # La bordure du plateau final est plane et libre, même dans les mondes de lave.
 cave=w.at(4.30,125.5)
 w.solidity.chamber=cave
 var shell:Array[Transform3D]=[]
 for sign in [-1,1]:
  wall(w,cave+Vector3(0,.84,sign*1.35),Vector3(3.22,1.97,.64))
  for j in 4:
   shell.append(w.xf(cave+Vector3(j*.88-1.29,.56,sign*1.39),Vector3(.88,1.68+.21*cos(j),.55),sign*.08))
  for j in 3:
   shell.append(w.xf(cave+Vector3(j*1.16-1.12,2.09,sign*.67),Vector3(1.19,.67+.20*sin(j),1.32),j*.24))
 wall(w,cave+Vector3(1.41,.84,0),Vector3(.44,1.97,2.55))
 shell.append(w.xf(cave+Vector3(1.54,.56,0),Vector3(.67,1.79,1.62),0.))
 w.batch(w.stone(),w.exploration.stone_mat,shell,33.)
 w.solidity.deck_box(cave+UP*2.08,Vector3(3.52,1.09,3.01))
 gate=wall(w,cave+Vector3(-1.40,.79,0),Vector3(.21,1.87,2.19))
 var slab:=BoxMesh.new()
 slab.size=Vector3(.21,1.86,2.23)
 w.geom(slab,w.exploration.trim,Vector3.ZERO,gate).visibility_range_end=31.
 for j in 3:
  var medal:=QuadMesh.new()
  medal.size=Vector2.ONE*.475
  var mat:=ShaderMaterial.new()
  mat.shader=preload("res://nature/seal.gdshader")
  mat.set_shader_parameter("sign_id",sequence[j])
  mat.set_shader_parameter("ink",Color(["ffd068","77edbb","a8b7ff"][sequence[j]]))
  var o=w.geom(medal,mat,Vector3(-.111,.05,(j-1)*.52),gate)
  o.rotation.y=-PI*.5
  o.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
  o.visibility_range_end=25.
 treasure=w.prop("A026",cave+Vector3(.63,.39,0),1.83,0.,"",17.)
 w.glint(Vector3.ZERO,Vector2.ONE*.48,"ffda76",.20,false,treasure)
 w.glint(cave+Vector3(-1.72,1.35,0),Vector2.ONE*.93,"78e2ff",.52)
 refresh()

func refresh()->void:
 cursor=0
 gate.visible=not opened.has(lock_id)
 gate.collision_layer=8 if gate.visible else 0
 treasure.visible=not looted.has(lock_id)

func context(g)->String:
 if not g.ground or not g.world.exploration.active.is_empty(): return ""
 if absf(g.player.z-trader.position.z)<1.50 and g.player.distance_to(trader.position)<1.45: return "trade"
 if absf(g.player.z-cave.z)>1.1 or absf(g.player.y-cave.y)>.69: return ""
 var x:float=g.player.x-cave.x
 if gate.visible and x>=-2.95 and x< -1.30: return "seal"
 if treasure.visible and not gate.visible and x>=-.73 and x<=1.23: return "relic"
 return ""

func interact(g,ctx:String)->bool:
 match ctx:
  "trade","seal":
   cursor=0
   g.timer=0.
   g.mode=ctx
   if ctx=="trade": g.world.play(trader,"Talk")
   return true
  "relic":
   looted[lock_id]=true
   treasure.visible=false
   coins+=20
   g.xp+=45
   g.loot+=1
   g.snd.fx("save")
   g.fx.burst(g.world,treasure.position,Color("ffd168"),25)
   g.persist(true)
   g.say("Relique · +20 écus et +45 XP")
   return true
 return false

func key(i:int)->int:
 return sequence[[i,2-i,(i+1)%3][rule]]

func command(g,id:String)->void:
 if id=="equipment" and g.mode=="bag":
  g.mode="equipment"
  g.timer=0.
 elif id=="bag" and g.mode=="equipment": g.mode="bag"
 elif id=="resume" and g.mode in ["trade","seal","equipment"]:
  if g.mode=="trade": g.world.play(trader,"Idle")
  cursor=0
  g.mode="game"
  g.timer=0.
 elif id in ["buy0","buy1","buy2"] and g.mode=="trade" and context(g)=="trade":
  var i:=int(id.right(1))
  var cost:=price(i)
  if ranks[i]>=5 or coins<cost: return
  coins-=cost
  ranks[i]+=1
  g.snd.fx("collect")
  g.persist(true)
  g.say("Équipement amélioré")
 elif id in ["rune0","rune1","rune2"] and g.mode=="seal" and context(g)=="seal":
  if int(id.right(1))!=key(cursor):
   g.snd.fx("swing")
   cursor=0
   g.say("La pierre résiste · Recommence")
   return
  g.timer=0.
  g.snd.fx("collect")
  cursor+=1
  if cursor==3:
   opened[lock_id]=true
   refresh()
   g.mode="game"
   g.fx.burst(g.world,gate.position,Color("79f6dc"),22)
   event(g,"puzzle")
   g.persist(true)
   g.say("Grotte ouverte · Entre et prends la relique")

func tick(g,prev:Vector3,dt:float)->void:
 var delta:Vector3=g.player-prev
 if delta.length()<maxf(1.,6.*dt):
  if g.glide: event(g,"glide",delta.length())
  if not g.world.exploration.active.is_empty(): event(g,"climb",maxf(0.,delta.y))
  if g.world.exploration.traversal.swimming: event(g,"swim",Vector2(delta.x,delta.z).length())
 if absf(g.player.z-trader.position.z)<5.:
  var near:bool=g.player.distance_to(trader.position)<2.9
  if near!=trader_near:
   g.world.play(trader,"Wave" if near else "Idle",not near)
   trader_near=near
  if near:
   var diff:Vector3=g.player-trader.position
   trader.rotation.y=lerp_angle(trader.rotation.y,atan2(diff.x,diff.z),minf(1.,dt*5.))
 if treasure.visible and absf(g.player.z-cave.z)<12.:
  treasure.rotation.y+=dt
  if g.notice==L.t("Grotte ouverte · Entre et prends la relique") and context(g)=="relic": g.timer=0.
  treasure.position.y=cave.y+.42+.071*sin(g.age*2.8)

func panel(g)->Dictionary:
 var ch:int=g.chapter
 var prices:Array=[]
 for i in 3: prices.append(price(i))
 var order:Array=[]
 for idx in sequence: order.append(L.t(SIGNS[idx]))
 return {"coins":coins,"ranks":ranks.duplicate(),"prices":prices,"items":ITEMS,"effects":EFFECTS,
 "quest":L.t(QUESTS[ch-1]),"done":mini(TARGETS[ch-1],floori(records.get(ch,0.))),"target":TARGETS[ch-1],
 "signs":SIGNS,"order":"   ·   ".join(order),"step":cursor,"rule":rule,
 "trader":g.map_uv(trader.position),"cave":g.map_uv(cave),"found":looted.has(lock_id)}
