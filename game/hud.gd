extends Control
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
var _font: Font
var _em: Font
var _skin: Dictionary = {}
var _signature := 0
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
	_font = ThemeDB.fallback_font
	var strong := FontVariation.new()
	strong.base_font = _font
	strong.variation_embolden = .55
	_em = strong
	if ResourceLoader.exists("res://portrait.png"):
		_face = load("res://portrait.png")
	_skin.top = _gradient(["1d302d", "132322", "0e1b1b", "091817"],false)
	_skin.pad = _gradient(["152823", "142421", "101e1c", "091616"],true)
	_skin.disc = _gradient(["304440", "1a302d", "132421", "0b1718"],true)
	_skin.knob = _gradient(["52736b", "36534d", "213b36", "112926"],true)
	_skin.lit = _gradient(["397268", "2b5149", "183f38", "10322d"],true)
	_skin.rim = _gradient(["fff2c4","ba9a5d","604125","c7a46a","765332","d7b87d"],false)
	_skin.bevel = _gradient(["8aafa0","465f54","142825","182f29","314f42"],false)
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

func _layout() -> void:
	_zoom = maxf(.01,minf(size.x/720.,size.y*.4/484.))
	_origin = Vector2((size.x-720.*_zoom)*.5,size.y*.6)
	_h = size.y*.4/_zoom
	_jr = clampf((_h-182.)*.326,99.,129.)
	_joy = Vector2(157.,173.+(_h-173.)*.472-clampf((545.-_h)*.16,0.,10.))
	_reset_touch()
	queue_redraw()

func sync(state: Dictionary) -> void:
	var next := str(state.get("mode","game"))
	if next != _mode:
		_mode = next
		_confirm = false
		_buttons.clear()
		_reset_touch()
	_state = state
	# Keep the expensive ornamental draw list while only the world is moving.
	var sig := hash([_mode, state.get("hp"),state.get("stamina"),state.get("xp"),state.get("level"),
		state.get("objective"),int(float(state.get("distance",0.0))*10),int(float(state.get("angle",0.0))*80),
		state.get("essence"),state.get("air"),state.get("sprint"),state.get("speaker"),state.get("speech"),state.get("boss_hp"),
		state.get("sound"),state.get("toast"),state.get("title"),state.get("player_uv") if next=="map" else null,
		state.get("goal_uv") if next=="map" else null, state.get("chapter"),state.get("mission"),state.get("boss"),
		state.get("slots") if next=="home" else null,state.get("difficulty"),state.get("resources"),
		state.get("optional") if next=="bag" else null,state.get("ending"),
		state.get("auto_update"),state.get("version"),state.get("can_update"),state.get("downloading"),
		state.get("update_status"),state.get("update_notes") if next=="settings" else null])
	if _signature != sig:
		_signature = sig
		queue_redraw()

func _reset_touch() -> void:
	_stick_id = -100
	_look_id = -100
	stick = Vector2.ZERO
	_held.clear()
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
		if id == _look_id:
			_look_id = -100
		_held.erase(id)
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
	queue_redraw()

func _drag(id: int, pos: Vector2, rel: Vector2) -> void:
	if id == _stick_id:
		_move_stick((pos-_origin)/_zoom)
	elif id == _look_id:
		camera_drag.emit(rel)

func _stroke(points: Array, color: Color, width := 1.5) -> void:
	draw_polyline(PackedVector2Array(points),color,width,true)

func _shape(points: Array, color: Color) -> void:
	draw_colored_polygon(PackedVector2Array(points),color)

func _line(a: Vector2,b: Vector2,c: Color,w := 1.4) -> void:
	draw_line(a,b,c,w,true)

func _ring(c: Vector2,r: float,color: Color,w := 1.5,from := 0.,to := TAU) -> void:
	draw_arc(c,r,from,to,clampi(int(r*(to-from)/4.),12,150),color,w,true)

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
	draw_polygon(points,PackedColorArray([Color.WHITE]),uvs,tex)

func _txt(s: String, x: float,y: float, w: float, px: int, color: Color,align := CENTRE,bold := false) -> void:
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
	draw_string(f,pt+Vector2(0,1.3),t,align,w,fs,Color("00000080"))
	draw_string(f,pt,t,align,w,fs,color)

