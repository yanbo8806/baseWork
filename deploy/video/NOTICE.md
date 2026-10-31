Video service: Frigate v0.18.2 (MIT), commit cfa08c56b23d23280c3d0a218e5a43182c97445b.
The pinned container includes go2rtc and the OpenVINO SSDlite MobileNet v2 model.
Source, notices and trademark policy: https://github.com/blakeblackshear/frigate

Work displays an authenticated camera frame and event snapshot through its own UI.
Continuous playback now uses the unmodified MIT go2rtc VideoRTC player over an
authenticated MSE WebSocket; the player source and its license are retained in the PC
repository's src/components/WorkVideo/vendor directory. Work only adds camera-bound
tickets and presentation; Frigate/go2rtc implement media transport and detection.
Frigate's administration interface is not exposed publicly. Frigate and OpenVINO
names identify third-party components; Work branding does not rename their licenses.

Footage: Sintel trailer © Blender Foundation | https://www.sintel.org/
License: Creative Commons Attribution 3.0; https://durian.blender.org/sharing/
Download: https://media.w3.org/2010/05/sintel/trailer.mp4
SHA256: b670602fa00934ca27c4351bb0efe7ea7a07fae57284e44226025eeed7c51254
Changes for playback: remove audio, resize to 640×360, loop, add diagnostic overlays.
The film is used as an explicitly labeled repeatable camera simulation. It is not
footage of the demonstration park and is not presented as real security surveillance.

The local configured FFmpeg exec source is enabled only inside the private video
container. No UI endpoint for modifying Frigate configuration is exposed by Work.
The default detector recognizes people, not fire or smoke. Smoke scenarios are
clearly labeled sensor threshold events from native IoT rules.
