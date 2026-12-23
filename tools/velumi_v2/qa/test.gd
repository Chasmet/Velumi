extends SceneTree
# Import a GLB at runtime without editor caches. Sample actual skeleton poses and
# reconstruct some weighted vertex positions in the imported skeleton's space.
var skeletons := []
var players := []
var meshes := []
var problems := []
var notices := []
var materials := {}
var probes := []
var total_vertices := 0
var triangles := 0
var surfaces := 0
var weighted_vertices := 0
var static_bounds := AABB()
var geometry_found := false

func _initialize():
    call_deferred("_run")

func collect(n):
    if n is AnimationPlayer: players.append(n)
    if n is Skeleton3D: skeletons.append(n)
    if n is MeshInstance3D and n.mesh: meshes.append(n)
    for child in n.get_children(): collect(child)

func v3(v):
    return [snappedf(v.x,0.00001), snappedf(v.y,0.00001), snappedf(v.z,0.00001)]

func inspect_surface(n, surf):
    surfaces += 1
    var m = n.mesh
    var mat = n.get_active_material(surf)
    var label = "%s/%d" % [n.name, surf]
    if mat:
        var info = {"name":mat.resource_name, "class":mat.get_class()}
        if mat is BaseMaterial3D:
            var maps = {}
            for pair in [["albedo",mat.albedo_texture],["normal",mat.normal_texture],["metallic",mat.metallic_texture],["roughness",mat.roughness_texture],["emission",mat.emission_texture]]:
                if pair[1]:
                    var dims = pair[1].get_size()
                    maps[pair[0]] = [int(dims.x),int(dims.y)]
                    if dims.x < 1 or dims.y < 1: problems.append("Invalid texture on "+label)
            info["maps"] = maps
            info["vertex_color"] = mat.vertex_color_use_as_albedo
            info["emissive"] = mat.emission_enabled
        materials[mat.get_instance_id()] = info
    else:
        notices.append("Default material on "+label)
    var arr = m.surface_get_arrays(surf)
    var vertices = arr[Mesh.ARRAY_VERTEX]
    var num = vertices.size()
    total_vertices += num
    var idx = arr[Mesh.ARRAY_INDEX]
    if m is ArrayMesh and m.surface_get_primitive_type(surf) == Mesh.PRIMITIVE_TRIANGLES:
        triangles += int((idx.size() if idx != null else num) / 3.0)
    if num == 0:
        problems.append("Empty surface "+label)
        return
    var xf = n.global_transform
    for v in vertices:
        var pos = xf * v
        if not pos.is_finite():
            problems.append("Non-finite coordinates on "+label)
            return
        if not geometry_found:
            static_bounds = AABB(pos,Vector3.ZERO)
            geometry_found = true
        static_bounds = static_bounds.expand(pos)
    var joints = arr[Mesh.ARRAY_BONES]
    var weights = arr[Mesh.ARRAY_WEIGHTS]
    if weights == null or joints == null: return
    var sk = n.get_node_or_null(n.skeleton)
    if not sk is Skeleton3D or not n.skin:
        problems.append("Missing skin or skeleton on "+label)
        return
    var skin = n.skin
    var bind_count = skin.get_bind_count()
    var ids = []
    for bi in bind_count:
        var id = skin.get_bind_bone(bi)
        if id < 0: id = sk.find_bone(skin.get_bind_name(bi))
        if id < 0 or id >= sk.get_bone_count():
            problems.append("Invalid skin binding on "+label)
            return
        ids.append(id)
    var stride = int(weights.size()/float(num))
    if stride not in [4,8] or joints.size()!=weights.size() or weights.size()!=stride*num:
        problems.append("Incorrect skin buffer on "+label)
        return
    var checks = []
    var sample_step = max(1,int(ceil(float(num)/256)))
    var bad_sum = 0
    var bad_bindings = 0
    for i in num:
        var sum = 0.0
        var sample = i % sample_step == 0
        var terms = []
        for j in stride:
            var k = i*stride+j
            var w = weights[k]
            if w == 0: continue
            if not is_finite(w) or w<0 or joints[k]<0 or joints[k]>=bind_count:
                bad_bindings += 1
                continue
            sum += w
            if sample:
                var vbind = skin.get_bind_pose(joints[k]) * vertices[i]
                terms.append([ids[joints[k]],w,vbind])
        if abs(sum-1.0)>0.002: bad_sum += 1
        if sample and terms.size(): checks.append(terms)
    if bad_sum: problems.append("%d abnormal skin weights on %s" % [bad_sum,label])
    if bad_bindings: problems.append("%d bad joint references on %s" % [bad_bindings,label])
    weighted_vertices += num
    probes.append([sk,checks])

func current_pose():
    var pose = []
    for sk in skeletons:
        for i in sk.get_bone_count(): pose.append(sk.get_bone_pose(i))
    return pose

