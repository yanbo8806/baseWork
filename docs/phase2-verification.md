# AI / IoT / H5 验收记录

2026-10-31，在本机真实 Docker、Microsoft Edge Chromium 浏览器中执行。

| 项目 | 结果 |
| --- | --- |
| Java 后端编译 | 通过 |
| PC Vue 3 构建与完整类型检查 | 通过 |
| 独立 uni-app H5 构建与 Work 入口类型检查 | 通过 |
| 模型 GGUF SHA-256 | 与锁定值一致，2,497,280,480 字节 |
| 本地 llama.cpp 模型服务 | healthy，实际生成中文回答 |
| IoT / H5 API | 13 项通过 |
| AI 实际推理与数据范围 API | 补充 5 项通过 |
| PC IoT / AI / 移动入口页面 | 5 项浏览器检查通过 |
| H5 登录、拜访、设备、AI 入口、窄屏 | 通过，360px / 390px 浏览器 |
| H5 拜访 → 原生 CRM 跟进 | 同一记录 ID、内容可核对 |
| PC 真正生成日报 → H5 查看同一报告 | 通过，日志 ai-ui-test.log |
| 普通业务账号从 H5 生成真实 AI 报告 | 通过，仅包含本人 1 个客户与 1 个商机 |
| PC 品牌切换 → 独立 H5 | 主题、Logo、名称同步；刷新后保留 |
| 一键启动复跑 | API / Web / H5 / model / MySQL / Redis 六个容器 healthy |

首次经营分析实测 42.8 秒；缩减模型输入、由系统固定生成事实段后，后续报告为 15–20 秒。本机同时运行其他任务会影响耗时，首次模型冷加载可达数分钟。

## 关键检查

IoT：24 台模拟设备；手动离线落库；告警确认；恢复后关闭；流量阈值告警；无需浏览器写请求也会继续产生遥测。模拟场景保持 90 秒，定时器每 10 秒运行。

H5：实际企业登录；客户详情；拜访提交；两次相同 requestKey 只生成一条跟进；PC 原生接口能读到；普通用户不能读取/写入管理员负责的客户；跨租户 token 拒绝；匿名移动业务和 AI 请求拒绝。

AI：模型可用性；真实生成且有 Token/耗时；原始统计快照保存；其他账号读报告被拒绝；系统事实与模型建议分开。后续改为只向模型提供由授权统计归纳的行动信号，避免小模型自行计算比例。业务数据本身不被模型修改。

浏览器：PC 设备离线/确认/恢复、遥测曲线、模型状态、H5 二维码；H5 手机端拜访提交、AI 与设备入口；品牌在不同端口下同步，未出现浏览器运行错误。

## 证据

- `.runtime/logs/backend-build-phase2.log`
- `.runtime/logs/pc-build-phase2.log` / `pc-types-phase2.log`
- `.runtime/logs/h5-build.log` / `h5-types.log`
- `.runtime/logs/phase2-api-test.log` / `phase2-api-ai-test.log`
- `.runtime/logs/phase2-ui-test.log` / `h5-browser-test.log`
- `.runtime/logs/ai-ui-test.log` / `.runtime/ai-ui-test.json`
- `.runtime/logs/h5-brand-test.log`
- `.runtime/logs/mobile-ai-scope.log` / `.runtime/mobile-ai-scope.json`
- `.runtime/logs/phase2-start-validation.log`
- `.runtime/phase2-ai-report.png` / `.runtime/h5-ai-report.png`
- `.runtime/phase2-iot.png` / `.runtime/phase2-telemetry.png`
- `.runtime/h5-home.png` / `.runtime/h5-visit.png` / `.runtime/h5-alternate-brand.png`

API 重建过程中之前保存的报告、拜访和告警都仍在。已完成的报告不会因重启改变；正在执行的报告若重启中断会明确标记失败，可重试。模拟设备和遥测全部保存在独立 Work 表，不与生产设备混合。
