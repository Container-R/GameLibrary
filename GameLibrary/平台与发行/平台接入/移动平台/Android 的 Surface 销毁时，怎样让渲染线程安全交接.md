# Android 的 Surface 销毁时，怎样让渲染线程安全交接

游戏切到后台再回来，有时只有一帧没画出来，有时画面一直黑。排查时先分开两个问题：**旧 Surface 被拿走之前，渲染线程真的停用它了吗？新 Surface 接上后，旧窗口排队的工作还会不会改它？** 两个问题都可能出现在一次旋转里，却需要不同的检查。

这里讨论使用 `SurfaceView`、独立渲染线程并自行管理窗口目标的 Android 游戏。以 EGL 渲染到窗口为例；如果用的是 `GLSurfaceView`，先确认框架已经负责哪些交接，再检查自己的任务队列，不要额外套一层会争抢渲染线程的等待。

## 暂停活动，不等于窗口已经销毁

Activity 暂停是应用状态，Surface 销毁是渲染目标状态。AOSP 的图形文档给了两个有用的反例：熄屏时可能收到 `onPause()`，却仍保有 Surface；快速启停时也可能已经暂停才收到 `surfaceCreated()`。恢复 Activity 后不一定有新的创建回调，也不能因为收到 Surface 创建就立刻恢复游戏逻辑。应用可以分别维护“是否按产品策略运行/出帧”和“是否拥有当前有效的窗口目标”；出帧还要等该目标完成绑定并取得可用尺寸。尺寸变化不必视为窗口重建；若后端重建了依赖尺寸的目标，再额外管理目标版本。[1][2]

真正的截止点在 `SurfaceHolder.Callback.surfaceDestroyed()`：如果另一个线程直接操作该 Surface，**返回前必须确认它已不再访问**。只把“不要再画”投递到队列尾部，或者在 UI 线程把引用置空，都不能结束已经进入后端的那一帧。读一遍 `isValid()` 也不能把检查和之后的操作绑在一起。[1]

## 先封住入口，再等窗口退役

给每次窗口安装分配一个代次（例如 g7、g8），不要用 `SurfaceHolder` 的对象地址来推断它是否仍代表同一轮。一种接入方式是让一个渲染线程独占窗口目标，其他线程只提交消息，不直接操作后端。概念上的交接如下：

1. **开始销毁 g7。** UI 把 g7 标为不再接新窗口操作，通知渲染线程处理退役。代次、接纳状态和“操作已经进入”要在同一互斥区更新，或者由单一所有者按明确顺序裁定；不能在一个线程检查“仍是 g7”，解锁后才允许另一个线程把同一操作登记为在途。
2. **结束已进入的操作。** 渲染线程可以丢掉未入场的旧帧。已开始的窗口调用要退出，渲染线程再解绑并清理属于 g7 的窗口目标。销毁的控制消息不能被无限追加的普通帧饿死；也不要从 UI 线程替仍在使用窗口的线程销毁其 EGL 目标。
3. **确认的是 g7 已退役，而不是消息已投递。** 渲染线程记录 g7 已完成、唤醒 UI；UI 等待时释放渲染线程需要的锁，醒来重新检查 g7 的条件，通过才从回调返回。用每代确认或等价的身份判断，不靠一个可能残留着上次结果的全局 `done`。超时可记录卡在哪一步，却不能把超时当成可以继续触碰旧窗口。如果后端调用无法退出，要修复阻塞的依赖或采用后端有明确定义的停止方式。
4. **建立 g8。** 新任务带创建时捕获的代次；在最后一个可能改窗口的接入点核对代次与接纳状态。不要让一个旧尺寸计算完后再读取全局 `currentWindow`，否则它可能给 g8 建一套 g7 的目标。若异步的是纯数据工作，可让它独立完成；只有使用窗口的那一步需要过门。多线程实现里，在核对与入场之间不能让销毁把这次操作漏过。

这里的“等”不是持有大锁做 `join`。一种典型循环是：UI 等渲染线程完成，渲染线程的最后一帧又同步向 UI 请求结果。即使条件变量正确释放了互斥锁，UI 仍没有机会处理这个同步请求。先画出等候关系，拆掉渲染→UI 的同步依赖；可在接纳窗口任务前准备好不可变的参数，或者改用不阻塞退出的异步回传。

## Android 15 的 GLSurfaceView 已经做了哪一段

在固定的 AOSP Android 15 `android-15.0.0_r1` 源码里，`GLThread.surfaceDestroyed()` 标记窗口不可用并等待 GL 线程进入等待 Surface 的状态，或者线程已经退出。正常的存活线程处理窗口丢失时，会先停用原 EGL 窗口面，再设等待标志并唤醒。EGL helper 先解除当前绑定，再销毁这张 EGL 窗口面。这里没有把“窗口面没了”直接等同为“EGL context 一定没了”：源码分别管理两者，具体是只重建目标还是重建 context 资源要看实际发生了什么。[3]

