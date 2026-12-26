extends Control
const L=preload("res://play/localization.gd")
## Velumi · Tactile instrument panel. All geometry is in panel-local units.
## The transparent upper image remains an independent camera drag surface.
signal action(id: String)
signal camera_drag(delta: Vector2)
var stick := Vector2.ZERO
var _state: Dictionary = {}
var _mode := "game"
var _held := {}
var _stick_id := -100
var _look_id := -100
var _confirm := false
var _buttons := {}
var _zoom := 1.0
var _origin := Vector2.ZERO
var _h := 576.0
var _joy := Vector2.ZERO
var _jr := 120.0
var _face: Texture2D
var _home_art := preload("res://identity/home.png")
var _home_font := preload("res://fonts/Lora_400Regular.ttf")
var _home_bold := preload("res://fonts/Lora_700Bold.ttf")
var _font: Font
var _em: Font
var _skin: Dictionary = {}
var _signature := 0
var _transition_time := 0.
# Each CanvasItem retains its draw commands until its own content changes.
# The static panel stays in this Control, including all button hit regions.
var _ink: CanvasItem
var _meters: Node2D
var _objective: Node2D
var _distance: Node2D
var _arrow: Node2D
var _directions: Node2D
var _knob: Node2D
var _layers: Array[Node2D] = []
var _meters_key := 0
var _objective_key := 0
var _distance_label := ""
var _direction_mask := 0
const SAND := Color("efdbad")
const GOLD := Color("bf9d62")
const DULL := Color("736044")
const TEAL := Color("7df3d4")
const DIM := Color("94ada6")
const WHITE := Color("f6f1dc")
const INK := Color("071412")
const EDGE := Color("253c35")
const LEFT := HORIZONTAL_ALIGNMENT_LEFT
const CENTRE := HORIZONTAL_ALIGNMENT_CENTER
const RIGHT := HORIZONTAL_ALIGNMENT_RIGHT

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_process(_mode=="transition")
	_font = ThemeDB.fallback_font
	var strong := FontVariation.new()
	strong.base_font = _font
	strong.variation_embolden = .55
	_em = strong
	if ResourceLoader.exists("res://portrait.png"):
		_face = load("res://portrait.png")
	_skin.home_cta = _gradient(["1d6146","2e8258","143d2b","0d2d23"],false)
	_skin.home_card = _gradient(["213e2c","122d23","102920","0b2018"],false)
	_skin.home_bg = _gradient(["102d20","0d291d","071812","0d1b14"],false)
	_skin.top = _gradient(["1d302d", "132322", "0e1b1b", "091817"],false)
	_skin.pad = _gradient(["152823", "142421", "101e1c", "091616"],true)
	_skin.disc = _gradient(["304440", "1a302d", "132421", "0b1718"],true)
	_skin.knob = _gradient(["52736b", "36534d", "213b36", "112926"],true)
	_skin.lit = _gradient(["397268", "2b5149", "183f38", "10322d"],true)
	_skin.rim = _gradient(["fff2c4","ba9a5d","604125","c7a46a","765332","d7b87d"],false)
	_skin.bevel = _gradient(["8aafa0","465f54","142825","182f29","314f42"],false)
	_ink = self
	_meters = _hud_layer(_draw_meters)
	_objective = _hud_layer(_draw_objective)
	_distance = _hud_layer(_draw_distance)
	_arrow = _hud_layer(_draw_arrow)
	_directions = _hud_layer(_draw_directions)
	_knob = _hud_layer(_draw_knob)
	resized.connect(_layout)
	_layout()

func _gradient(palette: Array, radial: bool) -> GradientTexture2D:
	var g := Gradient.new()
	var col := PackedColorArray()
	var stop := PackedFloat32Array()
	for i in palette.size():
		col.append(Color(palette[i]))
		stop.append(float(i)/(palette.size()-1))
	g.colors = col
	g.offsets = stop
	var tex := GradientTexture2D.new()
	tex.gradient = g
	tex.width = 192
	tex.height = 192
	tex.fill = GradientTexture2D.FILL_RADIAL if radial else GradientTexture2D.FILL_LINEAR
	tex.fill_from = Vector2(.42,.26) if radial else Vector2(.25,0)
	tex.fill_to = Vector2(.92,.89) if radial else Vector2(.66,1)
	return tex

func _hud_layer(paint: Callable) -> Node2D:
	var layer := Node2D.new()
	layer.draw.connect(_paint_layer.bind(layer,paint))
	_layers.append(layer)
	add_child(layer)
	return layer

func _paint_layer(layer: Node2D, paint: Callable) -> void:
	if _mode != "game":
		return
	_ink = layer
	paint.call()
	_ink = self

func _layout() -> void:
	if _mode=="home":
		_zoom = maxf(.01,minf(size.x/720.,size.y/1260.))
		_origin = Vector2((size.x-720.*_zoom)*.5,0.)
		_h = size.y/_zoom
	else:
		_zoom = maxf(.01,minf(size.x/720.,size.y*.4/484.))
		_origin = Vector2((size.x-720.*_zoom)*.5,size.y*.6)
		_h = size.y*.4/_zoom
	_jr = clampf((_h-182.)*.326,99.,129.)
	_joy = Vector2(157.,173.+(_h-173.)*.472-clampf((545.-_h)*.16,0.,10.))
	for layer in _layers:
		layer.visible = _mode=="game"
		if layer.visible:
			layer.position = _origin
			layer.scale = Vector2.ONE*_zoom
			layer.queue_redraw()
	if _arrow:
		_arrow.position = _origin+Vector2(47,145)*_zoom
	_reset_touch()

func _sync_game() -> void:
	var buttons_key := hash([_state.get("defense"),_state.get("ready"),_state.get("counter"),_state.get("air"),_state.get("interact_label"),_state.get("sprint"),int(_state.get("points",0))>0])
	if buttons_key != _signature:
		_signature = buttons_key
		queue_redraw()
	var meters_key := hash([_state.get("hp"),_state.get("stamina"),_state.get("xp"),_state.get("level")])
	if meters_key != _meters_key:
		_meters_key = meters_key
		_meters.queue_redraw()
	var objective_key := hash([_state.get("objective"),_state.get("toast"),_state.get("boss"),_state.get("boss_hp"),
		_state.get("sector"),_state.get("sector_name"),_state.get("subgoal")])
	if objective_key != _objective_key:
		_objective_key = objective_key
		_objective.queue_redraw()
		_distance.queue_redraw()
	var d := float(_state.get("distance",-1.))
	var label := ""
	if d>=0 and int(_state.get("boss_hp",-1))<0 and str(_state.get("toast","")).is_empty():
		label = ("%.1f m" % d if d<10 else "%d m" % roundi(d)).replace(".",",")
	if label != _distance_label:
		_distance_label = label
		_distance.queue_redraw()
	_arrow.rotation = float(_state.get("angle",0.))

func sync(state: Dictionary) -> void:
	var next := str(state.get("mode","game"))
	if next != _mode:
		_mode = next
		_transition_time = 0.
		set_process(next=="transition")
		_confirm = false
		_buttons.clear()
		_layout()
	_state = state
	if next=="game" and _arrow:
		_sync_game()
		return
	# Menus are retained until their displayed state changes.
	var sig := hash([_mode, state.get("adventure"),state.get("vibration"),state.get("hp"),state.get("stamina"),state.get("xp"),state.get("level"),
		state.get("objective"),int(float(state.get("distance",0.0))*10),int(float(state.get("angle",0.0))*80),
		state.get("essence"),state.get("air"),state.get("sprint"),state.get("speaker"),state.get("speech"),state.get("boss_hp"),
		state.get("sound"),state.get("toast"),state.get("title"),state.get("player_uv") if next=="map" else null,
		state.get("goal_uv") if next=="map" else null, state.get("chapter"),state.get("boss"),
		state.get("sector"),state.get("sector_name"),state.get("subgoal"),state.get("points"),
		state.get("skills") if next=="skills" else null,state.get("choices") if next=="dialogue" else null,
		state.get("route") if next=="map" else null,state.get("opponents") if next=="map" else null,
		state.get("chests") if next=="map" else null,
		state.get("slots") if next=="home" else null,state.get("resume_slot"),state.get("difficulty"),state.get("resources"),
		state.get("optional") if next=="bag" else null,state.get("ending"),
		state.get("graphics"),state.get("auto_update"),state.get("version"),state.get("can_update"),state.get("downloading"),
		state.get("update_status"),state.get("update_notes") if next=="settings" else null,state.get("language"),state.get("voice_language")])
	if _signature != sig:
		_signature = sig
		queue_redraw()

func _process(delta: float) -> void:
	# Seul l'écran de transition anime son décor en continu.
	var old := floori(_transition_time*24.)
	_transition_time += delta
	if old!=floori(_transition_time*24.):
		queue_redraw()

func _sector() -> int:
	return clampi(int(_state.get("sector",1)),1,8)

func _place() -> String:
	var location := str(_state.get("sector_name","")).strip_edges()
	return L.t("Secteur %d/8") % _sector()+("  ·  "+location if not location.is_empty() else "")

func _subgoal() -> int:
	return clampi(int(_state.get("subgoal",1)),1,3)

func _reset_touch() -> void:
	_stick_id = -100
	_look_id = -100
	stick = Vector2.ZERO
	_held.clear()
	if _knob:
		_position_stick(true)
	queue_redraw()

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_APPLICATION_PAUSED:
		_reset_touch()

