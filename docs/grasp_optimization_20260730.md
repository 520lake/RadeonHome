# Physical-contact grasp optimization log / 纯物理抓取优化记录

Date: 2026-07-30
Backend: AMD Radeon GPU (`gfx1100`) / ROCm 7.2 / Genesis 1.3.0
Seed: `20260729`

## Evidence policy / 证据说明

本页所有图片、视频和 JSON 都由对应 Radeon Cloud 仿真进程直接生成，没有
重建成功画面或人工修改结果。当前记录是一组**失败诊断实验**，不能作为成功
抓取演示。

All images, videos, and JSON files on this page were rendered or written
directly by the corresponding Radeon Cloud simulation run. This is a
**failed diagnostic experiment**, not a successful grasp demonstration.

完整真实运行视频 / Full unedited simulation video:
[mobile_grasp.mp4](experiments/20260730-grasp-yaw-sweep/yaw-0/mobile_grasp.mp4)

结构化结果 / Structured result:
[mobile_grasp_result.json](experiments/20260730-grasp-yaw-sweep/yaw-0/mobile_grasp_result.json)

溯源清单 / Provenance manifest:
[artifact_manifest.json](experiments/20260730-grasp-yaw-sweep/yaw-0/artifact_manifest.json)

## Key steps / 关键步骤

### 1. Pickup docking / 到达取物对接位

![Pickup docking](experiments/20260730-grasp-yaw-sweep/yaw-0/01_pickup_dock.png)

### 2. Pre-grasp pose / 预抓取位姿

![Pre-grasp](experiments/20260730-grasp-yaw-sweep/yaw-0/02_pregrasp.png)

### 3. Finger closure / 夹爪闭合

![Finger closure](experiments/20260730-grasp-yaw-sweep/yaw-0/03_gripper_closed.png)

### 4. First lift attempt / 第一次抬升

![First lift](experiments/20260730-grasp-yaw-sweep/yaw-0/04_first_lift.png)

### 5. Recovery attempt / 失败恢复重试

![Recovery attempt](experiments/20260730-grasp-yaw-sweep/yaw-0/05_retry_lift.png)

## Yaw candidate sweep / 抓取角度扫描

四个候选均使用相同随机种子、场景、物体和物理控制器顺序执行。

| Link-7 yaw | Full task success | Initial object–TCP distance | Outcome |
| ---: | ---: | ---: | --- |
| 0° | 0 | 8.7 mm | Contact occurred, payload was not retained |
| 45° | 0 | 855.8 mm | Object displaced before valid closure |
| 90° | 0 | 838.6 mm | Object displaced before valid closure |
| 135° | 0 | 35.6 mm | Contact occurred, payload was not retained |

## Findings / 结论

1. 补齐移动底盘虚拟链接惯量后，`basey/basez has no mass` 警告消失。
2. 为笛卡尔 waypoint 增加控制器保持时间后，下降 TCP 误差从约 80 mm
   降至约 4.35 mm。
3. 单纯增加摩擦、夹持力或改变 yaw 不能解决抓取问题。
4. 接触诊断曾记录到 5–7 个机器人–物体接触点，但物体仍未被两指稳定包夹。
5. 相同参数的重复探针有时在闭合前已将物体推出，说明开环下降与闭合对接触
   扰动敏感。

下一版将采用闭环抓取：下降后重新读取物体位置，若物体发生移动则重新对准
TCP，再渐进闭合；只有左右手指都产生有效接触后才允许抬升。

The next version will re-observe the object after descent, correct the TCP if
the object moved, close progressively, and permit lifting only after valid
contacts are detected on both fingers.
