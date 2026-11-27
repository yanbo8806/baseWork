# 独立客户大屏的数据契约

## 不变量

每个客户/大屏实例有自己的业务数据。可共享底座认证、权限、路由、数据库连接池和部署，但不自动读取 CRM/ERP/IoT/BPM 业务记录。截图的电信指标保持电信语义；没有真实业务源时提供明确标记的独立演示数据，不用其他业务数字替换。

当前方案是独立数据表和服务端行级隔离，不是物理独库。客户要求独库/独立部署时单独配置连接与授权，不默认复制平台数据。完整套餐和成员规则见 productization.md。

## 已实现的独立保存能力

源码：后端 WorkScreenInstanceController.java / WorkScreenInstanceService.java / WorkScreenTelecomDataStore.java；迁移 deploy/mysql/64、65、66、68；契约 extensions/screen-kit/telecom-data.mjs。

| 关系表 | 职责 |
| --- | --- |
| work_screen_instance / work_screen_member | 实例身份、产品、性质、状态、revision与显式授权 |
| work_screen_dataset | schema、标题、来源说明、业务时间及时区 |
| work_screen_metric | 指标键与数值，未知保留SQL NULL |
| work_screen_chart_point | 图表键、有序标签及数值，支持同标签多行 |
| work_screen_list_item | 有序文本列表，非平台CRM客户记录 |

GET从明细表组装payload；JSON列仅为同事务写入的兼容镜像，不能只更新镜像。创建/修改的父子表、镜像与revision必须同事务提交或回滚；读多个表使用一致性事务。68号迁移按原实例无损回填，保留编号/状态/成员/revision和业务时间；应用前停止旧版写入并备份，再启动匹配产物。表的tenant_id + product + instance_id复合外键补充服务端权限检查，不能替代鉴权。

消防/灾害产品可复用这些统计表，但设备、传感读数、告警、处置记录、资源等是各行业明细，按真实输入独立设计及验收。不强制每屏建一套物理数据库，不把演示节点当作已接硬件。需要精确金额时用独立定点数契约；当前统计DOUBLE与网页Number一致。

| 方法 | 模块相对路径 | 用途 |
| --- | --- | --- |
| GET | /work/screen-instances | 当前企业、当前账号可访问的实例摘要，最多100条 |
| POST | /work/screen-instances | 创建全新实例；name、dataKind、payload |
| GET | /work/screen-instances/{uuid} | 读取已授权实例 |
| PUT | /work/screen-instances/{uuid} | 按revision更新，不覆盖冲突版本 |
| GET | /work/screen-instances/capabilities | 当前产品、schema及操作授权 |
| PUT | /work/screen-instances/{uuid}/lifecycle | 按revision发布/撤回/归档/恢复 |
| GET/PUT | /work/screen-instances/{uuid}/members | 仅所有者读取/替换显式成员，写操作需要revision |
| GET | /work/screen-instances/member-candidates | 当前企业启用账号的编号/昵称，仅授权人员可读 |

HTTP实际前缀 /admin-api。使用 screen:instance:* 与 screen:product:telecom-v1，复用底座账号/角色/租户套餐，不再借用GoView权限。服务端取租户与登录用户，每次读取限定tenant/product/id，并验证owner或本实例显式成员。viewer只读已发布，editor可读写非归档，授权/发布/归档仅所有者。客户端不可传tenant/owner。未授权的同企业账号仍互相隔离。

实例响应含id、name、product、dataKind、lifecycle、ownerUserId、accessRole、actions、payload、revision、updatedAt。列表不含payload。dataKind为demo/customer，只说明来源性质，不证明客户数据已经核验。新实例默认draft且仅所有者，跨客户模板不含私有数据。

当前支持telecom-v1、fire-v1、geology-v1，分别使用work.telecom-screen.v1、work.fire-screen.v1、work.geology-screen.v1，最大256KB。新产品增加自己的schema/校验与产品权限，不能复用电信字段塞不相关业务。

## 消防与地灾产品

69号迁移新增work_screen_monitor_point、work_screen_device_group、work_screen_alert_event、work_screen_response_resource、work_screen_observation、work_screen_risk_assessment；元信息增加location/weather。两个产品复用指标/图表表，六张行业明细表按tenant/product/instance隔离。数据定义在extensions/screen-kit/safety-products.json，样例/校验在safety-data.mjs；后端WorkScreenSafetyStore从受控classpath读取同一定义，不能接受客户端表名或查询表达式。