func _input(event: InputEvent) -> void:
	if not is_visible_in_tree() or event.device == InputEvent.DEVICE_ID_EMULATION:
		return
	if event is InputEventScreenTouch:
		_press(event.index,event.position,event.pressed and not event.canceled)
	elif event is InputEventScreenDrag:
		_drag(event.index,event.position,event.relative)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		_press(-1,event.position,event.pressed)
	elif event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		_drag(-1,event.position,event.relative)

func _press(id: int, pos: Vector2, down: bool) -> void:
	if not down:
		if id == _stick_id:
			_stick_id = -100
			stick = Vector2.ZERO
			_position_stick(true)
		if id == _look_id:
			_look_id = -100
		if _held.erase(id):
			queue_redraw()
		return
	var p := (pos-_origin)/_zoom
	if p.y<0:
		if _mode=="game" and _look_id == -100:
			_look_id = id
		return
	if _mode=="game" and p.distance_to(_joy)<_jr+24 and _stick_id == -100:
		_stick_id = id
		_move_stick(p)
		_knob.queue_redraw()
		return
	for key in _buttons:
		var region: Variant = _buttons[key]
		var inside := false
		if region is Rect2:
			inside = region.has_point(p)
		else:
			inside = p.distance_to(region[0])<region[1]
		if inside:
			_held[id] = key
			if key == "_ask" or key == "_cancel":
				_confirm = key == "_ask"
				_buttons.clear()
			else:
				action.emit(key)
			queue_redraw()
			return

func _move_stick(p: Vector2) -> void:
	var raw := ((p-_joy)/(_jr*.63)).limit_length(1.)
	stick = raw.normalized() * clampf((raw.length()-.09)/.91,0.,1.)
	_position_stick(false)

func _position_stick(reset: bool) -> void:
	_knob.position = _origin+(_joy+stick*_jr*.60)*_zoom
	var mask := int(stick.x>.66) | (int(stick.y>.66)<<1) | (int(stick.x<-.66)<<2) | (int(stick.y<-.66)<<3)
	if mask != _direction_mask or reset:
		_direction_mask = mask
		_directions.queue_redraw()
	if reset:
		_knob.queue_redraw()

func _drag(id: int, pos: Vector2, rel: Vector2) -> void:
	if id == _stick_id:
		_move_stick((pos-_origin)/_zoom)
	elif id == _look_id:
		camera_drag.emit(rel)

func _stroke(points: Array, color: Color, width := 1.5) -> void:
	_ink.draw_polyline(PackedVector2Array(points),color,width,true)

func _shape(points: Array, color: Color) -> void:
	_ink.draw_colored_polygon(PackedVector2Array(points),color)

func _line(a: Vector2,b: Vector2,c: Color,w := 1.4) -> void:
	_ink.draw_line(a,b,c,w,true)

func _ring(c: Vector2,r: float,color: Color,w := 1.5,from := 0.,to := TAU) -> void:
	_ink.draw_arc(c,r,from,to,clampi(int(r*(to-from)/4.),12,150),color,w,true)

func _gem(c: Vector2,rx: float,ry: float,color: Color) -> void:
	_shape([c-Vector2(0,ry),c+Vector2(rx,0),c+Vector2(0,ry),c-Vector2(rx,0)],color)

func _disc(c: Vector2,r: float,tex: Texture2D) -> void:
	var points := PackedVector2Array()
	var uvs := PackedVector2Array()
	var count := 80 if r>68 else 48
	for i in count:
		var u := Vector2.from_angle(TAU*i/count)
		points.append(c+u*r)
		uvs.append(Vector2(.5,.5)+u*.5)
	_ink.draw_polygon(points,PackedColorArray([Color.WHITE]),uvs,tex)

func _txt(s: String, x: float,y: float, w: float, px: int, color: Color,align := CENTRE,bold := false) -> void:
	s=L.t(s)
	var f := _em if bold else _font
	var fs := px
	while fs>13 and f.get_string_size(s,LEFT,-1,fs).x>w:
		fs -= 1
	var t := s
	if f.get_string_size(t,LEFT,-1,fs).x>w:
		while t.length()>1 and f.get_string_size(t+"…",LEFT,-1,fs).x>w:
			t = t.left(-1)
		t += "…"
	var pt := Vector2(x,y+(f.get_ascent(fs)-f.get_descent(fs))*.5)
	_ink.draw_string(f,pt+Vector2(0,1.3),t,align,w,fs,Color("00000080"))
	_ink.draw_string(f,pt,t,align,w,fs,color)

func _paragraph(s: String,y: float,room: float,px: int,w := 600.,ink := WHITE) -> void:
	s=L.t(s)
	var lines := PackedStringArray()
	var fs := px
	while fs>=13:
		lines.clear()
		for paragraph in s.split("\n"):
			var line := ""
			for word in paragraph.split(" ",false):
				var t := line+" "+word if not line.is_empty() else word
				if not line.is_empty() and _font.get_string_size(t,LEFT,-1,fs).x>w:
					lines.append(line)
					line = word
				else:
					line = t
			lines.append(line)
		if lines.size()*fs*1.35<=room or fs==13:
			break
		fs -= 1
	for i in lines.size():
		_txt(lines[i],(720.-w)*.5,y+(i-(lines.size()-1)*.5)*fs*1.35,w,fs,ink)

func _capsule(a: Vector2,b: Vector2,w: float,col: Color) -> void:
	if a.distance_to(b)>.01:
		_line(a,b,col,w)
	_ink.draw_circle(a,w*.5,col,true,-1,true)
	_ink.draw_circle(b,w*.5,col,true,-1,true)

func _leaf(p: Vector2,d: Vector2,w: float,c: Color) -> void:
	var n := d.normalized().orthogonal()*w
	_shape([p,p+d*.29+n*.87,p+d*.57+n,p+d,p+d*.54-n*.6,p+d*.30-n*.52],c)
	_line(p,p+d*.79,Color("142922"),1.1)

func _sprig(p: Vector2,d: Vector2,signum: float,col: Color) -> void:
	var n := d.normalized().orthogonal()*signum
	var pts := PackedVector2Array()
	for i in 23:
		var t := i/22.
		pts.append(p+d*t+n*sin(PI*t)*d.length()*.13)
	_ink.draw_polyline(pts,col,1.8,true)
	for j in 5:
		var v := 3+4*j
		var forward := (pts[v+1]-pts[v]).normalized()
		var broad := d.length()*(.17-.015*j)
		_leaf(pts[v],(forward*.66+n*.84)*broad,broad*.19,col)
		_leaf(pts[v+1],(forward*.87-n*.61)*broad*.86,broad*.16,col)
	_leaf(pts[21],(pts[22]-pts[20])*2.4,3.8,col)

func _draw() -> void:
	if _skin.is_empty():
		return
	_buttons.clear()
	if _mode=="home":
		draw_rect(Rect2(Vector2.ZERO,size),Color("071611"))
		draw_set_transform(_origin,0.,Vector2.ONE*_zoom)
		_home()
		draw_set_transform(Vector2.ZERO,0.,Vector2.ONE)
		return
	var h0 := size.y*.60
	draw_rect(Rect2(0,h0,size.x,size.y-h0),Color("081613"))
	draw_set_transform(_origin,0.,Vector2.ONE*_zoom)
	draw_texture_rect(_skin.pad,Rect2(0,0,720,_h),false)
	var heading := 119.
	if _mode=="home":
		heading = 132.+(_h-484.)*.28
	if _mode=="bag":
		heading = 133.+(_h-484.)*.195
	if _mode in ["settings","skills","map","trade","seal","equipment"]:
		heading = 76.
	if _mode=="transition":
		heading = 1.
	draw_texture_rect(_skin.top,Rect2(0,0,720,heading),false)
	# Mirrored inlaid twigs define the panel boundary and avoid labels.
	for side in [-1,1]:
		var x: float = 360.+side*349.
		var a := Vector2(x,_h-114.)
		var b := Vector2(x-side*16.,_h-43.)
		var c := Vector2(x-side*86.,_h-17.)
		_stroke([Vector2(x,198),a,b,c,Vector2(360.+side*42.,_h-17.)],Color("365147"),1.25)
		_sprig(b,Vector2(-side*90.,21.),side,Color("36564a"))
		_sprig(a,Vector2(-side*4.,-66.),-side,Color("27443c"))
		_sprig(Vector2(360.+side*9.,_h-19.),Vector2(side*88.,-8. if _mode=="game" else 0.),side,Color("345a4d"))
		_line(Vector2(360.+side*26.,7.),Vector2(360.+side*360.,7.),DULL,1.2)
		_line(Vector2(360.+side*12.,5.),Vector2(360.+side*134.,5.),Color("86c7ac"),1.6)
	_line(Vector2(0,2.),Vector2(720,2.),GOLD,2.4)
	_gem(Vector2(360,7),20.,7.,DULL)
	_gem(Vector2(360,8),12.,7.,Color("144b41"))
	_gem(Vector2(360,7),6.,5.,TEAL)
	_gem(Vector2(360,_h-21),9.,15.,Color("8b8757"))
	_gem(Vector2(360,_h-21),6.,12.,Color("1b574f"))
	_gem(Vector2(360,_h-22),3.,7.,TEAL)
	if _mode=="game":
		_status()
		_controller()
	else:
		_panel()
	draw_set_transform(Vector2.ZERO,0.,Vector2.ONE)

