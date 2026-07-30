# Official Franka fingertip-pad evaluation / 官方 Franka 指垫评测

Date: 2026-07-30
Backend: Radeon Cloud AMD GPU / ROCm 7.2 / Genesis 1.3.0
Seed: `20260729`

## What changed / 修改内容

The five fingertip collision pads, positions, dimensions, and finger mass were
ported from Genesis' bundled
`assets/xml/franka_emika_panda/hand.xml` into the mobile Panda URDF:

- one `17 × 8 × 17 mm` central pad per finger;
- four smaller edge pads per finger;
- official `0.015 kg` finger mass and inertia;
- mirrored left/right geometry;
- official visual meshes remained unchanged.

项目将 Genesis 内置 `franka_emika_panda/hand.xml` 的 5 个指尖碰撞垫、
位置、尺寸和 `0.015 kg` 手指质量移植到移动 Panda URDF。外观仍使用官方
视觉网格。

## Real-run evidence / 真实运行证据

All files below were produced directly by the Radeon Cloud simulation. This run
failed its physical grasp verification and is not presented as a successful
demo.

以下文件全部由 Radeon Cloud 仿真直接输出。本次纯物理抓取验证失败，不能
作为成功演示。

Full video / 完整视频:
[mobile_grasp.mp4](experiments/20260730-official-pads/yaw-90/mobile_grasp.mp4)

Structured result / 结构化结果:
[mobile_grasp_result.json](experiments/20260730-official-pads/yaw-90/mobile_grasp_result.json)

Provenance / 溯源清单:
[artifact_manifest.json](experiments/20260730-official-pads/yaw-90/artifact_manifest.json)

### Pickup docking / 取物对接

![Pickup docking](experiments/20260730-official-pads/yaw-90/01_pickup_dock.png)

### Pre-grasp / 预抓取

![Pre-grasp](experiments/20260730-official-pads/yaw-90/02_pregrasp.png)

### Gripper closure / 夹爪闭合

![Gripper closure](experiments/20260730-official-pads/yaw-90/03_gripper_closed.png)

### Lift attempt / 抬升尝试

![Lift attempt](experiments/20260730-official-pads/yaw-90/04_first_lift.png)

### Recovery attempt / 失败恢复

![Recovery attempt](experiments/20260730-official-pads/yaw-90/05_retry_lift.png)

## Candidate sweep / 姿态扫描

| Link-7 yaw | Bilateral contact at final closure | Final object height | Result |
| ---: | ---: | ---: | --- |
| 0° | No | 0.7935 m | Failed |
| 45° | No | 0.8035 m | Failed |
| 90° | Yes, 6 contacts | 0.8035 m | Selected for full test |
| 135° | No; unstable IK/contact | invalid | Rejected |

The `90°` candidate was the only one that retained both left- and right-finger
contacts. Its full physical run still failed:

- measured object lift: `0.0000176 m`;
- retry count: `1`;
- grasp success: `false`;
- transport success: `false`;
- termination: `grasp_not_verified`.

`90°` 是唯一在闭合末态保持左右手指接触的候选，但完整物理实验仍失败：
物体抬升仅 `0.0000176 m`，重试一次后触发 `grasp_not_verified` 安全终止。

## Conclusion / 结论

The official pad geometry improves contact attribution but does not establish a
load-bearing grasp under the current mobile-URDF/legacy-parser setup. Further
parameter tuning on this wrapper is unlikely to be the best use of development
time. The next physical baseline should use the official Franka MJCF model
directly for manipulation, while treating the mobile base pose as a kinematic
world transform after navigation.

官方指垫提高了接触识别质量，但在当前移动 URDF/旧解析器组合中仍无法承载。
下一条物理基线应直接使用官方 Franka MJCF 做操作，并在导航完成后用运动学
世界变换设置移动底盘位姿，而不是继续修补此 URDF 包装器。
