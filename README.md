# RadeonHome

**Failure-Aware Mobile Manipulation on AMD Radeon GPUs and ROCm**

| Submission field | Value |
| --- | --- |
| Competition | AMD AI DevMaster Hackathon 2026 |
| Track | Track 3 - Physical AI Challenge |
| Applicant | Wang Suhu (王苏湖) |
| Application | RadeonHome |
| Platform | Radeon Cloud, one AMD Radeon `gfx1100` GPU, ROCm/HIP 7.2 |
| Scope | Genesis simulation; no real-robot or sim-to-real claim |

RadeonHome accepts a household transport instruction, plans a collision-aware
room route, docks a planar mobile base, physically grasps an object with the
official Franka MJCF collision model, carries it to a semantic destination,
and verifies placement. It records RGB, metric depth, contact, controller,
video, and machine-readable result evidence from the same Genesis run.

## Submission deliverables

| Official Track 3 requirement | Deliverable |
| --- | --- |
| Technical report | [PDF](output/pdf/RadeonHome_Technical_Report_20260802.pdf) and [Markdown source](docs/TECHNICAL_REPORT.md) |
| Project source code | This dedicated repository |
| Reproducibility README | This document |
| 3-5 minute demonstration | [4:17 English-narrated video with English/Chinese captions](output/video/RadeonHome_Track3_Demo_20260802.mp4) |
| Supplementary evidence | [ROCm benchmark](docs/final_rocm_benchmark_20260802.md), [multi-object evaluation](docs/final_multiobject_stability_20260731.md), and [matched ablation](docs/ablation_20260802.md) |

Video provenance, encoding details, checksum, and storyboard are documented in
[DEMO_VIDEO.md](docs/DEMO_VIDEO.md).

## Judge quick path

1. Watch the [4:17 complete-workflow video](output/video/RadeonHome_Track3_Demo_20260802.mp4).
2. Read the verified-result and limitation tables below.
3. Open the [three-page technical report](output/pdf/RadeonHome_Technical_Report_20260802.pdf).
4. Inspect the retained successful and failed JSON under `results/` and
   `docs/experiments/`.
