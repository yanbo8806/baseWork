# 首版验收记录

日期：2026-10-31，本机真实 Docker / 浏览器测试。

| 验收项 | 结果 |
| --- | --- |
| 原版 JDK 17 后端编译 | 通过 |
| 原版 Vue 3 前端构建 | 通过 |
| 原生管理员登录、权限菜单、用户查询 | 通过 |
| Work 扩展 + CRM/ERP/BPM 后端编译 | 通过 |
| Work 前端生产构建及完整 vue-tsc 类型检查 | 通过 |
| MySQL / Redis / Java API / Nginx | 4 个容器 healthy |
| 数据库容器重建后业务数据保留 | 通过 |
| API 镜像重建、API 重启后品牌与业务数据保留 | 通过 |
| 迁移重跑不重新写入种子 | 8 项迁移均报告 Unchanged |
| 业务 API 回归 | 23 项通过 |
| 品牌权限及冲突处理补充回归 | 5 项通过 |
| Chromium（Microsoft Edge）浏览器回归 | 18 项通过，无运行错误、无测试页面 API 错误 |
| 浏览器真实业务写入 | 新增客户、商机转单、订单审批 3 项通过 |
| 一键启动脚本复跑 | Windows PowerShell 执行成功，4 个容器 healthy，迁移与账号保持不变 |
| 390×844 手机登录视口 | 品牌正常，无横向溢出 |
| 标题清单 | 构建输出 6,315 个可替换静态文案 |
| GPL 甘特图库 | 当前 dist 中没有 dhtmlx-gantt 模块，MES 构建入口已排除 |

## API 检查内容

健康接口；客户、联系人、商机、CRM 产品、ERP 订单/产品、BPM 分类和流程模型列表；创建客户；创建商机；推进阶段；写跟进；两个并发请求只转换出一张订单；转单产品与金额一致；审核订单；驾驶舱反映新增数据；跨租户 token、匿名访问和 mock token 被拒绝；品牌预设、无效配置拒绝、匿名写拒绝。

补充品牌接口检查：Linux 容器保存后公开 JSON 仍可读；旧 revision 保存被拒绝；危险图片 URL 被拒绝；业务账号不能修改全站品牌；恢复默认品牌成功。

## 浏览器检查内容

真实登录、数据库工作台；客户/商机/订单/用户页面；一键切换品牌；浏览器标题及 CSS 主题色变化；客户表单与表格列标题替换；导出标题清单；新手机会话读取新品牌；恢复 Work 品牌；打开的其他页面同步恢复；刷新后保持；multipart Logo 上传并应用；恢复原始 Logo；无页面运行错误和接口错误。

## 证据位置

- `.runtime/logs/backend-build-delivery.log`
- `.runtime/logs/frontend-build-delivery.log`
- `.runtime/logs/frontend-types-delivery.log`
- `.runtime/logs/api-smoke-container.log` / `.runtime/api-smoke.json`
- `.runtime/logs/brand-api.log`
- `.runtime/logs/ui-smoke-final.log` / `.runtime/ui-smoke.json`
- `.runtime/logs/ui-business-smoke.log` / `.runtime/ui-business-smoke.json`
- `.runtime/logs/start-script-validation.log`
- `.runtime/home.png`、`.runtime/brand-work.png`、`.runtime/brand-aurora.png`、`.runtime/brand-customer-labels.png`、`.runtime/mobile-login.png`

测试中创建的“联调企业”客户与订单均标记为虚构演示记录，保留用于复现和查看业务链路。当前工作台显示数量可能高于原始种子数量。

## 当前边界

不代表全量原版模块全部通过验收。AI、IoT、支付、商城、MES、WMS、独立 H5 等未启用，菜单已隐藏；业务权限、数据约束和正式授权交付仍需按目标企业进一步配置。上传测试为真实 PNG 图片，当前未加入远程图片或 SVG 上传功能。
