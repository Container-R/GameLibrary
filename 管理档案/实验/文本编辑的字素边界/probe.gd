extends SceneTree

func _initialize() -> void:
    call_deferred("run")

func label_codes(s: String) -> String:
    var parts := PackedStringArray()
    for i in s.length():
        parts.append("%X" % s.unicode_at(i))
    return "+".join(parts)

func key(edit: LineEdit, k: Key) -> void:
    var ev := InputEventKey.new()
    ev.keycode = k
    ev.pressed = true
    root.push_input(ev)

func run() -> void:
    var edit := LineEdit.new()
    edit.size = Vector2(500, 80)
    root.add_child(edit)
    edit.grab_focus()
    await process_frame
    print("text_server=", TextServerManager.get_primary_interface().get_name())
    var rows := {
        "combining": ["Xe\u0301", "65+301", "58+65"],
        "flag": ["X🇯🇵", "1F1EF+1F1F5", "58+1F1EF"],
        "zwj": ["X👩‍🔧", "1F469+200D+1F527", "58+1F469+200D"],
        "modifier": ["X👍🏾", "1F44D+1F3FE", "58+1F44D"],
    }
    for name in rows:
        var row: Array = rows[name]
        for mid in [false, true]:
            for whole in [false, true]:
                edit.caret_mid_grapheme = mid
                edit.backspace_deletes_composite_character_enabled = whole
                edit.text = row[0]
                edit.caret_column = edit.text.length()
                key(edit, KEY_LEFT)
                var left := edit.caret_column
                edit.caret_column = edit.text.length()
                key(edit, KEY_BACKSPACE)
                var result := label_codes(edit.text)
                print("%s mid=%s whole=%s left=%d result=%s caret=%d" % [
                    name, mid, whole, left, result, edit.caret_column])
                assert(left == (row[0].length() - 1 if mid else 1))
                assert(result == ("58" if whole and not mid else row[2]))
                edit.text = row[0]
                edit.caret_column = 1
                key(edit, KEY_DELETE)
                print("  delete: %s caret=%d" % [label_codes(edit.text), edit.caret_column])
    edit.caret_mid_grapheme = false
    edit.backspace_deletes_composite_character_enabled = true
    edit.text = "X🇯🇵Y"
    edit.select(1, 2)
    key(edit, KEY_BACKSPACE)
    print("programmatic partial selection: ", label_codes(edit.text))
    assert(label_codes(edit.text) == "58+1F1F5+59")
    edit.text = "X🇯🇵Y"
    edit.select(1, 3)
    key(edit, KEY_BACKSPACE)
    print("programmatic full selection: ", label_codes(edit.text))
    assert(label_codes(edit.text) == "58+59")
    print("PASS")
    quit()
