# 按租户套餐交付独立大屏

2026-11-09 核对，源码为准。当前产品telecom-v1、fire-v1、geology-v1，独立模块screen，不依赖report/CRM/ERP/IoT。

## 原生开通入口

平台管理员在「租户套餐」勾选“独立客户大屏”，选择所售产品与操作权限，再在租户列表分配套餐、账号额度和有效期。套餐属于企业，企业账号按角色分配；一份套餐被多个企业使用时，改套餐影响全部使用者。模块撤权保留数据，不自动退款或续费。

- 菜单：/t/{tenantId}/screen/instances，页面 src/views/screen/instances/index.vue。表单在 DataEditor.vue，API 在 src/api/work/screens.ts。
- 能力目录：deploy/modules.json 的 screen，根节点971000，接口前缀 /work/screen-instances，独立套餐预设。构建前用 scripts/sync-module-catalog.py 同步。
- 迁移：65-screen-product-module.sql和66-screen-root-route.sql；只新增模块和表结构，不修改任何已有客户套餐。顶级菜单path必须为/screen这类绝对路径，不能写screen导致Vue Router拒绝登录路由。新部署使用现有迁移流程。
- 权限：screen:instance:query/create/update/publish/share/archive；产品节点screen:product:telecom-v1、screen:product:fire-v1、screen:product:geology-v1。查看角色至少需模块根、查询节点和所购产品节点；编辑另需update。69号迁移只增加节点和行业明细表，不扩大旧客户套餐。
- 后端 WorkScreenAccess 同时核对启用且未过期的租户、当前套餐、产品、操作和员工角色；模块拦截器兜底直访 API。不要只隐藏菜单。

## 实例生命期和成员

新实例默认私有 draft，表单初始指标为空，不自动套用演示值或复制平台数据。用户可显式载入演示草稿，性质标记 demo。现有实例不自动分享。

所有者可按自己角色的权限维护、显式授权本企业 viewer/editor、发布/撤回及归档/恢复。viewer 仅能读 published；editor 可读草稿和已发布并维护，但无权授权/发布/归档。即使拥有实例成员记录，也不能绕过套餐或角色。

published 表示已允许成员展示最新保存快照，不是匿名分享，也不是冻结的审批发布版本。此后保存数据会被已发布页面下次刷新读取。archived 保留数据并阻止成员读取；恢复只能回 draft，不自动重发。

成员变更和生命期变更也检查 revision；锁定实例并递增版本，以免并发修改覆盖。移除成员是撤销实例权限，不删除账号。

## 验收与限制

scripts/test-screen-product.py 在专用QA企业验证套餐/产品开关、只读、到期、跨企业、成员撤销、冲突和归档。scripts/test-screen-product-ui.cjs 验证真实管理表单、菜单、读写入口和撤权后清空。不拿真实客户套餐做撤权测试。凭据只在.runtime。

大屏API正文最大256KB，由独立元信息、指标、图表点和列表关系表组装，详见data.md；不是通用低代码数据库或完整行业工单后台。API源由客户明确提供后按契约接入，不建开放URL代理、不把平台token发第三方。列表展示最近100个授权实例，不是套餐实例额度。

普通版复用同一产品服务、页面与SQL，通过固定企业配置、独立数据库和发布包部署；管理路由省略/t/{tenantId}，按已购模块和员工角色授权，不开放SaaS租户/套餐管理。新增公共迁移加入deploy/migration-policy.json；升级保留账号、品牌和客户数据，不自动灌入演示。具体发行命令见项目docs/standalone-edition.md。

前端保留底座的鉴权/刷新封装，screen API错误带 code。只有网络/服务故障允许保留陈旧快照；权限失效/到期/成员撤回须清掉数据和编辑草稿，不保留“上次成功值”。服务端立即拒绝新请求；已打开页面在下次轮询核权（通常60秒），不是远程收回已导出的数据。

客户品牌、参考图片、字体/贴图的商业再分发需单独核实。当前客响是咸阳艺术化示意场景，非通用城市GIS。AI按钮为明确示意；“套餐可开通”不证明真实业务接口或商业素材已就绪。
