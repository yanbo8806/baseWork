# 原生能力版验证记录

日期：2026-10-31。本文件描述实际运行的验证，不将源码存在等同于功能已接通。

后续更新已将专家切换到 DeepSeek，并统一导航、修复 404 和连续视频播放；最新结果见 [模型与视频更新验证](centers-model-video-update.md)。下文保留首轮原生能力验证记录。

## 构建与运行

- JDK17 Maven 构建：AI1、IoT biz/core/gateway、server 成功。
- 精准单元测试：第一组 24 项通过，1 项 Linux Shell 工作目录测试在 Windows 跳过；补充记忆/SQL 缓存 8 项通过。Linux 容器默认只启用文档技能，不开放 Shell。测试覆盖文档技能隔离、规则跨租户/产品与多触发器遍历、原生规则处理、记忆来源和缓存类型隔离。日志 `.runtime/logs/native-final-build.log`、`native-reliability-build.log`。
- PC Vite 构建、完整 Vue TypeScript 检查通过；H5 专用构建和类型检查通过；三维独立构建通过。
- `scripts/start.ps1` 完整重跑成功，12 个服务健康；现有密码、业务记录、知识文档、规则和模型配置保留。日志 `.runtime/logs/native-delivery-start.log`。

## 实际 API 与数据

| 检查 | 结果 | 脚本 / 证据 |
| --- | --- | --- |
| 原生专家、RAG、设备、规则、视频、影子、OTA、记忆 | 25 项通过 | `scripts/smoke-native.py`；`.runtime/native-api-checks.json` |
| 外租户资源读取、设备控制、Agent 修改、会话与 token 换租户 | 10 项通过；隔离测试夹具已定向清理 | `scripts/test-native-tenant.py`；`.runtime/native-tenant-verification.json` |
| 原生专家真实 SSE 回复 | 制度问答约 24 秒；经营工具问答约 25 秒；不是固定回复 | `scripts/test-native-ai.py`；`.runtime/native-ai-verification.json` |
| 普通业务员的实时查询 | 经营工具只返回本人负责的 1 客户 / 1 商机；设备工具读取当前租户设备 | `scripts/test-native-expert-scope.py`；`.runtime/native-expert-scope.json` |
| 模型知识来源 | Milvus 检索返回真实文档名/分片/相似度，4 文档共 6 分片 | 原生 `/ai1/knowledge/search` |
| MQTT | 24 台设备接入原生网关，上报持续落 IoTDB；控制产生匹配回复 | 原生消息与属性历史接口 |
| HTTP 网关 | 设备签名认证、token 上报与原生消息日志验证 | `scripts/test-native-http.py` |
| 规则 | 高温驱动 01 号照明亮度 100；功率/烟感/门禁形成不同原生告警 | 原生规则及告警记录 |
| 影子 | 02 号照明期望亮度 58，上报值同步为 58 | 原生设备影子接口 |
| OTA | 04 号照明校验本地固件，升级记录 status=30、progress=100 | 原生固件任务及设备进度 |
| 视频 | OpenVINO 实际人员检测及区域事件，截图可取，原生告警可追溯事件 ID | Frigate 内部 stats/events；Work 鉴权代理 |
| BPM / ERP | 业务员发起检修表单，管理员批准；入库审核后库存 20 套 | `scripts/test-native-business.py`；`.runtime/native-business-verification.json` |
| 旧销售闭环 | 23 项通过 | `scripts/smoke-api.py`；`.runtime/logs/native-core-regression.log` |
| 旧移动拜访与通信设备模拟 | 13 项通过 | `scripts/smoke-phase2.py`；`.runtime/logs/native-phase2-regression.log` |

Frigate 实测配置 640×360、约 2 帧/秒采集与处理，CPU OpenVINO 单次推理约 9–13 ms（观察值，非性能保证）。页面每 2 秒取一帧，视频来源明确标注为 Sintel 演示素材。火/烟视觉识别模型未接入；烟感按钮是明确标注的传感器模拟。

## 浏览器操作

- `smoke-native-ui.cjs`：六位专家卡片、PC 真实问答、三维加载/巡览/设备跳转、鉴权视频画面、规则按钮、普通账号 H5 真实问答、25 台设备遥测和 360 px 无横向溢出，浏览器异常为 0。
- `verify-native-pages.cjs`：原生影子页、BPM 流程模型、发起流程和库存页均成功；接口/浏览器异常为 0。
- `test-h5-brand.cjs`：独立 H5 换品牌与刷新保持通过。
- `test-native-brand.cjs`：PC 中心标题、专家显示名、三维标题与巡游按钮在运行时更新，无需重编译；测试完成恢复 Work 品牌。
- 截图在 `.runtime/native-iot-delivery.png`、`native-device-delivery.png`、`native-shadow.png`、`native-h5-ai.png`、`native-h5-iot.png`。

## 已修正的接入问题

- IoTDB 2.0.8 的 JDBC 连接检查改为 `SHOW DATABASES`，避免不支持的无 FROM 查询；保持服务器 / JDBC 版本一致。
- 自编模块 DDL 的异步审计身份允许 NULL，与原生后台 worker 匹配。
- AI1 新建后需显式发布；文档新建后需显式向量化，初始化脚本分别处理。
- Nginx SSE 关闭缓存缓冲；API 容器更换地址后启动脚本重载 Nginx。
- IoT MQTT 属性控制、影子内层协议、OTA 方法名与底座保持一致；模拟器不直接写时序/告警表。
- 原生规则筛选检查设备租户、产品和所有触发器；跨租户设备动作拒绝执行。
- 原生设备/产品查询对无连接权限用户移除密钥；个人会话权限与管理会话权限分开。
- Work 演示没有配置短信渠道，BPM 短信开关关闭，避免手机号为空阻断审批。
- 三维材质依赖的 CC0 colormap 一并纳入；全部模型资源从本机加载。
- 迁移校验和统一为 LF 文本；只对内容完全一致、仅 CRLF 换行不同的旧校验和归一化，不重新执行 SQL，也不接受实质内容改动。
- AI1 的默认 RAG 提示只允许依据文档回答，与经营/设备实时工具冲突；现调整为文档回答制度、业务工具回答实时状态，仍禁止编造事实。
- 设备工具返回单独的服务端在线/离线/总量统计，并明确将设备样例标记为部分列表，避免小模型把样例条数当成总数。
- 长期记忆不再把助手回复作为用户陈述归档；实时查询提示要求忽略历史统计并重新查工具。
- 重启并发暴露原 SQL 解析缓存以同一键混存 `Statement` / `Statements` 的类型冲突；增加类型前缀隔离，并通过同一 SQL 交替解析的回归测试。
- 本次早期模拟器产生的 72 条无效 `ota.version` 重试记录已归档并按设备白名单确认消费；保留 Stream 历史，不清空有效队列。当前模拟器使用原生 `thing.ota.*` 协议。

早期调试失败与修复过程日志仍保留在 `.runtime/logs/`，最终结果以上述明确的验收脚本输出为准。未做压力测试、真实硬件验收或正式企业部署审计。
