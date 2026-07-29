# RadeonHome

**面向家庭桌面的语言引导、多步骤机械臂操作与失败恢复系统**

RadeonHome 是 RadeonSort 的独立后续项目。它不再根据预设类别做固定分拣，
而是把自然语言指令转换为带安全约束的操作计划，通过抓取候选 Policy 选择
动作，并在抓空、滑落、障碍物或目标移动时重新规划。

![RadeonHome Genesis household scene](docs/household_scene.png)

## 第一阶段范围

首个场景包含垃圾、钥匙、药盒、水杯、托盘与垃圾桶，支持：

- “把垃圾扔进垃圾桶”
- “把钥匙放进托盘”
- “把药盒放在水杯旁边，不要碰倒水杯”
- 将以上任务组合成一个连续的桌面整理任务

当前仓库已实现不依赖仿真器的任务规划与 Policy 接口，可以先在本地测试，
下一阶段接入 Genesis `gs.amdgpu` 场景。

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
- [ ] Franka 多步骤执行闭环
- [ ] AMD GPU 批量 Policy 评分
- [ ] 失败驱动数据飞轮
- [ ] 100+ 随机场景评测
- [ ] 双语演示视频与技术报告
