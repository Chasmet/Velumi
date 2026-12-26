extends Node
## Canal APK privé de VELUMI. Seule la consultation peut démarrer automatiquement.
## Le pont Android contrôle encore le package, le signataire et le code de version.
signal install_requested(absolute_path: String)

const LATEST := "https://api.github.com/repos/Chasmet/Velumi/releases?per_page=30"
const RELEASES := "https://github.com/chasmet/velumi/releases/download/"
const SETTINGS := "user://updates.cfg"
const FOLDER := "user://updates"
const APK := FOLDER + "/VELUMI-arm64.apk"
const PART := APK + ".part"
const RESUME_DELAY := 900
const INTERVAL := 43200
const MAX_BYTES := 536870912
const CDN := [
	"https://release-assets.githubusercontent.com/",
	"https://objects.githubusercontent.com/",
	"https://github-releases.githubusercontent.com/",
	"https://github-production-release-asset-2e65be.s3.amazonaws.com/"
]
var _version := str(ProjectSettings.get_setting("application/config/version", "0.6.0"))
var _version_code := int(ProjectSettings.get_setting("application/config/version_code", 10))
var _auto := true
var _last := 0
var _last_text := ""
var _quiet := false
var _status := "Vérification disponible"
var _notes := ""
var _offer := {}
var _phase := ""
var _request: HTTPRequest
var _serial := 0
var _reader: FileAccess
var _hash: HashingContext
var _checking_cache := false
var _timer := Timer.new()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var prefs := ConfigFile.new()
	if prefs.load(SETTINGS) == OK:
		_auto = bool(prefs.get_value("releases", "auto", true))
		_last = int(prefs.get_value("releases", "attempt", 0))
		_last_text = str(prefs.get_value("releases", "last_checked", ""))
	_quiet = DisplayServer.get_name() == "headless"
	for arg in OS.get_cmdline_user_args():
		if arg in ["--test", "--snap"]:
			_quiet = true
	_remove(PART)
	add_child(_timer)
	_timer.wait_time = float(INTERVAL)
	_timer.timeout.connect(_periodic)
	_timer.start()
	set_process(false)
	if _auto and not _quiet:
		call_deferred("_periodic")

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_RESUMED and is_node_ready():
		var elapsed := int(Time.get_unix_time_from_system()) - _last
		if elapsed >= RESUME_DELAY or elapsed < 0:
			_periodic()

func _periodic() -> void:
	if _auto and not _quiet and _phase.is_empty():
		_check()

func _persist() -> void:
	var prefs := ConfigFile.new()
	prefs.set_value("releases", "auto", _auto)
	prefs.set_value("releases", "attempt", _last)
	prefs.set_value("releases", "last_checked", _last_text)
	if prefs.save(SETTINGS) != OK:
		_status = "Préférences non sauvegardées"

func state() -> Dictionary:
	var text := _status
	if _phase == "download" and is_instance_valid(_request) and not _offer.is_empty():
		var count := _request.get_downloaded_bytes()
		var percent := clampi(int(100.0 * count / float(_offer.bytes)), 0, 100)
		text = "Téléchargement de %s · %d %%" % [_offer.version, percent]
	var detail := _notes
	if detail.is_empty() and not _last_text.is_empty():
		detail = "Dernière vérification réussie le " + _last_text
	return {"version":_version, "auto_update":_auto, "update_status":text,
		"update_notes":detail, "can_update":not _offer.is_empty() and _phase.is_empty(),
		"downloading":_phase in ["download","verify"], "checking_update":_phase == "check",
		"last_update_check":_last_text}

func act(id: String) -> void:
	match id:
		"toggle_update":
			_auto = not _auto
			_persist()
			if _auto:
				_periodic()
		"check_update":
			if _phase.is_empty():
				_check()
		"install_update":
			if _phase.is_empty() and not _offer.is_empty():
				if FileAccess.file_exists(APK):
					_start_verify(true)
				else:
					_download()
		"cancel_update":
			if not _phase.is_empty():
				_finish("Vérification annulée" if _phase == "check" else "Téléchargement annulé")

func set_install_status(message: String) -> void:
	_status = message

func _check() -> void:
	_phase = "check"
	_last = int(Time.get_unix_time_from_system())
	_offer = {}
	_notes = ""
	_status = "Vérification en cours…"
	_persist()
	_timer.start()
	_send_request(LATEST, 0)

func _download() -> void:
	if DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(FOLDER)) != OK:
		_finish("Stockage interne indisponible")
		return
	_phase = "download"
	_status = "Connexion à GitHub…"
	_send_request(_offer.url, 0)

