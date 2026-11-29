extends Node3D

const ROOT := 0
const ARM := 1
const HAND := 2

func clip(arm_deg: float, hand_deg: float) -> Animation:
    var anim := Animation.new()
    for tr in [[NodePath("Rig:Arm"), arm_deg], [NodePath("Rig:Hand"), hand_deg]]:
        var idx := anim.add_track(Animation.TYPE_ROTATION_3D)
        anim.track_set_path(idx, tr[0])
        anim.rotation_track_insert_key(idx, 0.0, Quaternion(Vector3.BACK, deg_to_rad(tr[1])))
    return anim

func number(x: float) -> String:
    if abs(x) < 0.000005:
        x = 0
    return "%.5f" % x

func report(label: String, rig: Skeleton3D) -> void:
    var hand := rig.get_bone_global_pose(HAND).origin
    var hand_local := rig.get_bone_pose(HAND).origin
    var hand_world := rig.to_global(hand)
    var local_a := rad_to_deg(rig.get_bone_pose_rotation(ARM).get_euler().z)
    var local_h := rad_to_deg(rig.get_bone_pose_rotation(HAND).get_euler().z)
    var global_h := rad_to_deg(rig.get_bone_global_pose(HAND).basis.get_euler().z)
    var vals := PackedStringArray([label])
    for x in [local_a, local_h, global_h, hand_local.x, hand_local.y, hand.x, hand.y, hand_world.x, hand_world.y]:
        vals.append(number(x))
    print(",".join(vals))

func _ready() -> void:
    call_deferred("run")

func run() -> void:
    var rig := Skeleton3D.new()
    rig.name = "Rig"
    rig.position = Vector3(10, 3, 0)
    add_child(rig)
    for b in ["Root","Arm","Hand"]:
        rig.add_bone(b)
    rig.set_bone_parent(ARM, ROOT)
    rig.set_bone_parent(HAND, ARM)
    rig.set_bone_rest(HAND, Transform3D(Basis.IDENTITY, Vector3(2,0,0)))
    rig.reset_bone_poses()

    var p := AnimationPlayer.new()
    p.name = "Player"
    add_child(p)
    var lib := AnimationLibrary.new()
    lib.add_animation("Base", clip(0.0, 15.0))
    lib.add_animation("Overlay", clip(90.0, 60.0))
    p.add_animation_library(&"",lib)

    var blend := AnimationNodeBlend2.new()
    blend.set_filter_path(NodePath("Rig:Arm"), true)
    var graph := AnimationNodeBlendTree.new()
    var base_anim := AnimationNodeAnimation.new()
    base_anim.animation = &"Base"
    var over_anim := AnimationNodeAnimation.new()
    over_anim.animation = &"Overlay"
    graph.add_node(&"Base", base_anim)
    graph.add_node(&"Upper", over_anim)
    graph.add_node(&"Mix", blend)
    graph.connect_node(&"Mix", 0, &"Base")
    graph.connect_node(&"Mix", 1, &"Upper")
    graph.connect_node(&"output", 0, &"Mix")
    var tree := AnimationTree.new()
    add_child(tree)
    tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    tree.anim_player = tree.get_path_to(p)
    tree.tree_root = graph
    tree.active = true

    print("case,arm_local_deg,hand_local_deg,hand_rig_deg,hand_local_x,hand_local_y,hand_rig_x,hand_rig_y,hand_world_x,hand_world_y")
    tree.set("parameters/Mix/blend_amount",0.0)
    tree.advance(0.01)
    report("base", rig)
    tree.set("parameters/Mix/blend_amount",1.0)
    tree.advance(0.01)
    report("overlay_unfiltered", rig)
    blend.filter_enabled = true
    tree.advance(0.01)
    report("overlay_arm_only", rig)
    rig.position += Vector3(1,0,0)
    tree.advance(0.01)
    report("arm_only_moved_root_node", rig)
    get_tree().quit()
