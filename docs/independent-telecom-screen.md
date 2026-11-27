# 客响运营指挥大屏：独立客户数据版

管理入口：http://localhost:8080/t/1/screen/instances ，菜单“独立客户大屏 → 大屏与数据管理”。原展示链接 http://localhost:8080/t/1/report/telecom-screen 保留。新客户使用自己的企业账号，平台在租户套餐单独开通“独立客户大屏”；不需要购买CRM/ERP/IoT或GoView模块。不要复用平台演示实例作为客户生产实例。

这是原生 Vue3 页面、真实 ECharts 图表与代码生成的艺术化地图，不是整图背景或 GoView 拖拽模板。地图可拖动、缩放和选节点；AI区按钮是服务入口示意，未连接客户派单/诊断系统，不触发平台AI或真实业务操作。

## 数据与交付边界

- 不读取平台CRM、ERP、IoT、BPM业务表。实例、成员和四类独立数据表共同持久化，结构见下表。
- 服务端按租户、产品、实例与所有者/显式成员限定读取和保存；默认同租户不同用户也不能互读。账号、角色和租户套餐复用底座，大屏使用自己的screen权限，不再借用GoView权限。
- 当前是共享数据库中的独立业务表/行级隔离，不是独立物理数据库；需要客户独库/私有部署时另配置。
- 当前交付实例是按截图填写的独立演示数据，非中国移动真实生产统计。页面明确标记演示性质。客户可导入自己的JSON或通过受权的独立接口更新。
- 未选实例在产品授权通过后显示独立演示；指定不存在/无权限实例显示空/错误，不回落到底座或别人的数据。普通网络/服务故障允许保留同实例陈旧值；撤权/到期/撤回时清除已加载数据。
- 保存使用revision乐观锁，冲突不覆盖；轮询间隔60秒。JSON最大256KB，前后端均校验版本、字段、范围。

接口：GET/POST /admin-api/work/screen-instances；GET/PUT /admin-api/work/screen-instances/{uuid}。使用screen:instance:query/create/update/publish/share/archive及screen:product:telecom-v1。请求体不能传tenantId或owner；业务正文为payload，性质为demo/customer。capabilities返回当前产品/权限；{uuid}/members显式授权本企业成员；{uuid}/lifecycle发布、撤回、归档及恢复。

保存并显示客户维护或导入的统计数据；不是完整的电信工单系统。外部派单、诊断、投诉数据需要该客户的明确数据源和授权。不要把动画/示例数字说成“实时生产接入”。

## 独立数据表

| 表 | 实际用途 |
| --- | --- |
| work_screen_instance | 实例、产品、所有者、演示/客户性质、发布状态、乐观锁版本；payload保留为兼容镜像 |
| work_screen_member | 本企业显式授权的展示/维护成员 |
| work_screen_dataset | schema、标题、副标题、数据来源说明、带时区的业务时间 |
| work_screen_metric | 当前客响产品的30个统计指标，SQL NULL保留为未知 |
| work_screen_chart_point | qualityTrend趋势和issues问题分布，按chart_key、sort_order排列 |
| work_screen_list_item | vipCustomers等有序展示标签，不是底座CRM客户表 |

68号公共迁移将旧payload无损拆到四张明细表，保留实例编号、成员、发布状态、创建/更新时间和revision；新安装不会自动写示例数据。明细外键按tenant_id + product + instance_id绑定，防止跨企业或产品混入记录。

GET实例时从明细表组装原payload契约；前端表单、KPI、地图统计和图表均读取这一结果。创建和保存将实例镜像、元信息及全部明细放在一个事务中；读取使用一致性事务；保存仍检查revision，任何写入失败整笔回滚。不要绕过API单独改JSON镜像；它不是第二个可独立维护的数据源。数字表用于展示统计，DOUBLE保持前端Number精度；财务金额类新产品应使用自己的定点数契约。

