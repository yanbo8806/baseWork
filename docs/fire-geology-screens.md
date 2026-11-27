# 消防与地质灾害独立大屏

两套截图分别实现为Vue页面、ECharts图表、独立数据库数据和可交互场景。与客响共用账号、实例管理、发布/归档、成员授权及普通版部署，业务数据不读取底座CRM/ERP/IoT。

| 产品 | 产品权限 | 页面 |
| --- | --- | --- |
| 消防安全监测 | screen:product:fire-v1 | /report/fire-screen |
| 地质灾害监测 | screen:product:geology-v1 | /report/geology-screen |

管理入口为/screen/instances，可选择产品；SaaS路径前加/t/{tenantId}，普通版省略。创建空白客户实例或显式载入演示，维护数据后预览；共享需要所有者添加成员并发布。菜单已存在的企业仍须套餐包含对应产品节点，69号迁移不自动扩充客户套餐。普通版按交付配置已开模块同步企业管理员权限，员工自定义角色不会自动扩权。

## 独立表与数据管理

复用work_screen_instance、work_screen_member、work_screen_dataset、work_screen_metric、work_screen_chart_point。69号迁移新增下列专用关系表，全部含tenant_id、product、instance_id、稳定记录编号与顺序，并用复合外键绑定数据集：

| 表 | 内容 |
| --- | --- |
| work_screen_monitor_point | 点位/场所、类型、风险等级、状态、显示坐标和监测值 |
| work_screen_device_group | 各类设备在线数与总数；不是逐台设备控制后台 |
| work_screen_alert_event | 点位关联、发生时间、事件类型、预警级别、处置状态与进度 |
| work_screen_response_resource | 重点场所、应急队伍、无人机等资源统计 |
| work_screen_observation | 监测当前值、单位、阈值、比较方式、变化及状态 |
| work_screen_risk_assessment | 已保存的研判项目、结果与级别 |

统一契约在extensions/screen-kit/safety-products.json，前后端使用同一份字段定义；scripts/sync-module-catalog.py同步到后端classpath。它是开发时受控资源，客户端不能提交表名或SQL字段。两个产品各自有schema和metrics/charts，不能混用电信数据。保存与实例版本在同一事务中更新，读取来自关系表，JSON镜像仅作兼容；未知数值保留NULL。

原API继续兼容客响。GET /work/screen-instances、/capabilities、/member-candidates可传product，默认telecom-v1；POST创建可传product，默认同上。GET /products仅返回当前套餐及角色允许的产品。按ID读写、发布、成员操作从实例反查不可变product，然后同时验证产品、操作、租户和所有者/成员；不能在更新中更换product。

管理表单提供统计指标、图表趋势、监测点、设备、预警与处置事件、资源、监测值/阈值、研判结果、标题及JSON导入导出。事件/监测值中的pointId须对应当前数据集内点位，空字符串表示无关联；closed进度必须为100%，其他状态必须小于100%；设备在线数不能大于总数。最大正文256KB、各类明细条数上限在契约定义中。

## 演示与真实接入边界

消防默认13项指标、4种分布、12个场所点位、4类设备、3条事件、4类防控资源；地灾默认10项指标、114个图表点、9个监测点、7类设备、5条事件、6项监测指标、3类资源、4项研判。日期保留截图示例，页面时钟显示当前时间，数据来源条注明统计时间。

示例创建使用scripts/seed-screen-data.mjs，显式传--product fire-v1或geology-v1及部署地址、企业和本地凭据文件；按回执或同名记录复用，不覆盖客户数据。安装/升级不自动灌入演示。

消防地图为数据驱动SVG艺术化轮廓、建筑、光柱和告警点位；地灾矿区为Three.js合成地形/矿坑，叠加可更新的热力、风险区、监测点、巡检线和图层开关。显示坐标x/y是0–100百分比，非经纬度；俯视按钮改变示意场景比例，不是另一套测绘投影。地灾历史入口展示已录入的时间趋势，未提供自动历史采集。

图中照片仅用于天际线、建筑卡片及视频静态缩略图；主地图、图表、文字和表格未使用截图贴回。现有Mapzen/USGS地形素材重映射到艺术化模型，不能作为真实矿区DEM或位移量测。素材列表public/safety-screen/assets.json与TERRAIN-ATTRIBUTION.md保留出处；参考照片的商业再分发需另核授权。

视频卡片明确为示意画面；AI显示已存研判记录，未接入真实视频流、无人机、传感器、AI模型、短信预警或调度系统。截图中的“今日预警12”与等级分布合计91、消防闭环率100%与活动告警并存，按独立统计维度保留，未凭空声称同一口径或生产准确性。

## 动效与交互

支持点位/事件详情、消防风险点筛选、监测趋势切换、地灾图层开关/缩放/拖动、历史趋势查看、管理跳转。底部悬浮工具条可打开数据配置、动效设置、暂停、全屏；键盘聚焦也能显示。粒子、地图光环和边框流光独立可设，按企业/账号/产品/实例存本浏览器。隐藏页面和系统减少动画设置暂停动效；卸载释放ECharts、SVG监听与WebGL资源。

稳定目标包括background、fire-map、geology-map、geology-ai、fire-bottom与fire-kpi-* / geology-kpi-*；聊天改动效优先改目标参数，不改数据契约。SVG水平光带的filter必须有显式userSpaceOnUse边界，否则零高度路径的模糊会失效。

共享SafetyHeader的左右装饰描边使用分离的SVG子路径，避免水平连接段穿过副标题；底边和两侧光效保留。修改标题几何后运行scripts/test-safety-headers.cjs，在消防、地灾两种主题及1366、1672、1920宽度下检查实际文字范围与可见描边的交点，并查看标题局部截图。通过SAFETY_QA_TARGET=saas或standalone选择已有演示实例，此检查不修改业务数据。

## 源码与验证

前端位于src/views/report/safety、fire、geology，管理表单SafetyDataEditor.vue；后端WorkScreenSafetyStore加现有实例服务。新增three 0.186.1，锁文件增量随补丁保存，运行不依赖Codex技能目录。

源码应用顺序：平台→telecom-screen→deployment→safety-screen。使用scripts/package-safety-sources.py保存本任务增量、scripts/verify-safety-source-patches.py在真正独立的临时Git库重放并核对；旧打包器阻止误把新层折入旧层。用户既有dompurify依赖修改不属于本次补丁。

检查包含test-safety-data.mjs、test-safety-migration.py、WorkScreenSafetyStoreTest和test-safety-screens-ui.cjs。浏览器脚本只创建专用QA实例并归档，保留交付演示与已有客响数据。两种部署均检查表单保存、关系数据回显、点位详情、图层/趋势、动效持久化、跨租户拒绝、1366×768与1920×1080缩放及同尺寸重复截图。

视觉记录和分区比对在.runtime/safety-screens/reconstruction.json及qa/。功能验证与像素比对分开；矿坑地形、建筑模型、图标和参考仍有残差，不声称真实测绘或像素级一致。

2026-11-09标题局部修正随2026.11.09.4同步到本地SaaS（8080）和普通版（8180）。两种部署各6项标题检查通过，共12项，浏览器无异常；截图与检查结果位于.runtime/safety-screens/header-fix/。项目及已安装basework-screen技能均更新至1.4.1，补充文字与装饰路径相交的诊断和复核方法。此修正只确认副标题横线问题消除，不改变既有整屏视觉残差结论。
