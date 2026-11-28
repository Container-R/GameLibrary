# 游戏文本框编辑边界：来源记录

- Unicode Consortium，[UAX #29 Rev. 47 / Unicode 17.0](https://www.unicode.org/reports/tr29/tr29-47.html)：第 3 节的编辑键示例说明默认分段不等于通用编辑键政策；GB11、GB12 与 GB13 分别支持 ZWJ 示例和区域指示符连续串的配对变化。没有执行完整一致性测试。
- Ecma International，[FindBoundary](https://tc39.es/ecma402/#sec-findboundary) 与 [CreateSegmentDataObject](https://tc39.es/ecma402/#sec-createsegmentdataobject)：迭代得到的 index 是当前字符串的码元偏移。Node.js 24.22.3／ICU 78.3／Unicode 17.0 测四类边界及连续 RI 反例，不推定任意引擎版本的底层数据。
- Godot 4.7，[LineEdit](https://docs.godotengine.org/en/4.7/classes/class_lineedit.html#class-lineedit-property-backspace-deletes-composite-character-enabled) 的两个独立编辑属性与 [select](https://docs.godotengine.org/en/4.7/classes/class_lineedit.html#class-lineedit-method-select) 的范围。Godot 4.7.2 实例的键事件与程序设选得出正文结果，不替代字形、IME 或硬件验证。
- [运行说明及输出](../实验/文本编辑的字素边界/README.md) 分开记录原生控件与 Node 分段。
- [旧例与塑形附注的历史材料](../支持资料/昵称计数是三，光标偏移为什么却是八.md) 保留原有内容和外链，正式文本输入导航与邻文只指向新主文。新主文增加真实控件测试、外来选区守卫、变更后拼接重分段及落点，不复制历史 HTML 与 HarfBuzz 例。

[返回正文](../../GameLibrary/界面与体验/交互设计/文本输入/游戏文本框退格时，怎样保住完整的组合字符.md)
