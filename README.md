# RadeonHome

> **Track 3 submission entry points (English):**
> [Reproducibility README](README_EN.md) · [Technical Report](docs/TECHNICAL_REPORT.md) ·
> [Current Progress and Remaining Work](docs/SUBMISSION_STATUS.md) ·
> [Final ROCm benchmark](docs/final_rocm_benchmark_20260802.md)

**最终演示视频：** [4 分 17 秒英文旁白＋中英双语字幕](output/video/RadeonHome_Track3_Demo_20260802.mp4)

**面向家庭桌面的语言引导、多步骤机械臂操作与失败恢复系统**

## Competition highlights

RadeonHome is a failure-aware, room-scale mobile-manipulation system running on
one AMD Radeon GPU through ROCm and Genesis. From different seeded starting
positions, a planar mobile base navigates to a household object, the official
Franka fingertip collision model physically grasps it, and the robot transports
it to the requested destination without teleporting, welding, latching, or
programmatically attaching the payload.

- Five controlled package profiles from 25 g to 200 g
- 15/17 full physical-contact tasks completed (88.24%)
- 65.66%-96.71% two-sided 95% Wilson confidence interval
- 11.48 mm mean successful horizontal placement error
- Continuous slip monitoring, stationary regrip, low body-centred carry, and a
  retractable collision-based support tray
- Raw successful and failed JSON, logs, videos, and generated MJCF assets

The two retained failures both occur during tall-carton unloading after
successful grasp and transport. This is a measured remaining limitation, not a
hidden or discarded result. See the
[final multi-object stability report](docs/final_multiobject_stability_20260731.md)
and the
[Track 3 competition strategy](docs/competition_strategy_20260731.md).

RadeonHome 是 RadeonSort 的独立后续项目。它不再根据预设类别做固定分拣，
而是把自然语言指令转换为带安全约束的操作计划，通过抓取候选 Policy 选择
动作，并在抓空、滑落、障碍物或目标移动时重新规划。

当前目标、全部阶段成果、真实成功范围、失败记录和后续参赛任务见
[`docs/project_status_20260730.md`](docs/project_status_20260730.md)。

![RadeonHome Genesis household scene](docs/household_scene.png)

![RadeonHome mobile Franka docking](docs/mobile_docking.png)

### 6×6 米双阶段路线（AMD GPU 实测）

![RadeonHome large-room transport](docs/large_room_final.png)

`seed=20260729` 生成的任务要求机器人从随机起点前往 bedside table
取回 trash，再送到 trash bin。Genesis `gs.amdgpu` 仿真实测记录了 525
个控制采样：取物停靠误差为 `0.0000011 m`，投放停靠误差为
`0.0000015 m`。视频见
[`docs/large_room_task.mp4`](docs/large_room_task.mp4)，结构化结果见
[`results/large_room_result.json`](results/large_room_result.json)。

### 移动抓取与抬升（AMD GPU 实测）

![RadeonHome mobile grasp](docs/mobile_grasp_final.png)

同一随机任务中，底盘以 `0.00011 m` 停靠误差到达床头柜，Panda 使用
逆运动学、夹爪力控和缓慢抬升抓起目标。目标物体高度实际增加
`0.1967 m`，因此本次 pick-and-lift 判定成功。负载抬升阶段的末端误差仍有
`0.162 m`，后续需要通过分段轨迹与反馈控制改善。真实视频见
[`docs/mobile_grasp.mp4`](docs/mobile_grasp.mp4)，完整测量见
[`results/mobile_grasp_result.json`](results/mobile_grasp_result.json)。

### 完整移动取放与失败恢复（AMD GPU 实测）

![RadeonHome mobile transport](docs/mobile_transport_final.png)

完整闭环使用全景导航镜头和 `36°` 抓取近景镜头。第一次抓取使物体掉到
地面后，系统重新观测位置并完成第二次抓取，随后携带目标穿过房间并放到
trash bin。取物停靠误差为 `0.000068 m`，投放停靠误差为
`0.0000047 m`，最终物体位置误差为 `0.0136 m`，自动判定
`transport_success=true`。真实视频见
[`docs/mobile_transport.mp4`](docs/mobile_transport.mp4)，测量与每阶段 TCP
误差见 [`results/mobile_transport_result.json`](results/mobile_transport_result.json)。

### 3 个随机任务批量基线

