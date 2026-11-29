# 拖尾纹理的距离锚定：Godot 网格读回

把 [project.godot](project.godot) 和 [probe.gd](probe.gd) 放在同一目录，运行 `godot --headless --path . --script probe.gd`。Godot 4.7.2 的自建网格读数见 [observed.txt](observed.txt)。

四点沿 X 排列，距离单位是米，网格宽 0.2 m。先保留全部，后删最旧点，再把尾端裁到第二和第三个截面之间。每次重建 `ArrayMesh`，用 `surface_get_arrays` 读目标截面的两个 UV。三种映射只改变 U，左右 V 依旧是 0 与 1。

另验证整周期统一换基准及跨周期的两种中点。中点由脚本用读取到的顶点 UV 插算，没测硬件光栅、采样、图集、引擎自带拖尾或实际可见动画。

[返回正文](../../../GameLibrary/视觉特效/特效制作/拖尾网格/拖尾删掉最旧一段后，怎样让剩下的纹理不跳.md)
