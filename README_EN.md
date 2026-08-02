# RadeonHome — AMD Radeon / ROCm Track 3 Submission

RadeonHome is a failure-aware mobile-manipulation system for household
transport tasks in Genesis on AMD Radeon GPUs. A planar mobile base navigates
through a 6×6 m room, an official Franka MJCF arm physically grasps a package,
and the robot carries and releases it at a requested destination.

This repository contains the source code, reproducibility instructions, raw
structured results, videos, and evaluation disclosures for the project.

**Final demo:** [watch the 4:17 English-narrated, bilingual-captioned Track 3
video](output/video/RadeonHome_Track3_Demo_20260802.mp4).

## Demonstrated capabilities

- Natural-language task interpretation with a local `Qwen/Qwen3-4B` service;
  the model never sends direct joint commands.
- A* navigation with an inflated safety grid, mobile docking, physical Franka
  fingertip contact, placement verification, slip detection, and regrip logic.
- Real Genesis RGB, metric depth arrays, live dashboard previews, MP4 video,
  contact measurements, and per-run JSON from the *same* continuous simulator
  run.
- Five controlled package profiles (25–200 g). The retained multi-object
  physical-contact result is 15/17 successes; both failures are tall-carton
  unloading failures and are retained in the repository.

See the [technical report](docs/TECHNICAL_REPORT.md) for scope and limitations.

## AMD Radeon / ROCm environment

The reference evaluation was run on Radeon Cloud with ROCm 7.2, HIP PyTorch
7.2, Genesis 1.3.0, and one Radeon GPU (`gfx1100`). The final physical pipeline
benchmark, including raw `rocm-smi` samples and a video-on/off comparison, is
available in [this report](docs/final_rocm_benchmark_20260802.md).

The controlled heavy-package carry/slip ablation is available in
[the matched ablation report](docs/ablation_20260802.md). It retains the
negative result: the current support-tray unloading branch failed both matched
seeds, while suspended gripper-only carry passed both.

The project relies on the official upstream Franka fruit-pick assets at a
separate local path. Their provenance and contribution boundary are described
in [the upstream assessment](docs/upstream_contribution_assessment_20260730.md).

## Reproduction on Radeon Cloud

### 1. Obtain the code and upstream reference assets

```bash
git clone https://github.com/520lake/RadeonHome.git
cd RadeonHome
# Follow the AMD Track 3 starter instructions to obtain the reference project.
# Expected location in the evaluation environment:
# /persistent/projects/reference-franka
```

Use the Radeon Cloud image containing ROCm, PyTorch, Genesis, and the Track 3
reference dependencies. The cloud commands below use `/opt/venv/bin/python`.

### 2. Run one physical end-to-end task

```bash
/opt/venv/bin/python -m radeon_home.mjcf_mobile_pipeline \
  --reference-root /persistent/projects/reference-franka \
  --output-dir outputs/reproduction-trash \
  --seed 20260707 \
  --object-profile parcel_small \
  --carry-mode lifted \
  --navigation-steps 25 \
  --transport-steps 80
```

The output directory contains `mobile_mjcf_pipeline_result.json`, an artifact
manifest, an MP4, RGB key frames, raw depth `.npy` arrays, and depth PNGs.
`transport_success=true` is only written after physical grasp, retention, and
placement checks all pass.

### 3. Run the local dashboard and local Qwen

```bash
# Terminal A: local Qwen service (weights are cached under /persistent/models)
./scripts/start_local_qwen_rocm.sh

# Terminal B: dashboard
/opt/venv/bin/python -m radeon_home.dashboard --host 127.0.0.1 --port 8080
```

From a local computer, use an SSH tunnel and open `http://127.0.0.1:8080`:

```bash
ssh -N -L 8080:127.0.0.1:8080 root@YOUR_CLOUD_HOST -p YOUR_SSH_PORT
```

The dashboard's real-execution button runs one supported physical task at a
time and displays live Genesis RGB/depth previews, then the resulting video.

### 4. Run tests

```bash
/opt/venv/bin/python -m pytest -q
```

## Important disclosures

- The mobile base is planar position-controlled. Collision safety for its
  footprint is enforced through the inflated navigation grid; it is not a
  wheel-dynamics transfer claim.
- Current semantic object locations use a simulator ground-truth adapter. RGB
  and depth frames are real Genesis renders, but a learned RGB-D detector is
  future work.
- Qwen provides a non-executable task explanation. A deterministic schema,
  safety constraints, and the planner remain the action boundary.

## Project materials

- [Technical Report](docs/TECHNICAL_REPORT.md)
- [Technical Report PDF](output/pdf/RadeonHome_Technical_Report_20260802.pdf)
- [Final 4:17 Demo Video](output/video/RadeonHome_Track3_Demo_20260802.mp4)
- [Demo video provenance and storyboard](docs/DEMO_VIDEO.md)
- [Progress / remaining work](docs/SUBMISSION_STATUS.md)
- [ROCm benchmark](docs/final_rocm_benchmark_20260802.md)
- [Matched carry/slip ablation](docs/ablation_20260802.md)
- [Multi-object physical stability evidence](docs/final_multiobject_stability_20260731.md)
- [Competition strategy and public baseline comparison](docs/competition_strategy_20260731.md)
