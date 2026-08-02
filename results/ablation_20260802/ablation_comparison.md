# Matched Carry/Slip Ablation (2026-08-02)

All conditions use the same object profile, seeds, navigation steps, transport steps, simulator, and Radeon Cloud environment.

| Condition | End-to-end | Grasp | Retain | Place | Mean placement error | Mean runtime | Outcomes |
|---|---:|---:|---:|---:|---:|---:|---|
| Gripper-only suspended carry | 2/2 (100.0%) | 100.0% | 100.0% | 100.0% | 18.48 mm | 65.38 s | success: 2 |
| Support tray + slip monitoring | 0/2 (0.0%) | 100.0% | 0.0% | 0.0% | n/a | 91.44 s | payload_lost: 2 |
| Support tray, slip monitoring disabled | 0/2 (0.0%) | 100.0% | 0.0% | 0.0% | n/a | 84.96 s | payload_lost: 2 |

## Interpretation boundary

Two seeds per condition provide a controlled engineering comparison, not a high-confidence population estimate. Raw per-trial JSON and failures are retained.
