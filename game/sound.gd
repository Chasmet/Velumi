extends Node
## Forêt de Veloluni. Une boucle stéréo et des effets joués sur huit voix.
const FOREST: AudioStreamOggVorbis = preload("res://audio/sous_bois.ogg")
const SOUNDS := {
	"jump": preload("res://audio/jump.ogg"),
	"swing": preload("res://audio/swing.ogg"),
	"hit": preload("res://audio/hit.ogg"),
	"hurt": preload("res://audio/hurt.ogg"),
	"collect": preload("res://audio/collect.ogg"),
	"talk": preload("res://audio/talk.ogg"),
	"win": preload("res://audio/win.ogg"),
	"save": preload("res://audio/save.ogg"),
	"over": preload("res://audio/over.ogg"),
	"step": preload("res://audio/step.ogg"),
	"step2": preload("res://audio/step2.ogg"),
	"step3": preload("res://audio/step3.ogg")
}
const STEPS := ["step", "step2", "step3"]
const LIMIT_MS := {"step":115, "swing":75, "hit":55, "hurt":120, "talk":210, "save":290, "win":800, "over":800}
var _forest := AudioStreamPlayer.new()
var speech_bus:=-1
var _speech := AudioStreamPlayer.new()
var _voices: Array[AudioStreamPlayer] = []
var _last_time := {}
var _enabled := true
var _foot := 0
var _surface_pitch:=1.0
var _surface_volume:=0.0
var _next := 0
var _duck: Tween
var _rng := RandomNumberGenerator.new()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_rng.randomize()
	add_child(_forest)
	speech_bus=AudioServer.get_bus_index("VelumiDialogue")
	if speech_bus<0:
		AudioServer.add_bus()
		speech_bus=AudioServer.bus_count-1
		AudioServer.set_bus_name(speech_bus,"VelumiDialogue")
	_speech.bus=&"VelumiDialogue"
	add_child(_speech)
	_speech.finished.connect(stop_speech)
	var background: AudioStreamOggVorbis = FOREST
	background.loop = true
	_forest.stream = background
	for i in range(8):
		var player := AudioStreamPlayer.new()
		add_child(player)
		_voices.append(player)
	if _enabled:
		_start()

func _start() -> void:
	_forest.volume_db = -50.0
	_forest.play()
	_duck = create_tween()
	_duck.tween_property(_forest, "volume_db", 0.0, 0.82).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)

func toggle(enabled: bool) -> void:
	_enabled = enabled
	if not is_node_ready():
		return
	if enabled:
		if _forest.stream_paused:
			_forest.stream_paused = false
		elif not _forest.playing:
			_start()
	else:
		stop_speech()
		_forest.stream_paused = true
		for player in _voices:
			player.stop()

func footstep(chapter:int,wet:bool)->void:
	_surface_pitch=.81 if wet else (.92 if chapter==6 else (1.13 if chapter==5 else 1.0))
	_surface_volume=-2.2 if wet else (-1.6 if chapter in [5,6] else 0.)
	fx("step")
	_surface_pitch=1.
	_surface_volume=0.

func fx(cue: String) -> void:
	if not _enabled or _voices.is_empty() or not SOUNDS.has(cue):
		return
	var now := Time.get_ticks_msec()
	if now - int(_last_time.get(cue, -2000)) < int(LIMIT_MS.get(cue, 32)):
		return
	_last_time[cue] = now
	if cue in ["over", "win"]:
		if _duck and _duck.is_valid():
			_duck.kill()
		_duck = create_tween()
		_duck.tween_property(_forest, "volume_db", -9.0, 0.19)
		_duck.tween_interval(3.2 if cue == "win" else 2.45)
		_duck.tween_property(_forest, "volume_db", 0.0, 1.32)
	var voice := _voices[_next]
	for i in _voices.size():
		if not voice.playing:
			break
		_next = (_next + 1) % _voices.size()
		voice = _voices[_next]
	_next = (_next + 1) % _voices.size()
	voice.stop()
	voice.volume_db = -1.0
	voice.pitch_scale = 1.0
	if cue == "step":
		_foot = (_foot + _rng.randi_range(1, 2)) % STEPS.size()
		cue = STEPS[_foot]
		voice.volume_db = _rng.randf_range(-4.0, -2.0)+_surface_volume
		voice.pitch_scale = _rng.randf_range(0.90, 1.12)*_surface_pitch
	elif cue in ["swing", "hit", "hurt", "jump", "talk"]:
		voice.pitch_scale = _rng.randf_range(0.94, 1.07)
	voice.stream = SOUNDS[cue]
	voice.play()

func speech_level()->float:
	if speech_bus<0 or not _speech.playing: return 0.
	var db:=AudioServer.get_bus_peak_volume_left_db(speech_bus,0)
	return smoothstep(-39.,-9.,db)

func stop_speech() -> void:
	_speech.stop()
	_speech.stream = null
	if _enabled:
		if _duck and _duck.is_valid(): _duck.kill()
		_duck=create_tween()
		_duck.tween_property(_forest,"volume_db",0.,.24)

func speak(locale:String,chapter:int,sector:int,line:int)->void:
	stop_speech()
	if not _enabled: return
	var path:="res://play/voices/%s/c%02d_s%02d_l%02d.ogg"%[locale,chapter,sector,line+1]
	if not ResourceLoader.exists(path): return
	var track=load(path)
	if not track is AudioStream: return
	if _duck and _duck.is_valid(): _duck.kill()
	_forest.volume_db=-14.
	_speech.stream=track
	_speech.volume_db=0.
	_speech.play()

func shutdown() -> void:
	stop_speech()
	_enabled = false
	if _duck and _duck.is_valid():
		_duck.kill()
	_forest.stop()
	_forest.stream = null
	for player in _voices:
		player.stop()
		player.stream = null

func region(chapter: int) -> void:
	var track = FOREST if chapter==1 else load("res://audio/ch%d.ogg" % chapter)
	if _forest.stream == track:
		return
	_forest.stop()
	track.loop = true
	_forest.stream = track
	if _duck and _duck.is_valid():
		_duck.kill()
	if _enabled:
		_start()

