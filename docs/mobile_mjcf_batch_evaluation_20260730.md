# RadeonHome 10-Seed Physical MJCF Evaluation

Date / 日期: 2026-07-30
Backend / 后端: AMD Radeon `gfx1100`, ROCm, Genesis GPU backend
Pipeline / 管线: single-scene planar mobile MJCF with physical contact

## Result / 结果

The same parcel transport benchmark was run from ten different seeded starting
positions. Every trial rebuilt the Genesis scene and executed navigation,
physical grasp, lift verification, loaded transport, release, and placement.
Video rendering was disabled to reduce evaluation overhead; structured JSON
and complete console logs were retained for every trial.

同一箱型物品搬运基准从十个不同随机种子生成的起始位置运行。每次实验都会
重新构建 Genesis 场景，并依次执行导航、物理抓取、抬升验证、带载运输、释放
和放置。为了降低批量评测开销，本轮关闭了视频渲染，但保存了每次实验的结构化
JSON 和完整控制台日志。

| Metric / 指标 | Result / 结果 |
|---|---:|
| Attempted and completed / 尝试与完成 | 10 / 10 |
| End-to-end success / 端到端成功 | 10 / 10 |
| Observed success rate / 样本成功率 | 100% |
| 95% Wilson interval / 95% Wilson 区间 | 72.25%–100% |
| Grasp success / 抓取成功率 | 100% |
| Payload retention / 带载保持率 | 100% |
| Placement success / 放置成功率 | 100% |
| Execution failures / 程序异常 | 0 |
| Mean transform error / 平均坐标变换误差 | 0.680 mm |
| Mean pickup dock error / 平均取物停靠误差 | 0.0015 mm |
| Mean delivery dock error / 平均送达停靠误差 | 0.0007 mm |
| Mean physical lift / 平均物理抬升 | 162.67 mm |
| Mean placement error / 平均放置水平误差 | 9.79 mm |
| Mean wall-clock runtime / 平均运行时间 | 160.62 s |

## Trial details / 单次结果

The source and target were fixed to `bedside_table → coffee_table`; the seed
changed the initial mobile-base position and therefore the pickup route and
total planned distance.

起点和终点固定为 `bedside_table → coffee_table`；随机种子改变移动底盘的
初始位置，从而改变到达取物点的路线和总规划距离。

| Seed | Start x,y (m) | Planned distance (m) | Runtime (s) | Lift (mm) | Placement error (mm) | Result |
|---:|---:|---:|---:|---:|---:|---|
| 20260729 | 0.50, 2.25 | 3.707 | 80.1 | 162.67 | 10.81 | success |
| 20260730 | -2.50, 1.75 | 6.500 | 170.9 | 162.65 | 8.62 | success |
| 20260731 | 2.25, -1.25 | 5.311 | 166.3 | 162.73 | 10.16 | success |
| 20260732 | 1.50, 2.25 | 2.707 | 167.9 | 162.63 | 9.49 | success |
| 20260733 | -2.50, 2.25 | 6.707 | 169.4 | 162.65 | 9.63 | success |
| 20260734 | 2.50, -2.25 | 6.207 | 170.8 | 162.73 | 9.76 | success |
| 20260735 | -0.75, 1.25 | 4.957 | 168.9 | 162.67 | 9.54 | success |
| 20260736 | 1.25, -1.75 | 6.225 | 169.8 | 162.73 | 10.72 | success |
| 20260737 | 2.50, -1.50 | 5.457 | 167.4 | 162.60 | 9.44 | success |
| 20260738 | -2.50, 1.00 | 6.811 | 174.7 | 162.66 | 9.69 | success |

## Interpretation / 结果解释

This experiment is evidence that the current parcel benchmark is repeatable
across the tested initial positions. It does **not** prove that the population
success probability is exactly 100%, nor does it establish robustness to
different object shapes, masses, friction values, perception noise, or
wheel-contact dynamics. The Wilson interval is reported specifically to avoid
overclaiming from a ten-trial sample.

本实验说明，当前箱型物品基准在这些初始位置下具有可重复性。它**不能**证明
总体成功概率恰好为 100%，也不能证明系统已经适应不同物体形状、质量、摩擦、
感知噪声或轮式底盘动力学。报告 Wilson 区间正是为了避免根据十次实验过度宣传。

## Reproduction / 复现

```bash
/opt/venv/bin/python -m radeon_home.mjcf_batch_evaluation \
  --start-seed 20260729 \
  --count 10 \
  --reference-root /persistent/projects/reference-franka \
  --source-zone bedside_table \
  --target-zone coffee_table \
  --output-dir outputs/mobile-mjcf-batch-10 \
  --resume
```

Raw summary / 原始汇总:
[`batch_summary.json`](experiments/20260730-mobile-mjcf-batch-10/batch_summary.json)

Driver log / 批量运行日志:
[`batch-driver.log`](experiments/20260730-mobile-mjcf-batch-10/batch-driver.log)

Each `seed-*` directory contains the individual structured result; each
`seed-*.log` file contains the corresponding Genesis/ROCm execution log.

每个 `seed-*` 文件夹保存单次结构化结果，每个 `seed-*.log` 保存对应的
Genesis/ROCm 执行日志。