GET /work/screen-instances/products枚举允许产品；列表/capabilities/member-candidates传product，缺省telecom-v1。POST创建传product；按ID操作从数据库查不可变产品并验证授权，PUT不接受更换product。菜单管理页按产品切换，展示路径/report/fire-screen、/report/geology-screen。

SafetyDataEditor提供指标、趋势、点位、设备、事件、资源、监测阈值、研判与JSON导入导出。pointId须指向当前实例点位；事件闭环与进度一致；设备在线数不能超总数。点位坐标为示意百分比，不是经纬度。视频为静态示意，AI为已录入研判数据，不宣称实际模型调用/设备控制。

部署源码层为平台→客响→普通版→safety-screen；修改这两屏用package-safety-sources.py和verify-safety-source-patches.py，避免把产品改动混入旧的telecom/deployment层。发行包通过同一common迁移升级普通版和SaaS；示例脚本用--product显式创建，客户升级不自动开产品或灌数据。

## 电信数据

meta：title、subtitle、dataLabel、带时区的updatedAt。

metrics：家宽用户万户数、政企专线数、OLT数/在线率、当日开通/故障、满意度、PON占用、光衰异常、ONU离线、装移修及时率、核心机房、重点客户、SLA、专线告警、月度目标及需求/确认/实施数、工单受理/派单/处理中/闭环/超时、平均响应分钟与修复小时。

qualityTrend 为 date/value 数组；issues 为 name/value 比例数组；vipCustomers 最多三个名称。精确字段和默认示例以 createTelecomDemo()/validateTelecomData() 为准，前后端均校验白名单、范围和容量。缺失业务数值允许null，缺字段属于契约错误；0保持0。

无实例入口在产品授权通过后展示明确标注的独立示例。带实例ID但初始请求失败显示空/错误，不能展示演示数字冒充该客户。切换实例先清空旧数据；同实例网络/服务故障可以保留上次有效值但标明过期，授权/到期/撤回失败必须清空。

## 请求封装差异

| 位置 | 输入路径 | 返回值 |
| --- | --- | --- |
| PC @/config/axios | /work/screen-instances/{id} | 已解包的实例对象，取instance.payload |
| GoView customizeHttp | origin空、url为模块相对路径 | 原生包裹code/data/msg；filter的data已是实例对象，取data.payload |
| 原始fetch | /admin-api/work/screen-instances/{id} | 原始code/data/msg，必须核对业务code |

不要重复填写 /admin-api。GoView filter使用 payload.metrics.oltDevices 等路径，不写 data.data。createIndependentScreenRequest({instanceId}) 生成正确GET请求。保留同源边界，第三方客户API不携带平台token。

## 客户外部接口

可把独立数据源适配成相同schema，但仅使用用户指定源，不搭建开放代理。密钥在服务端或客户受控环境，不进模板/截图/导出。按客户、实例和版本配置，失败不落回底座业务数据。UI只需最少配置：实例、数据性质、字段/单位和刷新周期。

当前对接为独立数据库→鉴权API→大屏/维护表单；尚无客户外部API定时同步。仅有汇总统计不代表设备台账、工单明细或真实监测接入。可用项目scripts/seed-screen-data.mjs显式创建30指标/7趋势/5分布/3标签的演示，参数指定部署、企业及凭据文件；它保留已有实例，不在客户升级时自动灌入示例。

## 持久化与权限验证

至少两个不同实例、同租户不同账号、不同租户进行读取/更新拒绝测试。测试只创建独立数据，不动客户/订单/设备业务表。乐观锁冲突返回明确错误，禁止无提示重试覆盖。交付演示实例可保留，测试实例清理由其精确ID限定。

验证实际SQL读写、NULL/0、列表顺序、事务回滚和迁移前后内容相等；不能仅看到JSON返回就宣称分表完成。项目scripts/test-screen-data-migration.py在临时MySQL库演练迁移，WorkScreenInstanceServiceTest用Spring事务代理检查回滚。客户趋势可能超出参考图刻度，图表轴不得截断合法数据。
