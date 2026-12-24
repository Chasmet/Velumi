extends SceneTree
## QA-only inventory of every in-game dialogue slot. No recording is generated.
const L = preload("res://play/localization.gd")

func _initialize() -> void:
 L.initialize(true)
 var game = load("res://main.tscn").instantiate()
 var rows: Array = []
 var problems: Array[String] = []
 var totals: Dictionary = {}
 var french: Dictionary = {}
 var roles: Dictionary = {}
 for locale in L.LANGS:
  L.language = locale
  var present = 0
  var expected = 0
  for ch in range(1, 11):
   for sec in range(1, 9):
    game.chapter = ch
    game.sector = sec
    game.prepare_chapter_story()
    if game.story.size() != 3:
     problems.append("Unexpected line count %d/%d" % [ch, sec])
    for i in game.story.size():
     var id = "c%02d_s%02d_l%02d" % [ch, sec, i+1]
     var spoken = L.t(game.story[i], locale)
     var path = "res://play/voices/%s/%s.ogg" % [locale, id]
     var valid = false
     var seconds = 0.0
     if ResourceLoader.exists(path):
      var track = load(path)
      if track is AudioStream:
       seconds = track.get_length()
       valid = seconds > 0.0
     if spoken.strip_edges().is_empty():
      problems.append("Empty text %s %s" % [locale, id])
     if locale == "fr":
      french[id] = spoken
     elif spoken == french.get(id, ""):
      problems.append("Untranslated %s %s" % [locale, id])
     roles[str(game.guide.name)] = true
     expected += 1
     if valid: present += 1
     rows.append({"locale":locale, "chapter":ch, "sector":sec, "line":i+1, "id":id, "speaker":game.guide.name, "text":spoken, "audio_path":path, "audio_present":valid, "duration_seconds":seconds})
  totals[locale] = {"expected":expected,"present":present,"missing":expected-present}
 var report = {"totals":totals,"roles":roles.keys(),"problems":problems,"lines":rows}
 var output = OS.get_environment("VELUMI_VOICE_REPORT")
 if output.is_empty(): output = "user://voice_inventory.json"
 var out = FileAccess.open(output, FileAccess.WRITE)
 if out == null:
  printerr("Could not write voice inventory")
  quit(1)
  return
 out.store_string(JSON.stringify(report, "\t"))
 out.close()
 print("VELUMI_VOICE_INVENTORY ",JSON.stringify(totals)," roles=",roles.size()," errors=",problems.size())
 print("Output: ",output)
 # The unmounted scene constructs helper nodes outside its child tree.
 for helper in [game.world, game.hud, game.camera, game.view, game.snd, game.billing]:
  if is_instance_valid(helper) and helper.get_parent() == null: helper.free()
 game.free()
 quit(0 if problems.is_empty() else 1)
