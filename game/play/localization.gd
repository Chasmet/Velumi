extends RefCounted
## French is the source language. Keep canonical gameplay keys independent of locale.
const LANGS = ["fr", "en", "es"]
const NAMES = ["Français", "English", "Español"]
const PREF = "user://velumi_language.cfg"
static var language: String = "fr"
static var voice_language: String = "fr"
static var words: Dictionary = {}
static func initialize(testing: bool = false) -> void:
 var file = FileAccess.get_file_as_string("res://play/translations.json")
 var data = JSON.parse_string(file)
 if data is Dictionary: words = data
 if testing: return
 var found = OS.get_locale_language()
 language = found if found in LANGS else "en"
 voice_language = language
 var cfg = ConfigFile.new()
 if cfg.load(PREF) == OK:
  var chosen = str(cfg.get_value("locale", "text", language))
  var voice = str(cfg.get_value("locale", "voice", voice_language))
  if chosen in LANGS: language = chosen
  if voice in LANGS: voice_language = voice
static func save() -> void:
 var cfg = ConfigFile.new()
 cfg.set_value("locale", "text", language)
 cfg.set_value("locale", "voice", voice_language)
 cfg.save(PREF)
static func cycle(voice: bool = false) -> void:
 if voice: voice_language = LANGS[(LANGS.find(voice_language)+1)%LANGS.size()]
 else: language = LANGS[(LANGS.find(language)+1)%LANGS.size()]
 save()
static func t(source: String, locale: String = "") -> String:
 var selected = language if locale.is_empty() else locale
 if selected == "fr": return source
 var pair = words.get(source, [])
 var index = LANGS.find(selected)-1
 if pair is Array and index >= 0 and index < pair.size(): return str(pair[index])
 return source