func _bar(x: float, y: float, w: float, value: float,col: Color,thick: float) -> void:
	var a := Vector2(x,y)
	var b := Vector2(x+w,y)
	_capsule(a,b,thick+4.,Color("465047"))
	_capsule(a,b,thick+2.,Color("07100e"))
	if value>0:
		var end := a.lerp(b,clampf(value*.01,0.,1.))
		_capsule(a,end,thick,col)
		_line(a-Vector2(0,thick*.22),end-Vector2(0,thick*.22),col.lightened(.43),thick*.19)

func _status() -> void:
	var q := Vector2(64,62)
	_disc(q,43.,_skin.rim)
	draw_circle(q,40.,INK)
	if _face:
		_disc(q,38.,_face)
	else:
		_disc(q,37.,_skin.lit)
		_sprig(q+Vector2(-11,21),Vector2(22,-43),1.,SAND)
	_ring(q,40.,Color("f1d497"),1.1)
	_gem(q+Vector2(0,40),8.,6.,GOLD)
	_gem(q+Vector2(0,40),4.,3.,TEAL)
	_txt("NIV.",116,46,57,17,SAND,CENTRE,true)
	_icon("heart",Vector2(201,38),12.,Color("ea8071"))
	_icon("spark",Vector2(201,64),12.,Color("65d9e7"))
	_txt("XP",181,89,40,15,GOLD,CENTRE,true)
	_line(Vector2(440,26),Vector2(440,96),Color("485344"),1.3)
	for j in 3:
		_medallion(["bag","map","pause"][j],Vector2(489.+j*87,63.),33.)
	if int(_state.get("points",0))>0:
		_badge(Vector2(514.,38.))
	_line(Vector2(16,117),Vector2(704,117),DULL,1.3)
	_line(Vector2(40,174),Vector2(680,174),EDGE,1.5)
	var at := Vector2(47,145)
	_ring(at,17.,Color("6b8c76"),1.3)

func _draw_arrow() -> void:
	_shape([Vector2(0,-15),Vector2(-8,9),Vector2(0,5),Vector2(8,9)],TEAL)

func _draw_meters() -> void:
	_txt("%02d" % int(_state.get("level",1)),114,76,61,29,WHITE,CENTRE,true)
	var hp := float(_state.get("hp",100))
	_bar(226,38,132,hp,Color("d76558"),12.)
	_bar(226,64,185,float(_state.get("stamina",100)),Color("3fafbe"),11.)
	_bar(226,89,185,float(_state.get("xp",0)),Color("76c592"),6.)
	_txt(str(int(hp)),369,37,49,20,WHITE,CENTRE,true)

func _draw_objective() -> void:
	var message := str(_state.get("toast",""))
	var boss := int(_state.get("boss_hp",-1))
	var y := 145.
	if boss>=0 and not message.is_empty():
		_txt(message,82,132,603,18,TEAL,LEFT,true)
		y = 156.
	elif _state.has("sector"):
		_txt(_place(),82,132,484,18,TEAL,LEFT,true)
		if _state.has("subgoal"):
			_txt(L.t("Objectif %d/3") % _subgoal(),565,132,118,17,DIM,RIGHT,true)
		y = 156.
	if boss>=0:
		_txt(str(_state.get("boss",_state.get("objective","Bramor"))),82,y,342,22,WHITE,LEFT,true)
		_bar(452,y,180,boss,Color("d57554"),11.)
		_txt(str(boss)+" %",642,y,64,16,WHITE)
	elif message!="":
		_txt(message,82,y,602,22,WHITE if y>145. else TEAL,LEFT,true)
	else:
		_txt(str(_state.get("objective","")),82,y,494,22,WHITE,LEFT,true)

func _draw_distance() -> void:
	if not _distance_label.is_empty():
		_txt(_distance_label,584,156. if _state.has("sector") else 145.,99,21,SAND,RIGHT,true)

func _badge(p: Vector2) -> void:
	draw_circle(p,12.,INK,true,-1,true)
	draw_circle(p,9.,TEAL,true,-1,true)
	_line(p-Vector2(5,0),p+Vector2(5,0),INK,2.1)
	_line(p-Vector2(0,5),p+Vector2(0,5),INK,2.1)

func _controller() -> void:
	var c := _joy
	var r := _jr
	draw_circle(c,r+8,Color("061310"),true,-1,true)
	_ring(c,r+5,Color("314d42"),2.)
	_disc(c,r,_skin.disc)
	_ring(c,r,Color("537563"),2.0)
	_ring(c,r-9,Color("325649"),1.6)
	_ring(c,r-23,Color("1c3e36"),1.4)
	var t := clampf((_h-180.)/396.,.77,1.08)
	var y := 174.+(_h-174.)*.438
	_medallion("jump",Vector2(539,y-104*t),52*t,str(_state.get("air","Saut")))
	_medallion("sprint",Vector2(424,y),51*t,"Course")
	_medallion("interact",Vector2(650,y),51*t,str(_state.get("interact_label","Agir")))
	_medallion("attack",Vector2(539,minf(y+108*t,_h-58.-61*t)),61*t,"Riposte" if _state.get("counter",false) else "Attaque")
	_medallion("defend",Vector2(343,y-94*t),38*t,str(_state.get("defense","Parade")))
	_medallion("center",Vector2(337,y+104*t),35*t,"Vue")
	_txt("Déplacer",58,c.y+r+32.,198,19,DIM)

func _draw_directions() -> void:
	var c := _joy
	var r := _jr
	for j in 4:
		var a := j*PI*.5
		var dir := Vector2.from_angle(a)
		var at := c+dir*(r-5.)
		var cross := dir.orthogonal()
		var col := TEAL if _direction_mask & (1<<j) else Color("8cceae")
		_ring(c,r-4.,col,2.3,a+.13,a+PI*.5-.13)
		_shape([at+dir*11.,at+cross*7.,at-dir*11.,at-cross*7.],Color("477966"))
		_shape([at+dir*7.,at+cross*3.,at-dir*6.,at-cross*3.],col)
		_stroke([at-dir*33.+cross*10.,at-dir*24.,at-dir*33.-cross*10.],col,2.6)

func _draw_knob() -> void:
	var held := _stick_id != -100
	var k := Vector2.ZERO
	var kr := _jr*.402
	_ink.draw_circle(k+Vector2(0,5),kr+6.,Color("020e0c88"),true,-1,true)
	_disc(k,kr+4,_skin.bevel)
	_disc(k,kr,_skin.knob)
	_ring(k,kr-4,Color("668579"),1.3)
	_ring(k,kr+3.,TEAL if held else Color("a6bbaa"),1.7,-2.90,-.34)
	_gem(k,10.,15.,Color("a7c7af"))
	_gem(k,6.,11.,Color("2b4d43"))
	_gem(k,3.,6.,TEAL)

func _medallion(id: String,c: Vector2,r: float,caption := "") -> void:
	_buttons[id] = [c,maxf(r+10.,42.)]
	var pressed := _held.values().has(id)
	var active := pressed or (id=="attack" and bool(_state.get("counter",false))) or (id=="sprint" and bool(_state.get("sprint",false))) or (id=="interact" and str(_state.get("interact_label","Agir"))!=L.t("Agir"))
	if pressed:
		c += Vector2(0,3.)
	draw_circle(c+Vector2(0,3),r+4.,Color("030d0c"),true,-1,true)
	_ring(c,r+5.,Color("366152") if active else Color("37493f"),1.4)
	_disc(c,r+1,_skin.rim)
	draw_circle(c,r-1.6,INK,true,-1,true)
	_disc(c,r-4.,_skin.lit if active or id=="attack" else _skin.disc)
	_ring(c,r-5.,TEAL if active else Color("64715a"),1.0)
	_ring(c,r+.35,TEAL if active else Color("ffe6b1"),1.5,-2.53,-.90)
	if r>38.:
		_gem(c-Vector2(0,r),6.,5.,Color("ebcc87"))
		_gem(c-Vector2(0,r),3.,3.,Color("6be2c0"))
	_icon(id,c+Vector2(0,1.8),r*.48,Color("051511"))
	_icon(id,c,r*.48,DULL if id=="defend" and not _state.get("ready",true) else (TEAL if active else SAND))
	if caption:
		_txt(caption,c.x-64.,c.y+r+20.,128.,18,TEAL if active else DIM,CENTRE,active)

