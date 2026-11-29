extends SceneTree

# Sample distance values are in metres. Geometry is a straight planar strip.
func _initialize() -> void:
    call_deferred("run")

func build(samples: Array, mode: String, period: float = 1.0, origin: float = 0.0) -> ArrayMesh:
    var verts := PackedVector3Array()
    var uv := PackedVector2Array()
    var ids := PackedInt32Array()
    var tail: float = samples.front()
    var span: float = samples.back() - tail
    for i in samples.size():
        var s: float = samples[i]
        var u := (s - origin) / period
        if mode == "stretch":
            u = (s - tail) / span
        elif mode == "reset_tile":
            u = (s - tail) / period
        verts.append(Vector3(s, -0.1, 0))
        verts.append(Vector3(s, 0.1, 0))
        uv.append(Vector2(u, 0))
        uv.append(Vector2(u, 1))
        if i > 0:
            var b := 2 * i
            ids.append_array(PackedInt32Array([b-2, b-1, b, b, b-1, b+1]))
    var arrays := []
    arrays.resize(Mesh.ARRAY_MAX)
    arrays[Mesh.ARRAY_VERTEX] = verts
    arrays[Mesh.ARRAY_TEX_UV] = uv
    arrays[Mesh.ARRAY_INDEX] = ids
    var mesh := ArrayMesh.new()
    mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
    return mesh

func read_u(mesh: ArrayMesh, i: int) -> float:
    var arrays := mesh.surface_get_arrays(0)
    var a: Vector2 = arrays[Mesh.ARRAY_TEX_UV][2*i]
    var b: Vector2 = arrays[Mesh.ARRAY_TEX_UV][2*i+1]
    assert(a.x == b.x and a.y == 0.0 and b.y == 1.0)
    return a.x

func run() -> void:
    var initial := [0.0, 0.75, 2.0, 3.5]
    var expired := [0.75, 2.0, 3.5]
    var clipped := [1.375, 2.0, 3.5] # midpoint on the .75 -> 2 segment
    for m in ["stretch", "reset_tile", "distance"]:
        var a := read_u(build(initial, m), 2)
        var b := read_u(build(expired, m), 1)
        var c := read_u(build(clipped, m), 1)
        print("%s survivor: %.6f %.6f %.6f" % [m,a,b,c])
        if m == "distance":
            assert(a == 2.0 and b == a and c == a)
        elif m == "reset_tile":
            assert(a == 2.0 and b == 1.25 and c == 0.625)
        else:
            assert(is_equal_approx(a,2.0/3.5) and is_equal_approx(b,1.25/2.75) and is_equal_approx(c,0.625/2.125))
    assert(read_u(build(clipped, "distance"),0) == 1.375)
    var rebased := read_u(build(expired, "distance", 1.0, 2.0), 1)
    assert(fposmod(rebased,1.0) == fposmod(2.0,1.0))
    print("whole-period rebase at survivor: %.3f -> %.3f" % [2.0,rebased])
    var mesh := build([2.75,3.25], "distance")
    var u0 := read_u(mesh,0)
    var u1 := read_u(mesh,1)
    var good := fposmod(lerpf(u0,u1,0.5),1.0)
    var bad := lerpf(fposmod(u0,1.0),fposmod(u1,1.0),0.5)
    assert(good == 0.0 and bad == 0.5)
    print("wrapped midpoint: after interpolation %.3f, before interpolation %.3f" % [good,bad])
    print("PASS")
    quit()