func _paragraph(s: String,y: float,room: float,px: int,w := 600.,ink := WHITE) -> void:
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
	draw_circle(a,w*.5,col,true,-1,true)
	draw_circle(b,w*.5,col,true,-1,true)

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
	draw_polyline(pts,col,1.8,true)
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
	var h0 := size.y*.60
	draw_rect(Rect2(0,h0,size.x,size.y-h0),Color("081613"))
	draw_set_transform(_origin,0.,Vector2.ONE*_zoom)
	draw_texture_rect(_skin.pad,Rect2(0,0,720,_h),false)
	var heading := 119.
	if _mode=="home":
		heading = 132.+(_h-484.)*.28
	if _mode=="bag":
		heading = 133.+(_h-484.)*.195
	if _mode=="settings":
		heading = 76.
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
	_txt("%02d" % int(_state.get("level",1)),114,76,61,29,WHITE,CENTRE,true)
	_icon("heart",Vector2(201,38),12.,Color("ea8071"))
	_icon("spark",Vector2(201,64),12.,Color("65d9e7"))
	_txt("XP",181,89,40,15,GOLD,CENTRE,true)
	var hp := float(_state.get("hp",100))
	_bar(226,38,132,hp,Color("d76558"),12.)
	_bar(226,64,185,float(_state.get("stamina",100)),Color("3fafbe"),11.)
	_bar(226,89,185,float(_state.get("xp",0)),Color("76c592"),6.)
	_txt(str(int(hp)),369,37,49,20,WHITE,CENTRE,true)
	_line(Vector2(440,26),Vector2(440,96),Color("485344"),1.3)
	for j in 3:
		_medallion(["bag","map","pause"][j],Vector2(489.+j*87,63.),33.)
	_line(Vector2(16,117),Vector2(704,117),DULL,1.3)
	_line(Vector2(40,174),Vector2(680,174),EDGE,1.5)
	var at := Vector2(47,145)
	var angle := float(_state.get("angle",0.))
	var up := Vector2.UP.rotated(angle)
	_ring(at,17.,Color("6b8c76"),1.3)
	_shape([at+up*15,at-up*9+up.orthogonal()*8,at-up*5,at-up*9-up.orthogonal()*8],TEAL)
	var message := str(_state.get("toast",""))
	var boss := int(_state.get("boss_hp",-1))
	if message!="":
		_txt(message,82,145,602,23,TEAL,LEFT,true)
	elif boss>=0:
		_txt(str(_state.get("boss",_state.get("objective","Bramor"))),82,145,342,22,WHITE,LEFT,true)
		_bar(452,145,180,boss,Color("d57554"),11.)
		_txt(str(boss)+" %",642,145,64,16,WHITE)
	else:
		_txt(str(_state.get("objective","")),82,145,494,23,WHITE,LEFT,true)
		var d := float(_state.get("distance",-1))
		if d>=0:
			_txt(("%.1f m" % d if d<10 else "%d m" % roundi(d)).replace(".",","),584,145,99,21,SAND,RIGHT,true)

func _controller() -> void:
	var c := _joy
	var r := _jr
	var held := _stick_id != -100
	draw_circle(c,r+8,Color("061310"),true,-1,true)
	_ring(c,r+5,Color("314d42"),2.)
	_disc(c,r,_skin.disc)
	_ring(c,r,Color("537563"),2.0)
	_ring(c,r-9,Color("325649"),1.6)
	_ring(c,r-23,Color("1c3e36"),1.4)
	for j in 4:
		var a := j*PI*.5
		var dir := Vector2.from_angle(a)
		var at := c+dir*(r-5.)
		var cross := dir.orthogonal()
		var col := TEAL if held and stick.dot(dir)>.66 else Color("8cceae")
		_ring(c,r-4.,col,2.3,a+.13,a+PI*.5-.13)
		_shape([at+dir*11.,at+cross*7.,at-dir*11.,at-cross*7.],Color("477966"))
		_shape([at+dir*7.,at+cross*3.,at-dir*6.,at-cross*3.],col)
		_stroke([at-dir*33.+cross*10.,at-dir*24.,at-dir*33.-cross*10.],col,2.6)
	var k := c+stick*r*.60
	var kr := r*.402
	draw_circle(k+Vector2(0,5),kr+6.,Color("020e0c88"),true,-1,true)
	_disc(k,kr+4,_skin.bevel)
	_disc(k,kr,_skin.knob)
	_ring(k,kr-4,Color("668579"),1.3)
	_ring(k,kr+3.,TEAL if held else Color("a6bbaa"),1.7,-2.90,-.34)
	_gem(k,10.,15.,Color("a7c7af"))
	_gem(k,6.,11.,Color("2b4d43"))
	_gem(k,3.,6.,TEAL)
	var t := clampf((_h-180.)/396.,.77,1.08)
	var y := 174.+(_h-174.)*.438
	_medallion("jump",Vector2(539,y-104*t),52*t,str(_state.get("air","Saut")))
	_medallion("sprint",Vector2(424,y),51*t,"Course")
	_medallion("interact",Vector2(650,y),51*t,"Agir")
	_medallion("attack",Vector2(539,minf(y+108*t,_h-58.-61*t)),61*t,"Attaque")
	_medallion("center",Vector2(337,y+104*t),35*t,"Vue")
	_txt("Déplacer",58,c.y+r+32.,198,19,DIM)