func _icon(id: String,c: Vector2,r: float,col: Color) -> void:
	# Hand-built silhouettes in a 48-unit field, with fixed optical weights.
	draw_set_transform(_origin+c*_zoom,0.,Vector2.ONE*(_zoom*r/24.))
	var v := Vector2.ZERO
	match id:
		"heart":
			_shape([Vector2(0,20),Vector2(-19,0),Vector2(-21,-10),Vector2(-16,-18),Vector2(-8,-20),Vector2(0,-14),Vector2(8,-20),Vector2(16,-18),Vector2(21,-10),Vector2(19,0)],col)
		"spark":
			_shape([Vector2(4,-23),Vector2(-15,3),Vector2(-3,3),Vector2(-8,22),Vector2(16,-5),Vector2(4,-5),Vector2(10,-23)],col)
		"jump":
			_shape([Vector2(-20,-2),Vector2(0,-23),Vector2(20,-2),Vector2(7,-6),Vector2(7,9),Vector2(-7,9),Vector2(-7,-6)],col)
			_ring(Vector2(0,-29),48.,col,3.8,1.14,2.)
			_line(Vector2(-18,10),Vector2(-18,3),col,2.)
			_line(Vector2(18,10),Vector2(18,3),col,2.)
		"defend":
			_shape([Vector2(0,-23),Vector2(-20,-15),Vector2(-17,5),Vector2(-11,14),Vector2(0,23),Vector2(11,14),Vector2(17,5),Vector2(20,-15)],col)
			_shape([Vector2(0,-17),Vector2(14,-12),Vector2(11,4),Vector2(0,17)],INK)
			_gem(v,5,8,TEAL)
		"attack":
			_shape([Vector2(-8,2),Vector2(13,-19),Vector2(23,-22),Vector2(20,-12),Vector2(-1,9)],col)
			_capsule(Vector2(-14,1),Vector2(-1,14),4.,col)
			_capsule(Vector2(-8,8),Vector2(-17,17),5.,col)
			_gem(Vector2(-19,19),5.,5.,col)
			_line(Vector2(-4,6),Vector2(17,-15),INK,1.1)
		"sprint":
			draw_circle(Vector2(11,-17),5.4,col,true,-1,true)
			_capsule(Vector2(5,-9),Vector2(-3,2),8.,col)
			_stroke([Vector2(-14,-4),Vector2(-6,-11),Vector2(4,-9),Vector2(12,-2),Vector2(21,-9)],col,4.7)
			_stroke([Vector2(-2,1),Vector2(9,8),Vector2(5,20)],col,5.6)
			_stroke([Vector2(-3,1),Vector2(-11,11),Vector2(-23,11)],col,5.2)
			_line(Vector2(-21,-12),Vector2(-14,-12),col,2.4)
			_line(Vector2(-24,1),Vector2(-12,1),col,2.5)
		"interact":
			_shape([Vector2(-11,21),Vector2(-13,10),Vector2(-20,0),Vector2(-16,-4),Vector2(-10,1),Vector2(-9,-7),Vector2(16,-5),Vector2(16,6),Vector2(9,21)],col)
			for j in 4:
				var x := -8.+j*7.2
				_capsule(Vector2(x,2),Vector2(x*1.22,[-17.,-21.,-18.,-12.][j]),5.8,col)
			_capsule(Vector2(-13,8),Vector2(-21,-3),6.2,col)
			_line(Vector2(-10,17),Vector2(11,17),INK,1.25)
		"center":
			_ring(v,17.,col,3.1)
			_ring(v,6.6,col,3.4)
			for j in 4:
				var d := Vector2.from_angle(PI*.5*j)
				_line(d*13.,d*24.,col,3.5)
		"bag":
			_stroke([Vector2(-7,-10),Vector2(-7,-18),Vector2(-4,-21),Vector2(4,-21),Vector2(7,-18),Vector2(7,-10)],col,3.)
			_shape([Vector2(-20,-7),Vector2(-14,-14),Vector2(14,-14),Vector2(20,-7),Vector2(20,15),Vector2(16,19),Vector2(-16,19),Vector2(-20,15)],col)
			_stroke([Vector2(-20,-3),Vector2(-12,4),Vector2(12,4),Vector2(20,-3)],INK,2.6)
			draw_rect(Rect2(-4,0,8,9),INK)
			draw_rect(Rect2(-1.5,2,3,4),col)
		"map":
			_stroke([Vector2(-21,-16),Vector2(-7,-21),Vector2(7,-15),Vector2(21,-20),Vector2(21,15),Vector2(7,20),Vector2(-7,14),Vector2(-21,20),Vector2(-21,-17)],col,3.2)
			_line(Vector2(-7,-19),Vector2(-7,14),col,2.)
			_line(Vector2(7,-14),Vector2(7,18),col,2.)
			draw_circle(Vector2(2,-4),10.,INK,true,-1,true)
			draw_circle(Vector2(2,-4),7.7,col,true,-1,true)
			_shape([Vector2(-5,-1),Vector2(9,-1),Vector2(2,10)],col)
			draw_circle(Vector2(2,-4),3.6,INK,true,-1,true)
		"pause":
			for x in [-9,9]:
				_capsule(Vector2(x,-14),Vector2(x,14),8.5,col)
		"seed":
			_shape([Vector2(0,-21),Vector2(13,0),Vector2(12,12),Vector2(4,20),Vector2(-5,20),Vector2(-13,11),Vector2(-14,1)],col)
			_line(Vector2(-5,11),Vector2(2,-10),INK,2.)
			_line(Vector2(-2,4),Vector2(7,0),INK,2.)
	draw_set_transform(_origin,0.,Vector2.ONE*_zoom)

func _option(id: String,word: String,x: float,y: float,w: float,accent := false,enabled := true) -> void:
	if enabled:
		_buttons[id] = Rect2(x,y-37,w,74)
	var a := Rect2(x+4,y-32,w-8,64)
	var pressed := _held.values().has(id)
	var active := accent or pressed
	var shade := StyleBoxFlat.new()
	shade.set_corner_radius_all(17)
	shade.set_border_width_all(2)
	shade.bg_color = Color("214f43") if active else Color("162e29")
	shade.border_color = Color("74c6a9") if active else Color("837a55")
	if not enabled:
		shade.bg_color = INK
		shade.border_color = EDGE
	shade.anti_aliasing = true
	draw_style_box(shade,a)
	var tint := (WHITE if active else SAND) if enabled else DIM
	if id=="difficulty":
		_txt("Difficulté",x+16,y-14,w-65,17,GOLD,CENTRE,true)
		_txt(word,x+16,y+10,w-65,23,tint,CENTRE,true)
		var at := Vector2(x+w-35,y)
		_ring(at,10.5,TEAL,2.4,.48,5.95)
		_shape([at+Vector2(4,-4),at+Vector2(15,-9),at+Vector2(12,1)],TEAL)
	else:
		_txt(word,x+12,y,w-24,24,tint,CENTRE,true)
	if id=="settings" and (_state.get("can_update",false) or _state.get("downloading",false)):
		var badge := Vector2(x+w-12.,y-25.)
		draw_circle(badge,10.,INK,true,-1,true)
		draw_circle(badge,7.,TEAL,true,-1,true)

# Lettrage dessiné pour garder les empattements identiques sur chaque appareil.
func _lettering(center: Vector2,k: float,ink: Color) -> void:
	draw_set_transform(_origin+(center-Vector2(166.*k,0.))*_zoom,0.,Vector2.ONE*_zoom*k)
	for mark in [[7,19],[46,15],[69,16],[126,19],[178,19],[217,15],[242,15],[290,19],[325,19]]:
		var x := float(mark[0])
		_line(Vector2(x-mark[1]*.5,-25),Vector2(x+mark[1]*.5,-25),ink,2.2)
	for x in [242,290,325]:
		_line(Vector2(x-10,25),Vector2(x+10,25),ink,2.2)
	# V
	_shape([Vector2(3,-25),Vector2(11,-25),Vector2(30,18),Vector2(26,28)],ink)
	_line(Vector2(46,-25),Vector2(26,27),ink,3.3)
	# E et L
	for x in [69.,126.]:
		_line(Vector2(x,-25),Vector2(x,25),ink,7.)
		_line(Vector2(x-9,25),Vector2(x+31,25),ink,3.)
		_shape([Vector2(x+25,25),Vector2(x+33,14),Vector2(x+31,26)],ink)
	_line(Vector2(69,-25),Vector2(99,-25),ink,3.)
	_shape([Vector2(92,-25),Vector2(99,-26),Vector2(101,-15)],ink)
	_line(Vector2(69,-1),Vector2(93,-1),ink,3.)
	_line(Vector2(94,-8),Vector2(94,6),ink,2.5)
	# U
	var curve := [Vector2(174.5,-25),Vector2(181.5,-25)]
	for i in 25:
		var v := Vector2.from_angle(PI*(1.-i/24.))
		curve.append(Vector2(198.425,6.)+v*16.925)
	curve.append(Vector2(215.35,-25))
	curve.append(Vector2(218.65,-25))
	for i in 25:
		var v := Vector2.from_angle(PI*i/24.)
		curve.append(Vector2(196.575,6.)+v*Vector2(22.075,20.7))
	_shape(curve,ink)
	# M et I
	_line(Vector2(242,-25),Vector2(242,25),ink,3.3)
	_shape([Vector2(241,-25),Vector2(249,-25),Vector2(268,17),Vector2(265,26)],ink)
	_line(Vector2(265,24),Vector2(288,-25),ink,3.3)
	for x in [290,325]:
		_line(Vector2(x,-25),Vector2(x,25),ink,7.)
	draw_set_transform(_origin,0.,Vector2.ONE*_zoom)

func _brand(y: float,k: float) -> void:
	_lettering(Vector2(360,y+3),k,Color("865328"))
	_lettering(Vector2(360,y),k,Color("ffe5a0"))
	for side in [-1,1]:
		var root := Vector2(360.+side*(177.*k+8.),y+11.)
		_sprig(root,Vector2(side*(296.-177.*k),-27.),side,Color("82aa78"))
		_gem(root+Vector2(side*11,-17),4,7,TEAL)

func _home_label(s: String, x: float,y: float,w: float,px: int, color: Color, align := CENTRE,bold := false) -> void:
	var old_font := _font
	var old_em := _em
	_font = _home_font
	_em = _home_bold
	_txt(s,x,y,w,px,color,align,bold)
	_font = old_font
	_em = old_em

