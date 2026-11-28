# 可变行高列表滚动锚定：来源与结论

- **Godot 4.7 ScrollContainer**：[scroll_vertical](https://docs.godotengine.org/en/4.7/classes/class_scrollcontainer.html#class-scrollcontainer-property-scroll-vertical) 的值与早写延迟，[ensure_control_visible](https://docs.godotengine.org/en/4.7/classes/class_scrollcontainer.html#class-scrollcontainer-method-ensure-control-visible) 的可见性语义，[scroll_started](https://docs.godotengine.org/en/4.7/classes/class_scrollcontainer.html#class-scrollcontainer-signal-scroll-started)／[scroll_ended](https://docs.godotengine.org/en/4.7/classes/class_scrollcontainer.html#class-scrollcontainer-signal-scroll-ended) 的触摸输入限定。文档未说明在任意动态排版中等固定帧数可保证稳定。本试件等候条件不能外推。
- **W3C Working Draft，2020-11-11**：[CSS Scroll Anchoring Module Level 1](https://www.w3.org/TR/2020/WD-css-scroll-anchoring-1-20201111/) 第 2.1 节定义从可见、未排除的候选 DOM 节点选锚，第 2.2 节定义相对滚动内容的行起始方向变化、调整与抑制，第 3 节定义 `overflow-anchor`。浏览器节点不等于业务条目；草案不作为任何浏览器实测或兼容表。
- **实测**：[Godot 控件试件、脚本与输出](../实验/可变行高列表的滚动锚定/README.md)。4.7.2 实测控件坐标及偏移，验证绝对目标、删除后候选、范围受限和尾部追加。迟到图片以控件最小高度变化替代；等候中的输入竞争是应用规则，未注入输入。
- **推导**：旧偏移定义为同一坐标系的行顶减可读视口顶，令补偿后的二者仍满足这一关系即可得绝对目标。是否跟随、谁可作锚点和如何处理删行是本文示例的产品约定，不是 Godot 或 W3C 的规范要求。

[返回正文](../../GameLibrary/界面与体验/界面编程/列表与数据绑定/可变行高列表更新时，怎样保住玩家的阅读位置.md)