func skin_sample():
    var positions = PackedVector3Array()
    for entry in probes:
        var sk = entry[0]
        var transforms = []
        for i in sk.get_bone_count():
            transforms.append(sk.global_transform * sk.get_bone_global_pose(i))
        for terms in entry[1]:
            var p = Vector3.ZERO
            for term in terms:
                p += (transforms[term[0]] * term[2]) * term[1]
            positions.append(p)
    return positions

func clip_report(player, clip):
    var anim = player.get_animation(clip)
    var length = anim.length
    var tracks = anim.get_track_count()
    var row = {"clip":clip,"duration":snappedf(length,0.001),"tracks":tracks}
    if not is_finite(length) or length<=0 or tracks<1:
        problems.append("Invalid length or tracks on "+clip)
        return row
    player.stop()
    for sk in skeletons: sk.reset_bone_poses()
    player.play(clip)
    player.advance(0.0)
    var first_pose = current_pose()
    var first_pos = skin_sample()
    var changed = {}
    var peak_move := 0.0
    var sample_box := AABB()
    if first_pos.size(): sample_box = AABB(first_pos[0],Vector3.ZERO)
    var last_t = 0.0
    var clip_ok = true
    for fraction in [0.0,0.071,0.193,0.311,0.435,0.5,0.617,0.757,0.887,0.973]:
        player.advance((fraction-last_t)*length)
        last_t = fraction
        if not player.is_playing() or abs(player.current_animation_position - fraction*length)>0.005:
            clip_ok = false
        var pose = current_pose()
        for i in pose.size():
            if not pose[i].is_finite():
                problems.append("Non-finite pose on "+clip)
                return row
            if not pose[i].is_equal_approx(first_pose[i]): changed[i]=true
        var pos = skin_sample()
        for i in pos.size():
            if not pos[i].is_finite():
                problems.append("Non-finite skin on "+clip)
                return row
            peak_move = maxf(peak_move,pos[i].distance_to(first_pos[i]))
            sample_box=sample_box.expand(pos[i])
    player.seek(length,true)
    var end_pos = skin_sample()
    var closure_error = 0.0
    for i in end_pos.size():
        closure_error = maxf(closure_error,end_pos[i].distance_to(first_pos[i]))
    row["end_gap"] = snappedf(closure_error,0.00001)
    row["advanced"] = clip_ok
    row["moving_bones"] = changed.size()
    row["max_sample_displacement"] = snappedf(peak_move,0.00001)
    row["sample_min"] = v3(sample_box.position)
    row["sample_max"] = v3(sample_box.end)
    if not clip_ok: problems.append("Playback stalled on "+clip)
    if changed.is_empty() or peak_move < 0.00001:
        notices.append("No skin motion measured on "+clip+" (check for morph-only or pose clip)")
    if sample_box.size.length()>static_bounds.size.length()*3:
        notices.append("Large motion envelope on "+clip)
    player.stop()
    return row

func _run():
    var args = OS.get_cmdline_user_args()
    if args.size()!=1 or not args[0].is_absolute_path() or not FileAccess.file_exists(args[0]):
        printerr("Pass exactly one existing absolute GLB path after --")
        quit(2)
        return
    var path = args[0]
    var state = GLTFState.new()
    var doc = GLTFDocument.new()
    var err = doc.append_from_file(path,state)
    if err != OK:
        printerr("GLB import failed: "+error_string(err))
        quit(1)
        return
    var model = doc.generate_scene(state)
    if not model:
        printerr("GLB scene not generated")
        quit(1)
        return
    root.add_child(model)
    collect(model)
    for mesh in meshes:
        for s in mesh.mesh.get_surface_count(): inspect_surface(mesh,s)
    if not geometry_found or triangles<1 or materials.is_empty(): problems.append("Geometry or materials missing")
    if skeletons.is_empty() or not weighted_vertices: problems.append("No skinned mesh")
    var report = {"file":path.get_file(),"meshes":meshes.size(),"surfaces":surfaces,"triangles":triangles,"vertices":total_vertices,"weighted_vertices":weighted_vertices,"skeletons":skeletons.size(),"bones":current_pose().size(),"probes":skin_sample().size(),"materials":materials.values(),"min":v3(static_bounds.position),"max":v3(static_bounds.end),"size":v3(static_bounds.size),"center":v3(static_bounds.get_center())}
    var motions = []
    var moving = 0
    for player in players:
        for clip in player.get_animation_list():
            if clip == "RESET": continue
            var row = clip_report(player,clip)
            motions.append(row)
            if row.get("moving_bones",0)>0 and row.get("max_sample_displacement",0)>0: moving += 1
    if moving==0: problems.append("No clip moved sampled skinned vertices")
    report["animations"]=motions
    report["animated_clips"]=moving
    report["errors"]=problems
    report["warnings"]=notices
    report["ok"]=problems.is_empty()
    print("GODOT_QA ", JSON.stringify(report))
    model.free()
    quit(0 if problems.is_empty() else 1)