func _home_rounded_gradient(rect: Rect2,r: float,tex: Texture2D) -> void:
	var points := PackedVector2Array()
	var uv := PackedVector2Array()
	for i in 4:
		var cx := rect.end.x-r if i==0 or i==3 else rect.position.x+r
		var cy := rect.end.y-r if i==0 or i==1 else rect.position.y+r
		var start := i*PI*.5
		for j in 17:
			var p := Vector2(cx,cy)+Vector2.from_angle(start+PI*.5*j/16.)*r
			points.append(p)
			uv.append((p-rect.position)/rect.size)
	draw_polygon(points,PackedColorArray([Color.WHITE]),uv,tex)

func _home_box(rect: Rect2,id: String,accent := false) -> void:
	var active := accent or _held.values().has(id)
	var border := StyleBoxFlat.new()
	border.set_corner_radius_all(roundi(rect.size.y*.32))
	border.set_border_width_all(3 if active else 2)
	border.border_color = Color("ffe6a0") if active else Color("c29b55")
	border.bg_color = Color("195c41") if active else Color("112d23")
	border.shadow_color = Color("00000080")
	border.shadow_size = 8
	border.shadow_offset = Vector2(0,4)
	border.anti_aliasing = true
	draw_style_box(border,rect)
	var inset := rect.grow(-5.)
	var fill := StyleBoxFlat.new()
	fill.set_corner_radius_all(roundi(inset.size.y*.32))
	fill.set_border_width_all(1)
	fill.border_color = Color("a6f5c2") if active else Color("526743")
	fill.bg_color = Color("205d44") if active else Color("102b23")
	fill.anti_aliasing = true
	draw_style_box(fill,inset)
	_home_rounded_gradient(inset.grow(-1.5),maxf(2.,inset.size.y*.32-1.6),_skin.home_cta if active else _skin.home_card)
	if active:
		_line(Vector2(rect.position.x+rect.size.x*.25,rect.position.y+2),Vector2(rect.position.x+rect.size.x*.75,rect.position.y+2),Color("fff1a7"),2.4)
	if not id.is_empty(): _buttons[id]=rect

func _home_chevron(p: Vector2,side: int,k: float,ink := SAND) -> void:
	_stroke([p+Vector2(-side*6*k,-11*k),p+Vector2(side*5*k,0),p+Vector2(-side*6*k,11*k)],ink,3.8*k)

func _home_icon(kind: String,p: Vector2,r: float) -> void:
	if kind=="leaf":
		_leaf(p+Vector2(0,r*.58),Vector2(-r*.64,-r*1.22),r*.25,SAND)
		_leaf(p+Vector2(-r*.02,r*.23),Vector2(r*.71,-r*.91),r*.25,Color("d4d795"))
	elif kind=="gear":
		for i in 8:
			var delta := Vector2.from_angle(i*TAU/8.)
			_capsule(p+delta*r*.81,p+delta*r*1.06,r*.31,SAND)
		draw_circle(p,r*.88,SAND,true,-1,true)
		draw_circle(p,r*.45,Color("102b23"),true,-1,true)
	elif kind=="book":
		for side in [-1,1]:
			_shape([p+Vector2(side*3,-r*.72),p+Vector2(side*r*.87,-r*.91),p+Vector2(side*r*.87,r*.68),p+Vector2(side*3,r*.88)],SAND)
		_line(p+Vector2(0,-r*.74),p+Vector2(0,r*.98),Color("102b23"),2.3)
	elif kind=="difficulty":
		_icon("attack",p,r,SAND)
	else:
		_icon("seed",p,r,TEAL)

func _home() -> void:
	draw_rect(Rect2(0,0,720,_h),Color("081c15"))
	var art_height := _h*.485
	# Artwork is shown unchanged above the menu. The mockup's sample text and buttons are outside the displayed region.
	var source := Rect2(0,0,_home_art.get_width(),floorf(_home_art.get_height()*.482))
	draw_texture_rect_region(_home_art,Rect2(0,0,720,art_height),source)
	var sy := (_h-art_height)/800.
	var y := art_height
	draw_texture_rect(_skin.home_bg,Rect2(0,y,720,800*sy),false)
	var records := Array(_state.get("slots",[]))
	var found := false
	for record in records:
		if str(record)!="Nouvelle partie": found=true
	var warm := Color("ffe5aa")
	var rim := Color("c3a15e")
	var cta := Rect2(57,y+8*sy,606,88*sy)
	_home_box(cta,"continue_saved",true)
	_home_label("Reprendre l’aventure" if found else "Commencer l’aventure",85,cta.get_center().y,518,37,warm,CENTRE,true)
	_home_chevron(Vector2(629,cta.get_center().y),1,1.3,warm)
	_sprig(Vector2(47,cta.end.y-3),Vector2(54,-24*sy),1,rim)
	_sprig(Vector2(673,cta.end.y-3),Vector2(-54,-24*sy),-1,rim)
	var heading := y+126*sy
	_home_label("Mes sauvegardes",193,heading,334,27,warm,CENTRE,true)
	for side in [-1,1]:
		_line(Vector2(360+side*155,heading),Vector2(360+side*331,heading),DULL,1.1)
		_sprig(Vector2(360+side*139,heading),Vector2(side*54,-8*sy),side,rim)
	# A distinct touch target and dynamic progression for each save file.
	for i in 3:
		var label := str(records[i]) if records.size()>i else "Nouvelle partie"
		var fresh := label=="Nouvelle partie"
		var row := Rect2(46,y+(157+106*i)*sy,628,91*sy)
		var id := "slot%d"%(i+1)
		_home_box(row,id,_held.values().has(id))
		var at := Vector2(106,row.get_center().y)
		var rad := minf(34.,row.size.y*.39)
		_disc(at,rad,_skin.disc)
		_ring(at,rad+1.5,rim,1.9)
		if fresh: _home_icon("leaf",at,rad*.62)
		elif _face: _disc(at,rad-2.,_face)
		else: _home_icon("seed",at,rad*.65)
		_line(Vector2(158,row.position.y+row.size.y*.22),Vector2(158,row.end.y-row.size.y*.22),DULL,1.2)
		_home_label(L.t("Partie %d")%(i+1),183,at.y-15*sy,400,29,warm,LEFT,true)
		_home_label(label,183,at.y+17*sy,408,22,SAND,LEFT)
		if fresh:
			_capsule(Vector2(626-10,at.y),Vector2(626+10,at.y),3.7,warm)
			_capsule(Vector2(626,at.y-10),Vector2(626,at.y+10),3.7,warm)
		else:
			_home_chevron(Vector2(626,at.y),1,1.1)
	# Selector supports both directions and keeps the existing difficulty logic.
	var divider := y+489*sy
	_line(Vector2(72,divider),Vector2(630,divider),DULL,1.1)
	_gem(Vector2(360,divider),8.,6.,rim)
	var difficulty := Rect2(46,y+510*sy,628,76*sy)
	_home_box(difficulty,"")
	_home_icon("difficulty",Vector2(100,difficulty.get_center().y),19.)
	_home_label("Difficulté",137,difficulty.get_center().y,183,27,warm,LEFT,true)
	var chooser := Rect2(311,difficulty.position.y+9*sy,347,difficulty.size.y-18*sy)
	_home_box(chooser,"")
	_buttons["difficulty_prev"]=Rect2(chooser.position.x,chooser.position.y,75,chooser.size.y)
	_buttons["difficulty"]=Rect2(chooser.position.x+75,chooser.position.y,chooser.size.x-75,chooser.size.y)
	_home_chevron(Vector2(chooser.position.x+31,chooser.get_center().y),-1,.8)
	_home_chevron(Vector2(chooser.end.x-31,chooser.get_center().y),1,.8)
	_home_label(str(_state.get("difficulty","Aventure")),chooser.position.x+61,chooser.get_center().y,chooser.size.x-122,28,warm,CENTRE,true)
	for i in 2:
		var id := "settings" if i==0 else "credits"
		var rect := Rect2(46+i*324,y+613*sy,304,80*sy)
		_home_box(rect,id)
		_home_icon("gear" if i==0 else "book",Vector2(rect.position.x+56,rect.get_center().y),20.)
		_home_label("Réglages" if i==0 else "Crédits",rect.position.x+86,rect.get_center().y,rect.size.x-100,29,warm,CENTRE,true)
		if i==0 and (_state.get("can_update",false) or _state.get("downloading",false)):
			draw_circle(Vector2(rect.end.x-18,rect.position.y+12),7.,TEAL,true,-1,true)
	var footer := "SYNC 30 NUMÉRIQUE"
	var color := SAND
	if _state.get("downloading",false): footer="Téléchargement en cours"
	elif _state.get("can_update",false): footer="Mise à jour disponible"
	if footer!="SYNC 30 NUMÉRIQUE": color=TEAL
	_home_label(footer,70,y+739*sy,470,18,color,CENTRE,true)
	_home_label("v"+str(_state.get("version","0.5.2")),564,y+739*sy,102,17,SAND,RIGHT)
	for side in [-1,1]:
		var edge: float = 360.+side*339.
		_stroke([Vector2(edge,y+119*sy),Vector2(edge,y+710*sy),Vector2(edge-side*15,y+765*sy),Vector2(360.+side*20,y+765*sy)],DULL,1.5)
		_sprig(Vector2(edge-side*15,y+763*sy),Vector2(-side*49,-13*sy),side,rim)
	_gem(Vector2(360,y+765*sy),8.,11.,rim)
	_gem(Vector2(360,y+765*sy),4.,6.,TEAL)