5. Reproduce one end-to-end physical-contact run with the command in
   [Quick reproduction](#quick-reproduction).

## Verified results

### Robot capability

| Evaluation | Result | Evidence boundary |
| --- | ---: | --- |
| Multi-object physical-contact tasks | 15/17 (88.24%) | Five controlled box-like profiles, 25-200 g |
| 95% Wilson interval | 65.66%-96.71% | Sample uncertainty is retained |
| Mean successful placement error | 11.48 mm | Horizontal error, successful trials only |
| Latest dashboard run | Success | Grasp, retention, and placement all passed |
| Latest placement error | 16.27 mm | Seed `20260707`, `trash` to `trash_bin` |

The two multi-object failures are retained tall-carton unloading failures. A
separate matched heavy-package ablation found that lifted gripper-only carry
passed 2/2 trials, while support-tray carry passed 0/2 both with and without
slip monitoring. This negative result localizes the current support branch's
bottleneck to unloading; RadeonHome does not claim that the tray is currently
better.

### AMD Radeon and ROCm

The final benchmark runs the same successful physical task with video disabled
and enabled. `rocm-smi` was sampled every 0.5 seconds while the local Qwen
service remained resident.

| Metric | Video off | Video on |
| --- | ---: | ---: |
| End-to-end wall time | 71.36 s | 94.74 s |
| Control steps | 3,541 | 3,541 |
| Control throughput | 49.62 steps/s | 37.38 steps/s |
| Recorded frames | 0 | 331 |
| Mean / peak GPU utilization | 49.33% / 95% | 35.09% / 65% |
| Peak VRAM used | 8,861.34 MiB | 9,309.69 MiB |
| Mean / peak power | 29.76 / 45 W | 54.43 / 78 W |
| Physical outcome | Success | Success |

Raw telemetry and physical results are committed under
[`results/final_rocm_benchmark_20260802/`](results/final_rocm_benchmark_20260802/).

## System architecture

![RadeonHome architecture](docs/architecture_overview.svg)

```text
Natural-language instruction
          |
          v
Local Qwen3-4B explanation (non-executable)
          |
          v
Validated task schema and safety constraints
          |
          v
A* room planner -> semantic docking transform
          |
          v
Genesis mobile Franka physical controller on AMD Radeon / ROCm
          |
          v
Contact + slip + placement verification
          |
          v
RGB + metric depth + MP4 + JSON + ROCm telemetry
```

The language model never sends joint commands. A deterministic task schema,
planner, and physical controller remain the execution boundary.

## Technical contributions

1. **Room-to-MJCF coordinate bridge.** Semantic docking poses are transformed
   into the official Franka MJCF world frame with generated planar root joints.
2. **Physical-contact success criteria.** Claims require bilateral finger
   contact, measured lift, payload retention, and verified containment. No
   weld, latch, teleport, or programmatic payload attachment is used.
3. **Failure-aware transport.** Hand-relative drift checkpoints, stationary
   regrip, and explicit failure reasons make transport auditable.
4. **Task-consistent evidence.** Live RGB, depth, MP4, contact measurements,
   and JSON are generated by the same continuous simulator execution.
5. **Honest matched ablation.** Failed support-tray variants and wide
   confidence intervals are retained instead of being removed from results.

## Dataset and evaluation inputs

No proprietary training dataset is used. The final submitted controller is a
deterministic, failure-aware physical controller rather than a learned policy.
Genesis generates the evaluation scenes, seeded initial poses, package
geometry, mass, friction, RGB, metric depth, contacts, and outcome data.

The local `Qwen/Qwen3-4B` model is used only for natural-language explanation.
Its output is validated before a deterministic task object is created.

## Verified environment and dependencies

The following versions were measured on the final Radeon Cloud instance:

| Component | Verified version |
| --- | --- |
| Operating system | Ubuntu 24.04 LTS |
| Python | 3.12.3 (`/opt/venv/bin/python`) |
| AMD GPU architecture | `gfx1100`, 48 GiB VRAM |
| ROCm / HIP | `7.2.53211-e1a6bc5663` |
| AMD GPU driver | `6.16.13` |
| PyTorch | `2.9.1+gitff65f5b` ROCm build |
| Genesis | `1.3.0` |
| NumPy | `2.1.2` |
| Transformers | `4.57.6` |
| FastAPI | `0.135.1` |
| Uvicorn | `0.42.0` |
| pytest | `9.0.2` |
| Local language model | `Qwen/Qwen3-4B` |

### Required external asset

RadeonHome reuses the official Track 3 Franka starter asset from:

```text
https://github.com/wangxunx/franka_fruit_pick_demo
tested commit: 64ae838
```

The expected Cloud path is `/persistent/projects/reference-franka`. The
provenance and contribution boundary are documented in
[upstream_contribution_assessment_20260730.md](docs/upstream_contribution_assessment_20260730.md).

## Environment setup

The recommended path is the AMD Radeon Cloud image used by the hackathon,
because it already provides the compatible ROCm PyTorch and Genesis runtime.

```bash
# Persistent project directory on Radeon Cloud
mkdir -p /persistent/projects
cd /persistent/projects

git clone https://github.com/520lake/RadeonHome.git radeon-home
git clone https://github.com/wangxunx/franka_fruit_pick_demo.git reference-franka

cd reference-franka
git checkout 64ae838

cd /persistent/projects/radeon-home
/opt/venv/bin/python -m pip install -e .
```

Verify the GPU runtime before executing experiments:

```bash
rocm-smi --showproductname --showdriverversion --showmeminfo vram

/opt/venv/bin/python - <<'PY'
import genesis as gs
import torch

print("PyTorch:", torch.__version__)
print("HIP:", torch.version.hip)
print("GPU available:", torch.cuda.is_available())
print("GPU:", torch.cuda.get_device_name(0))
print("Genesis:", gs.__version__)
PY
```

If these versions are not already present, use the official Radeon Cloud image
and Track 3 starter installation instructions. Do not replace the ROCm PyTorch
build with a CUDA wheel.

## Quick reproduction

Run one complete navigation, physical grasp, loaded transport, and placement
task:

```bash
cd /persistent/projects/radeon-home

/opt/venv/bin/python -m radeon_home.mjcf_mobile_pipeline \
  --reference-root /persistent/projects/reference-franka \
  --output-dir outputs/reproduction-trash \
  --seed 20260707 \
  --object-profile parcel_small \
  --carry-mode lifted \
  --navigation-steps 25 \
  --transport-steps 80
```

Expected output:

```text
outputs/reproduction-trash/
|- mobile_mjcf_pipeline_result.json
|- artifact_manifest.json
|- mobile_mjcf_pipeline.mp4
|- 00_start.png ... 08_released_and_settled.png
|- 00_start_depth.npy ... 08_released_and_settled_depth.npy
`- 00_start_depth.png ... 08_released_and_settled_depth.png
```

Verify the structured result:

```bash
/opt/venv/bin/python - <<'PY'
import json
from pathlib import Path

path = Path("outputs/reproduction-trash/mobile_mjcf_pipeline_result.json")
result = json.loads(path.read_text())
for key in (
    "grasp_success",
    "payload_lost_during_transport",
    "place_success",
    "transport_success",
):
    print(f"{key}: {result[key]}")
assert result["transport_success"] is True
PY
```

`transport_success=true` is written only after grasp, payload retention, and
placement checks all pass.

## Local Qwen and live dashboard

Model weights are cached under `/persistent/models` by default.

```bash
# Terminal A: local Qwen service
cd /persistent/projects/radeon-home
./scripts/start_local_qwen_rocm.sh

# Terminal B: local-only control dashboard
/opt/venv/bin/python -m radeon_home.dashboard \
  --host 127.0.0.1 \
  --port 8080
```

From the evaluator's local computer:

```bash
ssh -N -L 8080:127.0.0.1:8080 \
  root@YOUR_RADEON_CLOUD_HOST \
  -p YOUR_SSH_PORT
```

Open `http://127.0.0.1:8080`. The dashboard can preview the validated route,
start one physical experiment at a time, display live Genesis RGB/depth, and
link the resulting MP4 and JSON.

## Reproduce evaluation and tests

### Unit and regression tests

```bash
cd /persistent/projects/radeon-home
/opt/venv/bin/python -m pytest -q
```

Final Cloud validation: **31 passed**.

### Matched carry/slip ablation

The script uses the same heavy package, seeds, navigation steps, and transport
steps for all three conditions:

```bash
cd /persistent/projects/radeon-home
./scripts/run_ablation_cloud.sh
```

It compares lifted carry, support carry with slip monitoring, and support carry
with monitoring disabled. See [ablation_20260802.md](docs/ablation_20260802.md)
for the result and statistical boundary.

## Repository layout

```text
radeon_home/       Core planning, language, control, telemetry, and evaluation
scripts/           Cloud launch, ablation, report, and video build scripts
tests/             Unit and regression tests
docs/              Technical documentation and retained experiment evidence
results/           Machine-readable benchmark and ablation outputs
output/pdf/        Final technical-report PDF
output/video/      Final 4:17 demonstration video
```

## Limitations and claim boundaries

- This is a Genesis simulation project; no real-robot validation is claimed.
- Semantic object locations currently use a simulator-ground-truth adapter,
  not a learned RGB-D detector.
- The mobile base is planar position-controlled. Collision safety uses an
  inflated navigation grid; this is not a wheel-dynamics sim-to-real claim.
- The current evaluation covers controlled box-like objects, not arbitrary
  household geometry.
- Tall-carton unloading succeeded in 3/5 retained trials.
- The collision support branch failed the matched heavy-package ablation and
  remains experimental.
- Two-seed and three-seed groups are engineering repeatability evidence, not
  proof of universal success.
- A portable Docker image is preferable under the official rules but is not
  claimed because it has not been verified on Radeon Cloud.

## Team contribution

**Wang Suhu (王苏湖)** - application direction, system integration, Radeon Cloud
experiments, evaluation, documentation, and submission. AI-assisted
implementation was reviewed through committed tests and recorded experiments.

## Submission links

- [Technical report PDF](output/pdf/RadeonHome_Technical_Report_20260802.pdf)
- [Technical report source](docs/TECHNICAL_REPORT.md)
- [Final demonstration video](output/video/RadeonHome_Track3_Demo_20260802.mp4)
- [Video provenance and storyboard](docs/DEMO_VIDEO.md)
- [ROCm benchmark](docs/final_rocm_benchmark_20260802.md)
- [Multi-object physical evaluation](docs/final_multiobject_stability_20260731.md)
- [Matched ablation](docs/ablation_20260802.md)
- [Submission completion status](docs/SUBMISSION_STATUS.md)

The official pull-request title is:

```text
Track 3, Wang Suhu (王苏湖), RadeonHome
```
