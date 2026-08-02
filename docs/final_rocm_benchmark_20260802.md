# Final ROCm physical-pipeline benchmark / 最终 ROCm 物理管线性能对照

## Scope / 范围

This benchmark runs the same continuous Genesis physical-contact task twice on
one Radeon Cloud GPU: semantic `trash` from `coffee_table` to `trash_bin`,
with the collision-corrected mobile Franka model, official arm/hand/fingertip
collisions, a ground-level chassis proxy, and a 25 g `parcel_small`
payload, A* navigation, slip monitoring, and physical release into the bowl.
Both runs completed successfully (`transport_success=true`).

两个实验使用完全相同的物理任务与随机种子（`20260707`）。唯一差异是是否录制
相机视频；因此它隔离了渲染/编码对端到端吞吐的影响。

## Results / 结果

| Metric | Video off | Video on | Interpretation |
|---|---:|---:|---|
| Wall time | 73.32 s | 93.25 s | Full end-to-end runtime |
| Control steps | 3,569 | 3,568 | One convergence step of natural controller variation |
| Throughput | 48.68 steps/s | 38.26 steps/s | Video reduces throughput by 21.4% |
| Video frames | 0 | 333 | Recorded directly from Genesis |
| Mean / peak GPU use | 50.24% / 96% | 33.33% / 71% | `rocm-smi`, 0.5 s sampling |
| Peak VRAM used | 8,862.33 MiB | 9,309.69 MiB | Includes resident local Qwen service |
| Mean / peak power | 30.40 / 50 W | 55.19 / 78 W | Video rendering increases power |
| Physical task outcome | success | success | Grasp, carry, and placement all passed |

## Reproducibility / 可复现性

- Telemetry: [`no_video_telemetry.json`](../results/final_mobile_migration_rocm_20260802/no_video_telemetry.json), [`video_telemetry.json`](../results/final_mobile_migration_rocm_20260802/video_telemetry.json)
- Physical outcomes: [`no_video_result.json`](../results/final_mobile_migration_rocm_20260802/no_video_result.json), [`video_result.json`](../results/final_mobile_migration_rocm_20260802/video_result.json)
- Sampling command: `radeon_home.rocm_telemetry` using `rocm-smi --json` every 0.5 seconds.

## Disclosure / 披露

The local `Qwen/Qwen3-4B` server remained resident on the same GPU during both
runs, but was not queried by the physical controller. Therefore VRAM/power
numbers represent the live dashboard system with local-language capability
available; they are not a bare-simulator benchmark.

两次实验均保留本地 Qwen 服务的显存驻留，但物理控制器没有向它发请求。因此显存与
功耗记录代表“可交互控制台 + 本地语言模型在线”的系统开销，而不是裸仿真成绩。