func _send_request(url: String, redirects: int) -> void:
	# La redirection du téléchargement est contrôlée avant chaque nouvelle requête.
	var r := HTTPRequest.new()
	_request = r
	add_child(r)
	r.max_redirects = 0
	r.use_threads = true
	r.accept_gzip = false
	r.timeout = 20.0 if _phase == "check" else 600.0
	var headers := PackedStringArray(["User-Agent: VELUMI-Android/" + _version])
	if _phase == "check":
		r.body_size_limit = 1048576
		headers.append("Accept: application/vnd.github+json")
	else:
		r.body_size_limit = int(_offer.bytes)
		r.download_file = PART
		r.download_chunk_size = 131072
		headers.append("Accept: application/octet-stream")
	_serial += 1
	r.request_completed.connect(_response.bind(_serial, redirects), CONNECT_ONE_SHOT)
	if r.request(url, headers) != OK:
		_finish("Connexion impossible. Réessaie plus tard.")

func _response(result: int, code: int, headers: PackedStringArray, body: PackedByteArray, serial: int, redirects: int) -> void:
	if serial != _serial or _phase.is_empty():
		return
	_request.queue_free()
	_request = null
	if _phase == "download" and code in [301,302,303,307,308]:
		var next := ""
		for header in headers:
			if header.to_lower().begins_with("location:"):
				next = header.substr(9).strip_edges()
		if redirects < 4 and _trusted_cdn(next):
			_send_request(next, redirects + 1)
		else:
			_finish("Redirection refusée")
		return
	if code == 404:
		_finish("Aucune publication accessible" if _phase == "check" else "APK introuvable")
		return
	if code in [403,429]:
		_finish("GitHub indisponible. Réessaie plus tard.")
		return
	if result != HTTPRequest.RESULT_SUCCESS or code != 200:
		if result in [HTTPRequest.RESULT_DOWNLOAD_FILE_CANT_OPEN, HTTPRequest.RESULT_DOWNLOAD_FILE_WRITE_ERROR]:
			_finish("Vérifie l’espace de stockage")
		else:
			_finish("Connexion interrompue. Réessaie.")
		return
	if _phase == "check":
		_read_release(body)
	elif _phase == "download":
		_start_verify(false)

func _trusted_cdn(url: String) -> bool:
	if "\\" in url or "\r" in url or "\n" in url:
		return false
	for prefix in CDN:
		if url.begins_with(prefix):
			return true
	return false

func _match(pattern: String, text: String) -> String:
	var regex := RegEx.new()
	if regex.compile(pattern) == OK:
		var found := regex.search(text)
		if found:
			return found.get_string(1)
	return ""

func _version_parts(text: String) -> PackedInt32Array:
	var parts := PackedInt32Array()
	for digit in text.split("."):
		if digit.length() > 9 or not digit.is_valid_int() or str(int(digit)) != digit or int(digit) < 0:
			return PackedInt32Array()
		parts.append(int(digit))
	return parts if parts.size() == 3 else PackedInt32Array()

func _newer(remote: String) -> bool:
	var a := _version_parts(remote)
	var b := _version_parts(_version)
	if a.is_empty() or b.is_empty():
		return false
	for i in 3:
		if a[i] != b[i]:
			return a[i] > b[i]
	return false