首轮 AMD GPU 端到端批量评测覆盖 trash、medicine 和 keys 三种语义任务。
三个任务均正常执行，但只有 medicine 完成运输，真实成功率为 `1/3`
（`33.3%`）；三个任务都触发了抓取重试。平均取物与投放停靠误差分别仅为
`0.000071 m` 和 `0.000005 m`，说明当前瓶颈是接触抓取而不是导航。
完整失败数据保存在
[`results/mobile_batch_3_summary.json`](results/mobile_batch_3_summary.json)。

### 物理接触与任务级约束对照

为避免把旧版移动 Panda URDF 的随机 IK/接触不稳定混入导航与任务规划评测，
项目提供两个明确区分的抓取模式：

- `physical_contact`：完全依赖夹爪接触，3 个任务成功率为 `33.3%`；
- `verified_latch`：仅在夹爪闭合位姿与物体距离验证通过后启用仿真抓取约束，
  用于隔离评测导航、恢复、携带和放置，3 个任务成功率为 `100%`。

后者不是纯物理抓取成功率。三个约束模式任务的平均投放误差为 `0.137 m`，
其中 keys 任务触发一次重试后成功。视频见
[`docs/mobile_transport_latch_retry.mp4`](docs/mobile_transport_latch_retry.mp4)，
汇总数据见
[`results/mobile_batch_3_latch_summary.json`](results/mobile_batch_3_latch_summary.json)。
自动生成的中英双语摘要见
[`docs/evaluation_report_bilingual.md`](docs/evaluation_report_bilingual.md)，
归一化对照数据见
[`results/evaluation_comparison.json`](results/evaluation_comparison.json)。

### 官方 Franka MJCF 纯物理抓取基线（AMD GPU 实测）

移动 URDF 在加入简化碰撞垫和官方 Franka 指垫后仍无法形成稳定承载抓取，
因此操作层改为直接使用官方 Franka MJCF。Radeon Cloud 实测中，夹爪通过
物理接触和力控成功将 YCB 柠檬抓起并放入 YCB 碗，结构化结果为
`success=true`；本次记录了 804 个控制步、100 帧连续视频和 8 张关键帧。

![Official Franka MJCF physical lift](docs/experiments/20260730-official-mjcf-success/04_04_lift.png)

完整视频、运行日志、结果 JSON、关键图与上游来源披露见
[`docs/official_mjcf_success_20260730.md`](docs/official_mjcf_success_20260730.md)。
该结果是固定基座操作层成功基线，尚未宣称移动导航到物理抓取的全链路成功。

### 导航—物理抓取—运输—放置全链路（AMD GPU 实测）

项目已将房间停靠位姿转换到 Franka MJCF 局部坐标，并为官方 MJCF 生成
`base_x/base_y/base_yaw` 三个平面移动关节。在同一个连续 Genesis 状态中，
机器人从随机起点导航至 bedside table，以官方指垫纯物理抓取小型包裹，
携带通过 9 个 A* 路段，到达 coffee table 后将包裹释放到碗内。

![Mobile MJCF end-to-end placement](docs/experiments/20260730-mobile-mjcf-success/08_released_and_settled.png)

本次坐标变换误差为 `0.680 mm`、物体抬升 `0.1627 m`、最终放置水平误差
`9.43 mm`，结构化结果为 `transport_success=true`。完整 61.334 秒真实视频、
关键图、失败对照、运行日志与限制披露见
[`docs/mobile_mjcf_pipeline_success_20260730.md`](docs/mobile_mjcf_pipeline_success_20260730.md)。

### ROCm 性能与稳定性复测（2026-07-30）

在 ROCm 7.2、PyTorch HIP 7.2 和 Genesis 1.3.0 环境中重新运行三个完整
任务，结果为 `3/3` 成功，其中一个任务在首次抓取失败后自动调整并重试成功。
229 秒实验期间，Radeon GPU 平均利用率为 `50.24%`、峰值为 `99%`，
显存分配峰值为 `2%`，平均/峰值功耗为 `43.81 W / 85 W`。

中英文实验说明与披露见
[`docs/rocm_benchmark_20260730.md`](docs/rocm_benchmark_20260730.md)，
结构化指标见
[`results/rocm_benchmark_20260730.json`](results/rocm_benchmark_20260730.json)。

## 第一阶段范围

