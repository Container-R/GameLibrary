# 文本编辑的字素边界：可复现实验

## Godot 单行编辑器

把 [project.godot](project.godot) 和 [probe.gd](probe.gd) 放同一目录，从中运行：

```sh
godot --headless --path . --script probe.gd
```

在 Godot 4.7.2 的初始化窗口中创建真实 LineEdit，获得焦点后向 Viewport 注入三个合成键：Left、Backspace 和 Delete。对四个输入切换两个设置，记录左移后的列、操作后的文本和列。另用 `select(1, 2)` 与 `select(1, 3)` 验证程序化选区。原始结果见 [observed.txt](observed.txt)。未注入真实设备／IME 输入，不检验字形或屏幕位置。

## UTF-16、码点与字素分段

```sh
node segment.mjs
```

[segment.mjs](segment.mjs) 使用 Node.js 24.22.3、ICU 78.3、Unicode 17.0 的 Intl.Segmenter 得到逻辑边界，另对照简单去掉一个代码单元或完整码点，直接记录剩余十六进制值。输出见 [segments.txt](segments.txt)。这七组样例不等于运行了 Unicode 的完整一致性测试。

[返回正文](../../../GameLibrary/界面与体验/交互设计/文本输入/游戏文本框退格时，怎样保住完整的组合字符.md)