func _settings() -> void:
	var extra := _h-484.
	var enabled := bool(_state.get("auto_update",false))
	var ready_to_load := bool(_state.get("can_update",false))
	var running := bool(_state.get("downloading",false))
	_txt("Réglages",64,44,297,31,SAND,LEFT,true)
	_txt(L.t("Version ")+str(_state.get("version","")),359,46,297,20,DIM,RIGHT)
	var choices: Array = [
		["language","Langue",L.NAMES[L.LANGS.find(L.language)]],
		["voice_language","Voix",L.NAMES[L.LANGS.find(L.voice_language)]],
		["graphics","Qualité graphique",L.t(str(_state.get("graphics","Élevé")))],
		["audio","Audio",L.t("Son activé" if _state.get("sound",true) else "Son coupé")],
		["vibration","Vibrations",L.t("Oui" if _state.get("vibration",true) else "Non")],
		["toggle_update","Mise à jour automatique",L.t("Oui" if enabled else "Non")]]
	for i in choices.size():
		var y:=84.+i*(33.+extra*.040)
		var entry: Array=choices[i]
		_buttons[entry[0]]=Rect2(61,y-16.,598,32)
		_txt(entry[1],65,y,330,21,WHITE,LEFT,true)
		_txt(entry[2]+"  ›",384,y,271,21,TEAL,RIGHT,true)
		_line(Vector2(62,y+16),Vector2(658,y+16),EDGE,1.1)
	var status:=str(_state.get("update_status","")).strip_edges().replace("\n"," ")
	if status.is_empty(): status="Mise à jour disponible" if ready_to_load else "Mises à jour de Velumi"
	if status.length()>130: status=status.left(129)+"…"
	_paragraph(status,287.+extra*.33,46.+extra*.12,19,592,TEAL)
	var row:=342.+extra*.60
	_option("check_update","Vérifier les mises à jour",61,row,598,false,not running)
	var last:=_h-67.
	if running or ready_to_load:
		_option("cancel_update" if running else "install_update","Annuler" if running else "Télécharger et installer",61,last,387,not running)
		_option("back_settings","Retour",456,last,203)
	else:
		_option("back_settings","Retour",208,last,304,true)

func _track(y: float,ch: int) -> void:
	_line(Vector2(117,y),Vector2(603,y),DULL,1.8)
	if ch>1:
		_line(Vector2(117,y),Vector2(117.+(ch-1)*54.,y),TEAL,2.)
	for i in 10:
		var p := Vector2(117.+i*54.,y)
		var current := ch==i+1
		var w := 9. if current else 6.
		_gem(p,w+3.,w+5.,INK)
		_gem(p,w,w+2.,SAND if current else (TEAL if i<ch else DULL))
		if current:
			_gem(p,w-3.,w-1.,Color("197560"))
			_gem(p,3.,5.,TEAL)

func _journal(ch: int,title: String,info: String,notice: String) -> void:
	var extra := _h-484.
	var quests := Array(_state.get("optional",[]))
	var hp := clampi(int(_state.get("hp",100)),0,100)
	var count := int(_state.get("resources",0))
	var allow := count>=2 and hp<100
	_txt("Journal",53,43.+extra*.06,141,29,SAND,LEFT,true)
	_txt(L.t("Chapitre %d  ·  %s") % [ch,title],195,44.+extra*.06,470,22,WHITE,RIGHT,true)
	var place_y := 77.+extra*.125
	_txt(L.t("Secteur %d/8") % _sector(),53,place_y,161,22,TEAL,LEFT,true)
	_txt(str(_state.get("sector_name","")),224,place_y,441,22,SAND,LEFT,true)
	var primary := 110.+extra*.195
	_txt(L.t("Objectif %d/3") % _subgoal(),53,primary,161,22,TEAL,LEFT,true)
	_txt(info,224,primary,441,23,WHITE,LEFT,true)
	_line(Vector2(54,primary+23),Vector2(666,primary+23),DULL,1.)
	_txt("Quêtes annexes",54,158.+extra*.27,615,21,SAND,LEFT,true)
	for i in 4:
		var p := Vector2(67.,189.+extra*.34+i*(31.+extra*.101))
		var task := str(quests[i]) if quests.size()>i else "À découvrir"
		var parts := task.split("·",true,1)
		var score := parts[0].strip_edges().split("/")
		var checked := score.size()==2 and score[0].is_valid_int() and score[1].is_valid_int() and int(score[1])>0 and int(score[0])>=int(score[1])
		_gem(p,9,10,TEAL if checked else DULL)
		_gem(p,7,8,INK)
		if checked:
			_stroke([p+Vector2(-5,0),p+Vector2(-1,4),p+Vector2(7,-6)],TEAL,2.6)
		if parts.size()==2:
			_txt(parts[0].strip_edges(),91,p.y,74,21,TEAL if checked else SAND,LEFT,true)
			_txt(parts[1].strip_edges(),172,p.y,492,21,DIM if checked else WHITE,LEFT)
		else:
			_txt(task,91,p.y,574,21,WHITE,LEFT)
	var seam := 307.+extra*.715
	_line(Vector2(54,seam),Vector2(666,seam),DULL,1.)
	_icon("seed",Vector2(66,seam+26),14.,TEAL)
	_txt(L.t("%d ressource%s") % [count,"s" if count>1 else ""],91,seam+26,267,21,WHITE,LEFT,true)
	_icon("heart",Vector2(475,seam+26),12.,Color("ea8071"))
	_txt(L.t("Vie  %d / 100") % hp,497,seam+26,171,21,WHITE,LEFT,true)
	var hint := "Fabrique un soin avec 2 ressources." if allow else ("Ta vie est au maximum." if hp==100 else "Il te faut 2 ressources pour te soigner.")
	_txt(notice if notice else hint,50,361.+extra*.835,620,19,TEAL if notice else DIM)
	_option("craft","Créer un soin",39,_h-72.,166,allow,allow)
	_option("skills","Talents",206,_h-72.,134)
	if int(_state.get("points",0))>0:
		_badge(Vector2(326.,_h-98.))
	_option("equipment","Équipement",341,_h-72.,192)
	_option("resume","Retour",534,_h-72.,147,not allow)

func _panel() -> void:
	var cx := 360.
	var cy := _h*.5
	var bottom := _h-89.
	var extra := _h-484.
	var info := str(_state.get("objective",""))
	var title := str(_state.get("title","L’Éveil des Racines"))
	var notice := str(_state.get("toast",""))
	var ch := clampi(int(_state.get("chapter",1)),1,10)
	if _mode=="home":
		_home()
		return
	if _mode=="settings":
		_settings()
		return
	if _mode=="bag":
		_journal(ch,title,info,notice)
		return
	if _mode in ["equipment","trade","seal"]:
		_adventure_panel()
		return
	if _mode=="skills":
		_talents()
		return
	if _mode=="transition":
		_transition(ch,title)
		return
	if _mode=="map":
		_map(info)
		return
	var finish := "Le Souffle des Bois" if ch==10 else L.t("Chapitre %d terminé") % ch
	var label := {"dialogue":str(_state.get("speaker","Maelor")),"pause":"Pause","credits":"Crédits","dead":"Souffle épuisé","victory":finish}
	_txt(str(label.get(_mode,"VELUMI")),68,56,584,34,SAND,CENTRE,true)
	if _mode in ["pause","victory"]:
		_track(97.,ch)
	else:
		for side in [-1,1]:
			_line(Vector2(cx+side*14.,111),Vector2(cx+side*244.,111),Color("675f43"),1.6)
			_gem(Vector2(cx+side*244.,111),5.,4.,GOLD)
		_gem(Vector2(cx,111),7.,11.,TEAL)
	match _mode:
		"dialogue":
			_paragraph(str(_state.get("speech","")), (bottom+88.)*.5,bottom-179.,29,590)
			var choices := Array(_state.get("choices",[]))
			if choices.size()==2:
				_option("choose_a",str(choices[0]),43,bottom,311,true)
				_option("choose_b",str(choices[1]),366,bottom,311,true)
			else:
				_option("continue","Continuer",208,bottom,304,true)
		"pause":
			if _confirm:
				_paragraph("Repartir du début et remplacer ta sauvegarde ?",(bottom+90.)*.5,bottom-188.,27,525)
				_option("_cancel","Annuler",61,bottom,290,true)
				_option("restart","Recommencer",369,bottom,290)
			else:
				_txt(L.t("Chapitre %d  ·  %s") % [ch,title],40,133.+extra*.11,640,25,WHITE,CENTRE,true)
				_txt(notice if notice else info,46,168.+extra*.22,628,22,TEAL if notice else DIM)
				var row := 225.+extra*.375
				var spacing := 74.+extra*.15
				_option("audio","Son activé" if _state.get("sound",true) else "Son coupé",61,row,290)
				_option("save","Sauvegarder",369,row,290)
				_option("_ask","Recommencer",61,row+spacing,290)
				_option("home","Accueil",369,row+spacing,290)
				_option("settings","Réglages",61,row+spacing*2.,290)
				_option("resume","Reprendre",369,row+spacing*2.,290,true)
				_txt("Glisse sur le paysage pour tourner la caméra.",42,_h-55.,636,19,DIM)
		"credits":
			_brand(171.+extra*.14,.85)
			_txt("Le Souffle des Bois",60,218.+extra*.27,600,24,WHITE,CENTRE,true)
			_txt("Un jeu de Sync 30 Numérique",48,265.+extra*.44,624,24,TEAL,CENTRE,true)
			_txt("Moteur Godot   ·   Textures Poly Haven",48,302.+extra*.58,624,20,DIM)
			_txt("Merci d’avoir fait ce chemin avec Veloluni.",48,340.+extra*.695,624,21,SAND)
			_option("home","Accueil",208,_h-77.,304,true)
		"dead":
			_paragraph("La brume t’a surpris. Retrouve ton souffle et retourne dans la clairière.",cy-15,bottom-180.,27,545)
			_option("retry","Réessayer",208,bottom,304,true)
		"victory":
			if _confirm and ch==10:
				_paragraph("Revenir au premier chapitre avec tes talents et ton expérience ? La nouvelle aventure remplacera cet épilogue.",cy-15,bottom-182.,26,595)
				_option("_cancel","Annuler",61,bottom,290,true)
				_option("replay","Rejouer",369,bottom,290)
				return
			var ending := str(_state.get("ending",""))
			if ending.is_empty():
				ending = "La lumière traverse de nouveau la canopée. Le chemin s’ouvre devant Veloluni."
			_txt("Épilogue" if ch==10 else title,48,136.+extra*.115,624,25,TEAL,CENTRE,true)
			_paragraph(ending,233.+extra*.45,143.+extra*.59,26,595)
			if ch==10:
				_txt(str(_state.get("results","Épilogue")),45,_h-148.,630,22,SAND)
				_option("home","Accueil",35,_h-79.,202)
				_option("credits","Crédits",258,_h-79.,202)
				_option("_ask","Rejouer +",481,_h-79.,202,true)
			else:
				_txt(L.t("Chapitre %d sur 10") % ch,42,_h-148.,636,21,DIM)
				_option("next","Chapitre suivant",162,_h-79.,396,true)
		_:
			_option("resume","Retour",208,bottom,304,true)

