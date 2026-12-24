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
 g.billing.public_build=false
 check(g.billing.can_access(10),"Preview unaffected")
 if failures==0: print("VELUMI_PLAY_SMOKE_OK")
 g.snd.shutdown()
 await process_frame
 quit(2 if failures else 0)
