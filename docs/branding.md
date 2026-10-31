# 企业品牌配置

品牌是部署级配置，适用于每个企业独立部署一套模板。当前部署内多个租户共用同一视觉品牌；租户数据仍按芋道原生策略隔离。若以后需要同一实例按域名显示不同品牌，应新增域名到品牌的路由层，不能直接让租户管理员修改全站配置。

## 一键切换

使用 admin 登录，进入 **平台管理 → 品牌管理**，选择 `Work工作台` 或 `星河企业工作台`，点击 **一键应用品牌**。服务器校验并原子写入 `branding/current.json`，保存前一版到 `branding/history/`；当前页面即时生效，其他活动页面最多 15 秒同步。

## 可配置项

| 字段 | 用途 |
| --- | --- |
| name / shortName / company | 平台名、品牌简称、企业名称 |
| loginTitle / tagline / description | 登录标题、标语、简介 |
| logoUrl / faviconUrl / avatarUrl | 导航 Logo、浏览器图标、默认头像 |
| loginBackgroundUrl | 登录背景图片，空值时采用品牌渐变 |
| primaryColor / menuBackgroundColor | 六位十六进制主题色和菜单背景 |
| copyright / supportUrl | 页脚署名与帮助链接 |
| titles | 页面标题、静态文字、字段标题的原文到目标文案映射 |
| translations | 上游国际化键名到企业用语的映射 |
| icons | 原 Iconify 图标名到替代图标名的映射 |

标题覆盖包含菜单、面包屑、页签、通用卡片与弹窗，以及 Vue 模板中的静态文本、标题、输入框提示、表单标签和表格列标题。构建生成 `brand-text-catalog.json`，可在品牌页 **导出标题清单** 后选择需要替换的项。模板构建插件把这些展示文字接入运行时映射；切换企业品牌仍无需重新编译。动态业务数据、操作权限编码、URL、数据库表名与选项值不参与替换。

图标示例：`{"ep:home-filled":"ep:office-building"}`。常用 ep / mdi / ant-design / carbon / radix-icons / fa-solid / lucide 图标集已随前端打包，内网不依赖在线图标服务；新增图标集时应在源码的 `offline-icons.ts` 注册并重新构建一次。

## 图片和品牌包

后台允许上传 PNG/JPEG，单张不超过 2 MB、4096 像素，服务端解码后重新编码 PNG；模板自带 SVG 在 `branding/assets/` 中。图像 URL 限制为本机品牌资源路径。导出的品牌 JSON 不内嵌二进制图片，跨部署交付时将 `branding/assets/` 及所引用的 `branding/uploads/` 文件一起打包。

导入 JSON 会载入编辑表单，检查后点击 **保存并全站应用**。服务端验证字段、图像路径、颜色与 JSON 大小，利用 revision 防止覆盖其他管理员刚保存的版本。

品牌管理只允许部署管理租户中的 `super_admin`。业务演示账号看不到此入口，后端也会拒绝直接调用。公开品牌读取不包含密钥、密码或业务数据。

原生能力版的 AI / IoT 中心、PC / H5 专家显示名、三维场景标题与按钮也接入相同配置。园区通过同源消息接收品牌包；第三方组件许可证和 Sintel 素材署名保留，不参与企业品牌替换。
