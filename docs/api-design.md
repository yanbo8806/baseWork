# Work 扩展接口

所有接口均使用原生 `{code, data, msg}` 返回格式。认证头为 `Authorization: Bearer <token>`，业务请求带 `tenant-id`；身份与租户不匹配会被后端拒绝。

| 接口 | 权限 | 用途 |
| --- | --- | --- |
| GET /admin-api/work/health | 公开 | 确认 Java 与数据库可用，返回 UP |
| GET /admin-api/work/dashboard | work:dashboard:query | 当前租户/本人经营统计 |
| POST /admin-api/work/sales/convert/{id} | work:sales:convert + erp:sale-order:create + 商机写权限 | 将商机转换为订单，重复调用返回同一订单 |
| GET /admin-api/work/brand/public | 公开 | 只读公开品牌信息 |
| GET /admin-api/work/brand/presets | 管理租户 super_admin | 枚举品牌预设 |
| PUT /admin-api/work/brand | 管理租户 super_admin | 验证并原子保存带 revision 的品牌 JSON |
| POST /admin-api/work/brand/upload | 管理租户 super_admin | PNG/JPEG 上传与重新编码 |

Nginx 提供 `/branding/current.json` 并禁用缓存；仅开放 assets / uploads 图片路径，品牌历史不通过 Web 访问。

客户、商机、跟进、产品、订单继续使用原生 `/crm/*`、`/erp/*` 接口。页面调用点与真实接口回归脚本见 `scripts/smoke-api.py`。UI 不暴露 API 凭证，不直接连接 MySQL。

默认演示配置未开放真实短信、第三方登录、模型调用或支付通道。
