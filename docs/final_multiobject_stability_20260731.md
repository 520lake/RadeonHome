# Final Multi-object Stability Evaluation / 最终多物体稳定性评测

Date / 日期: 2026-07-31

Backend / 后端: AMD Radeon `gfx1100` / ROCm / Genesis GPU

## Result / 结果

RadeonHome completed **15 of 17** full mobile-manipulation trials across five
controlled package profiles. The observed end-to-end success rate is
**88.24%**, with a **65.66%–96.71%** two-sided 95% Wilson confidence interval.
Successful trials averaged **11.48 mm** horizontal placement error; the maximum
successful error was **18.70 mm**.

RadeonHome 在五类包装物上完成了 **17 次**完整移动操作实验，其中 **15 次**
端到端成功。样本成功率为 **88.24%**，双侧 95% Wilson 置信区间为
**65.66%–96.71%**。成功实验的平均水平放置误差为 **11.48 mm**，最大误差为
**18.70 mm**。

All trials used one continuous Genesis scene for navigation, physical grasp,
lift, loaded transport, tray unload, release, and containment verification.
No object teleport, kinematic grasp attachment, or latch was used.

所有实验均在同一连续 Genesis 场景中完成导航、物理抓取、抬升、带载运输、
托盘卸载、释放和目标容器验证；未使用物体瞬移、运动学吸附或抓取锁定。

## Per-object stability / 各类别稳定性

| Object / 物品 | Mass / 质量 | Success / 成功 | Sample rate / 样本成功率 | 95% Wilson interval | Mean successful placement error |
| --- | ---: | ---: | ---: | ---: | ---: |
| `parcel_small` | 25 g | 3/3 | 100% | 43.85%–100% | 14.23 mm |
| `parcel_medium` | 40 g | 3/3 | 100% | 43.85%–100% | 9.96 mm |
| `parcel_wide` | 90 g | 3/3 | 100% | 43.85%–100% | 14.01 mm |
| `carton_tall` | 120 g | 3/5 | 60% | 23.07%–88.24% | 6.17 mm |
| `package_heavy` | 200 g | 3/3 | 100% | 43.85%–100% | 13.02 mm |

The 3/3 rows are repeatability evidence, not proof of universal 100%
robustness; their confidence intervals remain wide at this sample size.

各个 3/3 结果仅表示当前样本下具有可重复性，不代表普遍意义上的 100% 稳定；
由于样本量仍小，其置信区间较宽。

## Trial ledger / 实验明细

| Object | Seed | Planned route | Outcome | Placement error | Runtime |
| --- | ---: | ---: | --- | ---: | ---: |
| `carton_tall` | 20260729 | 3.707 m | success | 4.98 mm | archived earlier |
| `carton_tall` | 20260730 | 6.500 m | success | 5.60 mm | 92.1 s |
| `carton_tall` | 20260731 | 5.311 m | payload lost while unloading support | — | 96.3 s |
| `carton_tall` | 20260732 | 2.707 m | success | 7.94 mm | 170.2 s |
| `carton_tall` | 20260733 | 6.707 m | payload lost while unloading support | — | 162.4 s |
| `package_heavy` | 20260729 | 3.707 m | success | 10.19 mm | archived earlier |
| `package_heavy` | 20260730 | 6.500 m | success | 10.17 mm | 94.3 s |
| `package_heavy` | 20260731 | 5.311 m | success | 18.70 mm | 105.7 s |
| `parcel_medium` | 20260729 | 3.707 m | success | 2.10 mm | archived earlier |
| `parcel_medium` | 20260730 | 6.500 m | success | 9.79 mm | 85.4 s |
| `parcel_medium` | 20260731 | 5.311 m | success | 18.00 mm | 84.2 s |
| `parcel_small` | 20260729 | 3.707 m | success | 14.19 mm | 77.6 s |
| `parcel_small` | 20260730 | 6.500 m | success | 14.41 mm | 166.3 s |
| `parcel_small` | 20260731 | 5.311 m | success | 14.07 mm | 167.2 s |
| `parcel_wide` | 20260729 | 3.707 m | success | 13.11 mm | 81.2 s |
| `parcel_wide` | 20260730 | 6.500 m | success | 15.50 mm | 83.4 s |
| `parcel_wide` | 20260731 | 5.311 m | success | 13.41 mm | 80.3 s |

The 14 new trials required **1,546.6 s** of measured evaluation runtime
(mean **110.5 s**). Video recording was disabled to reduce GPU time and
storage. The three previously archived final-controller trials were reused
instead of rerun.

本轮新增 14 次实验的实测运行时间合计 **1,546.6 秒**，平均 **110.5 秒**。
为节省 GPU 时间和存储，本轮关闭视频录制，并复用先前已经归档的三次最终控制器
实验，没有重复运行。

## Failure finding / 失败定位

Both failures were the same specific failure:

1. grasp and lift succeeded;
2. the low body-centred supported carry completed;
3. the payload remained held through the final transport checkpoint;
4. the tall carton was lost while being lifted vertically off the support
   tray at the destination.

两次失败均发生在同一阶段：抓取、抬升和托盘支撑运输已经完成，但高纸盒在目标端
从托盘垂直卸载时丢失。因此当前瓶颈不是 A* 导航或途中运输，而是高物体卸载时的
夹持裕量。

The next efficient engineering step is a targeted unload controller for tall
objects: unload in smaller vertical increments, verify bilateral finger
contact after every increment, pause and regrip before the payload-hand
distance crosses the loss threshold, then rerun only the failed tall-carton
seeds.

下一步最节省算力的改进是只修改高物体卸载控制：分段小步抬升，每一步检查双侧
指垫接触，在物体—手距离超过丢失阈值前停车并重新夹紧，然后只重跑两个失败的
高纸盒种子。

## Evidence / 证据

- Machine-readable combined result:
  [`combined_summary.json`](experiments/20260731-mobile-mjcf-final-stability/combined_summary.json)
- Two-seed five-object batch:
  [`new-seeds/batch_summary.json`](experiments/20260731-mobile-mjcf-final-stability/new-seeds/batch_summary.json)
- Reused-seed small/wide regression:
  [`baseline-missing/batch_summary.json`](experiments/20260731-mobile-mjcf-final-stability/baseline-missing/batch_summary.json)
- Targeted tall-carton trials:
  [`tall-targeted/batch_summary.json`](experiments/20260731-mobile-mjcf-final-stability/tall-targeted/batch_summary.json)
- Earlier final-controller seed:
  [`supported_carry_success_20260730.md`](supported_carry_success_20260730.md)

Raw per-trial JSON, logs, and generated MJCF assets are retained under
`docs/experiments/20260731-mobile-mjcf-final-stability/`.

## Honest limitations / 诚实限制

- Tall-carton unloading is not yet robust: 3/5 trials succeeded.
- The collision-based support tray is position controlled.
- The planar base is position controlled rather than wheel-ground dynamic.
- The experiment covers controlled box-like profiles, not arbitrary objects.
- Real-robot and sim-to-real validation have not yet been performed.
