# 拖尾纹理距离锚定：来源与验证

- Unity 6000.0，[LineTextureMode](https://docs.unity3d.com/cn/6000.0/ScriptReference/LineTextureMode.html)：Tile 使用世界长度，Static 保持已有点的 UV。文稿不将 Tile 的具体原点、Static 的全部映射或跨版本行为写成实测。
- Epic Games，[NiagaraRibbonUVDistributionMode 5.7](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/NiagaraRibbonUVDistributionMode?application_version=5.7)：按段或长度拉伸，按 TilingLength 或结合 RibbonUVDistance 平铺。文稿不把本库三种演示公式等同引擎当前实现。
- Godot，[ArrayMesh](https://docs.godotengine.org/en/4.7/classes/class_arraymesh.html) 和 [Mesh](https://docs.godotengine.org/en/4.7/classes/class_mesh.html)：提交网格数组、读取 UV。使用 Godot 4.7.2 自建条带，实测已提交的顶点 UV；折回前后算术不是 GPU 像素测量。
- [复现](../实验/拖尾纹理的距离锚定/README.md)：不等长度点、删首点／半段裁切、统一整周期基准及折回插值。独立技术在隔离目录复跑，输出逐字节一致。这一试件未测运动、视觉连贯或原生 Trail。

[返回正文](../../GameLibrary/视觉特效/特效制作/拖尾网格/拖尾删掉最旧一段后，怎样让剩下的纹理不跳.md)