func _adventure_panel() -> void:
	var a: Dictionary=_state.adventure
	var extra:=_h-484.
	var shop:=_mode=="trade"
	var seal:=_mode=="seal"
	var message:=str(_state.get("toast",""))
	var head: String="Le sceau de pierre" if seal else ("Atelier" if shop else "Équipement")
	_txt(head,52,44,380,30,SAND,LEFT,true)
	_txt(L.t("Étape %d/3")%(int(a.step)+1) if seal else L.t("%d écus")%int(a.coins),434,44,235,23,TEAL,RIGHT,true)
	_line(Vector2(52,76),Vector2(668,76),DULL,1.3)
	if seal:
		_txt("L’inscription sur la pierre",50,107.+extra*.11,620,20,DIM)
		_txt(str(a.order),40,145.+extra*.19,640,27,SAND,CENTRE,true)
		var rules:=["Lis de gauche à droite.","Lis de droite à gauche.","Commence au milieu, va à droite, puis reviens au début."]
		_txt(rules[int(a.rule)],40,190.+extra*.32,640,21,WHITE)
		for j in 3:
			var at:=Vector2(157.+j*203,239.+extra*.45)
			_gem(at,11.,17.,[Color("ffd068"),Color("77edbb"),Color("a8b7ff")][j])
			_option("rune%d"%j,a.signs[j],at.x-98.,284.+extra*.58,196.)
		_txt(message if message else "Touche les trois signes dans le bon ordre.",48,_h-135.,624,20,TEAL)
		_option("resume","Retour",209,_h-74.,302)
		return
	for i in 3:
		var y:=116.+extra*.09+i*(75.+extra*.15)
		var level:=int(a.ranks[i])
		var cost:=int(a.prices[i])
		var ink: Color=[SAND,TEAL,Color("98cfff")][i]
		_icon(["attack","defend","sprint"][i],Vector2(77,y),21.,ink)
		_txt(a.items[i],120,y-13,192,23,WHITE,LEFT,true)
		_txt(a.effects[i],120,y+14,320,18,DIM,LEFT)
		for j in 5: _gem(Vector2(322+j*23,y-13),7.,9.,ink if level>j else DULL)
		if shop:
			var buy:=level<5 and cost<=int(a.coins)
			_option("buy%d"%i,L.t("%d écus")%cost if level<5 else "Rang max.",453,y,215,buy,buy)
		else:
			_txt("%d / 5"%level,455,y,192,23,ink,RIGHT,true)
	_line(Vector2(52,305.+extra*.5),Vector2(668,305.+extra*.5),EDGE,1.3)
	_txt(str(a.quest),53,330.+extra*.56,538,21,WHITE,LEFT,true)
	_txt("%d/%d"%[a.done,a.target],590,330.+extra*.56,78,21,TEAL,RIGHT,true)
	var hint: String="Achète un rang pour l’équiper." if shop else "Le marchand t’attend au départ du secteur."
	if int(a.done)>=int(a.target): hint="Contrat rempli · +25 écus et +70 XP"
	_txt(message if message else hint,46,361.+extra*.66,628,19,TEAL)
	_option("resume" if shop else "bag","Retour" if shop else "Journal",204,_h-72.,312,true)

func _talents() -> void:
	var ranks := Array(_state.get("skills",[]))
	var points := maxi(0,int(_state.get("points",0)))
	var extra := _h-484.
	var names := ["Puissance","Souffle","Cœur"]
	var details := ["+2 dégâts par rang","Récupération d’endurance +15 % par rang","−8 % de dégâts reçus par rang"]
	var colors := [Color("f9d690"),Color("70d3e2"),Color("f39885")]
	var icons := ["attack","spark","heart"]
	_txt("Talents",54,44,217,31,SAND,LEFT,true)
	var count_text := L.t("%d points disponibles") % points if points>1 else ("1 point disponible" if points==1 else "Aucun point disponible")
	_txt(count_text,262,46,403,22,TEAL if points>0 else DIM,RIGHT,true)
	_line(Vector2(54,76),Vector2(666,76),DULL,1.4)
	for i in 3:
		var y := 123.+extra*.13+i*(87.+extra*.265)
		var level := clampi(int(ranks[i]),0,5) if i<ranks.size() else 0
		var ready_to_raise := level<5 and points>0
		var at := Vector2(83.,y)
		var tint: Color = colors[i]
		_disc(at,32.,_skin.rim)
		draw_circle(at,30.,INK,true,-1,true)
		_disc(at,27.,_skin.disc)
		_icon(icons[i],at,17.,tint)
		_txt(names[i],133,y-15.,161,25,WHITE,LEFT,true)
		for j in 5:
			var pin := Vector2(307.+j*23,y-15.)
			_gem(pin,8.,10.,tint if level>j else DULL)
			_gem(pin,5.,7.,tint.lightened(.38) if level>j else INK)
		_txt("%d/5" % level,423,y-15.,58,20,SAND,CENTRE,true)
		_txt(details[i],134,y+16.,355,19,DIM,LEFT)
		_option("upgrade%d" % i,"Améliorer" if level<5 else "Rang max.",498,y,173,ready_to_raise,ready_to_raise)
		_line(Vector2(55,y+43.+extra*.13),Vector2(665,y+43.+extra*.13),EDGE,1.2)
	_txt("Chaque rang coûte 1 point.",50,_h-123.-extra*.085,620,19,DIM)
	_option("bag","Journal",206,_h-76.,308,true)

func _transition(ch: int,title: String) -> void:
	var t := _transition_time
	var c := Vector2(360.,_h*.31)
	var radius := clampf(_h*.109,52.,78.)
	var pulse := .5+.5*sin(t*3.)
	_txt(L.t("CHAPITRE  %02d") % ch,150,_h*.114,420,21,SAND,CENTRE,true)
	for side in [-1,1]:
		var inner := c+Vector2(side*(radius+17.),0.)
		_sprig(inner,Vector2(side*148.,-17.),side,Color("79a77b"))
		_sprig(inner,Vector2(side*97.,31.),-side,Color("4a8165"))
		_line(inner+Vector2(side*5.,0.),c+Vector2(side*288.,0.),DULL,1.3)
		_gem(c+Vector2(side*288.,0.),8.,5.,GOLD)
		_gem(c+Vector2(side*306.,0.),3.,3.,TEAL)
		for j in 6:
			var rise := fmod(t*.32+float(j)*.42,1.)
			var mote := inner+Vector2(side*(14.+float(j)*34.+sin(t+j)*3.),22.-rise*83.)
			_gem(mote,2.,4.,Color(SAND,sin(PI*rise)*.86))
	_disc(c,radius,_skin.lit)
	_ring(c,radius,Color("846839"),2.6)
	_ring(c,radius-6.,Color("81be9f"),1.1)
	for i in 8:
		var a := i*PI*.25
		var dir := Vector2.from_angle(a)
		var cross := dir.orthogonal()
		var end := dir*(radius*(.75 if i%2==0 else .5))
		var arm := (dir*.25+cross*.13)*radius
		var folded := (dir*.25-cross*.13)*radius
		_shape([c,c+arm,c+end,c+folded],Color("c68941") if i%2==0 else Color("769f79"))
		_shape([c,c+arm,c+end],SAND if i%2==0 else Color("ace3b3"))
		var begin := a+t*.45
		_ring(c,radius+6.,TEAL if i%2==0 else GOLD,2.,begin,begin+.53)
		_gem(c+Vector2.from_angle(begin+.66)*(radius+6.),2.,3.,SAND)
	_gem(c,13.,18.,INK)
	_gem(c,10.,15.,TEAL.lerp(WHITE,pulse))
	_gem(c,6.,10.,Color("218965"))
	_gem(c,3.,6.,TEAL)
	_txt(title,47,_h*.531,626,36,WHITE,CENTRE,true)
	_txt(_place(),52,_h*.631,616,25,TEAL,CENTRE,true)
	var y := _h*.748
	_line(Vector2(192,y),Vector2(528,y),DULL,1.8)
	for i in 8:
		var p := Vector2(192.+i*48.,y)
		var selected := _sector()==i+1
		var tone := SAND.lerp(TEAL,pulse) if selected else (TEAL if i<_sector() else DULL)
		_gem(p,10.,13.,INK)
		_gem(p,9. if selected else 6.,11. if selected else 7.,tone)
		if selected:
			_gem(p,5.,7.,INK)
			_gem(p,2.5,4.,tone)
	_txt("Chargement…",80,_h*.852,560,21,DIM.lerp(WHITE,pulse),CENTRE,true)

