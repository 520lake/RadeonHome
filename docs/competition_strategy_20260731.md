# RadeonHome Track 3 Competition Strategy

Updated: 2026-07-31

This document compares the public Track 3 pull requests visible in
`AMD-DEV-CONTEST/Radeon-hackathon-2026-07` on the date above. It is an internal
strategy assessment, not an AMD judging result. Score ranges are estimates
based only on public evidence and the published 30/20/20/20/10 rubric.

## 1. Official requirements

Track 3 is scored on:

| Dimension | Points | What the submission must prove |
| --- | ---: | --- |
| Robot capability | 30 | Stable completion of a meaningful physical-AI task |
| AMD Radeon and ROCm | 20 | Key simulation, training, and/or inference stages actually run on Radeon/ROCm |
| Innovation | 20 | Original system or application design, ideally with a baseline and ablation |
| Application value | 20 | Clear relationship to a real industry or daily-life need |
| Upstream contribution | 10 | Reusable contribution to an upstream open-source project, especially AMD support |

Required deliverables are a technical report, a dedicated source repository,
a detailed reproducibility README, and a 3-5 minute workflow video. A Docker
image is recommended.

## 2. Public Track 3 field

### Competitive comparison

| PR | Project | Public strengths | Public weaknesses or judging risk | Threat |
| --- | --- | --- | --- | --- |
| [#49](https://github.com/AMD-DEV-CONTEST/Radeon-hackathon-2026-07/pull/49) | Chaal | End-to-end PPO training from scratch; 4,096 parallel Go2 robots; 49.2M steps in 8m41s; strong scaling study; out-of-distribution payload, friction, and push tests; real Genesis upstream PR | Legged velocity tracking is a familiar benchmark; no real robot; application story is less specific than warehouse or household manipulation | Very high; current benchmark for AMD evidence and upstream work |
| [#39](https://github.com/AMD-DEV-CONTEST/Radeon-hackathon-2026-07/pull/39) | GuardianSim | Original counterfactual safety layer; 30 scenarios and 4,608 candidate-world pairs; excellent GPU scaling and utilization evidence; interactive evidence site; careful claims | Bounded candidate set and sampled safety proxies; non-real-time; no real robot; upstream contribution is not prominent in the PR | Very high; current benchmark for innovation and evidence design |
| [#28](https://github.com/AMD-DEV-CONTEST/Radeon-hackathon-2026-07/pull/28) | G1D Organize Table | Real Unitree G1-D manipulation; OpenPI pi0.5 VLA; direct household application; real-robot story is visually strong | Expensive hardware makes reproduction difficult; checkpoint is external; public instructions include local NVIDIA dependencies; AMD appears mainly on the policy-server path; official PR does not visibly include a final PDF | High if the video and real-robot evidence are convincing |
| [#45](https://github.com/AMD-DEV-CONTEST/Radeon-hackathon-2026-07/pull/45) | Franka Multi-Fruit Sorting via SmolVLA | Complete VLA data-record/train/evaluate story; ROCm training; Dockerfile, PDF and four-minute video; open LeRobot ROCm issue | Only 2/2 evaluation episodes; resembles the official fruit-grasp workshop; PR cites training/evaluation logs that are not visible in its submitted file list; fixed-base task | Medium-high; strong learning narrative, weaker statistical evidence |
| [#11](https://github.com/AMD-DEV-CONTEST/Radeon-hackathon-2026-07/pull/11) | NaviSense AI | Polished product, live demo and containers; local Whisper and Qwen inference; maritime training has clear real value; reusable MuJoCo ship model | Robotic capability is a 3-DOF ship response driven by language validation, not a difficult contact or learning task; GPU mainly serves STT/LLM rather than physics/control | Medium-high; strong application and presentation |
| [#13](https://github.com/AMD-DEV-CONTEST/Radeon-hackathon-2026-07/pull/13) | 1bit.systems Physical AI | Technically ambitious low-level inference engine; custom kernels; largest existing source-repository visibility among current Track 3 entries | NPU is the headline hardware; submitted report does not show a measured robot task completion loop; hardware claims span devices beyond the contest W7900 environment | Medium; strong systems engineering but weak Track 3 task evidence |
| [#24](https://github.com/AMD-DEV-CONTEST/Radeon-hackathon-2026-07/pull/24) | VisionPilot | Large released vision dataset; 2,110 FPS MIGraphX inference; aviation application; held-out perception metrics | PR is closed; humanoid cockpit execution and vision model appear loosely coupled; no visible upstream contribution in the PR summary | Not currently active, but useful presentation reference |
| [#44](https://github.com/AMD-DEV-CONTEST/Radeon-hackathon-2026-07/pull/44) | RadeonSort | 30 randomized trials; 29/30 final success after recovery; polished 8-page report; 4m15s bilingual release video; failure is shown, not hidden | Fixed-base sorting is close to the starter task; object class comes from configuration; no learned policy; limited Radeon utilization/performance measurements; no upstream issue or PR; no Dockerfile or repository license | Good complete submission, but unlikely top three without a major differentiator |

Repository stars are not a judging criterion and most dedicated repositories,
including Chaal, GuardianSim, RadeonSort, and RadeonHome, currently have zero
stars. Stars should not drive project selection.

## 3. Approximate competitive bands

These are conservative internal estimates, not official scores.

| Project | Capability /30 | AMD /20 | Innovation /20 | Value /20 | Upstream /10 | Estimated band |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Chaal | 28-30 | 19-20 | 17-19 | 15-18 | 8-10 | 87-97 |
| GuardianSim | 27-30 | 19-20 | 18-20 | 16-19 | 0-5 | 80-94 |
| G1D Organize Table | 25-30 | 14-19 | 17-20 | 19-20 | 2-7 | 77-96 |
| Franka Multi-Fruit SmolVLA | 18-24 | 17-20 | 14-18 | 16-19 | 4-7 | 69-88 |
| NaviSense AI | 18-24 | 17-20 | 16-19 | 18-20 | 5-8 | 74-91 |
| 1bit.systems | 10-20 | 12-18 | 18-20 | 13-18 | 2-7 | 55-83 |
| RadeonSort | 23-27 | 11-15 | 12-16 | 16-19 | 0-2 | 62-79 |
| RadeonHome today, if submitted as-is | 24-28 | 12-16 | 15-18 | 17-20 | 0-2 | 68-84 |

RadeonHome can plausibly enter an **86-94** band if it closes the concrete gaps
below. That would make it competitive for a top-three result; it cannot
guarantee one.

## 4. RadeonSort retrospective

### What the first submission did well

- It delivered every mandatory format: dedicated source repository, English
  report, reproduction instructions, and a correctly sized bilingual video.
- The 30-trial evaluation is much stronger than a single successful demo.
- Recovery improved the observed result from 86.67% first-attempt success to
  96.67% final success.
- Its report is visually clean, consistent, readable, and free of clipping or
  broken tables.
- It clearly states that task classes are configured and that no learned model
  is being claimed.

### Why it is unlikely to be a top-three submission

1. The task is still fixed-base fruit sorting, close to the official workshop
   baseline and to the SmolVLA fruit-sorting entry.
2. Classification is supplied by the task configuration rather than perceived
   from an image.
3. The recovery controller changes hand-written parameters; there is no
   learned policy or formal ablation against a matched baseline.
4. The report records ROCm, GPU identity, and available memory, but not mean
   utilization, peak allocated VRAM, power, throughput, or an optimization
   comparison.
5. The local compatibility patch was never offered upstream, so it earns
   little or no credit in the 10-point upstream category.
6. The source repository has no visible license or Dockerfile.
7. The official PR is a thin four-file pointer package. This is valid, but less
   self-contained than the strongest entries.

RadeonSort should remain submitted as the stable first project. RadeonHome
should be a separate second entry only after confirming with the organizer that
multiple entries by one participant in the same track are allowed.

## 5. RadeonHome's defensible differentiator

### One-sentence pitch

> RadeonHome is a failure-aware mobile manipulation system that navigates from
> arbitrary room positions, physically grasps different household packages
> with the official Franka fingertip collisions, transports them across the
> room, detects payload loss, and reports statistically reproducible outcomes
> on a single AMD Radeon GPU.

### Why it is different

- **Mobile plus manipulation:** none of the active Track 3 submissions publicly
  combines arbitrary-start room navigation with long-distance physical-contact
  Franka transport.
- **Contact is real:** the final result does not teleport, weld, latch, or
  programmatically attach the object.
- **Failure-aware engineering:** failed gripper geometry, long-distance slip,
  over-preload, tray interference, and unload loss are preserved and used to
  redesign the controller.
- **Broad controlled payload range:** five box-like profiles span 25-200 g and
  different dimensions and friction values.
- **Evidence over cherry-picking:** 15/17 full trials succeeded; the report
  gives a 95% Wilson interval and retains both failed runs.
- **Practical recovery mechanism:** continuous hand-relative slip monitoring,
  stationary regrip, low body-centred carry, and retractable collision-based
  support address a real mobile-manipulation failure mode.

### Ready-to-use Chinese highlight copy

> RadeonHome 不是一次预设轨迹的成功动画，而是一套运行在单张 AMD Radeon
> GPU 上的房间级移动操作系统。机器人从不同随机起点规划路线，停靠到物体
> 附近，使用官方 Franka 指垫碰撞模型完成物理抓取，再通过连续滑移检测、
> 停车重新夹紧和可伸缩物理托盘将不同重量物品送达目标位置。最终评测覆盖
> 5 类、17 次完整任务，15 次成功；两个失败均被保留并定位到高纸盒卸载阶段。

## 6. What is still missing

### P0 - Eligibility and deliverables

- [ ] Confirm whether one participant may submit RadeonSort and RadeonHome as
  two separate Track 3 entries.
- [ ] Create a separate official submission PR and folder for RadeonHome.
- [ ] Produce an English technical-report PDF.
- [ ] Produce one 3-5 minute final bilingual video.
- [ ] Make the top-level README English-first, with Chinese as a second section.
- [ ] Add a Dockerfile or an exact Radeon Cloud bootstrap path.
- [ ] Add a clear repository license and third-party asset/license table.
- [ ] Pin a final release tag and publish checksums.

### P0 - Capability

- [ ] Replace one-shot tall-carton tray unload with incremental unload:
  small vertical steps, bilateral-contact checks, pre-loss stop, and stationary
  regrip.
- [ ] Rerun only the two failed tall-carton seeds first.
- [ ] If both pass, run at least three unseen tall-carton seeds; do not rerun
  stable categories without a reason.
- [ ] Demonstrate one complete instruction-to-plan-to-navigation-to-grasp-to-
  delivery workflow in the final video.

### P0 - AMD evidence

- [ ] Collect `rocm-smi` telemetry on the **final physical MJCF pipeline**.
  Existing 50.24% utilization evidence is from the disclosed
  `verified_latch` benchmark and must not be reused as final physical-pipeline
  performance.
- [ ] Report wall time, mean/peak GPU utilization, peak VRAM, mean/peak power,
  control steps per second, and video-on versus no-video runtime.
- [ ] Record the exact W7900, `gfx1100`, ROCm, HIP, PyTorch, Genesis, driver,
  and container versions.
- [ ] Explain the measured bottleneck instead of listing hardware only.

### P0 - Innovation evidence

- [ ] Run a matched ablation on tall and heavy objects:
  gripper-only lifted carry versus supported body-centred carry.
- [ ] Run a second ablation with continuous slip monitoring disabled/enabled,
  or explain why no slip event is triggered under supported carry.
- [ ] Use identical seeds and report raw results, not selected videos.
- [ ] Distinguish the heuristic policy, recovery state machine, and physical
  mechanism. Do not call the heuristic controller a learned policy.

### P0 - Upstream contribution

- [ ] Ask the `franka_fruit_pick_demo` maintainer to clarify licensing and
  whether a generic evaluation contribution is welcome.
- [ ] Offer a small upstream PR containing structured outcome metrics,
  resumable multi-seed evaluation, Wilson intervals, and `--no-video`.
- [ ] Keep the room scenario and competition-specific UI out of that PR.
- [ ] If the maintainer declines, preserve the public issue and response as
  evidence; do not claim a local patch as upstream contribution.

## 7. Recommended final video structure

Target: 3m30s-4m15s.

| Time | Content | Evidence |
| --- | --- | --- |
| 0:00-0:20 | Household need and one-sentence claim | Room overview and five objects |
| 0:20-0:45 | Architecture | instruction -> plan -> A* -> Franka -> slip/recovery -> metrics |
| 0:45-1:10 | AMD/ROCm proof | terminal versions, `rocm-smi`, live utilization |
| 1:10-2:15 | One uninterrupted real run | arbitrary start, dock, physical grasp, carry, unload, place |
| 2:15-2:45 | Multi-object montage | small, medium, wide, tall, heavy |
| 2:45-3:15 | Failure and redesign | slip/drop -> detector -> low carry/tray -> result |
| 3:15-3:40 | Ablation and statistics | baseline vs final, 15/17 and confidence interval |
| 3:40-4:00 | Limits, real-world bridge, upstream contribution | honest boundary and next step |

The video must show only experiment-rendered footage as robot evidence. Slides
and overlays may explain it, but must not imply that an animation is a trial.

## 8. Execution order to maximize score per GPU hour

1. Implement incremental, contact-verified tall-object unload.
2. Rerun the two known failed seeds.
3. Run the two matched ablations on only tall and heavy objects.
4. Collect final-pipeline ROCm telemetry during those runs.
5. Prepare and submit the small upstream evaluation PR.
6. Freeze a release, then generate the report, video, poster, checksums, and
   official submission PR from the frozen evidence.

This order improves capability, AMD evidence, innovation, and upstream scoring
using the same small set of cloud runs.