本屏地图节点位置、区域轮廓和AI按钮仍为视觉示意；当前没有设备台账、逐单工单库、真实监测点或客户外部系统同步任务。消防/灾害新屏可复用实例、权限和统计表；需要设备、传感读数、告警、处置、救援资源等明细时，按提供的截图和业务定义新增各自的product/schema、适配器、领域表及套餐节点，不能把它们塞进电信字段。

演示数据显式创建命令：

    node scripts/seed-screen-data.mjs --origin http://localhost:8080 --tenant 1 --account-file .runtime/demo-accounts.json --account-key admin --output .runtime/screen-data/saas-demo.json

普通版使用自己的地址、固定企业编号与独立凭据文件。脚本复用已有同名演示或上次记录的实例，不覆盖已存在数据；遇到客户数据、归档或其他所有者则停止。凭据不打印。默认新演示有30项指标、7个趋势点、5种问题分布、3个客户标签；业务时间设为生成时间并标记“手工示例 · 非生产统计”。数据录入后由用户决定成员授权和发布。

## 操作

平台管理员：租户套餐 → 勾选“独立客户大屏”及客响产品 → 租户列表分配套餐、账号额度、有效期。现有客户套餐不会被迁移自动扩大。套餐分配给企业，企业管理员再给员工配置角色。修改共享套餐会影响其下所有企业，单客定制可建独立套餐。

企业管理员：大屏与数据管理 → 创建独立大屏 → 录入指标/趋势/问题分布/客户标签 → 保存 → 成员授权 → 发布。新客户表单为空数据，不自动复制平台演示；可显式载入演示草稿。JSON导入导出仍作为高级入口。

只读展示角色至少需要模块根、查询和客响产品节点；维护角色另需维护节点。同时还要由实例所有者显式添加viewer/editor成员。viewer仅能读已发布屏；editor可维护草稿/已发布，但不能转授权、发布或归档。

发布展示的是最新保存快照，后续保存将在下次刷新生效，不是不可变审批版本；仍需要登录，不提供匿名链接。归档保留全部数据，恢复只回草稿。套餐撤销立即阻止新API请求，浏览器下次轮询核权时清空显示（通常60秒）；不可能远程撤回已导出数据。

右下悬浮操作条：数据配置、我的实例、动效设置、暂停动效、全屏。键盘Tab也可显示操作条。

数据配置可编辑JSON、导入/导出、应用预览、保存当前实例、另存新实例。名称和数据性质独立可设。保存到数据库，跨刷新保留；“应用预览”尚未保存时不触发业务写入。

动效按background、kpi-olt、business-map、ai-core目标分别配置，可关闭粒子、流光、地图光环、AI轨道。系统减少动画设置生效，后台页面暂停。动效配置仅存本浏览器、当前企业/用户/实例，不与其他客户共享。

聊天修改可说：“只给kpi-olt增加慢速蓝色流光，其他保持不动”或“降低background粒子密度”。技能优先修改现有参数，不重写数据与布局。

## 源码与复现

前端：app/yudao-ui-admin-vue3/src/views/report/telecom/；通用轮廓组件 src/components/ScreenChrome/；根 extensions/screen-kit/ 保存独立契约、边框几何和动效配置。

后端：WorkScreenInstanceController/Service/Access与WorkScreenTelecomDataStore；迁移64、65、66、68分别建立实例、权限/成员、根路由和关系明细。应用68前先停止大屏写入并备份，迁移后启动匹配版本；只应用大屏迁移可运行 python scripts/apply-screen-migration.py。普通版通过同一发布包manage.py upgrade执行公共迁移，不能修改已发布SQL或复制客户数据到发行包。能力清单deploy/modules.json包含screen，构建前同步到后端classpath。

app目录被根仓库忽略，新增功能使用 patches/telecom-screen-frontend.patch、patches/telecom-screen-backend.patch 保存本任务增量，不覆盖用户已有主补丁。bootstrap和build会调用 scripts/apply-screen-sources.ps1，已存在时跳过，冲突时停止且不重置文件。后续修改本屏后需维护对应补丁或纳入完整主补丁；不要用旧增量强行覆盖新源。

