extends SceneTree
# Standalone HUD regression and timing probe. Run with --headless --fixed-fps 60.
# Measures wall time for the HUD scene only. This is not a GPU/phone FPS test.
var hud
var panels := 0
var failures := 0

func _initialize() -> void:
	hud = preload("res://hud.gd").new()
	root.add_child(hud)
	hud.draw.connect(_panel_redrawn)
	call_deferred("_test")

func _panel_redrawn() -> void:
	panels+=1

func _check(condition: bool, label: String) -> void:
	if not condition:
		failures+=1
		printerr("FAIL HUD ",label)

func _test() -> void:
	var state := {"mode":"game","hp":90,"level":3,"xp":25,"stamina":100,"sprint":false,"air":"Saut",
		"sector":2,"sector_name":"La clairière","subgoal":1,"objective":"Retrouve Maelor", "distance":52.0, "angle":.0}
	hud.sync(state)
	for i in 5: await process_frame
	_check(hud._buttons.has("jump"),"jump hit area")
	var initial := panels
	var center: Vector2 = hud._origin+hud._joy*hud._zoom
	hud._press(1,center,true)
	var elapsed := Time.get_ticks_usec()
	for i in 400:
		state.stamina=100-i%90
		state.distance=52.-i*.11
		state.angle=i*.02
		hud.sync(state)
		hud._drag(1,center+Vector2.from_angle(i*.02)*67.*hud._zoom,Vector2.ZERO)
		await process_frame
	print("HUD sample: 400 frames, ",Time.get_ticks_usec()-elapsed," us; full panel redraws during movement: ",panels-initial)
	_check(panels==initial,"full panel redrawn during movement")
	_check(hud._knob.position.distance_to(center)>4.,"knob follows finger")
	_check(hud._distance_label=="8,1 m","sub-ten-metre rounding")
	_check(is_equal_approx(cos(hud._arrow.rotation),cos(state.angle)),"compass rotation")
	hud._press(1,center,false)
	_check(hud.stick==Vector2.ZERO and hud._knob.position.is_equal_approx(center),"stick release")
	state.boss_hp=83
	hud.sync(state)
	await process_frame
	_check(hud._distance_label.is_empty(),"boss message hides distance")
	state.boss_hp=-1
	state.toast="Information"
	hud.sync(state)
	await process_frame
	_check(hud._distance_label.is_empty(),"toast hides distance")
	hud.sync({"mode":"pause"})
	await process_frame
	_check(hud._buttons.has("resume") and not hud._buttons.has("jump"),"menu hit testing")
	for layer in hud._layers:
		_check(not layer.visible,"game layer hidden in menu")
	hud.sync(state)
	await process_frame
	_check(hud._buttons.has("jump") and not hud._buttons.has("resume"),"restored game hit testing")
	for layer in hud._layers:
		_check(layer.visible,"game layer restored")
	print("HUD LAYERS: ",failures," failures")
	quit(1 if failures else 0)
