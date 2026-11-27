# 代码版本

## 公开源码快照（2026-11-27）

当前对外源码以根目录 `upstream-lock.json`、`public-source-lock.json` 和 `patches/public/` 为准。五个上游工程的完整 Work 差异已经在临时 Git index 中逐个还原并比对 tree；涵盖已提交和导出时尚未提交但未被忽略的源码。引导脚本优先应用完整快照，不再重复叠加历史交付补丁。

开发后使用 `python scripts/export-public-sources.py` 更新这一组快照；原有 `export-patches.py` 和本文下方记录保留为历史阶段资料。完整 `app/` 由固定上游与公开补丁复现，本机运行配置和模型不纳入 Git。项目与来源总览见根 README。

## 以下为各阶段本机历史记录

2026-11-02 报表/商城补充：新增商城 checkout 固定 9b3af4106719c080290f46eb9f6ffe86e67247a8，补丁为 patches/mall-work.patch。文旅大屏取用户提供的本地项目并保留素材说明，位于 extensions/tourism-dashboard。当前补丁包含本机尚未提交的工作区改动；本轮没有提交或推送 Git。

2026-11-02 全模块版本：新增 GoView checkout 与 patches/goview-work.patch，固定上游 be58daa1a52a553a4aab10ce1047a9ae0f2d0721。当前源码补丁包含未提交的模块开通、租户能力套餐、隔离与演示配置改动，详细状态见 [模块启用](module-enablement.md)。

上游固定提交见根目录 `upstream-lock.json`。

本机后端提交：

- `3db0a3b`：启用 CRM / ERP / BPM。
- `dd94a3a`：品牌服务、经营统计与事务化商机转单。

本机前端提交：

- `01d0796`：Work 登录与经营工作台、运行时品牌层、模板文案映射、离线图标及实际构建修复。

根仓库保存完整部署、文档、品牌模板、自有 SQL、初始化及验证脚本，并用源码补丁保留以上改动。两个补丁均已执行反向 `git apply --check`，确认与本机提交完全一致。

没有推送远程仓库或进行公网发布。

## 第二阶段

- 后端 `6dae307`：真实模型适配、AI 报告与授权数据、IoT 模拟、移动业务 API。
- PC `1c050ae`：AI 中心、IoT 中心、独立移动入口。
- H5 `cee9962`：独立 uni-app Work 入口、品牌映射与业务页面。

新增移动工程固定上游提交与 `patches/mobile-work.patch`；三个源码补丁均可按锁定提交复现。模型二进制不进 Git，固定 SHA-256 的下载脚本和 `docs/model-lock.json` 支持复现与离线迁移。

## 原生能力演示版

- 后端 `dc62d7a`：启用原生 AI1 / IoT，业务工具、时序库、网关、视频连接、调度、边界修正和 BPM 演示短信开关。
- 后端 `2a1f3c9`：修正 RAG / 业务工具提示冲突、实时统计与长期记忆来源，隔离 SQL 解析缓存的单/多语句类型。
- PC `7749c5e`：数字专家与知识入口、完整设备监测、三维 / 视频、影子 UI 和品牌映射。
- H5 `cd56232`：原生专家 SSE 对话与全部设备遥测。
- 根仓库增加自编迁移、12 服务 Compose、可重复初始化、三维源文件与明确许可素材、自动验收。

三个 patch 均导出自固定上游提交与以上已提交版本之间的差异。三维的上游 URL 与交付哈希记录在 `extensions/park/sources.json`。本次未推送远程。

## 模型、导航与连续视频反馈修复

- 后端 `0c59d53`：沿用原生 OAuth / 租户 / 设备权限，签发一次性摄像头播放票据，供 Nginx 代理现有 go2rtc 连续流。
- PC `c79a9ac`：统一两个中心、修复菜单/详情路由、嵌入官方 go2rtc 播放器及摄像头实时视频页签。
- H5 `ae4fe20`：显示当前绑定的原生专家模型。
- 本机 DeepSeek 地址与密钥保存在忽略提交的部署环境；原生模型配置使用环境占位符，切换脚本为 `scripts/configure-ai-model.py`。