# Les points et les repères empruntent la même projection locale, y compris
# les coins de la carte. La marge conserve les pictogrammes dans leur cadre.
func _uv_point(area: Rect2,uv: Vector2) -> Vector2:
	return area.position+area.size*uv.clamp(Vector2.ZERO,Vector2.ONE)

# Lorsqu'un coffre, un ennemi et la cible sont au même endroit, un filet
# relie chaque pictogramme décalé à sa position exacte sur le chemin.
func _marker_slot(at: Vector2,occupied: PackedVector2Array,bounds: Rect2) -> Vector2:
	for step in range(5):
		var directions := 1 if step==0 else 12
		for i in directions:
			var q := at+Vector2.from_angle(TAU*i/directions)*step*34.
			if not bounds.has_point(q):
				continue
			var clear := true
			for previous in occupied:
				if q.distance_squared_to(previous)<27.*27.:
					clear = false
					break
			if clear:
				return q
	return at

func _marker(kind: String,p: Vector2,close := false) -> void:
	match kind:
		"hero":
			draw_circle(p,12.,INK,true,-1,true)
			draw_circle(p,8.5,TEAL,true,-1,true)
			draw_circle(p,4.,Color("35716b"),true,-1,true)
			draw_circle(p,2.5,WHITE,true,-1,true)
		"goal":
			var r := 19. if close else 11.
			_gem(p,r+3.,r+6.,INK)
			_gem(p,r,r+3.,Color("ffda7b"))
			_gem(p,r-4.,r-1.,Color("794b23"))
			_gem(p,r-6.,r-3.,WHITE)
		"opponent":
			_shape([p+Vector2(0,-12),p+Vector2(-13,10),p+Vector2(13,10)],INK)
			_shape([p+Vector2(0,-10),p+Vector2(-10,8),p+Vector2(10,8)],Color("fe886d"))
			_line(p+Vector2(0,-4),p+Vector2(0,2),INK,2.6)
			draw_circle(p+Vector2(0,5),1.25,INK,true,-1,true)
		"chest":
			draw_rect(Rect2(p-Vector2(13,10),Vector2(26.,20.)),INK)
			draw_rect(Rect2(p-Vector2(11,8),Vector2(22.,16.)),Color("edb976"))
			draw_rect(Rect2(p-Vector2(8,5),Vector2(16.,11.)),Color("7d4628"))
			_line(p-Vector2(11,1),p+Vector2(11,-1),Color("edb976"),2.2)
			draw_rect(Rect2(p-Vector2(2,2),Vector2(4,6)),WHITE)
		"trader":
			draw_circle(p,11.,INK,true,-1,true)
			_ring(p,8.,TEAL,3.0)
			_gem(p,3.,5.,TEAL)
		"cave":
			_shape([p+Vector2(-13,9),p+Vector2(-8,-7),p+Vector2(2,-13),p+Vector2(12,9)],Color("bfadff"))
			draw_circle(p+Vector2(0,5),5.,INK,true,-1,true)
		"path":
			_stroke([p+Vector2(-11,6),p+Vector2(-4,-2),p+Vector2(3,2),p+Vector2(11,-7)],Color("c2be8b"),4.)

func _map(info: String) -> void:
	var extra := _h-484.
	var opponents := Array(_state.get("opponents",[]))
	var chests := Array(_state.get("chests",[]))
	var route := Array(_state.get("route",[]))
	_txt("Carte",54,44,130,31,SAND,LEFT,true)
	_txt(_place(),184,46,481,22,TEAL,RIGHT,true)
	_line(Vector2(54,76),Vector2(666,76),DULL,1.4)
	var a := Rect2(53,99.+extra*.061,310.,_h-155.-extra*.061)
	var area := a.grow(-16.)
	draw_rect(a,Color("112924"))
	draw_rect(a.grow(-5.),Color("1b382e"))
	for j in range(1,6):
		var r := j/6.
		_line(a.position+Vector2(a.size.x*r,0),a.position+Vector2(a.size.x*r,a.size.y),Color("2e4a3e"),1.)
		_line(a.position+Vector2(0,a.size.y*r),a.position+Vector2(a.size.x,a.size.y*r),Color("2e4a3e"),1.)
	# Les bordures végétales sont purement décoratives.
	for j in 2:
		var start := a.position+Vector2(12.,16.) if j==0 else a.end-Vector2(12.,16.)
		var orientation := 1. if j==0 else -1.
		_sprig(start,Vector2(15.,73.)*orientation,1.,Color("3b5943"))
		_sprig(start,Vector2(62.,12.)*orientation,-1.,Color("3b5943"))
	draw_rect(a,GOLD,false,1.6,true)
	for x in [a.position.x,a.end.x]:
		for y in [a.position.y,a.end.y]:
			_gem(Vector2(x,y),5.,6.,SAND)
	var path := PackedVector2Array()
	for uv in route:
		var p := _uv_point(area,uv)
		if path.is_empty() or path[-1].distance_squared_to(p)>.01:
			path.append(p)
	if path.size()>=2:
		draw_polyline(path,Color("28493a"),23.,true)
		draw_polyline(path,Color("514f37"),10.,true)
		draw_polyline(path,Color("c2be8b"),4.,true)
	var goal: Vector2 = _state.get("goal_uv",Vector2(.5,.2))
	var player: Vector2 = _state.get("player_uv",Vector2(.5,.9))
	var here := _uv_point(area,player)
	var ahead := _uv_point(area,goal)
	var together := here.distance_to(ahead)<8. and a.grow(-25.).has_point(ahead)
	var occupied := PackedVector2Array([here])
	var pins := []
	var groups: Array=[["goal",[goal]],["opponent",opponents],["chest",chests]]
	if _state.has("adventure"):
		var adv: Dictionary=_state.adventure
		groups.insert(1,["trader",[adv.trader]])
		if not adv.found: groups.insert(2,["cave",[adv.cave]])
	for group in groups:
		var kind: String = group[0]
		for uv in group[1]:
			var original := _uv_point(area,uv)
			var close := kind=="goal" and together
			var pos := original if close else _marker_slot(original,occupied,a.grow(-15.))
			if pos!=original:
				_line(original,pos,INK,4.)
				_line(original,pos,SAND,1.8)
				draw_circle(original,3.8,INK,true,-1,true)
				draw_circle(original,2.4,SAND,true,-1,true)
			pins.append([kind,pos,close])
			occupied.append(pos)
	for pin in pins:
		_marker(pin[0],pin[1],pin[2])
	_marker("hero",here)
	# Légende à droite, avec pictogrammes identiques à ceux de la carte.
	_marker("goal",Vector2(403.,113.+extra*.08))
	_txt(L.t("Objectif %d/3") % _subgoal(),431,113.+extra*.08,232,23,SAND,LEFT,true)
	_map_description(info,155.+extra*.175)
	var d := float(_state.get("distance",-1))
	if d>=0:
		_txt(("%.1f m" % d if d<10 else "%d m" % roundi(d)).replace(".",","),390,194.+extra*.278,276,20,TEAL,LEFT,true)
	_line(Vector2(389,213.+extra*.335),Vector2(664,213.+extra*.335),DULL,1.)
	var labels := ["Veloluni",L.t("Ennemis  ·  %d") % opponents.size(),L.t("Coffres  ·  %d") % chests.size(),"Marchand","Grotte"]
	var markers := ["hero","opponent","chest","trader","cave"]
	for i in 5:
		if i==4 and _state.get("adventure",{}).get("found",false): continue
		var y := 232.+extra*.41+i*(30.+extra*.11)
		_marker(markers[i],Vector2(403.,y))
		_txt(labels[i],431,y,232,21,WHITE,LEFT,true)
	_option("resume","Retour",386,_h-77.,285,true)

func _map_description(info: String,y: float) -> void:
	# La consigne locale tient sur deux lignes et garde la distance distincte.
	var fs := 20
	var lines := PackedStringArray()
	while fs>=13:
		lines.clear()
		var part := ""
		for word in info.split(" ",false):
			var item := part+" "+word if not part.is_empty() else word
			if not part.is_empty() and _font.get_string_size(item,LEFT,-1,fs).x>273.:
				lines.append(part)
				part = word
			else:
				part = item
		lines.append(part)
		if lines.size()<=2 or fs==13:
			break
		fs -= 1
	_txt(lines[0],390,y-9. if lines.size()>1 else y,274,fs,WHITE,LEFT)
	if lines.size()>1:
		_txt(lines[1]+("…" if lines.size()>2 else ""),390,y+13.,274,fs,WHITE,LEFT)

