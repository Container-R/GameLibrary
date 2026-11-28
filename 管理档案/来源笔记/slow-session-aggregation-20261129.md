# 慢帧会话指标：来源与证据

- [Android Developers：Slow Sessions](https://developer.android.com/games/optimize/vitals/slow-session) 定义呈现门槛 50 ms、第二口径 34 ms、会话内超过 25% 及运行一分钟后才开始监测。平台数据来自 SurfaceFlinger；应用方案只借用门槛，不复刻 Play 会话定义及采集覆盖。
- [Perfetto：Android Jank detection with FrameTimeline](https://perfetto.dev/docs/data-sources/frametimeline) 将实际呈现及调度预测区分，阅读时文档明示 SurfaceView 不在覆盖内。文中不把调度错过、生产耗时、提交调用和呈现间隔当同一指标。
- [SQLite：Window Functions](https://sqlite.org/windowfunctions.html#builtins) 的 `lag` 以分区和排序决定上一行；是否跨丢项及被排除的场由示例规则判断，不是 SQLite 的推定。50 ms 边界与 25% 严格门槛由脚本断言。
- [SQLite 复现](../实验/慢帧与受影响会话/README.md) 执行窗口 SQL 和整数判定。A/B 来自合成时间序列，不是线上组别；不推断置信区间、真实设备或真实更新效果。

[返回正文](../../GameLibrary/数据分析/指标设计/性能指标/慢帧占比下降，为什么受卡顿影响的会话反而变多.md)
