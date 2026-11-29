# 手柄方向与焦点邻接：Godot 试件

[返回正文](../../../GameLibrary/界面与体验/交互设计/键盘与手柄导航/手柄按右，为什么焦点会跳到斜上方.md)

Godot `4.7.2.stable.official.ed1daf0bf`，运行 `godot --headless --path .`。四个同级 Button 是 60 × 28 像素，无旋转和缩放，视窗 500 × 160。试件每轮给 A 焦点，先用 `find_valid_focus_neighbor(SIDE_RIGHT)` 读候选，再用 Viewport.push_input 输送一个合成的 `ui_right`，读取 `gui_get_focus_owner()`，随后送释放。候选与实际不同并不矛盾：最后一组在 GUI 处理掉了方向动作。

[焦点日志](result.csv) 保留七个对照。隐藏 B 时，显式 A→B→D 和 A→B 后从 B 自动挑 D 在这个布局给出相同结果；清空 A 的路径则重新从 A 自动选 C。最后 B、D 都隐藏，候选仍可查询到 C，但消费向右后实际焦点留在 A。结果是 UI 状态和输入路由，不是手柄硬件、玩家表现、截图、容器换行或屏幕阅读器实测。
