extends Node
## Non-consumable ownership: validated, acknowledged Google Play receipts only.
signal changed
const PRODUCT = "velumi_full_unlock"
const PACKAGE = "com.sync30.velumi.play"
const KEY_PATH = "res://play/billing_public_key.pem"
const CACHE_PATH = "user://velumi_play_entitlement.cfg"
const PLUGIN = "GodotGooglePlayBilling"
var public_build := OS.has_feature("play_store")
var review_access := false
const REVIEW_HASH_PATH = "res://play/review_code_hash.txt"
var plugin = null
var public_key: CryptoKey
var owned := false
var price := ""
var option_id := ""
var status := "Connexion à Google Play…"
var connecting := false
var querying := false
var pending_ack: Dictionary = {}
var receipt: Dictionary = {}
func _ready() -> void:
 if not public_build: return
 var pem := FileAccess.get_file_as_string(KEY_PATH)
 public_key = CryptoKey.new()
 if pem.is_empty() or public_key.load_from_string(pem,true) != OK:
  public_key = null
  status = "Clé de validation indisponible."
  return
 _load_cache()
 if not Engine.has_singleton(PLUGIN):
  status = "Paiement Google Play indisponible."
  return
 plugin = Engine.get_singleton(PLUGIN)
 plugin.connected.connect(_on_connected)
 plugin.disconnected.connect(_on_disconnected)
 plugin.connect_error.connect(_on_error)
 plugin.query_product_details_response.connect(_on_products)
 plugin.query_purchases_response.connect(_on_owned)
 plugin.on_purchase_updated.connect(_on_purchase)
 plugin.acknowledge_purchase_response.connect(_on_ack)
 plugin.initPlugin()
 restore()
func _exit_tree() -> void:
 if plugin != null: plugin.endConnection()
func _notification(what: int) -> void:
 if what == NOTIFICATION_APPLICATION_RESUMED and public_build: restore()
func can_access(chapter: int) -> bool:
 return chapter == 1 or not public_build or owned or review_access
static func review_code_valid(code: String, expected: String) -> bool:
 if code.length() != 43 or expected.length() != 64: return false
 return code.sha256_text() == expected
func activate_review(code: String) -> bool:
 if not public_build: return false
 var expected := FileAccess.get_file_as_string(REVIEW_HASH_PATH).strip_edges()
 if not review_code_valid(code.strip_edges(),expected): return false
 review_access=true
 return true
func can_purchase() -> bool:
 return public_build and not review_access and plugin != null and public_key != null and not owned and not price.is_empty() and not connecting and not querying and pending_ack.is_empty()
func restore() -> void:
 if not public_build or plugin == null: return
 if plugin.isReady(): _on_connected()
 elif not connecting:
  connecting = true
  status = "Connexion à Google Play…"
  changed.emit()
  plugin.startConnection()
func _on_connected() -> void:
 connecting = false
 price = ""
 option_id = ""
 plugin.queryProductDetails(PackedStringArray([PRODUCT]),"inapp")
 _query_owned()
 changed.emit()
func _query_owned() -> void:
 if querying or plugin == null or not plugin.isReady(): return
 querying = true
 plugin.queryPurchases("inapp",false)
func _on_disconnected() -> void:
 connecting = false
 querying = false
 pending_ack.clear()
 price = ""
 status = "Connexion interrompue. Réessaie."
 changed.emit()
func _on_error(_code: int, _message: String) -> void:
 _on_disconnected()
func _on_products(response: Dictionary) -> void:
 price = ""
 option_id = ""
 if int(response.get("response_code",-1)) == 0:
  for product in response.get("product_details",[]):
   if not product is Dictionary or str(product.get("product_id","")) != PRODUCT: continue
   var offers = product.get("one_time_purchase_offer_details_list")
   if not offers is Array: continue
   for offer in offers:
    if not offer is Dictionary or offer.get("rental_details") != null: continue
    if offer.get("offer_id") != null and not str(offer.get("offer_id","")).is_empty(): continue
    var formatted := str(offer.get("formatted_price",""))
    if formatted.is_empty(): continue
    price = formatted
    option_id = str(offer.get("purchase_option_id",""))
    break
 status = "Jeu complet déverrouillé." if owned else ("Achat unique · jeu complet" if not price.is_empty() else "Produit Google Play non disponible.")
 changed.emit()