同一版本还有一个容易漏看的顺序：普通 `queueEvent` 的队列先于这轮常规生命周期及绘制条件检查。常规出帧有 Surface、尺寸和暂停条件，但这不能替自定义 Runnable 担保窗口身份。不是每个入队工作都危险：如果它只是更新一份与窗口无关的模型，就不必跟随 Surface 代次；如果要改窗口尺寸、换窗口目标或直接调用窗口相关后端，不能因为跑在 GL 线程上就默认当前窗口仍是工作发出时那一张。[3]

若项目用 Vulkan，渲染线程确认“不再发起旧窗口调用”也不能证明已提交的呈现工作完成。销毁 swapchain 前要满足已取得图像的未完成操作要求，并先于父 `VkSurfaceKHR` 销毁关联的 swapchain；不要把普通渲染提交的 fence 自动当成呈现完成的证明。采用哪个退休条件，要按后端同步方案另外验证。[4]

## 用两次故障注入验收，而不是只试一次旋转

先在可控制的后端替身里让 g7 的一次呈现**进入后停住**，发起销毁，再由不依赖 UI 的测试控制器放行。检查窗体最后一次调用退出和后端解绑都在 g7 的确认前，g7 的确认在销毁回调返回前。另一次把 g7 的尺寸结果暂存，等 g8 已安装才交付，检查它没有改变 g8。只测空闲时销毁可能全绿，因为那时确实没有旧调用跨过边界。

下面的脚本明确安排了窗口调用进入、退出、销毁返回与旧消息到达的顺序。它复算的是应用控制条件，不执行 Android、EGL 或 GPU，也不提供线程等待时长。[复现材料](../../../../管理档案/实验/Android渲染Surface交接/README.md)

| 已启用的保护 | 旧调用跨过销毁返回 | 旧尺寸误写新窗口 |
| --- | ---: | ---: |
| 都没有 | 1 | 1 |
| 仅验证代次 | 1 | 0 |
| 仅等待退役确认 | 0 | 1 |
| 两项都有 | 0 | 0 |

接回设备测试时，每行日志至少带单调时钟、线程、窗口代次和操作：关闭入口、最后调用退出、后端解绑、确认、回调返回、新窗口安装、旧任务被丢弃。再分别做熄屏恢复、快速重建、渲染中销毁；是否真的重建以系统回调和代次为准，不以操作名称猜测。若销毁先返回，先修旧目标的退役；若退役顺序正确但新窗口尺寸或状态被改坏，就追那条消息的代次和最后一次窗口操作；若次序都正确却卡在回调里，再查线程依赖和后端调用是否能退出。

## 参考资料

1. Android Developers，[SurfaceHolder.Callback](https://developer.android.com/reference/android/view/SurfaceHolder.Callback#surfaceDestroyed(android.view.SurfaceHolder))，Surface 可用期、尺寸与销毁回调合同。
2. Android Open Source Project，[SurfaceView and the activity lifecycle](https://source.android.com/docs/core/graphics/arch-sv-glsv#surfaceview_and_the_activity_lifecycle)，两套状态机及熄屏与快速启停示例。
3. AOSP，Android 15 固定源码，[销毁等待](https://github.com/aosp-mirror/platform_frameworks_base/blob/android-15.0.0_r1/opengl/java/android/opengl/GLSurfaceView.java#L1704-L1719)、[旧窗口退出](https://github.com/aosp-mirror/platform_frameworks_base/blob/android-15.0.0_r1/opengl/java/android/opengl/GLSurfaceView.java#L1384-L1405)、[EGL 解绑](https://github.com/aosp-mirror/platform_frameworks_base/blob/android-15.0.0_r1/opengl/java/android/opengl/GLSurfaceView.java#L1183-L1193)、[普通任务队列](https://github.com/aosp-mirror/platform_frameworks_base/blob/android-15.0.0_r1/opengl/java/android/opengl/GLSurfaceView.java#L1326-L1345)和[绘制条件](https://github.com/aosp-mirror/platform_frameworks_base/blob/android-15.0.0_r1/opengl/java/android/opengl/GLSurfaceView.java#L1624-L1632)。
4. Khronos，[vkDestroySwapchainKHR](https://docs.vulkan.org/refpages/latest/refpages/source/vkDestroySwapchainKHR.html)、[vkDestroySurfaceKHR](https://docs.vulkan.org/refpages/latest/refpages/source/vkDestroySurfaceKHR.html)、[Swapchain Semaphore Reuse](https://github.khronos.org/Vulkan-Site/guide/latest/swapchain_semaphore_reuse.html)。