首个场景包含垃圾、钥匙、药盒、水杯、托盘与垃圾桶，支持：

- “把垃圾扔进垃圾桶”
- “把钥匙放进托盘”
- “把药盒放在水杯旁边，不要碰倒水杯”
- 将以上任务组合成一个连续的桌面整理任务

当前仓库已经接入 Genesis `gs.amdgpu`，完成语义任务生成、A* 路径规划、
移动 Franka 双阶段路线执行、抓取、失败重试、携带、放置和实测误差记录。
下一阶段将进行多随机种子批量评测与 Policy 对比。

### 本地控制面板（新增）

现在可通过一个不依赖云端 API 的本地 Web 控制面板演示完整叙事：输入中英文
家庭任务，界面展示模拟 RGB-D 语义观测、室内语义地图、碰撞膨胀后的导航路线，
以及“感知 → 导航 → 物理抓取校验 → 放置”的可审计状态序列。

```bash
python -m radeon_home.dashboard
```

在浏览器打开 `http://127.0.0.1:8080`。当前的感知层明确是
`simulator_ground_truth_adapter`，用于先验证系统接口和演示流程；它不会伪称为
已训练的 RGB-D 检测模型。下一步会将此接口替换为 Genesis 相机真实帧、深度图和
执行结果，同时保留同一任务与事件格式。

### 云端本地 Qwen（ROCm）

云端部署使用 `Qwen/Qwen3-4B` 和本地 OpenAI 兼容接口，不使用 DashScope API 或
API Key。云镜像的 vLLM 若遇到 CUDA-only FlashAttention 依赖，会自动使用 ROCm
PyTorch 的 eager-attention 兼容服务。Qwen 只负责解释自然语言；它的输出不直接控制机器人，
所有可执行任务仍必须经过 RadeonHome 的确定性任务模式、安全约束和路径规划验证。
部署脚本见 `scripts/start_local_qwen_rocm.sh`。

## 架构

```text
自然语言指令
   ↓
任务解析与安全约束
   ↓
多步骤任务计划
   ↓
抓取候选生成 → Policy 批量评分
   ↓
Genesis / Franka 执行
   ↓
成功检测 → 失败分类 → 恢复与重新规划
```

## 本地运行

无需安装额外依赖：

```bash
cd radeon-home
python -m radeon_home.cli
```

传入自定义指令：

```bash
python -m radeon_home.cli \
  "清理桌面，把垃圾扔掉，把钥匙放进托盘，把药盒放在水杯旁边，不要碰倒水杯"
```

云端生成家庭桌面场景预览：

```bash
cd /persistent/projects/radeon-home
/opt/venv/bin/python -m radeon_home.scene \
  --output-dir outputs/scene-smoke
```

运行官方 Franka MJCF 纯物理取放并保存完整证据：

```bash
/opt/venv/bin/python -m radeon_home.mjcf_reference \
  --reference-root /persistent/projects/reference-franka \
  --output-dir outputs/official-mjcf-reference \
  --pick 014_lemon \
  --place 024_bowl
```

运行移动 MJCF 全链路实验：

```bash
/opt/venv/bin/python -m radeon_home.mjcf_mobile_pipeline \
  --reference-root /persistent/projects/reference-franka \
  --output-dir outputs/mobile-mjcf-pipeline \
  --seed 20260729 \
  --target-zone coffee_table \
  --navigation-steps 40 \
  --transport-steps 300
```

运行当前物理 MJCF 管线的 10-seed 可恢复稳定性评测（不渲染视频，
每个 trial 仍保存 JSON 和日志）：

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

`batch_summary.json` 包含端到端成功率、95% Wilson 置信区间、抓取率、
带载保持率、放置率、失败阶段计数、平均误差和单次运行时间。

2026-07-30 Radeon Cloud 正式评测完成 10/10 次端到端成功，样本成功率
100%，95% Wilson 区间为 72.25%–100%，平均放置水平误差 9.79 mm。
原始 JSON、逐次日志和严谨结果解释见
[`docs/mobile_mjcf_batch_evaluation_20260730.md`](docs/mobile_mjcf_batch_evaluation_20260730.md)。

与 Franka Fruit-Pick 上游项目的贡献边界、可拆分 PR 和许可证风险见
[`docs/upstream_contribution_assessment_20260730.md`](docs/upstream_contribution_assessment_20260730.md)。