func purchase() -> void:
 if not can_purchase(): return
 var result: Dictionary = plugin.purchase(PRODUCT,option_id,"",false)
 var code := int(result.get("response_code",-1))
 if code == 7: restore()
 elif code != 0:
  status = "Achat non effectué. Réessaie."
  changed.emit()
static func valid_receipt(purchase: Dictionary, key: CryptoKey) -> bool:
 if key == null or int(purchase.get("purchase_state",-1)) != 1: return false
 var raw := str(purchase.get("original_json",""))
 var signature := Marshalls.base64_to_raw(str(purchase.get("signature","")))
 if raw.is_empty() or signature.is_empty() or not Crypto.new().verify(HashingContext.HASH_SHA1,raw.sha1_buffer(),signature,key): return false
 var data = JSON.parse_string(raw)
 if not data is Dictionary or data.get("packageName","") != PACKAGE or int(data.get("purchaseState",-1)) != 0: return false
 var ids = data.get("productIds",[])
 if data.get("productId","") != PRODUCT and (not ids is Array or PRODUCT not in ids): return false
 var token := str(data.get("purchaseToken",data.get("token","")))
 return not token.is_empty() and token == str(purchase.get("purchase_token",""))
func _accept(purchase: Dictionary) -> void:
 if not valid_receipt(purchase,public_key): return
 if bool(purchase.get("is_acknowledged",false)):
  _mark_owned(purchase)
  return
 var token := str(purchase.get("purchase_token",""))
 if pending_ack.has(token) or plugin == null: return
 pending_ack[token] = purchase.duplicate(true)
 plugin.acknowledgePurchase(token)
 status = "Validation de l’achat…"
 changed.emit()
func _mark_owned(purchase: Dictionary) -> void:
 if not valid_receipt(purchase,public_key) or not bool(purchase.get("is_acknowledged",false)): return
 receipt = purchase.duplicate(true)
 owned = true
 _save_cache()
 status = "Jeu complet déverrouillé."
 changed.emit()
func _save_cache() -> void:
 if not owned:
  if FileAccess.file_exists(CACHE_PATH): DirAccess.remove_absolute(ProjectSettings.globalize_path(CACHE_PATH))
  return
 var cfg = ConfigFile.new()
 cfg.set_value("purchase","receipt",receipt)
 if cfg.save(CACHE_PATH+".tmp") == OK: DirAccess.rename_absolute(ProjectSettings.globalize_path(CACHE_PATH+".tmp"),ProjectSettings.globalize_path(CACHE_PATH))
func _load_cache() -> void:
 var cfg = ConfigFile.new()
 if cfg.load(CACHE_PATH) != OK: return
 var saved = cfg.get_value("purchase","receipt",{})
 if saved is Dictionary and bool(saved.get("is_acknowledged",false)) and valid_receipt(saved,public_key):
  receipt = saved
  owned = true
func _on_owned(response: Dictionary) -> void:
 querying = false
 if int(response.get("response_code",-1)) != 0:
  status = "Vérification indisponible. Réessaie."
  changed.emit()
  return
 var found := false
 var pending := false
 for item in response.get("purchases",[]):
  if not item is Dictionary: continue
  if int(item.get("purchase_state",-1)) == 2 and PRODUCT in item.get("product_ids",[]): pending = true
  if valid_receipt(item,public_key):
   found = true
   _accept(item)
 if not found:
  owned = false
  receipt.clear()
  pending_ack.clear()
  _save_cache()
 status = "Paiement en attente." if pending else ("Jeu complet déverrouillé." if owned else "Aucun achat du jeu complet trouvé.")
 changed.emit()
func _on_purchase(response: Dictionary) -> void:
 var code := int(response.get("response_code",-1))
 if code == 0:
  for item in response.get("purchases",[]):
   if not item is Dictionary: continue
   if int(item.get("purchase_state",-1)) == 2:
    status = "Paiement en attente."
    changed.emit()
   else: _accept(item)
  _query_owned()
 elif code == 7: restore()
 else:
  status = "Achat annulé." if code == 1 else "Achat non effectué. Réessaie."
  changed.emit()
func _on_ack(response: Dictionary) -> void:
 var token := str(response.get("token",""))
 if not pending_ack.has(token): return
 var item: Dictionary = pending_ack[token]
 pending_ack.erase(token)
 if int(response.get("response_code",-1)) == 0 and valid_receipt(item,public_key):
  item["is_acknowledged"] = true
  _mark_owned(item)
  _query_owned()
 else:
  status = "Validation de l’achat à réessayer."
  changed.emit()
