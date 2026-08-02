# Submission Progress and Remaining Work

Last updated: 2026-08-02

## Completed and retained

- [x] Dedicated RadeonHome repository and English submission entry points.
- [x] Genesis mobile Franka room navigation, physical grasp, transport, and
  placement pipeline.
- [x] Local Qwen3-4B running on Radeon Cloud; its constrained semantic JSON
  plan is allow-list validated before deterministic planning and execution.
- [x] Dashboard with live Genesis RGB/depth previews and result-linked MP4.
- [x] Raw contact, slip, placement, RGB, depth, video, and JSON artifacts.
- [x] Final physical video-on/off ROCm telemetry benchmark, including source
  data committed under `results/final_rocm_benchmark_20260802/`.
- [x] Full local regression suite passed (46 tests), including accepted and
  rejected Qwen-plan cases and the physical-run integration boundary.
- [x] Three-condition, matched-seed heavy-package ablation, including six raw
  trials and the retained negative support-unloading result.
- [x] Technical report PDF and editable SVG architecture figure.

## Required before official final PR

- [x] Record/edit a 3–5 minute English demonstration video: cloud launch,
  local Qwen/dashboard, live RGB/depth, physical run, ROCm telemetry, and an
  honest failure/limitation segment.
- [x] Add final video and PDF links to this repository (avoid committing large
  editable source footage if GitHub limits are exceeded).
- [ ] Create the English official PR in the AMD contest fork with title:
  `Track 3, lake, RadeonHome`.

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
The repository release package is complete: source, reproduction README,
structured evidence, matched ablation, technical-report PDF, and the verified
4:17 demo video are linked. The remaining external action is to create or mark
ready the official AMD contest PR.
