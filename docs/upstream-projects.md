# baseWork 上游项目、版本与扩展位置

整理日期：2026-11-27。以下以工作区的锁定文件、实际源码、包声明和随附许可为依据，记录本仓库使用的版本，不宣称它们是上游最新版本。

## 基础源码：固定提交并以完整补丁复现

| 项目 | 固定上游提交 | 用途 / Work 修改 |
| --- | --- | --- |
| [YunaiV/ruoyi-vue-pro](https://github.com/YunaiV/ruoyi-vue-pro) master-jdk17 | `da0d2a6ca2b83f7b60fe1943845fa5ea266cddd3` | Java 模块化后端；Work 服务主要在 yudao-server 的 server/work 下，增加业务、品牌、租户、表单、AI/数据桥和行业扩展 |
| [yudaocode/yudao-ui-admin-vue3](https://github.com/yudaocode/yudao-ui-admin-vue3) | `f6d3a83d2d3a553afaf08d863e88fe5cf7450fc8` | 管理后台，增加 Work 工作台、员工应用中心、品牌层、大屏和行业页面 |
| [yudaocode/yudao-ui-admin-uniapp](https://github.com/yudaocode/yudao-ui-admin-uniapp) | `1375a027081d1af649c8a3bf322cce02fded1e60` | 企业移动端，Work H5 的专用 work-src 入口 |
| [yudaocode/yudao-ui-go-view](https://github.com/yudaocode/yudao-ui-go-view) | `be58daa1a52a553a4aab10ce1047a9ae0f2d0721` | GoView 可视化大屏设计，加入 Work 配置和身份适配 |
| [yudaocode/yudao-mall-uniapp](https://github.com/yudaocode/yudao-mall-uniapp) | `9b3af4106719c080290f46eb9f6ffe86e67247a8` | 商城 H5，Work 构建、会话、演示入口和界面适配 |

上述五个固定提交的 LICENSE 文本均随 `../third-party/licenses/` 保留。`../patches/public/` 是完整差异，包含已提交修改和导出时未提交但未被忽略的源码；`../public-source-lock.json` 记录补丁 SHA-256 和重建 tree。通过 bootstrap 获取上游后可以还原全部这些修改。

## AI、低代码与数据分析

| 项目 | 本地记录版本 / 来源 | 使用方式与 Work 扩展 |
| --- | --- | --- |
| [MaxKB](https://github.com/1Panel-dev/MaxKB) | v2.10.10-lts，`5290738e7fe8bea2ce42d7c173e8f04604af595d` | 基于固定镜像的覆盖层，位于 extensions/maxkb-demo；统一入口、SSO、账号映射、受控业务节点和演示模板；上游 GPLv3，X-Pack 边界保留 |
| [AMIS](https://github.com/baidu/amis) | 6.13.0 | extensions/appliance-ui 的 React/AMIS 搭建器；AMIS Apache-2.0，amis-editor 包声明 ISC |
| [CloudBeaver](https://github.com/dbeaver/cloudbeaver) | CE 26.2.5 | 数据库工作台；deploy/appliance 的构建、品牌和网关适配；Apache-2.0 |
| [Apache Superset](https://github.com/apache/superset) | 6.1.0 | BI 数据集、图表、仪表盘；网关身份、角色、行过滤、中文界面与同步脚本；Apache-2.0 |
| [DeepSeek Superagent](https://github.com/deepseek-ai/dsh-superagent-prototype) | `6337fc823ce20251c8de8085948165c81aaa701e` | 仅复用记录在 sources.json 的核心文件，Work Harness runner 提供执行服务和演示沙箱；MIT |
| DeepSeek Harness SDK | `@deepseek-ai/dsh-sdk-client` 0.2.1-rc.3 | extensions/harness-runner 的执行依赖，包级许可与快照保留 |
| [Model Context Protocol Python SDK](https://github.com/modelcontextprotocol/python-sdk) / time server | mcp 1.26.0，mcp-server-time 2025.8.4 | 时间、工具连接与真实服务调用记录，见 deploy/mcp；MIT |
| Spring AI / Milvus | BOM 1.1.8 / 镜像 2.6.4 | 原生 AI1 RAG 与向量存储；Apache-2.0 |

## OCR、语音与模型

| 项目 | 来源记录 | 用途与分发方式 |
| --- | --- | --- |
| [Xiaomi-OCR-0](https://github.com/xiaomi-research/Xiaomi-OCR-0) | `b1a9bb4c07060c453785e9151715ccda6b96f0b1`，代码 Apache-2.0 | bootstrap 获取官方源码；extensions/ocr-worker 实现服务适配；采用本机 BF16 社区转换及独立记录的 PP-DocLayoutV3 布局权重 |
| [Vosk API](https://github.com/alphacep/vosk-api) | 0.3.45；small-cn-0.22 模型来源记录 | 本地中文录音识别与管材客户跟进；模型另行下载；Apache-2.0 记录见 pipe-speech/NOTICE.md |
| Qwen3-4B-Instruct-2507 | Q4_K_M，来源与摘要见 docs/model-lock.json | 本地演示模型，不随公开 Git 仓库上传权重 |
| BGE-M3 | 下载脚本记录 SHA-256 | 文档嵌入，独立模型缓存；MIT 记录见许可证清单 |
| llama.cpp / Ollama | 镜像摘要见相关 Compose 和模型记录 | 本地模型服务，不把调用外部 DeepSeek 等服务描述为自研模型 |

百度地图、企查查、DeepSeek 模型接口和企业微信为按需配置的外部服务适配，没有复制其实现或商业数据。

## IoT、视频、三维与基础设施

| 项目 | 版本 / 来源记录 | 用途及许可记录 |
| --- | --- | --- |
| [Apache IoTDB](https://github.com/apache/iotdb) | 2.0.8 | IoT 历史时序数据，Apache-2.0 |
| [Frigate](https://github.com/blakeblackshear/frigate) / [go2rtc](https://github.com/AlexxIT/go2rtc) | 0.18.2 / 1.9.14 | 视频流、检测事件、浏览器播放器；MIT；保留其原始许可和依赖声明 |
| [smartPark-3D](https://github.com/zenitlab/smartPark-3D) | `46d2ff03fa0118fc7d61173b913a2e4f580b5083` | 选择性复用 Viewer、灯光、鼠标等模块，不复制来源不明的上游视频/模型/天空纹理；MIT |
| [Kenney City Builder](https://github.com/kenneyNL/Starter-Kit-City-Builder) | `4535092b740b378b700efd9df9e27a631815b84a` | 园区演示模型与纹理；模型 CC0 声明和哈希保留 |
| [Three.js](https://github.com/mrdoob/three.js) | 园区 0.146.0 | 三维场景渲染，MIT |
| [Eclipse Paho MQTT](https://github.com/eclipse-paho/paho.mqtt.python) | 2.1.0 | 虚拟设备协议客户端，EPL-2.0 / EDL-1.0 |
| [Noto Sans SC](https://github.com/google/fonts/tree/main/ofl/notosanssc) | 文件哈希见 appliance-resources/sources.json | 本地中文文档字体，SIL OFL 1.1 |
| Sintel 演示片段 | deploy/video/NOTICE.md | 演示画面，CC BY 3.0，下载后保留署名，原始视频不提交 |
| MySQL / Redis / Nginx / Temurin | Compose 锁定版本和镜像 | 数据库、缓存、网关和 JVM，分别保留其组件许可 |

Spring、Flowable、Vue、Element Plus、Vite、Apache ECharts、Apache POI/PDFBox、qrcode 等仍为各自独立依赖。Iconify 图标按图标集分别保留许可。

## 未启用或不随公开仓库分发的内容

- 未引入 Dify、FastGPT、ThingsBoard。
- 未使用另外附带限制的官方 CRM / ERP / AI / IoT SQL 包；Work 业务迁移在 deploy/mysql 自行维护。
- 积木报表/BI 留为可选 profile，当前默认报表设计使用 GoView。
- 原 MES 的 dhtmlx-gantt 仍可能出现在上游源码或锁文件，但 Work 当前 MES 时间轴实现不使用该库；不能由此推定完整上游依赖均为 MIT。
- 文旅大屏本地副本及其用户地图不在公开仓库中，原因见 third-party/README.md；其他独立大屏工程和自绘商城插画照常提供。
- 不发布本机凭据、模型文件、数据库/客户数据、运行备份、录屏视频或离线镜像包。

更多历史许可核对及来源哈希见 [完整清单](license-inventory.md)，现有项目的“未推送”等历史文字仅对应当时状态，公开版本以 GitHub 与当前根 README 为准。
