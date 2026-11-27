# 11 月 20 日全量演示清单

预检日期：2026-11-19，北京时间。本机程序已启动，16 个项目服务健康；本页记录真实本地联调结果。

## 开场前

1. 本机打开 [工作台](http://localhost:8080/t/1/)。建议今天保持 Docker Desktop 和程序运行，避免明天首次启动等待模型加载。
2. 重启电脑后双击根目录 `start.cmd`。启动脚本现在会启动 Docker Desktop、本项目模型连接桥及本地备用模型。冷启动约数分钟，首页打开不代表所有模型已预热。
3. 平台管理员账号在 `.runtime/demo-accounts.json`；A/B/C 企业在 `.runtime/module-tenants.json`；商城会员在 `.runtime/mall-demo.json`。管理员和商城会员分开登录。密码保留在本机文件。
4. 演示前先打开下面各入口，确认登录和数据；统计页需要历史数据时选择包含 2026 年 10 月的区间，明细报表选 2026-06。

## 建议的完整演示顺序

| 顺序 | 入口 | 建议操作 |
| --- | --- | --- |
| 1 | [平台首页](http://localhost:8080/t/1/) / [19 项基座能力](http://localhost:8080/t/1/system/capabilities) | 介绍统一权限、租户、品牌和模块套餐；OA/PMS/HRM/FMS/WMS/MES 可打开原生页面，不把空业务表说成已完成行业落地 |
| 2 | [客户](http://localhost:8080/t/1/crm/customer) / [销售订单](http://localhost:8080/t/1/erp/sale/order) / [库存](http://localhost:8080/t/1/erp/stock/stock) | 展示现有客户、商机、订单、库存及追溯关系 |
| 3 | [流程模型](http://localhost:8080/t/1/bpm/manager/model) / [发起流程](http://localhost:8080/t/1/bpm/task/create) | 打开设备检修或差旅表单；本轮验证入口与已有数据，未代办现有审批 |
| 4 | [数字员工中心](http://localhost:8080/t/1/ai1/overview) | 搜索“制度”、切工作类别、打开会话和专项工作区；手机宽度也已验证 |
| 5 | [本地备用制度问答与已验证回答](http://localhost:8080/t/1/ai1/session?agentId=987654307&id=987654336) | 已完成真实 Qwen3 问答：出差后 7 个工作日内报销，附件为行程、发票、审批编号，并引用演示制度。新回答需核对来源，小模型可能遗漏细节 |
| 6 | [图片与资料整理](http://localhost:8080/t/1/ai1/ocr) | 回看采购清单表格、下载 CSV、加载原始资料；“归档规范”已新跑一次真实本地 OCR，结果可刷新回看 |
| 7 | [研发协作专家](http://localhost:8080/t/1/ai1/research?taskId=313dfd70-e4be-44b0-af1f-55497d3ae658) | 打开“会议出发时间算错”已有完成记录，展示 5 项基线失败、6 项通过、代码差异和补丁下载 |
| 8 | [原生工作流](http://localhost:8080/t/1/ai/workflow) | 选择“需求整理工作流（无需模型）”，图形编辑器内输入“客户现场演示”并测试，已真实执行通过 |
| 9 | [消费者商城](http://localhost:8080/mall/?tenantId=164) / [A 企业后台预览](http://localhost:8080/t/164/mall/demo) | 搜索键盘、选规格、会员登录、购物车、核价、未支付订单、取消确认、后台同单同步 |
| 10 | [经营明细报表](http://localhost:8080/t/1/report/center) / [模板市场](http://localhost:8080/t/1/report/templates) | 月份筛选、CSV、模板创建、编辑保存、刷新后预览；已真实跑通 |
| 11 | [咸阳文旅](http://localhost:8080/t/1/report/examples) | 景区点选、缩放、立体/GIS、全屏 |
| 12 | [物联总览](http://localhost:8080/t/1/iot/overview) / [设备影子](http://localhost:8080/t/1/iot/device/detail/10?tab=shadow) / [视频](http://localhost:8080/t/1/iot/video) | 25 台模拟设备实际上报、期望/上报状态、连续视频。视频为许可演示素材，不称为现场实拍 |
| 13 | [独立移动工作台](http://localhost:8081/t/1/) | 登录、客户详情、设备状态、数字专家；独立 H5 与 PC 共用实际后端 |

四套独立大屏均已验证保存数据、显示与主要点选交互：

- [咸阳客响运营](http://localhost:8080/t/1/report/telecom-screen?instance=3c50817c-68d3-4483-bff2-2cd0181bf762)
- [消防安全监测](http://localhost:8080/t/1/report/fire-screen?instance=c6897c6b-874f-487b-885b-8d446d1cb9f9)
- [地质灾害监测](http://localhost:8080/t/1/report/geology-screen?instance=1732ca06-a661-4dfa-ad5d-f48bb149df7f)
- [数字政府](http://localhost:8080/t/1/report/government-screen?instance=63246ee7-2c1f-456b-8f85-5bf1a6dd8e42)

## 当前明确限制

- **DeepSeek 新生成请求尚不可用。** 原本端口 50101 的 IPv4/IPv6 被两个代理分别占用，已用仅监听本机 51891 的连接桥接到正确代理，原密钥验证通过；但其上游 `127.0.0.1:18080/zen/v1` 的已有代理出口持续返回 403，最终生成返回 502。仅“模型列表可读取”和“研发执行服务健康”不代表模型推理成功。已停止本轮临时启动且验证失败的上游代理。原有 DeepSeek 专家、模型、密钥、历史会话未替换；本轮单独新增“本地备用 · 制度问答”。
- 明天优先演示本地备用制度问答、知识检索、OCR，以及研发历史结果。暂勿现场派发依赖 DeepSeek 的新研发任务、经营分析或外部工具自动对话。恢复原上游后可再执行 `python scripts/test-native-ai.py` 验证。不要把本地 Qwen3 说成 DeepSeek。
- 绘图/音乐、支付/物流、公众号和通知渠道仍需相应服务配置。本轮没有实际收款、发货、发送消息或对外发布。
- 全页面巡检检查的是授权入口加载和接口响应，不等同于数百项业务写入全部验收。B 企业仍使用自己的模型配置，不能继承平台密钥。

## 真实验证记录

- 409 个授权菜单页面：无缺失页面、浏览器错误或业务 API 错误；100 项基础/扩展模块接口读取通过。
- 商城 18 项真实联调通过：新订单 12 未支付，后台同单、扣减库存、取消确认、取消后库存完全恢复；原会员购物车已还原。订单审计记录保留为已取消。
- 报表 20 项、文旅 10 项、租户入口 5 项、GoView 会话刷新 5 项、原生工作流/模块展示 5 项通过。报表测试新建的两个项目已通过原生软删除清理。
- OCR 8 项、连续视频与权限 8 项、研发既有结果回看 9 项、演示预检 6 项通过；新增 OCR 结果和备用问答保留便于现场回看。
- 数字员工、移动端、四套独立大屏及备用问答界面 23 项专项检查通过。设备影子、流程模型、发起申请和库存页复测通过。
- 后台生产包重建与完整 TypeScript 检查通过；修复设备详情加载期间提前点击页签被覆盖的问题，源码已同步至 `patches/frontend-work.patch`。

证据保存在 `.runtime/project-page-review.json`、`.runtime/demo-readiness-audit.json`、`.runtime/expanded-api-audit.json`、`.runtime/mall-live-demo-20261119.json`、`.runtime/demo-surfaces-20261119.json` 和相关截图；启动/构建日志在 `.runtime/logs/`。
