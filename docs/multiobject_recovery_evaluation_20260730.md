# Multi-Object and Recovery Evaluation

Date: 2026-07-30

Backend: AMD Radeon `gfx1100` / ROCm / Genesis GPU

## Controlled object set

The original fixed parcel was replaced with five explicit physical profiles.
All profiles use box primitives so that size, mass, friction, and control
changes can be isolated before introducing irregular YCB meshes.

| Profile | Size x,y,z (mm) | Mass | Friction | Close force |
|---|---:|---:|---:|---:|
| `parcel_small` | 35 × 35 × 50 | 25 g | 2.5 | -12 N |
| `parcel_medium` | 45 × 45 × 70 | 40 g | 3.0 | -12 N |
| `parcel_wide` | 60 × 40 × 55 | 90 g | 2.8 | -12 N |
| `carton_tall` | 40 × 40 × 100 | 120 g | 2.7 | -12 N |
| `package_heavy` | 50 × 40 × 60 | 200 g | 3.2 | -14 N |

## Five-object smoke result

Each object ran the complete physical pipeline with seed `20260729`:
navigation, grasp, lift, loaded transport, release, and placement.

| Object | Grasp | Payload retained | Place | End-to-end |
|---|---:|---:|---:|---:|
| `parcel_small` | yes | yes | yes | success |
| `parcel_medium` | yes | yes | yes | success |
| `parcel_wide` | yes | yes | yes | success |
| `carton_tall` | yes | no | no | payload lost |
| `package_heavy` | yes | no | no | payload lost |

Observed result: 3/5 end-to-end successes. All five objects were initially
grasped and physically lifted. The two failures occurred during loaded
transport, which isolates the next engineering problem to payload retention
rather than navigation or initial IK reach.

Raw evidence:
[`batch_summary.json`](experiments/20260730-mobile-mjcf-multiobject-smoke/batch_summary.json)

## Automatic recovery experiment

The recovery controller classifies `grasp_failure`, `payload_lost`,
`placement_failure`, and `execution_failure`. It then chooses a bounded action
that can adjust grasp height, finger preload, and transport duration. Every
attempt rebuilds the same seeded episode and records its exact action and
result. It never attaches or teleports the payload.

One `carton_tall` task was run with a baseline plus at most two retries:

| Attempt | Selected action | Outcome |
|---:|---|---|
| 0 | baseline, 300 transport steps | placement failure |
| 1 | slower delivery, 400 transport steps | payload lost |
| 2 | grasp +5 mm, 450 transport steps | payload lost |

The retry mechanism worked as designed but did not recover this task. This is
reported as `final_success=false`, not converted into a successful sample.

Raw evidence:
[`recovery_summary.json`](experiments/20260730-mobile-mjcf-auto-recovery-carton/recovery_summary.json)

## Interpretation and next engineering change

Simple parameter search is insufficient for the high-centre-of-mass and heavy
objects. The next controller revision should change the physical transport
strategy:

1. move the arm into a lower, body-centred carry pose after lift;
2. measure object pose/contact continuously rather than only at path cells;
3. stop the base as soon as slip velocity exceeds a threshold;
4. re-centre or regrasp before resuming the route;
5. use acceleration-limited base trajectories tied to payload mass and height.

After that change, run at least three seeds per object. Irregular YCB objects
should be added only after the controlled box benchmark explains which failure
comes from geometry and which comes from control.