func _medallion(id: String,c: Vector2,r: float,caption := "") -> void:
	_buttons[id] = [c,maxf(r+10.,42.)]
	var pressed := _held.values().has(id)
	var active := pressed or (id=="sprint" and bool(_state.get("sprint",false)))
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
	_icon(id,c,r*.48,TEAL if active else SAND)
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

func _home() -> void:
	var extra := _h-484.
	_brand(61.+extra*.14,1.04+minf(.20,extra*.0014))
	var sub_y := 111.+extra*.245
	for side in [-1,1]:
		_line(Vector2(360+side*154,sub_y),Vector2(360+side*249,sub_y),DULL,1.5)
		_gem(Vector2(360+side*154,sub_y),4.,6.,GOLD)
	_txt("Le Souffle des Bois",210,sub_y,300,26,WHITE,CENTRE,true)
	var records := Array(_state.get("slots",[]))
	var dy := 66.+extra*.125
	var start := 165.+extra*.36
	var first := 0
	for i in mini(records.size(),3):
		if str(records[i])!="Nouvelle partie":
			first = i
			break
	for i in 3:
		var y := start+dy*i
		var id := "slot%d" % (i+1)
		var data := str(records[i]) if records.size()>i else "Nouvelle partie"
		var fresh := data=="Nouvelle partie"
		var pressed := _held.values().has(id)
		var focus := pressed or i==first
		var h := minf(82.,dy-8.)
		_buttons[id] = Rect2(61,y-dy*.5,598,dy)
		var box := StyleBoxFlat.new()
		box.bg_color = Color("326958") if pressed else (Color("1c4438") if focus else Color("132c27"))
		box.border_color = Color("81c8a9") if focus else Color("6c704f")
		box.set_border_width_all(2)
		box.set_corner_radius_all(13)
		draw_style_box(box,Rect2(65,y-h*.5,590,h))
		var p := Vector2(102,y)
		_gem(p,26.,26.,GOLD if focus else DULL)
		_gem(p,23.,23.,INK)
		_txt(str(i+1),82,y,40,22,TEAL if focus else SAND,CENTRE,true)
		_txt(data,141,y,444,24,WHITE if focus else SAND,LEFT,true)
		var at := Vector2(615,y)
		if fresh:
			_line(at-Vector2(10,0),at+Vector2(10,0),TEAL if focus else GOLD,3.)
			_line(at-Vector2(0,10),at+Vector2(0,10),TEAL if focus else GOLD,3.)
		else:
			_shape([at+Vector2(-7,-12),at+Vector2(12,0),at+Vector2(-7,12)],TEAL if focus else SAND)
	var low := 374.+extra*.795
	_option("difficulty",str(_state.get("difficulty","Aventure")),61,low,234)
	_option("settings","Réglages",300,low,184)
	_option("credits","Crédits",489,low,170)
	var footer := "Sync 30 Numérique"
	if _state.get("downloading",false):
		footer += "   ·   Téléchargement en cours"
	elif _state.get("can_update",false):
		footer += "   ·   Mise à jour disponible"
	_txt(footer,57,_h-58.-extra*.045,606,19,TEAL if footer.contains("·") else DIM,CENTRE,true)

