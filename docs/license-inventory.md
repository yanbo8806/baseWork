# 许可证与来源清单

公开源码补充（2026-11-27）：五个基础上游的原始 MIT 许可证随 `third-party/licenses/` 保留；MaxKB 原始 GPLv3 文本随 `extensions/maxkb-demo/LICENSE` 保留。当前完整源码差异见 `patches/public/`。文旅大屏本地副本因其地图/图片及代码总括许可未确认，已排除公开集合；下方“本地演示、未发布”等描述保留其历史语境。本项目没有把 MaxKB、其他第三方素材或全部原创代码统一重授权为 MIT。总览见 `docs/upstream-projects.md` 和 `third-party/README.md`。

2026-11-20管材拓展：二维码复用现有qrcode 1.5.4（MIT）；文档提取复用已包含的Apache PDFBox与POI。新增可选Vosk API 0.3.45及vosk-model-small-cn-0.22中文模型，均为Apache-2.0；已核对模型官网表项，来源/使用边界见extensions/pipe-speech/NOTICE.md，下载摘要随演示包optional/model-source.json保存。语音模型独立于客户数据，客户录音不包含在发行包中。

2026-11-03：Xiaomi-OCR-0官方代码固定b1a9bb4c（Apache-2.0，保留LICENSE/THIRD_PARTY_NOTICES），BF16社区转换longwayxu/xiaomi-ocr-0与PP-DocLayoutV3权重仅保存本机缓存，来源哈希见deploy/ocr/source-lock.json。推理复用现有Ollama官方容器，region使用PaddlePaddle/PaddleX与Shapely。各依赖保留各自许可；未将第三方权重放入根仓库。新商城横幅为原有代码插画的透明组合，不引入第三方商品摄影。

2026-11-02 报表/商城补充：消费者前端复用 MIT 的 yudao-mall-uniapp（固定提交见 upstream-lock.json），保留原许可证。48 张商品插画及首页插画由本项目代码原创，标注示意图，未下载第三方产品照片。用户提供的 frontend-dashboard-lab-main/apps/dashboard 复制为 extensions/tourism-dashboard，仅用于本地演示；原项目无总括 LICENSE，用户地图、DataV 边界及地形署名/授权边界按其 ASSETS.md 保留，不将整个副本重新声明为 MIT。未发布到公网或外部仓库。

2026-11-02 全模块更新：原生 OA/PMS/HRM/FMS/WMS/MES/商城/会员/支付/公众号/IM/AI 的公开源码已启用，自行生成增量 DDL。新增 GoView 2.1.6（MIT，固定 be58daa1a52a553a4aab10ce1047a9ae0f2d0721）；未打包其 XE2/Cesium 演示扩展。默认报表构建使用 GoView，积木报表/BI 移入可选 work-jimu profile，当前产物不含其 starter。MES 原 dhtmlx-gantt 页面改为 Vue/Element Plus 时间轴与原生排产接口，当前构建不再引入该 GPL 组件。TinyFlow 模板依赖 Enjoy 5.1.3 已恢复并用于真实模板执行；保留第三方许可。各旧记录描述其对应版本。

截至 2026-10-31，对本次实际使用的来源作如下记录，不把主仓库 MIT 自动等同于全部附件、依赖或商标均无限制。

| 项目 / 组件 | 已核验信息 | 当前用途 |
| --- | --- | --- |
| ruoyi-vue-pro master-jdk17 | 克隆 commit da0d2a6... 内 LICENSE 为 MIT | Java 框架、system/infra、CRM/ERP/BPM 源码；保留 LICENSE |
| yudao-ui-admin-vue3 master | commit f6d3a83... 内 LICENSE 为 MIT | 管理后台源码；保留 LICENSE |
| CRM / ERP 配套 SQL 附件 | 官方页面写明另有使用条款 | **未下载、未使用**；按用户最新指示自主编写 SQL |
| 本项目业务 SQL / 演示数据 | 依据公开 MIT 实体及业务行为自行编写 | deploy/mysql 与生成脚本，保留来源说明 |
| MySQL 8.0.46 | Community Server GPL | 独立数据库容器 |
| Redis 6.2.24 | 所选 6.2 系列 BSD 3-Clause | 独立缓存容器，未切换较新许可系列 |
| Eclipse Temurin 17 | OpenJDK GPLv2 + Classpath Exception | JRE 镜像 |
| Nginx | BSD 2-Clause | Web 服务器与反向代理 |
| Spring / Flowable | Apache 2.0 | 后端与流程引擎 |
| Vue / Element Plus / Vite | MIT | 前端框架和工具链 |
| Apache ECharts | Apache 2.0 | 经营统计图表 |
| dhtmlx-gantt 9.1.4 | 本机 package.json 为 GPL-2.0 | 原前端包含，当前 Work 构建排除 MES 页面及其入口；打包产物检查无该库。源仓库和 lockfile 仍保留它，若交付原仓库全量依赖或未来启用 MES，必须处理该依赖许可 |
| Iconify 图标集 | 各图标集有独立许可 | ep、mdi、ant-design、carbon、radix、fa-solid、lucide 随前端本地打包，保留图标数据中的 info/license 与 notices |

没有引入 Dify、FastGPT 或 ThingsBoard。2026-11-25新增 Apache Superset 6.1.0，Apache-2.0，具体记录见下方一体机组件。

依赖清单可通过 `pnpm licenses list --json` 导出，当前快照为 `frontend-dependency-licenses.json`。企业对外授权前仍需按最终交付形式审阅完整依赖清单、图片/图标许可及商标权；本项目不伪造已经完成法律审查的结论。

