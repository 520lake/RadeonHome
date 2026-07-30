# Official Franka MJCF physical-grasp baseline / 官方 Franka MJCF 物理抓取基线

Date / 日期: 2026-07-30
Backend / 后端: AMD Radeon GPU, Genesis `gs.amdgpu`, Genesis 1.3.0
Seed / 随机种子: `20260729`

## Result / 结果

The official Franka MJCF gripper successfully picked the YCB lemon and placed
it inside the YCB bowl using physical contacts and force-controlled fingers.
The structured success check returned `true`.

官方 Franka MJCF 夹爪通过真实仿真接触与夹爪力控，成功抓起 YCB 柠檬并将其
放入 YCB 碗中，结构化成功检测返回 `true`。

| Metric / 指标 | Value / 数值 |
| --- | ---: |
| Pick object / 抓取物体 | `014_lemon` |
| Place target / 放置目标 | `024_bowl` |
| Control steps recorded / 已记录控制步 | `804` |
| Continuous video frames / 连续视频帧 | `100` |
| Video / 视频 | H.264, 1280×720, 8.334 s |
| Initial object position / 物体初始位置 | `(0.3400, -0.0800, 0.7765) m` |
| Final object position / 物体最终位置 | `(0.5119, -0.1057, 0.7820) m` |
| Success / 成功 | `true` |

## Real-run evidence / 真实运行证据

Every image and video below was rendered directly from this Radeon Cloud
Genesis run. They are not reconstructed animations. The run log records
Genesis selecting `AMD Radeon Graphics`, `gs.amdgpu`, and 47.98 GiB device
memory.

以下图片和视频均由本次 Radeon Cloud Genesis 实验直接渲染，不是后期重建
动画。运行日志记录了 Genesis 选择 `AMD Radeon Graphics`、`gs.amdgpu`
后端和 47.98 GiB 设备显存。

- [Full continuous video / 完整连续视频](experiments/20260730-official-mjcf-success/official_mjcf_pick_place.mp4)
- [Structured result / 结构化结果](experiments/20260730-official-mjcf-success/official_mjcf_result.json)
- [Artifact manifest / 产物溯源清单](experiments/20260730-official-mjcf-success/artifact_manifest.json)
- [Full run log / 完整运行日志](experiments/20260730-official-mjcf-success/run.log)

### Start / 开始

![Start](experiments/20260730-official-mjcf-success/00_00_start.png)

### Reach and grasp / 接近与抓取

![Grasp](experiments/20260730-official-mjcf-success/03_03_grasp.png)

### Physical lift / 物理抬升

![Lift](experiments/20260730-official-mjcf-success/04_04_lift.png)

### Above target / 到达目标上方

![Above target](experiments/20260730-official-mjcf-success/05_05_above_target.png)

### Released and settled / 释放并稳定

![Done](experiments/20260730-official-mjcf-success/07_07_done.png)

## Reproduction / 复现

```bash
cd /persistent/projects/radeon-home
/opt/venv/bin/python -m radeon_home.mjcf_reference \
  --reference-root /persistent/projects/reference-franka \
  --output-dir outputs/official-mjcf-reference-20260730 \
  --pick 014_lemon \
  --place 024_bowl \
  --video-stride 8
```

The RadeonHome adapter saves eight stage images, a continuous video, a JSON
result, and a provenance manifest in one run.

RadeonHome 适配器会在一次运行中保存 8 张阶段图、连续视频、结果 JSON 与
溯源清单。

## Attribution and scope / 来源与范围

The fixed-base grasp implementation and Franka/YCB assets come from
[`wangxunx/franka_fruit_pick_demo`](https://github.com/wangxunx/franka_fruit_pick_demo),
tested at commit `64ae838`. RadeonHome adds the AMD-cloud runner, continuous
video recorder, structured evidence bundle, and the integration boundary for
the mobile task.

固定基座抓取实现和 Franka/YCB 资产来自
[`wangxunx/franka_fruit_pick_demo`](https://github.com/wangxunx/franka_fruit_pick_demo)，
测试提交为 `64ae838`。RadeonHome 新增 AMD 云端运行适配、连续视频记录、
结构化证据包，以及与移动任务的集成边界。

This result proves the official MJCF manipulation layer works on the Radeon
GPU. It does **not** yet prove the complete mobile-base navigation-to-grasp
pipeline. The next integration step is to convert the navigation docking pose
into the fixed robot/world transform and then rerun the same physical
controller.

本结果证明官方 MJCF 操作层可在 Radeon GPU 上正常完成纯物理取放；它尚不
代表移动底盘“导航到抓取”的全流程已经打通。下一步需将导航停靠位姿转换为
机械臂/世界坐标变换，再复用同一物理控制器测试。
