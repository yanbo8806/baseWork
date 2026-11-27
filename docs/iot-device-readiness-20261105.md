# 市售设备与海康摄像头接入核查

核查日期：2026-11-05。检查对象为本机已部署基座、原生 IoT 网关、Frigate/go2rtc 视频服务和现有设备界面。没有连接或扫描用户未指定的实体设备。

## 结论

基座有真实设备接入基础，但当前演示版不等于任意市售设备即插即用。必须区分传输协议、设备数据格式、设备管理功能和已完成的硬件联调。

| 设备/协议 | 当前情况 | 接入条件与剩余工作 |
| --- | --- | --- |
| 可配置 MQTT 的传感器、控制器、边缘网关 | MQTT 网关已启用，模拟设备通过真实 MQTT 持续上报 | 在基座建立产品、物模型、设备，使用生成的认证参数和规定的 Topic/消息格式；只有 MQTT 字样不代表直接兼容 |
| HTTP 上报设备 | 原生 HTTP 认证及上报入口已启用，已有软件客户端验证 | 设备或适配器须调用本系统认证和属性/事件接口 |
| Modbus TCP / RTU over TCP 设备 | 仓库有主动轮询、点位映射和服务端接入实现 | 当前部署未启用；需配置协议、设备地址、从站号、寄存器和数据类型，再做实体设备联调；RS485 设备通常还需串口/网络网关 |
| TCP、UDP、WebSocket、CoAP、EMQX | 仓库有协议实现 | 当前运行配置未启用，仍需设备协议适配和验证 |
| 海康等支持 RTSP 的摄像头或 NVR 通道 | Frigate/go2rtc 可承接标准 RTSP，当前播放器已收到真实转流媒体 | 需配置设备取流地址与账号、网络可达、兼容编码，并绑定基座租户和设备；当前没有完整摄像头接入表单 |
| ONVIF / GB/T 28181 / 厂商专有能力 | 不能将媒体组件的能力当作基座已交付功能 | 基座未接入自动发现、国标注册、PTZ 云台、厂商报警、双向对讲和录像回放业务流程 |
| 仅提供厂商 App / 云服务的设备 | 没有通用直连能力 | 需要厂商开放协议、API/SDK、授权，或兼容边缘网关 |

## 本机运行证据

- 平台租户当前有 25 个设备，全部在 work_native_demo_device 中标记为演示；产品协议字段均为 mqtt。24 台由模拟器上报，摄像头状态由视频桥接服务写入，不能说已接入 25 台物理设备。
- 当前只有一个已绑定视频通道 demo_gate。运行中的 Frigate 配置取源于本地 Sintel 视频文件，录像关闭，区域名为 restricted_area。
- 网关仅启用 work-mqtt:1883 与 work-http:8092。Docker 端口绑定为 127.0.0.1，外部传感器无法直接连接电脑局域网 IP 的这两个端口。实体设备试点需选择合适的内网绑定与防火墙规则；本轮未更改端口暴露。
- 视频容器未将管理端口发布到主机。浏览器经基座签发的短期票据和 Nginx 代理播放；摄像头 RTSP 接入是视频服务主动拉取，和传感器向 1883 上报是两个网络方向。
- 本轮重跑视频访问测试共 8 项通过：授权账号收到 MSE 媒体、缺票据/重放/错摄像头/跨站/注销后的票据拒绝，媒体管理接口未开放。该测试证明现有演示视频链路及访问边界，不能代替海康硬件兼容测试。

## 海康的具体接入路线

建议先用一台支持标准 RTSP、可访问的海康 IPC 或 NVR 通道，在视频服务可达的网络配置 H.264 子码流。实际 RTSP 端口、通道、路径与账号权限按设备型号/固件确认。Frigate 官方兼容说明给出的常见路径：

```text
rtsp://<用户名>:<密码>@<设备IP>:554/streaming/channels/101
rtsp://<用户名>:<密码>@<设备IP>:554/streaming/channels/102
```

101 通常为通道 1 主码流，102 为通道 1 子码流；这只是格式示例，不是已验证的某台设备地址。密码中的特殊字符需正确编码，实际凭据放服务端配置而非页面链接。不同型号、NVR 接法、编码和浏览器会影响兼容性；首次验证优先 H.264。

链路：海康 IPC/NVR → RTSP → Frigate/go2rtc → 基座播放鉴权 → 浏览器。

基座侧至少还需要把视频源、camera_key、设备编号、租户绑定成一个可管理流程。当前只是新增普通 IoT 设备记录，不会自动建立 RTSP 通道。

## 从演示走向实体设备的待补项

1. 摄像头接入管理：按企业填写设备地址、端口、通道、账号，测试连通/解码，保存配置，绑定设备，并提供失败原因。
2. 来源与状态：当前视频标签和事件媒体来源写死为演示素材，应改为每路配置；断流/重连与在线状态需要故障实测。
3. 告警：目前仅轮询 person 且固定 restricted_area，按最近 30 条和进程启动时间取事件；生产用需配置检测对象/区域并持久化处理位置，验证重启补偿与突发事件不丢失。
4. 视频功能：当前仅播放视频，player.media='video'；录像、回放、云台与双向对讲要按使用需求逐项接入，不能展示为已经具备。
5. 容量：现有测试是单路低分辨率演示流；多路高清视频、并发观看、录像留存和推理负载需实测后给出容量。
6. 设备协议：优先验证可配置 MQTT 的网关，再接一类 Modbus 传感器；厂商私有报文/云设备单独建适配。

## 代码与文档依据

- deploy/native/application-gateway.yaml：实际启用协议。
- deploy/compose.native.yaml：1883 / 8092 的主机绑定。
- app/yudao/yudao-module-iot/yudao-module-iot-core/src/main/java/cn/iocoder/yudao/module/iot/core/util/IotDeviceAuthUtils.java：设备 clientId、username 和 HMAC-SHA256 认证。
- app/yudao/yudao-module-iot/yudao-module-iot-gateway/src/main/java/cn/iocoder/yudao/module/iot/gateway/protocol/：可用协议实现，存在源码不代表已经启用或实测。
- deploy/video/config.yml 以及本机 .runtime/frigate/config.yml：演示视频源与录像设置。
- app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work/WorkVideoController.java：当前仅有通道读取、票据、截图和事件，没有新增摄像头接口。
- WorkVideoService.java：固定演示来源、区域和事件拉取逻辑。
- app/yudao-ui-admin-vue3/src/components/WorkVideo/LiveCamera.vue：MSE 连续播放，当前只使用 video。
- .runtime/logs/iot-physical-video-access-20261105.log：本轮 8 项播放边界验证。
- [Frigate 海康接入说明](https://docs.frigate.video/configuration/camera_specific/#hikvision-cameras)。
- [go2rtc 项目及协议说明](https://github.com/AlexxIT/go2rtc)：上游文档说明组件能力，不代表本机基座已提供对应控制界面。

尚缺实体摄像头的型号、可达地址与本机配置的设备账号；本轮没有声称任何海康型号已经完成硬件验收。
