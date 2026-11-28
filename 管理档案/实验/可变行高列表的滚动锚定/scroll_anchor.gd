extends SceneTree

var sc := ScrollContainer.new()
var list := VBoxContainer.new()
var rows := {}

func _initialize() -> void:
    call_deferred("run")

func add_row(id: String, height: int) -> void:
    var row := Control.new()
    row.custom_minimum_size.y = height
    list.add_child(row)
    rows[id] = row

func top(id: String) -> int:
    return roundi(rows[id].position.y)

func offset(id: String) -> int:
    return top(id) - sc.scroll_vertical

func maximum() -> int:
    var bar := sc.get_v_scroll_bar()
    return roundi(bar.max_value - bar.page)

func settle() -> void:
    for i in 3:
        await process_frame

func sample(label: String, id: String = "") -> void:
    var y = top(id) if id != "" else -1
    var d = offset(id) if id != "" else -1
    if id != "":
        assert(roundi(rows[id].global_position.y - sc.global_position.y) == d)
    print("%s anchor=%s top=%d scroll=%d offset=%d max=%d" %
        [label, id, y, sc.scroll_vertical, d, maximum()])

func run() -> void:
    sc.size = Vector2(300, 100)
    sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
    sc.follow_focus = false
    list.add_theme_constant_override("separation", 0)
    root.add_child(sc)
    sc.add_child(list)
    add_row("A", 56)
    add_row("B", 64)
    add_row("C", 68)
    add_row("D", 74)
    add_row("E", 90)
    await settle()
    sc.scroll_vertical = 132
    await settle()
    var c := offset("C")
    var d := offset("D")
    sample("baseline", "C")
    assert(c == -12 and d == 56)
    add_row("X", 48)
    list.move_child(rows["X"], 0)
    await settle()
    sample("prepend without correction", "C")
    assert(top("C") == 168 and offset("C") == 36)
    sc.scroll_vertical = top("C") - c
    await settle()
    sample("prepend corrected", "C")
    assert(sc.scroll_vertical == 180 and offset("C") == c)
    rows["B"].custom_minimum_size.y += 20
    await settle()
    sample("late resize without correction", "C")
    assert(top("C") == 188 and offset("C") == 8)
    sc.scroll_vertical = top("C") - c
    await settle()
    sample("late resize corrected", "C")
    assert(sc.scroll_vertical == 200 and offset("C") == c)
    var removed = rows["C"]
    rows.erase("C")
    list.remove_child(removed)
    removed.queue_free()
    await settle()
    sc.scroll_vertical = top("D") - d
    await settle()
    sample("deleted C fallback D", "D")
    assert(sc.scroll_vertical == 132 and offset("D") == d)
    removed = rows["E"]
    rows.erase("E")
    list.remove_child(removed)
    removed.queue_free()
    rows["D"].custom_minimum_size.y = 20
    await settle()
    var requested := top("D") - d
    sc.scroll_vertical = clampi(requested, 0, maximum())
    await settle()
    sample("tail trimmed target %d clamped" % requested, "D")
    assert(requested == 132 and sc.scroll_vertical == 108 and offset("D") == 80)
    var was_near_end := maximum() - sc.scroll_vertical <= 8
    add_row("Y", 40)
    await settle()
    if was_near_end:
        sc.scroll_vertical = maximum()
    await settle()
    sample("append following end", "Y")
    assert(sc.scroll_vertical == 148 and offset("Y") == 60)
    print("PASS")
    quit()
