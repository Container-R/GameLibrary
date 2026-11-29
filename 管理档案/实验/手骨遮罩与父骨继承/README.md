# 手骨遮罩与父骨继承：动画图对照

[返回正文](../../../GameLibrary/角色动画/动画运行时/姿态叠加/动画遮罩明明排除了手，为什么手还是跟着动.md)

运行 `godot --headless --path .`。Godot 4.7.2 stable official `ed1daf0bf`；无皮肤网格。三根骨依序为 Root、Arm、Hand，Hand 的 rest 平移为 (2,0,0)。Base 与 Overlay 动画都为 Arm 和 Hand 写局部 Z 旋转，没有平移轨道。手部位移来源是骨层级，而不是逐帧位置动画。

`AnimationTree` 用手动推进的 `AnimationNodeBlend2`，依序比较基础、无过滤、覆盖通路仅允许 `Rig:Arm`，以及前三骨保持时把骨架节点整体平移。每组读手相对父骨、相对骨架、世界位置与相应角度。CSV 可与 [result.csv](result.csv) 比较。骨架空间 pose 由 `get_bone_global_pose` 获取；世界空间位置由骨架节点 `to_global` 换算。这个试件不验证 IK、手掌偏移补偿、网格蒙皮、渲染或道具更新时序。
