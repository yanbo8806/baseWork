# Work 应用搭建模块

页面设计与运行复用 baidu/amis 的 amis、amis-editor 6.13.0，保留各 npm 包中的 LICENSE/NOTICE。主仓库 Apache-2.0；amis-editor 包元数据标记 ISC。React 为 MIT，Vite 为 MIT，Axios 为 MIT。依赖的实际版本由 package-lock.json 锁定，交付应携带依赖许可证清单。

此模块为 Work 的独立 React 构建，通过同源受限会话访问平台接口；不使用远程 CDN，也不包含商业爱速搭能力。平台限制可发布的页面类型、动作和接口范围，禁止任意脚本与外部请求。