## 第二阶段新增

- yudao-ui-admin-uniapp：固定提交 1375a027081d1af649c8a3bf322cce02fded1e60，MIT，保留原 LICENSE。
- llama.cpp server：MIT，镜像摘要见 model-lock.json。
- Qwen3-4B-Instruct-2507 Q4_K_M：模型页面声明 Apache 2.0；文件 SHA-256 和来源已锁定。
- H5 图标：随工程内置 Element Plus 图标数据，其 info/license 保留。
- 没有下载官方受限 AI/IoT SQL；新增表均为本项目自主编写，未引入第三方 IoT 平台。
- 配套移动工程的全依赖许可快照见 `mobile-dependency-licenses.json`；本次 H5 仅构建 Work 专用入口，未启用原仓库其他业务页面。

## 原生能力版新增

| 来源 | 版本 / 锁定信息 | 用途与许可 |
| --- | --- | --- |
| 原生 AI1 / IoT | 与原底座同一固定提交 | MIT 源码；独立编写 27 张模块表和 Work 关联表，不使用受限 SQL |
| Spring AI / Milvus | BOM 1.1.8 / Milvus 2.6.4 镜像固定摘要 | Apache 2.0；原生 RAG 与向量存储 |
| BGE-M3 | SHA256 `daec91ff…e3062c`，完整值见 `scripts/download-native-models.py` | MIT，多语言文档嵌入；模型来自公开 Ollama registry |
| Apache IoTDB | 2.0.8，镜像与 JDBC 对齐 | Apache 2.0，时序存储 |
| Frigate / go2rtc | 0.18.2 / 容器所含 1.9.14 | MIT；画面、检测、事件；仅内部组件，保留其版权和商标标识 |
| OpenVINO / SSDlite MobileNet v2 | Frigate 固定镜像内转换模型 | Apache 2.0 来源；模型下载链见核验的 Frigate Dockerfile |
| Sintel 预告片 | SHA256 `b670602f…c51254` | Blender Foundation，CC BY 3.0；页面署名，许可与修改说明在 `deploy/video/NOTICE.md` |
| smartPark-3D 渲染模块 | `46d2ff03…b5083` | MIT，仅复用 Viewer / 灯光 / 鼠标交互模块；没有使用来源不明的上游模型、视频和天空纹理 |
| Kenney City Builder 模型与纹理 | `4535092b…815b84a` | 作者明确声明所含模型为 CC0；原文随 `extensions/park/public/models/SOURCE.md` 保留 |
| Three.js | 0.146.0 | MIT，独立构建园区，不升级主前端 Three 依赖 |
| Eclipse Paho MQTT | 2.1.0 wheel 与 SHA256 固定 | EPL 2.0 / EDL 1.0，保留 wheel 内许可；虚拟设备标准协议客户端 |

引入组件的源文件 / 镜像摘要见 `extensions/park/sources.json`、`deploy/compose.native.yaml`、`deploy/compose.video.yaml`。外部素材署名与第三方许可证保持独立于企业品牌配置。

连续视频更新：PC 新增复用 go2rtc v1.9.14 官方 `VideoRTC` 播放器，MIT 许可保留在 `src/components/WorkVideo/vendor/LICENSE`，未自建编解码或转流引擎。DeepSeek 对话通过用户配置的服务访问，未下载或打包其模型权重。

MCP 助手更新：新增官方 `mcp` 1.26.0 与 `mcp-server-time` 2025.8.4，均为 MIT；依赖 wheel 内保留原许可，版本、SHA256 与许可路径记录在 `deploy/mcp/dependencies.json`，说明见 `deploy/mcp/NOTICE.md`。百度地图和企查查接入远程服务，未复制提供商实现或数据集。

研发协作更新：DeepSeek Harness / dsh-sdk-client 0.2.1-rc.3 为 MIT，保留依赖包原始许可证；dsh-superagent-prototype 6337fc823ce20251c8de8085948165c81aaa701e 的 src/core 为 MIT，复制至 extensions/harness-runner/vendor/superagent-core 并保留LICENSE，未改动原始核心文件。来源校验与依赖许可快照在同目录 sources.json / dependencies.json。额外运行镜像 node:24-bullseye 固定摘要。

## 2026-11-25 一体机组件

- AMIS 6.13.0：Apache-2.0；amis-editor包声明ISC。依赖明细见 extensions/appliance-ui/licenses.json；上游许可原文存于 extensions/appliance-resources/licenses/amis-LICENSE。
- CloudBeaver CE 26.2.5：Apache-2.0；保留SQL、驱动和完整社区功能，修改品牌标题、图标及中文入口。源码许可存于同目录cloudbeaver-LICENSE。
- Apache Superset 6.1.0：Apache-2.0；LICENSE/NOTICE随包保留。加入Work可信网关身份、角色映射、本地中文语言包、Work主题与关闭遥测像素。原SQL/图表编辑功能保留。
- Noto Sans SC：SIL OFL 1.1；字体及OFL随extensions/appliance-resources/fonts分发，用于离线中文报告。
- PyMySQL 1.1.2、cryptography 46.0.5：用于本地分析数据库连接，包自身许可保留在镜像中。
- Qwen3-4B-Instruct-2507 Q4_K_M：沿用既有演示权重及固定SHA-256；不作为正式报告质量或25路推理承诺。
- LibreOffice、Poppler：仅用于隔离的本地文档视觉验收容器，不是客户核心运行包依赖。

品牌替换只作用于产品入口与界面；依赖许可证、NOTICE、第三方源文件版权不随品牌替换移除。
