# 活动门闭合投影参考：来源与验证

- Epic Games，[UE 5.8 Texturing Material Functions](https://dev.epicgames.com/documentation/unreal-engine/texturing-material-functions-in-unreal-engine?application_version=5.8#worldalignedtexture)：WorldAlignedTexture 按世界单位设置尺度，活动件可从固定的世界纹理之下滑过。默认节点未被当作闭合参考实现。
- Unity，[Shader Graph 17.0 Triplanar Node](https://docs.unity3d.com/Packages/com.unity.shadergraph@17.0/manual/Triplanar-Node.html#generated-code-example)：默认类型的生成例将 Position 用于平面采样、Normal 用于权重；另有法线贴图类型。本稿只验证位置与颜色权重，不由此推断任一引擎完整法线输出。
- 关门参考是本文对刚性网格的位置变换推导：用实时逆变换得到同一网格点，再把点放进闭合参考的墙面投影。组级平移/旋转需要在稳定的组参考定义门到投影的关系。已有[墙组共同坐标文章](../../GameLibrary/技术美术/环境管线/纹理与材质/两块墙一起搬动，污渍怎样跟着走又不断缝.md)专讲一起移动的部件，本稿补充独立门转动与闭合相位。
- [运行与读数](../实验/活动门的闭合投影参考/README.md) 包含精确量、Mesa 25.0.7 / llvmpipe GLSL pbuffer 回读、错误首开与配色对照。仅运行自制程序相位着色器；未运行生产材质、纹理过滤、实体 GPU、Unreal 或 Unity。

[返回正文](../../GameLibrary/技术美术/环境管线/纹理与材质/墙上的花纹能跨过门缝，开门时怎样让它跟着门走.md)
