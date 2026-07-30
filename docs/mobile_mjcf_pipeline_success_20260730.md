# Mobile MJCF end-to-end pipeline / 移动 MJCF 全链路实验

Date / 日期: 2026-07-30
Backend / 后端: AMD Radeon GPU, Genesis `gs.amdgpu`, Genesis 1.3.0
Seed / 随机种子: `20260729`

## Outcome / 结果

One continuous Genesis state completed:

> room navigation → pickup docking → physical grasp → physical lift → loaded
> transport → delivery docking → physical release → containment check

一个连续 Genesis 物理状态完成：

> 房间导航 → 取物停靠 → 物理抓取 → 物理抬升 → 带载荷运输 →
> 交付停靠 → 物理释放 → 容器内检测

The run used the official Franka MJCF arm and fingertip collision pads. Only
three generated planar root joints (`base_x`, `base_y`, `base_yaw`) and a
visual pedestal were added. The parcel was never attached, teleported, or
latched to the gripper.

实验使用官方 Franka MJCF 手臂和指垫碰撞资产，只新增三个平面根关节
（`base_x`、`base_y`、`base_yaw`）和可视化底座。包裹没有绑定、瞬移或
吸附到夹爪。

| Metric / 指标 | Result / 结果 |
| --- | ---: |
| Room / 房间 | 6×6 m |
| Start / 起点 | `(0.50, 2.25) m` |
| Pickup / 取物点 | `bedside_table` |
| Delivery / 交付点 | `coffee_table` |
| Planned total distance / 规划总距离 | `3.7071 m` |
| Loaded delivery segments / 带载荷配送路段 | `9` |
| Dock-to-MJCF transform error / 坐标变换误差 | `0.000680 m` |
| Pickup docking error / 取物停靠误差 | `0.00000060 m` |
| Physical object lift / 物体物理抬升 | `0.1627 m` |
| Delivery docking error / 交付停靠误差 | `0.00000036 m` |
| Final horizontal placement error / 最终水平放置误差 | `0.00943 m` |
| Object below bowl rim / 物体低于碗口 | `true` |
| Recorded control steps / 记录控制步 | `4442` |
| Raw video / 原始视频 | H.264, 1280×720, 61.334 s |
| End-to-end success / 全链路成功 | `true` |

## Coordinate conversion / 坐标转换

The navigation planner reports a room-frame docking pose
`(x_d, y_d, yaw_d)`. A local MJCF point is mapped into the room with:

导航规划器输出房间坐标中的停靠位姿 `(x_d, y_d, yaw_d)`，MJCF 局部点按
以下方式转换到房间坐标：

```text
p_room.xy = [x_d, y_d] + Rz(yaw_d) · p_mjcf.xy
p_room.z  = p_mjcf.z
```

For the successful pickup:

```text
T_room_from_mjcf =
[[ 0, -1, 0, 2.00],
 [ 1,  0, 0, 1.75],
 [ 0,  0, 1, 0.00],
 [ 0,  0, 0, 1.00]]
```

The predicted parcel position differed from the simulated position by only
`0.680 mm`.

转换后的包裹预测位置与仿真实际位置只相差 `0.680 mm`。

## Real-run evidence / 真实实验证据

All files below came directly from the same successful Radeon Cloud process.
The video is not reconstructed from key frames.

以下文件均来自同一个成功的 Radeon Cloud 进程，视频不是由关键帧后期重建。

- [Full continuous video / 完整连续视频](experiments/20260730-mobile-mjcf-success/mobile_mjcf_pipeline.mp4)
- [Structured result / 结构化结果](experiments/20260730-mobile-mjcf-success/mobile_mjcf_pipeline_result.json)
- [Artifact manifest / 产物溯源清单](experiments/20260730-mobile-mjcf-success/artifact_manifest.json)
- [Full Radeon/Genesis log / 完整运行日志](experiments/20260730-mobile-mjcf-success/run.log)
- [Generated planar MJCF / 生成的平面 MJCF](experiments/20260730-mobile-mjcf-success/generated_assets/panda_planar_official_gripper.xml)

