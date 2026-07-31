# RadeonHome project status / 项目状态总览

Updated / 更新时间: 2026-07-30

## 1. Original goal / 最初目标

The original Track 3 goal was to build a competition-ready embodied-AI robot
that can start from an arbitrary location in a room, navigate to different
objects, physically grasp them, deliver them to requested destinations, detect
failure, retry, and report measurable results on AMD Radeon/ROCm.

赛道三最初目标是完成一个可参赛、可真实演示的具身智能机器人：

> 机器人从房间任意位置出发，导航到不同物品附近，通过机械臂物理抓取物品，
> 运输到指定位置；系统能够检测失败、调整并重试，并在 AMD Radeon/ROCm
> 上输出可复核的指标、图片和完整视频。

This was split into two complementary projects:

该目标被拆成两个互补项目：

1. **RadeonSort** — small-warehouse classification, sorting, failure detection,
   retry, statistics, and the first demo video.
2. **RadeonHome** — room-scale navigation plus mobile manipulation, which is
   the project in this repository.

RadeonSort is the simpler application baseline. RadeonHome is the more
ambitious Track 3 entry and does not overwrite the first project.

RadeonSort 是较简单的应用基线；RadeonHome 是更有挑战性的赛道三作品，两者
相互独立，不会互相覆盖。

## 2. Work completed / 已完成工作

### Task and policy layer / 任务与策略层

- Natural-language task parsing and safety constraints.
- Multi-step task plans.
- Explainable `HeuristicGraspPolicy` candidate scoring.
- Failure classification and recovery decisions.
- Batch evaluation and bilingual evaluation reports.

已完成自然语言任务解析、安全约束、多步骤计划、可解释抓取候选评分、失败分类、
恢复决策、批量评测和中英双语报告。

### Room navigation / 房间导航

- 6×6 m semantic room.
- Inflated obstacle map using robot radius and safety margin.
- A* planning from random start to pickup and delivery zones.
- Measured pickup and delivery docking errors.
- Large-room videos and structured JSON results.

已完成 6×6 米语义房间、考虑机器人半径和安全距离的障碍物膨胀、随机起点到
取物点/交付点的 A* 规划，以及停靠误差实测。

### Mobile-URDF manipulation baseline / 移动 URDF 操作基线

- Mobile Panda inverse kinematics, close, lift, transport, release, and retry.
- `physical_contact` and disclosed `verified_latch` evaluation modes.
- Three-task physical baseline: `1/3`.
- Three-task verified-latch task-level baseline: `3/3`.
- Full contact diagnostics, key frames, continuous videos, artifact manifests.

物理接触模式与任务级约束模式被明确分开；任务级约束结果从未冒充纯物理抓取。

### ROCm benchmark / ROCm 实测

- ROCm 7.2, PyTorch HIP 7.2, Genesis 1.3.0.
- Three end-to-end task-level benchmark runs: `3/3`.
- 229 s measured run.
- Mean/peak Radeon GPU utilization: `50.24% / 99%`.
- Mean/peak power: `43.81 W / 85 W`.
- Peak allocated VRAM: `2%`.

### Physical-contact investigation / 物理接触排查

- Added controlled box pads to both fingers.
- Ported all five official Franka fingertip pad collision boxes per finger.
- Added contact pair, force, bilateral-contact, and finger-width diagnostics.
- Added gradual preload, close-event detection, position correction, and retry.
- Preserved failed videos and JSON results.

结论是：旧移动 URDF/解析器组合即使加入官方指垫，仍不能形成稳定承载抓取。
该失败被完整记录，没有包装成成功。

### Official fixed-base MJCF baseline / 官方固定基座 MJCF 基线

- Integrated the official Franka MJCF and YCB assets.
- Official fingertip pads physically picked a YCB lemon and placed it in a YCB
  bowl.
- Result: `success=true`.
- Saved 804 control steps, 100 video frames, eight key frames, JSON, log, and
  provenance manifest.
- Credited upstream repository and tested commit.

### Mobile MJCF end-to-end MVP / 移动 MJCF 全链路 MVP

- Generated a planar-root MJCF with `base_x`, `base_y`, and `base_yaw` while
  preserving the official arm, hand, and finger-pad collision assets.
- Converted navigation docking poses into the MJCF manipulation frame.
- Used one continuous Genesis physical state for navigation, grasp, lift,
  loaded transport, delivery, release, and containment verification.
- No object teleport, grasp attachment, or latch was used.

Successful run:

| Metric / 指标 | Result / 结果 |
| --- | ---: |
| Room / 房间 | 6×6 m |
| Start / 起点 | `(0.50, 2.25) m` |
| Pickup → delivery / 取物→交付 | bedside table → coffee table |
| Planned total route / 规划总路线 | `3.7071 m` |
| Loaded route segments / 带载荷路段 | `9` |
| Frame-transform error / 坐标变换误差 | `0.680 mm` |
| Physical lift / 物理抬升 | `0.1627 m` |
| Final placement error / 最终放置误差 | `9.43 mm` |
| End-to-end result / 全链路结果 | `transport_success=true` |

The raw successful video is 61.334 s and was rendered directly from the
experiment.

成功原始视频为 61.334 秒，直接来自本次实验。

## 3. What is genuinely successful / 当前真实成功范围

The current strongest defensible claim is:

当前最强且能够被证据支持的表述是：

> RadeonHome can plan a route in a 6×6 m room, convert a measured docking pose
> to the manipulation frame, physically grasp a flat-sided parcel with the
> official Franka fingertip pads, carry it across nine A* segments, and
> physically release it inside a target bowl on AMD Radeon/ROCm.

