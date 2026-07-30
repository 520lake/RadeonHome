# AMD Radeon / ROCm Benchmark — 2026-07-30

## 中文

本次实验在 Radeon Cloud 的 AMD Radeon GPU（`gfx1100`，47.98 GiB
显存）上运行 RadeonHome 的三次完整移动操作任务。软件环境为 ROCm 7.2、
PyTorch 2.9.1（HIP 7.2）与 Genesis 1.3.0。仿真采用无 GUI 的离屏渲染，
每秒通过 `rocm-smi` 采集一次利用率、显存和功耗。

| 指标 | 结果 |
| --- | ---: |
| 完整任务 | 3 / 3 |
| 运输与放置成功率 | 100% |
| 触发自动重试的任务 | 1 / 3 |
| 执行异常 | 0 |
| 总耗时 | 229 秒 |
| GPU 利用率（平均 / 峰值） | 50.24% / 99% |
| 显存占用（平均 / 峰值） | 1.44% / 2% |
| GPU 功耗（平均 / 峰值） | 43.81 W / 85 W |
| 平均拾取对接误差 | 0.009 mm |
| 平均投放对接误差 | 0.076 mm |
| 平均物体投放 XY 误差 | 10.11 cm |

随机种子 `20260731` 在第一次抓取验证失败后触发位置调整并重试，最终完成
运输与放置。这一结果验证了恢复流程能够将一次局部失败转化为任务成功。

**披露：** 本批次使用 `verified_latch` 任务级仿真约束。该约束只在夹爪闭合
位置通过距离阈值验证后启用，不能表述为纯物理接触抓取成功率。纯物理接触
结果与该模式必须分开报告。

## English

This benchmark ran three complete RadeonHome mobile-manipulation tasks on an
AMD Radeon GPU (`gfx1100`, 47.98 GiB VRAM) in Radeon Cloud. The software stack
was ROCm 7.2, PyTorch 2.9.1 with HIP 7.2, and Genesis 1.3.0. The simulation used
headless off-screen rendering, while `rocm-smi` sampled utilization, memory, and
power once per second.

| Metric | Result |
| --- | ---: |
| Completed tasks | 3 / 3 |
| Transport-and-place success rate | 100% |
| Tasks requiring automatic retry | 1 / 3 |
| Execution failures | 0 |
| Wall-clock time | 229 s |
| GPU utilization (mean / peak) | 50.24% / 99% |
| VRAM allocation (mean / peak) | 1.44% / 2% |
| GPU power (mean / peak) | 43.81 W / 85 W |
| Mean pickup docking error | 0.009 mm |
| Mean delivery docking error | 0.076 mm |
| Mean object placement XY error | 10.11 cm |

Seed `20260731` failed its first grasp verification, adjusted the grasp position,
retried, and then completed transport and placement. This demonstrates recovery
from a local grasp failure at the task level.

**Disclosure:** this batch used the `verified_latch` task-level simulation
constraint. The constraint is enabled only after a distance-gated grasp check
and must not be presented as a pure physical-contact grasp success rate.