### Pickup docking / 取物停靠

![Pickup docking](experiments/20260730-mobile-mjcf-success/01_pickup_dock.png)

### Physical grasp / 物理抓取

![Physical grasp](experiments/20260730-mobile-mjcf-success/03_grasp.png)

### Physical lift / 物理抬升

![Physical lift](experiments/20260730-mobile-mjcf-success/04_physical_lift.png)

### Delivery docking / 交付停靠

![Delivery docking](experiments/20260730-mobile-mjcf-success/06_delivery_dock.png)

### Released inside target / 释放到目标内

![Released and settled](experiments/20260730-mobile-mjcf-success/08_released_and_settled.png)

## Reproduction / 复现

```bash
cd /persistent/projects/radeon-home
/opt/venv/bin/python -m radeon_home.mjcf_mobile_pipeline \
  --reference-root /persistent/projects/reference-franka \
  --output-dir outputs/mobile-mjcf-pipeline \
  --seed 20260729 \
  --target-zone coffee_table \
  --navigation-steps 40 \
  --transport-steps 300 \
  --video-stride 30 \
  --grip-preload-m 0.0 \
  --grip-preload-steps 1
```

## What failed before success / 成功前的关键失败

The failed results are retained rather than removed:

失败结果被保留，没有删除：

- [Root/table docking collision](experiments/20260730-mobile-mjcf-failures/v1-dock-collision.json):
  the base stopped `0.510 m` before the target.
- [YCB lemon long-transport loss](experiments/20260730-mobile-mjcf-failures/v2-lemon-long-transport-loss.json):
  physical lift succeeded, but the smooth lemon was lost during the 4.16 m
  delivery leg.
- [Parcel 14/15-segment stress test](experiments/20260730-mobile-mjcf-failures/v18-parcel-14-of-15.json):
  the parcel stayed in contact for 14 route segments and slipped on the final
  segment.

对应结论：

- 关闭的只是固定安装座 `link0` 与桌面的无意义安装碰撞，官方手臂、指垫、
  物体、桌面和碗的接触保持开启；
- 光滑柠檬适合作为固定基座抓取基线，但当前不适合作为长距离移动载荷；
- 首个全链路 MVP 改用平行侧面的纸盒包裹；
- 带载荷时锁定底盘航向，利用平面全向底座沿 A* 路径平移，避免不必要的
  载荷旋转。

## Attribution and current limits / 来源与当前限制

The Franka MJCF and fingertip pads come from
[`wangxunx/franka_fruit_pick_demo`](https://github.com/wangxunx/franka_fruit_pick_demo),
tested at commit `64ae838`. RadeonHome adds the planar mobile root, room-frame
transform, A* navigation coupling, payload checks, continuous evidence
recording, and end-to-end success gates.

Franka MJCF 和指垫来自
[`wangxunx/franka_fruit_pick_demo`](https://github.com/wangxunx/franka_fruit_pick_demo)，
测试提交为 `64ae838`。RadeonHome 新增平面移动根关节、房间坐标转换、
A* 导航耦合、载荷检测、连续证据记录和全链路成功门控。

Current limits:

- the planar base is position-controlled; obstacle safety comes from the
  inflated A* grid rather than wheel/contact dynamics;
- loaded motion preserves heading because the base is holonomic;
- the successful payload is a small flat-sided parcel;
- the 4.16 m smooth-lemon stress test is still a failure case.

当前限制：

- 底盘采用位置控制，避障安全来自膨胀 A* 网格，不是轮地接触动力学；
- 带载荷运输利用全向底盘保持航向；
- 当前成功载荷是小型平行侧面包裹；
- 4.16 米光滑柠檬压力测试仍未成功。