The following must not yet be claimed:

以下内容目前不能宣称已经完成：

- arbitrary-object physical grasp success;
- stable 4 m+ transport of smooth round objects;
- wheel-ground or real mobile-base dynamics;
- learned-policy superiority over the heuristic baseline;
- real-robot sim-to-real validation.

## 4. Important failed results / 重要失败结果

- The first planar MJCF dock was blocked by the fixed-base mounting collision:
  `0.510 m` error.
- The YCB lemon could be physically lifted but slipped during long loaded
  transport.
- The parcel completed 14/15 stress-test route segments before slipping.
- Excessive finger preload squeezed smooth or convex objects out.
- Rotating the loaded base was less stable than holonomic heading-preserving
  transport.

These failures drove the final design and are retained in
`docs/experiments/20260730-mobile-mjcf-failures/`.

这些失败推动了最终设计，原始 JSON 被保留用于技术报告和评审答辩。

## 5. What to do next / 下一步需要做什么

### P0 — Competition submission / 参赛提交

1. Produce a 3–5 minute bilingual final video:
   problem, architecture, ROCm proof, successful full run, failure recovery,
   metrics, limitations.
2. Finish a concise English technical report and English-first README section.
3. Add competition screenshots: Radeon/ROCm terminal, coordinate transform,
   physical grasp, loaded route, final containment, metric panel.
4. Submit the project to the official hackathon repository using the required
   fork/branch/PR format.
5. Pin a release commit/tag and include exact reproduction commands.

### P1 — Raise judging score / 提高评审分数

1. Run at least 10–20 seeds of the successful parcel task and report confidence
   intervals, not only one successful run.
2. Add 3–5 flat-sided object classes and automatic target selection.
3. Add closed-loop retry to the official MJCF pipeline:
   re-observe → reopen → offset → regrasp → verify.
4. Collect ROCm utilization, peak VRAM, power, and wall time specifically for
   the final mobile-MJCF pipeline.
5. Build a clear bilingual information panel for the final video.

### P2 — Research upgrades / 研究升级

1. Long-distance transport of smooth objects with tactile/contact-state
   feedback.
2. Compare heuristic and learned grasp/transport policies.
3. Domain randomization and failure-driven data collection.
4. Wheel/contact mobile-base dynamics.
5. Real2Sim2Real or real-robot validation when hardware is available.

## 6. Current competition assessment / 当前参赛判断

The project is now a real, evidence-backed Track 3 MVP rather than only a
navigation animation or a kinematic grasp demo. It is suitable for submission,
but an award is not guaranteed. Its competitiveness now depends mainly on:

项目现在已经是有真实实验、失败证据和 AMD 指标支撑的赛道三 MVP，不再只是
导航动画或运动学抓取演示，可以提交参赛；但能否获奖仍取决于：

- multi-seed stability;
- clarity of the 3–5 minute story;
- English technical communication;
- explicit AMD Radeon/ROCm contribution;
- honest comparison with baselines and limitations.

## 7. Evidence index / 证据索引

- [Mobile MJCF successful run](mobile_mjcf_pipeline_success_20260730.md)
- [Official fixed-base MJCF success](official_mjcf_success_20260730.md)
- [Official fingertip-pad failure study](official_pad_evaluation_20260730.md)
- [Grasp optimization log](grasp_optimization_20260730.md)
- [ROCm benchmark](rocm_benchmark_20260730.md)

The resumable physical-MJCF multi-seed runner is now available as
`python -m radeon_home.mjcf_batch_evaluation`. It reports a 95% Wilson
confidence interval and separates grasp, payload-retention, placement, and
execution failures. The first 10-seed Radeon Cloud run is the next active
experiment.

The first Radeon Cloud batch has now completed: 10/10 end-to-end successes
across ten seeded starting positions, with a 95% Wilson interval of
72.25%–100%, no execution failures, and 9.79 mm mean horizontal placement
error. This is repeatability evidence for the fixed parcel benchmark, not a
claim of universal 100% robustness. See
[the bilingual batch report](mobile_mjcf_batch_evaluation_20260730.md).

Multi-object phase 1 is also implemented with five controlled package
profiles spanning 25–200 g. The first full-chain smoke evaluation achieved
3/5: small, medium, and wide parcels succeeded; the tall carton and heavy
package were grasped and lifted but lost during transport. A bounded,
failure-aware episode-level retry controller was then implemented and tested.
Its first tall-carton run classified the changing failure stages and executed
two distinct recovery actions, but correctly reported final failure rather
than hiding it. See
[the multi-object and recovery report](multiobject_recovery_evaluation_20260730.md).

The transport controller has since been structurally upgraded with a lower
body-centred carry pose, per-step slip monitoring, stationary force regrip, a
retractable collision-based support tray, and vertical unloading with live
payload-offset compensation. The previously failing 120 g tall carton and
200 g heavy package now both complete the full task; a 40 g parcel regression
also remains successful. A real 66 s heavy-package video and all structured
results are documented in
[the supported-carry success report](supported_carry_success_20260730.md).

The final multi-object stability evaluation now contains 17 physical-contact
trials across five controlled package profiles. Fifteen completed the full
task (88.24%; 95% Wilson interval 65.66%–96.71%). Small, medium, wide, and
200 g heavy packages each completed 3/3 trials. The 120 g tall carton completed
3/5; both failures occurred during destination-side unloading from the support
tray, after successful grasp and transport. This identifies a narrow remaining
controller problem instead of a navigation or loaded-transport failure. See
[the final bilingual stability report](final_multiobject_stability_20260731.md).
- [Bilingual evaluation report](evaluation_report_bilingual.md)