func _settings() -> void:
	var extra := _h-484.
	var enabled := bool(_state.get("auto_update",false))
	var ready_to_load := bool(_state.get("can_update",false))
	var running := bool(_state.get("downloading",false))
	_txt("Réglages",64,44,297,31,SAND,LEFT,true)
	_txt("Version "+str(_state.get("version","")),359,46,297,20,DIM,RIGHT)
	_line(Vector2(62,76),Vector2(658,76),DULL,1.4)
	var y := 123.+extra*.12
	_buttons["toggle_update"] = Rect2(61,y-38.,598,76)
	_txt("Mise à jour automatique",65,y,392,25,WHITE,LEFT,true)
	_txt("Oui" if enabled else "Non",474,y,82,20,TEAL if enabled else DIM,CENTRE,true)
	var left := Vector2(585,y)
	var right := Vector2(627,y)
	_capsule(left,right,50.,TEAL if enabled else DULL)
	_capsule(left,right,47.,Color("246454") if enabled else INK)
	draw_circle(right if enabled else left,18.,TEAL if enabled else SAND,true,-1,true)
	_line(Vector2(62,y+42),Vector2(658,y+42),EDGE,1.4)
	var status := str(_state.get("update_status","")).strip_edges().replace("\n"," ")
	if status.is_empty():
		status = "Mise à jour disponible" if ready_to_load else "Mises à jour de Velumi"
	if status.length()>135:
		status = status.left(134)+"…"
	_paragraph(status,199.+extra*.267,54.+extra*.17,23,592,TEAL)
	var notes := str(_state.get("update_notes","")).strip_edges().replace("\n"," ")
	if notes.length()>160:
		notes = notes.left(159).strip_edges()+"…"
	if notes.is_empty():
		notes = "Tu peux aussi rechercher une nouvelle version à tout moment."
	_paragraph(notes,255.+extra*.49,53.+extra*.22,19,590,DIM)
	var last := _h-77.
	var progress := -1.
	if running and status.contains("%"):
		var before := status.get_slice("%",0).strip_edges().replace(",",".")
		var start := before.length()
		while start>0 and before[start-1] in "0123456789.":
			start -= 1
		var value := before.substr(start)
		if value.is_valid_float():
			progress = clampf(float(value),0.,100.)
	if progress>=0.:
		_bar(84.,325.+extra*.72,459.,progress,TEAL,14.)
		_txt("%d %%" % int(progress),553.,325.+extra*.72,104,23,WHITE,RIGHT,true)
	else:
		_option("check_update","Vérifier les mises à jour",61,325.+extra*.72,598,false,not running)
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
	var mission := clampi(int(_state.get("mission",1)),1,6)
	var quests := Array(_state.get("optional",[]))
	var hp := clampi(int(_state.get("hp",100)),0,100)
	var count := int(_state.get("resources",0))
	var allow := count>=2 and hp<100
	_txt("Journal",53,43.+extra*.06,141,29,SAND,LEFT,true)
	_txt("Chapitre %d  ·  %s" % [ch,title],195,44.+extra*.06,470,22,WHITE,RIGHT,true)
	_track(76.+extra*.105,ch)
	var primary := 110.+extra*.195
	_txt("Mission %d/6" % mission,53,primary,161,22,TEAL,LEFT,true)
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
	_txt("%d ressource%s" % [count,"s" if count>1 else ""],91,seam+26,267,21,WHITE,LEFT,true)
	_icon("heart",Vector2(475,seam+26),12.,Color("ea8071"))
	_txt("Vie  %d / 100" % hp,497,seam+26,171,21,WHITE,LEFT,true)
	var hint := "Fabrique un soin avec 2 ressources." if allow else ("Ta vie est au maximum." if hp==100 else "Il te faut 2 ressources pour te soigner.")
	_txt(notice if notice else hint,50,361.+extra*.835,620,19,TEAL if notice else DIM)
	_option("craft","Fabriquer un soin",61,_h-75.,319,allow,allow)
	_option("resume","Retour",390,_h-75.,269,not allow)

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
	var finish := "Le Souffle des Bois" if ch==10 else "Chapitre %d terminé" % ch
	var label := {"dialogue":str(_state.get("speaker","Maelor")),"pause":"Pause","map":"Carte","credits":"Crédits","dead":"Souffle épuisé","victory":finish}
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
			_option("continue","Continuer",208,bottom,304,true)
		"pause":
			if _confirm:
				_paragraph("Repartir du début et remplacer ta sauvegarde ?",(bottom+90.)*.5,bottom-188.,27,525)
				_option("_cancel","Annuler",61,bottom,290,true)
				_option("restart","Recommencer",369,bottom,290)
			else:
				_txt("Chapitre %d  ·  %s" % [ch,title],40,133.+extra*.11,640,25,WHITE,CENTRE,true)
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
		"map":
			_map(Rect2(61,142.,295.,_h-205.))
			_txt(title,384,164,293,23,WHITE,LEFT,true)
			_gem(Vector2(397,217),10.,13.,SAND)
			_txt("Objectif",426,217,235,21,SAND,LEFT,true)
			draw_circle(Vector2(397,261),9.,TEAL,true,-1,true)
			_txt("Veloluni",426,261,236,21,TEAL,LEFT,true)
			_txt(info,386,302,280,18,WHITE,LEFT)
			var d := float(_state.get("distance",-1))
			if d>=0:
				_txt("%d m" % roundi(d),386,336,280,20,DIM,LEFT)
			_option("resume","Retour",380,bottom,287,true)
		"dead":
			_paragraph("La brume t’a surpris. Retrouve ton souffle et retourne dans la clairière.",cy-15,bottom-180.,27,545)
			_option("retry","Réessayer",208,bottom,304,true)
		"victory":
			var ending := str(_state.get("ending",""))
			if ending.is_empty():
				ending = "La lumière traverse de nouveau la canopée. Le chemin s’ouvre devant Veloluni."
			_txt("Épilogue" if ch==10 else title,48,136.+extra*.115,624,25,TEAL,CENTRE,true)
			_paragraph(ending,233.+extra*.45,143.+extra*.59,26,595)
			if ch==10:
				_txt("Au creux des arbres, ton pas résonne encore.",45,_h-148.,630,22,SAND)
				_option("home","Accueil",61,_h-79.,290)
				_option("credits","Crédits",369,_h-79.,290,true)
			else:
				_txt("Chapitre %d sur 10" % ch,42,_h-148.,636,21,DIM)
				_option("next","Chapitre suivant",162,_h-79.,396,true)
		_:
			_option("resume","Retour",208,bottom,304,true)

