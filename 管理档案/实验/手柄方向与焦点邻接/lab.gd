extends Control

var a: Button
var b: Button
var c: Button
var d: Button
var failed := false

func make_button(id: String, at: Vector2) -> Button:
    var button := Button.new()
    button.name = id
    button.text = id
    button.focus_mode = Control.FOCUS_ALL
    button.position = at
    button.size = Vector2(60, 28)
    add_child(button)
    return button

func _ready() -> void:
    a = make_button("A", Vector2(10, 80))
    b = make_button("B", Vector2(230, 80))
    c = make_button("C", Vector2(90, 24))
    d = make_button("D", Vector2(340, 80))
    call_deferred("run_probe")

func probe(label: String, expected: Button) -> void:
    a.grab_focus()
    var predicted := a.find_valid_focus_neighbor(SIDE_RIGHT)
    var event := InputEventAction.new()
    event.action = &"ui_right"
    event.pressed = true
    get_viewport().push_input(event)
    var actual := get_viewport().gui_get_focus_owner()
    event = InputEventAction.new()
    event.action = &"ui_right"
    event.pressed = false
    get_viewport().push_input(event)
    print("%s,%s,%s" % [label, predicted.name if predicted != null else "-", actual.name if actual != null else "-"])
    if actual != expected:
        push_error("Unexpected focus: " + label)
        failed = true

func run_probe() -> void:
    print("case,resolved_right,actual_focus")
    probe("automatic", c)
    a.focus_neighbor_right = a.get_path_to(b)
    b.focus_neighbor_right = b.get_path_to(d)
    probe("explicit", b)
    b.hide()
    probe("hidden_chain", d)
    b.focus_neighbor_right = NodePath("")
    probe("hidden_chain_end_auto", d)
    a.focus_neighbor_right = NodePath("")
    probe("clear_to_auto", c)
    a.focus_neighbor_right = a.get_path_to(d)
    probe("rebuild_skip_hidden", d)
    d.hide()
    a.focus_neighbor_right = NodePath("")
    a.gui_input.connect(hold_right_at_boundary)
    probe("explicit_stay", a)
    get_tree().quit(1 if failed else 0)

func hold_right_at_boundary(event: InputEvent) -> void:
    if event.is_action(&"ui_right"):
        a.accept_event()
