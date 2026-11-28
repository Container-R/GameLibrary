# Android Surface 交接：来源与验证

- [Android SurfaceHolder.Callback](https://developer.android.com/reference/android/view/SurfaceHolder.Callback#surfaceDestroyed(android.view.SurfaceHolder))：Surface 的使用期限以及销毁返回前渲染线程必须已经停止访问；`surfaceChanged` 描述格式或尺寸变化。
- [AOSP 图形架构：SurfaceView 和 Activity 生命周期](https://source.android.com/docs/core/graphics/arch-sv-glsv#surfaceview_and_the_activity_lifecycle)：应用状态与资源状态是分开的状态机，文档中的熄屏保留窗口和快速启停用于反例，不是对所有设备、UI 和版本的回调排序保证。
- AOSP 固定 `android-15.0.0_r1`：[GLThread 销毁等待](https://github.com/aosp-mirror/platform_frameworks_base/blob/android-15.0.0_r1/opengl/java/android/opengl/GLSurfaceView.java#L1704-L1719)、[丢窗时先停 EGLSurface](https://github.com/aosp-mirror/platform_frameworks_base/blob/android-15.0.0_r1/opengl/java/android/opengl/GLSurfaceView.java#L1384-L1405)、[EGL helper 解绑](https://github.com/aosp-mirror/platform_frameworks_base/blob/android-15.0.0_r1/opengl/java/android/opengl/GLSurfaceView.java#L1183-L1193)、[普通队列顺序](https://github.com/aosp-mirror/platform_frameworks_base/blob/android-15.0.0_r1/opengl/java/android/opengl/GLSurfaceView.java#L1326-L1345)。范围是固定实现正常分支，不推定生产代码的线程行为。
- Khronos：[销毁 swapchain 前的图像操作要求](https://docs.vulkan.org/refpages/latest/refpages/source/vkDestroySwapchainKHR.html)、[父 Surface 的释放顺序](https://docs.vulkan.org/refpages/latest/refpages/source/vkDestroySurfaceKHR.html)、[呈现相关同步的实际区别](https://github.khronos.org/Vulkan-Site/guide/latest/swapchain_semaphore_reuse.html)。只用来区分 CPU 无后续调用、已提交呈现与对象释放条件。
- [事件顺序和实际输出](../实验/Android渲染Surface交接/README.md)：执行确定性 Python 模型，并由技术审稿者独立复跑。没有真机、线程调度、EGL、GPU 或驱动测试；代次检查与接纳原子性依据所列竞态推导，未由模型复现。

[返回正文](../../GameLibrary/平台与发行/平台接入/移动平台/Android%20的%20Surface%20销毁时，怎样让渲染线程安全交接.md)
