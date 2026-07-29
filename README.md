# RadeonHome

**面向家庭桌面的语言引导、多步骤机械臂操作与失败恢复系统**

RadeonHome 是 RadeonSort 的独立后续项目。它不再根据预设类别做固定分拣，
而是把自然语言指令转换为带安全约束的操作计划，通过抓取候选 Policy 选择
动作，并在抓空、滑落、障碍物或目标移动时重新规划。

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

## 第一阶段范围

首个场景包含垃圾、钥匙、药盒、水杯、托盘与垃圾桶，支持：

- “把垃圾扔进垃圾桶”
- “把钥匙放进托盘”
- “把药盒放在水杯旁边，不要碰倒水杯”
- 将以上任务组合成一个连续的桌面整理任务

当前仓库已经接入 Genesis `gs.amdgpu`，完成语义任务生成、A* 路径规划、
移动 Franka 双阶段路线执行、抓取、失败重试、携带、放置和实测误差记录。
下一阶段将进行多随机种子批量评测与 Policy 对比。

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
- [ ] AMD GPU 批量 Policy 评分
- [ ] 失败驱动数据飞轮
- [ ] 100+ 随机场景评测
- [ ] 双语演示视频与技术报告
