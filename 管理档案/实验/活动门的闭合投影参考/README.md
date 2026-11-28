# 活动门闭合投影参考：复现材料

在同一目录运行 `python3 phase_probe.py`（标准库 Fractions，见 [observed.txt](observed.txt)）。试件用精确的四分之一转，将 1.2 m 门板绕铰链从 +X 转到 +Y，分别读取两处相同网格实例的铰链、中点与自由边相位。三轴颜色对照只读平方绝对值的归一化权重。

另在装有 Mesa EGL/OpenGL 库、软件光栅可用的 Linux 机器运行 `python3 gl_probe.py`。它在 10 × 1 离屏缓冲中编译并运行 [phase.frag](phase.frag)，使用 2D 正逆旋转计算实时或参考坐标，再用读取到的 RGB 验证每种条件。这里是程序相位，不是纹理文件。实际运行 Mesa 25.0.7 / llvmpipe，见 [gl-observed.txt](gl-observed.txt)。试件允许 1 个 8 位量化级的差；不同版本的 OpenGL 标题并不必一致。没有运行 Unity、Unreal、实体硬件、纹理过滤或法线贴图。

[返回正文](../../../GameLibrary/技术美术/环境管线/纹理与材质/墙上的花纹能跨过门缝，开门时怎样让它跟着门走.md)