scripts/package-screen-sources.py支持--target frontend/backend；更新前端补丁时会在临时目录剥离后续deployment层在管理页中的差异，避免重复打包。用scripts/verify-deployment-source-patches.py核对底座→大屏→普通版组合复现。

## 验证与素材

检查脚本：scripts/test-telecom-model.mjs、extensions/screen-kit/screen-kit.test.mjs、scripts/test-telecom-api.mjs、scripts/test-telecom-ui.cjs；后端 WorkScreenInstanceServiceTest。API/UI检查会创建或修改其专用QA实例，实例ID保存在.runtime/telecom-screen/test-instance.json，不修改底座业务记录。

关系数据验收增加scripts/test-screen-data-migration.py（隔离临时MySQL库）、scripts/screen_data_qa.py（预览数据库迁移前后只读核对）和WorkScreenInstanceServiceTest中的真实事务回滚、NULL/顺序/精度、SQL取数与跨实例测试。证据保存在.runtime/screen-data/；数据库核对只打印计数，不输出客户正文。

2026-11-09：2026.11.09.1共用发布包已更新本机8080 SaaS及8180普通版。22项Java测试、8项MySQL迁移检查、5项数据映射测试、两版各12项浏览器回写检查、23项普通版升级检查通过，类型检查/构建及源码组合复现通过。迁移前SaaS的9个实例与普通版的1个实例内容/版本/成员均保留；QA回写实例已归档。

两版分别保留“客响运营大屏（独立数据演示）”，实例ID记录在.runtime/screen-data/saas-demo.json与standalone-demo.json。普通版入口http://localhost:8180/screen/instances；SaaS入口http://localhost:8080/t/1/screen/instances。各自有30项指标、7趋势、5分布、3标签，可从维护界面修改再预览。这里验证的是数据链路，视觉参考差异仍按原记录，不宣称像素级通过。

产品化验收：scripts/test-screen-product.py、scripts/test-screen-product-ui.cjs与WorkScreenAccessTest。使用专用QA企业/角色/独立实例，检查产品/套餐开关、租户到期、只读角色、跨租户、成员撤权、冲突、真实表单与菜单。测试凭据不进源码。列表目前展示最近100个授权实例，没有另做按套餐实例数计费/自动扣费。

2026-11-07 本机最终验收：25项产品接口、14项产品页面、10项原实例API、19项原大屏浏览器回归、11项Java测试通过；前端构建与类型检查通过。证据在.runtime/telecom-screen/product-*.json、ui-verification.json与构建日志。验收后QA企业已停用、QA实例归档（可恢复），原交付实例仍保留。源码补丁经scripts/verify-screen-source-patches.py在隔离临时目录验证，可接续已保存底座补丁复现，不混入其他脏改动。

构建、隔离检查、浏览器截图及对比在.runtime/telecom-screen/。视觉与功能分开：艺术化地图材质、图标造型等仍存在参考图差异，不承诺像素级一致，也不把功能测试当作视觉通过。

品牌Logo、两侧天际线及VIP建筑小图来自用户提供参考，只用于本次授权还原。蓝色夜景和内部山体纹理来自用户此前提供的文旅素材；山体只是无文字材质，地图外轮廓、立面、标签、站点、线路和交互为代码，未贴回整块地图。地形晕渲来自已有Mapzen/Terrarium资产，归属见 extensions/tourism-dashboard/ASSETS.md 和 terrain/xianyang/ATTRIBUTION.md。向独立客户商业交付时，需替换品牌并确认这些素材的再分发授权，不能把原用户素材自动转授权。

客户数据实例默认隐藏参考中国移动Logo；地图仍是咸阳艺术化示意，不是可任意换城市的GIS产品。通用的账号/套餐/数据管理交付链路与商业客户所需真实数据、授权素材、生产备份/域名/运维分别验收，不能仅因菜单可见就宣称所有商务和生产条件已完成。
