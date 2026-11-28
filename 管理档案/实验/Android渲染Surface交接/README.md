# Android 渲染 Surface 交接：事件顺序模型

运行 `python3 lifecycle_model.py`，用 [实际输出](observed.txt) 做对照。脚本安排旧窗口调用先进入，改变销毁回调是否立即返回，之后模拟解绑、安装新窗口并交付旧代次的尺寸结果。同一脚本还有无在途调用的对照和独立测试门/同步 UI 依赖的等待图检查。

- `past_return`：模拟的窗口调用在该窗口的销毁回调返回之后才退出。
- `wrong_window`：旧代次的尺寸结果作用在第二代窗口。
- `wait-graph`：只有 UI 与渲染线程互相等待时形成环；对照中的测试门不依赖 UI。

[脚本](lifecycle_model.py) 是一个确定性事件顺序模型，未创建 Java、Android、EGL 或 GPU 资源，也未测量真实线程的调度、锁和呈现时间。设备测试要另做。

[返回正文](../../../GameLibrary/平台与发行/平台接入/移动平台/Android%20的%20Surface%20销毁时，怎样让渲染线程安全交接.md)
