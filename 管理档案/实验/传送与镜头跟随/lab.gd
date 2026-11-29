extends Node

const NAMES = ["neither", "target_only", "camera_only", "both", "translated"]
const OFFSET = 4.0
const HALF_LIFE = 0.1
var targets: Array[Node3D] = []
var camera_state: Array[Camera3D] = []
var tick := 0
var frame := 0
var pending_warp := false

func _ready() -> void:
    print("case,tick,frame,alpha,physics_x,target_x,desired_x,camera_x")
    for _i in NAMES:
        var target := Node3D.new()
        add_child(target)
        targets.append(target)
        var camera := Camera3D.new()
        camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
        add_child(camera)
        # Provide the same initial 2-unit lag relative to desired X=-4.
        camera.position.x = -6.0
        camera_state.append(camera)

func _physics_process(_dt: float) -> void:
    tick += 1
    if tick == 5:
        for i in range(NAMES.size()):
            targets[i].position.x = 100
            if i == 1 or i == 3 or i == 4:
                targets[i].reset_physics_interpolation()
        pending_warp = true
    elif tick == 7:
        # Ordinary movement after the cut: must still interpolate and damp.
        for target in targets:
            target.position.x = 102
    elif tick == 9:
        get_tree().quit()

func _process(dt: float) -> void:
    frame += 1
    var alpha := Engine.get_physics_interpolation_fraction()
    var weight := 1.0 - pow(2.0, -dt / HALF_LIFE)
    for i in range(NAMES.size()):
        var sampled := targets[i].get_global_transform_interpolated().origin.x
        var desired := sampled - OFFSET
        var camera := camera_state[i]
        if pending_warp:
            if i == 2 or i == 3:
                camera.position.x = 100.0 - OFFSET
            elif i == 4:
                camera.position.x += 100.0

        # A hard cut skips damping this sample, not every subsequent sample.
        if tick >= 5 and not (pending_warp and (i == 2 or i == 3 or i == 4)):
            camera.position.x = lerpf(camera.position.x, desired, weight)

        if tick >= 4 and tick <= 8:
            print("%s,%d,%d,%.6f,%.6f,%.6f,%.6f,%.6f" %
                [NAMES[i],tick,frame,alpha,targets[i].position.x,sampled,desired,camera.position.x])
    pending_warp = false