运行五类不同尺寸、质量和摩擦参数的包装物冒烟评测：

```bash
/opt/venv/bin/python -m radeon_home.mjcf_batch_evaluation \
  --seeds 20260729 \
  --object-profiles \
    parcel_small parcel_medium parcel_wide carton_tall package_heavy \
  --reference-root /persistent/projects/reference-franka \
  --source-zone bedside_table \
  --target-zone coffee_table \
  --output-dir outputs/mobile-mjcf-multiobject-smoke
```

对失败物体运行最多两次、参数可追踪的回合级自动调整与重试：

```bash
/opt/venv/bin/python -m radeon_home.recovery_evaluation \
  --seeds 20260729 \
  --object-profiles carton_tall package_heavy \
  --reference-root /persistent/projects/reference-franka \
  --source-zone bedside_table \
  --target-zone coffee_table \
  --max-retries 2 \
  --output-dir outputs/mobile-mjcf-recovery
```

当前恢复器会根据抓取失败、运输掉落或放置失败选择不同动作，并重建相同
seed 的实验回合。它不是在同一连续场景中对已经掉落的物体现场再抓取。

最新的物理运输策略为“低位靠身姿态＋逐步滑移检测＋可伸缩物理托盘＋
垂直卸载”。原先失败的 120 g 高纸盒和 200 g 重包裹均已完成端到端任务，
标准包裹回归也保持成功。重包裹真实视频包含 5,914 个控制步、528 帧，
最终放置误差 10.15 mm。设计、失败迭代、关键帧和 66 秒完整视频见
[`docs/supported_carry_success_20260730.md`](docs/supported_carry_success_20260730.md)。

2026-07-31 的最终多物体稳定性评测共保留 17 次真实物理仿真：15 次成功，
样本成功率 88.24%，95% Wilson 区间为 65.66%–96.71%。小件、标准件、宽件
和 200 g 重包裹均为 3/3；120 g 高纸盒为 3/5，两次失败均发生在目标端从
托盘卸载时。报告不将 3/3 宣称为普遍 100% 鲁棒性。完整试验表、原始 JSON
和日志见
[`docs/final_multiobject_stability_20260731.md`](docs/final_multiobject_stability_20260731.md)。

运行任务级约束模式批量对照：

```bash
/opt/venv/bin/python -m radeon_home.batch_evaluation \
  --seeds 20260729 20260730 20260731 \
  --grasp-latch \
  --output-dir outputs/mobile-batch
```

生成中英双语评测报告：

```bash
python -m radeon_home.evaluation_report \
  --physical results/mobile_batch_3_summary.json \
  --latch results/mobile_batch_3_latch_summary.json \
  --output-json results/evaluation_comparison.json \
  --output-markdown docs/evaluation_report_bilingual.md
```

运行测试：

```bash
python -m pytest
```

## Policy 说明

第一版 `HeuristicGraspPolicy` 是可解释的基线 Policy：它根据抓取点偏移、
夹爪偏航角、障碍物间距和历史失败次数对候选动作评分。后续将用 Genesis
自动生成的成功/失败数据训练 `LearnedGraspPolicy`，并保持相同接口，以便
进行规则 Policy 与学习 Policy 的公平对比。

## 路线图

- [x] 自然语言任务解析
- [x] 多步骤计划与安全约束
- [x] 抓取候选和基线 Policy
- [x] 失败分类与恢复决策
- [x] Genesis 家庭桌面场景
- [x] A* 室内路径规划
- [x] 6×6 米语义空间与底盘半径障碍膨胀
- [x] 随机取物—送达双阶段任务规划
- [x] 官方移动 Franka 底盘停靠
- [x] 6×6 米 Genesis 双阶段路线执行
- [x] 移动 Franka 逆运动学抓取与抬升检测
- [x] Franka 多步骤执行闭环
- [x] 3 个随机任务端到端基线评测
- [x] 官方 Franka MJCF 纯物理取放基线
- [x] 导航停靠位姿到 MJCF 操作坐标的集成
- [x] 单场景导航—纯物理抓取—运输—放置 MVP
- [ ] 4 米以上光滑物体长距离搬运
- [ ] AMD GPU 批量 Policy 评分
- [ ] 失败驱动数据飞轮
- [ ] 100+ 随机场景评测
- [ ] 双语演示视频与技术报告