func _map(a: Rect2) -> void:
	var origin := a.position
	var sz := a.size
	draw_rect(a,Color("19322b"))
	for j in range(1,6):
		var t := j/6.
		_line(origin+Vector2(sz.x*t,0),origin+Vector2(sz.x*t,sz.y),EDGE,1.)
		_line(origin+Vector2(0,sz.y*t),origin+Vector2(sz.x,sz.y*t),EDGE,1.)
	var river := PackedVector2Array()
	for i in 41:
		var t := i/40.
		river.append(origin+Vector2(sz.x*(.23+.08*sin(t*8.)+.04*sin(t*18.)),6.+(sz.y-12.)*t))
	draw_polyline(river,Color("315d55"),16,true)
	draw_polyline(river,Color("428279"),8,true)
	for j in 30:
		var uv := Vector2(.51+.42*cos(j*2.52),.5+.43*sin(j*4.68))
		if absf(uv.x-(.23+.08*sin(uv.y*8.)+.04*sin(uv.y*18.))) < .06:
			continue
		var at := origin+sz*uv
		_shape([at+Vector2(0,-11),at+Vector2(-6,4),at+Vector2(6,4)],Color("396043"))
		_line(at+Vector2(0,2),at+Vector2(0,7),Color("60704d"),1.5)
	draw_rect(a,GOLD,false,1.6,true)
	var goal: Vector2 = _state.get("goal_uv",Vector2(.5,.2))
	var player: Vector2 = _state.get("player_uv",Vector2(.5,.9))
	var here := origin+sz*player.clamp(Vector2.ZERO,Vector2.ONE)
	var ahead := origin+sz*goal.clamp(Vector2.ZERO,Vector2.ONE)
	if here.distance_to(ahead)>16.:
		draw_dashed_line(here,ahead,Color("c4bd8e"),2.,7.,true,true)
	_gem(ahead,11.,15.,INK)
	_gem(ahead,8.,12.,SAND)
	draw_circle(here,11.,INK,true,-1,true)
	draw_circle(here,8.,TEAL,true,-1,true)
