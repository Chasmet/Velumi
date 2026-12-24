extends SceneTree
const L=preload("res://play/localization.gd")
const Store=preload("res://play/play_store.gd")
var g
var failures=0
func check(cond,msg):
 if not cond:
  failures+=1
  printerr("VELUMI PLAY FAIL: ",msg)
func _initialize():
 g=load("res://main.tscn").instantiate()
 root.add_child(g)
 call_deferred("run")
func signed_receipt(data,key):
 var raw=JSON.stringify(data)
 return {"purchase_state":1,"original_json":raw,"signature":Marshalls.raw_to_base64(Crypto.new().sign(HashingContext.HASH_SHA1,raw.sha1_buffer(),key)),"purchase_token":str(data.purchaseToken),"is_acknowledged":true}
func run():
 await process_frame
 g.set_physics_process(false)
 g.testing=true
 check(L.words.size()>=500,"Translation catalog")
 for phrase in L.words:
  check(L.t(phrase,"en")!="","English text "+phrase)
  check(L.t(phrase,"es")!="","Spanish text "+phrase)
 for area in g.Lands:
  check(L.words.has(area[0]),"Chapter title "+area[0])
 for chapter_tales in g.Tales:
  for tale in chapter_tales:
   for item in tale:
    if item is String and not item.is_empty(): check(L.words.has(item),"Sector translation "+item)
 var key=Crypto.new().generate_rsa(2048)
 var pub=CryptoKey.new()
 check(pub.load_from_string(key.save_to_string(true),true)==OK,"Public key")
 var data={"packageName":Store.PACKAGE,"purchaseState":0,"productId":Store.PRODUCT,"purchaseToken":"qa-token"}
 var valid=signed_receipt(data,key)
 check(Store.valid_receipt(valid,pub),"Valid signed receipt")
 var altered=valid.duplicate()
 altered["original_json"]+=" "
 check(not Store.valid_receipt(altered,pub),"Tampered receipt")
 altered=valid.duplicate()
 altered["purchase_state"]=2
 check(not Store.valid_receipt(altered,pub),"Pending receipt")
 var wrong=data.duplicate()
 wrong["packageName"]="com.example.other"
 check(not Store.valid_receipt(signed_receipt(wrong,key),pub),"Wrong package")
 wrong=data.duplicate()
 wrong["productId"]="other"
 check(not Store.valid_receipt(signed_receipt(wrong,key),pub),"Wrong product")
 g.billing.public_build=true
 g.billing.owned=false
 check(g.billing.can_access(1) and not g.billing.can_access(2) and not g.billing.can_access(10),"Chapter gate")
 g.mode="victory"
 g.stage=4
 g.travel(1,8)
 check(g.mode=="transition" and g.next_sec==8,"All trial sectors")
 g.mode="victory"
 g.action("next")
 check(g.mode=="paywall" and g.chapter==1 and g.stage==4,"Chapter two blocked")
 g.action("paywall_back")
 check(g.mode=="victory" and g.chapter==1,"Cancel leaves progress")
 g.enter_region(2,false)
 check(g.chapter==1 and g.mode=="paywall","Direct entry blocked")
 g.billing.owned=true
 g._billing_changed()
 check(g.mode=="victory","Unlock closes paywall")
 g.action("next")
 check(g.mode=="transition" and g.next_ch==2,"Owned unlocks chapter two")
 g.billing.owned=false
 # Use an isolated, previously nonexistent fixture to verify no bypass or overwrite.
 var path=g.save_name(3)
 var data_home=OS.get_environment("XDG_DATA_HOME")
 if not data_home.is_empty() and ProjectSettings.globalize_path("user://").begins_with(data_home+"/") and not FileAccess.file_exists(path):
  var fixture=ConfigFile.new()
  fixture.set_value("game","chapter",3)
  fixture.set_value("game","sector",2)
  fixture.set_value("game","format",3)
  check(fixture.save(path)==OK,"Save fixture")
  var digest=FileAccess.get_sha256(path)
  g.mode="home"
  g.testing=false
  var prior=g.slot
  g.select_slot(3)
  check(g.mode=="paywall" and g.locked_slot==3 and g.slot==prior,"Paid save blocked before selecting")
  check(FileAccess.get_sha256(path)==digest,"Paid save preserved")
  g.action("paywall_back")
  check(g.mode=="home" and FileAccess.get_sha256(path)==digest,"Leaving paywall preserves paid save")
  g.testing=true
  DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
 else:
  check(false,"Test requires an isolated, empty XDG_DATA_HOME")
 # Reviewer access is not a purchase and never rewrites an existing save.
 var sample="r".repeat(43)
 check(Store.review_code_valid(sample,sample.sha256_text()),"Review valid digest")
 check(not Store.review_code_valid(sample+"x",sample.sha256_text()),"Review wrong code")
 check(not g.billing.activate_review("invalid"),"No access with invalid code")
 check(not g.billing.owned and not g.billing.can_access(2),"Invalid review retains purchase gate")
 g.mode="settings"
 g.open_review_dialog()
 await process_frame
 check(is_instance_valid(g.review_dialog) and g.review_dialog.visible,"Review dialog opens")
 if is_instance_valid(g.review_dialog):
  g.review_dialog.canceled.emit()
  await process_frame
 check(not is_instance_valid(g.review_dialog),"Review dialog closes")
 var review_code=OS.get_environment("VELUMI_TEST_REVIEW_CODE")
 if not review_code.is_empty():
  check(g.billing.activate_review(review_code),"Actual reviewer credential matches")
 else:
  # CI only verifies gate behavior; no production credential in repository.
  g.billing.review_access=true
 check(g.billing.can_access(10) and not g.billing.owned and not g.billing.can_purchase(),"Review separate from purchase")
 g.mode="settings"
 g.open_review_dialog()
 await process_frame
 var options=g.review_dialog.find_children("*","OptionButton",true,false)
 check(options.size()==2,"Review chapter and sector chooser")
 if options.size()==2:
  options[0].select(9)
  options[1].select(7)
  g.review_dialog.confirmed.emit()
  await process_frame
  check(g.chapter==10 and g.sector==8 and g.mode=="game","Review opens selected end-game sector")
  check(not is_instance_valid(g.review_dialog) and not Input.emulate_mouse_from_touch,"Review dialog releases touch")
 g.mode="game"
 g.testing=false
 var review_path=g.save_name(3)
 var old_save=g.SAVE
 g.SAVE=review_path
 check(not FileAccess.file_exists(review_path),"Isolated review save fixture")
 g.persist(true)
 check(not FileAccess.file_exists(review_path),"Reviewer cannot write player save")
 g.SAVE=old_save
 g.testing=true
 g.mode="settings"
 g.open_review_dialog()
 await process_frame
 if is_instance_valid(g.review_dialog):
  g.review_dialog.custom_action.emit("leave_review")
  await process_frame
 check(not g.billing.review_access and g.mode=="home" and not g.billing.can_access(2),"Review exit restores purchase gate")
 for n in range(1,4):
  check(ResourceLoader.exists("res://play/voices/en/c01_s01_l%02d.ogg"%n),"English voice asset")
 g.billing.public_build=false
 check(g.billing.can_access(10),"Preview unaffected")
 if failures==0: print("VELUMI_PLAY_SMOKE_OK")
 g.snd.shutdown()
 g.queue_free()
 await process_frame
 quit(2 if failures else 0)