func _read_release(data: PackedByteArray) -> void:
	var entries = JSON.parse_string(data.get_string_from_utf8())
	var release: Dictionary = {}
	if entries is Array:
		for entry in entries:
			if not entry is Dictionary or entry.get("draft",false) or not str(entry.get("tag_name","")).begins_with("preview49-v"):
				continue
			var candidate := str(entry.get("tag_name","")).trim_prefix("preview49-v")
			if _version_parts(candidate).is_empty():
				continue
			if release.is_empty():
				release=entry
			else:
				var previous := _version_parts(str(release.get("tag_name","")).trim_prefix("preview49-v"))
				var parts := _version_parts(candidate)
				for idx in 3:
					if parts[idx]!=previous[idx]:
						if parts[idx]>previous[idx]:
							release=entry
						break
	if release.is_empty():
		_finish("Aucune publication pour le canal Test 4.9")
		return
	if not release is Dictionary or release.get("draft",false):
		_finish("Publication non valide")
		return
	var tag := str(release.get("tag_name",""))
	var ver := tag.trim_prefix("preview49-v")
	if _version_parts(ver).is_empty():
		_finish("Version non reconnue")
		return
	var body := str(release.get("body","")).replace("*","").replace("`","").replace("\r","")
	var code_text := _match(r"(?i)\bversion[ _-]?code\b\s*[:=]?\s*([1-9][0-9]{0,9})\b",body)
	var newer := _newer(ver)
	if newer and (code_text.is_empty() or int(code_text) > 2100000000 or int(code_text) <= _version_code):
		_finish("Code de version incompatible")
		return
	if not newer:
		_record_check()
		_finish("Application à jour")
		return
	var file_name := "VELUMI-%s-arm64.apk" % ver
	var expected := RELEASES + tag + "/" + file_name.to_lower()
	var candidates = release.get("assets",[])
	if not candidates is Array:
		_finish("Liste des fichiers invalide")
		return
	for asset in candidates:
		if not asset is Dictionary or asset.get("name","") != file_name or asset.get("state","uploaded") != "uploaded":
			continue
		var url := str(asset.get("browser_download_url",""))
		var amount = asset.get("size",0)
		if url.to_lower() != expected or not (amount is float or amount is int) or amount < 1 or amount > MAX_BYTES or int(amount) != amount:
			_finish("Adresse ou taille APK invalide")
			return
		var digest := _match(r"(?i)^sha256:([a-f0-9]{64})$",str(asset.get("digest","")))
		if digest.is_empty():
			digest = _match(r"(?i)\bsha[ -]?256\b[\t ]*[:=]?[\t ]*([a-f0-9]{64})\b",body)
		if digest.is_empty():
			for line in body.split("\n"):
				if line.strip_edges().ends_with(file_name):
					digest = _match(r"(?i)^\s*([a-f0-9]{64})\s+",line)
					if not digest.is_empty():
						break
		if digest.is_empty():
			_finish("Empreinte SHA-256 absente")
			return
		_offer = {"version":ver,"code":int(code_text),"url":url,"sha":digest.to_lower(),"bytes":int(amount)}
		for line in body.split("\n"):
			var text := line.strip_edges().trim_prefix("- ").strip_edges()
			if text.is_empty() or "versioncode" in text.to_lower().replace(" ","") or "sha256" in text.to_lower().replace("-","") or digest.to_lower() in text.to_lower():
				continue
			_notes = (_notes+" "+text).strip_edges().left(200)
			if _notes.length() >= 200:
				break
		if _notes.is_empty():
			_notes = str(release.get("name","VELUMI "+ver)).left(100)
		_record_check()
		_finish("Nouvelle version disponible · "+ver)
		return
	_finish("Aucun APK arm64 pour cette version")

func _record_check() -> void:
	var now := Time.get_datetime_dict_from_system(false)
	_last_text = "%02d/%02d/%04d à %02d h %02d" % [now.day, now.month, now.year, now.hour, now.minute]
	_persist()

func _start_verify(cached: bool) -> void:
	_phase = "verify"
	_checking_cache = cached
	_status = "Contrôle du fichier…"
	_reader = FileAccess.open(APK if cached else PART, FileAccess.READ)
	if not _reader or _reader.get_length() != int(_offer.bytes) or _reader.get_length() < 4 or _reader.get_32() != 0x04034b50:
		_invalid()
		return
	_reader.seek(0)
	_hash = HashingContext.new()
	if _hash.start(HashingContext.HASH_SHA256) != OK:
		_finish("Contrôle indisponible")
		return
	set_process(true)

func _process(_delta: float) -> void:
	if _phase != "verify" or not _reader:
		return
	# Limite le travail de chaque image et laisse le bouton Annuler accessible.
	var left := _reader.get_length() - _reader.get_position()
	if left > 0:
		var amount := mini(1048576,left)
		var chunk := _reader.get_buffer(amount)
		if chunk.size() != amount or _hash.update(chunk) != OK:
			_invalid()
			return
		_status = "Contrôle du fichier · %d %%" % int(100.0*_reader.get_position()/_reader.get_length())
		return
	_reader.close()
	_reader = null
	var fingerprint := _hash.finish().hex_encode()
	_hash = null
	if fingerprint != _offer.sha or not _valid_archive(APK if _checking_cache else PART):
		_invalid()
		return
	if not _checking_cache:
		if DirAccess.rename_absolute(ProjectSettings.globalize_path(PART),ProjectSettings.globalize_path(APK)) != OK:
			_finish("Écriture du fichier impossible")
			return
	_finish("Mise à jour prête à installer")
	install_requested.emit(ProjectSettings.globalize_path(APK))

func _valid_archive(path: String) -> bool:
	var zip := ZIPReader.new()
	if zip.open(path) != OK:
		return false
	var valid := zip.file_exists("AndroidManifest.xml") and zip.file_exists("classes.dex") and zip.file_exists("lib/arm64-v8a/libgodot_android.so")
	zip.close()
	return valid

func _invalid() -> void:
	var old_cache := _checking_cache
	_finish("APK incomplet ou non conforme")
	if old_cache:
		_remove(APK)
		_download()

func _remove(path: String) -> void:
	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(path))

func _finish(message: String) -> void:
	_serial += 1
	if is_instance_valid(_request):
		_request.cancel_request()
		_request.queue_free()
		_request = null
	if _reader:
		_reader.close()
		_reader = null
	_hash = null
	_checking_cache = false
	set_process(false)
	_remove(PART)
	_phase = ""
	_status = message

func _exit_tree() -> void:
	_finish("")

