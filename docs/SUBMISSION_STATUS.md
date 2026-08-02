# Submission Progress and Remaining Work

Last updated: 2026-08-02

## Completed and retained

- [x] Dedicated RadeonHome repository and English submission entry points.
- [x] Genesis mobile Franka room navigation, physical grasp, transport, and
  placement pipeline.
- [x] Local Qwen3-4B running on Radeon Cloud; it is restricted to
  non-executable task interpretation.
- [x] Dashboard with live Genesis RGB/depth previews and result-linked MP4.
- [x] Raw contact, slip, placement, RGB, depth, video, and JSON artifacts.
- [x] Final physical video-on/off ROCm telemetry benchmark, including source
  data committed under `results/final_rocm_benchmark_20260802/`.
- [x] Baseline tests passed on Radeon Cloud (30 tests in the available shard).

## In progress

- [ ] Three-condition ablation: gripper-only, support tray + slip monitoring,
  and support tray with slip monitoring disabled. Each condition uses two
  matched seeds and the same heavy package profile.

## Required before official final PR

- [ ] Convert the technical report to final PDF and add an architecture figure.
- [ ] Record/edit a 3–5 minute English demonstration video: cloud launch,
  local Qwen/dashboard, live RGB/depth, physical run, ROCm telemetry, and an
  honest failure/limitation segment.
- [ ] Add final video and PDF links to this repository (avoid committing large
  editable source footage if GitHub limits are exceeded).
- [ ] Create the English official PR in the AMD contest fork with title:
  `Track 3, Wang Xunx, RadeonHome`.

## Valuable improvements if time permits

- [ ] Replace simulator-ground-truth semantic locations with a learned local
  RGB-D detector.
- [ ] Extend dashboard physical execution from one task to a continuous
  multi-object sequence.
- [ ] Improve tall-carton unloading; retained failures currently occur there.
- [ ] Build and verify a portable Docker image. This is preferable in the
  official requirements but not claimed complete until tested on Radeon Cloud.

## Submission decision rule

The project is ready to open a **draft** official PR now, because the source,
reproduction instructions, technical report, and real evidence are present.
It is ready to mark the PR final after the ablation table, final PDF, and
3–5 minute video are linked and verified.
