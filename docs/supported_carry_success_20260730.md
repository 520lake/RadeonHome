# Supported Carry and Continuous Slip Monitoring

Date: 2026-07-30

Backend: AMD Radeon `gfx1100` / ROCm / Genesis GPU

## Problem

The first multi-object benchmark completed 3/5 tasks. The 120 g tall carton
and 200 g heavy package were both physically grasped and lifted, but slipped
during loaded base motion. Increasing finger preload and slowing the base did
not solve the problem reliably and sometimes squeezed the object out.

## Controller and mechanism changes

The final controller combines five changes:

1. **Low body-centred carry pose.** Tall or heavy objects are moved closer to
   the mobile base after the initial verified lift.
2. **Continuous slip monitoring.** Payload position is measured relative to
   the hand every simulation step. Sustained relative drift or slip velocity
   can stop the base before the 180 mm loss threshold.
3. **Stationary regrip.** After a slip stop, the arm remains still while the
   fingers return to force control and apply only 0.1 mm symmetric preload.
   The controller then re-establishes its stable relative-pose reference.
4. **Retractable physical support tray.** The tray stays behind the base
   during pickup, extends only after the payload has been lifted, and supports
   downward slip through ordinary collision contact. It is neither a latch
   nor a kinematic attachment.
5. **Vertical unload before placement.** At the destination, the arm first
   lifts the payload vertically clear of the tray, then computes the placement
   hand target from the live payload-to-hand offset.

## Final physical results

All tests use seed `20260729` and the complete
`bedside_table → coffee_table` task.

| Object | Mass | Carry mode | Lift | Post-transport hand distance | Placement error | Result |
|---|---:|---|---:|---:|---:|---|
| `parcel_medium` | 40 g | original lifted pose, tray retracted | 162.70 mm | 131.25 mm | 2.10 mm | success |
| `carton_tall` | 120 g | low pose, tray extended | 132.49 mm | 118.28 mm | 4.98 mm | success |
| `package_heavy` | 200 g | low pose, tray extended | 170.19 mm | 103.90 mm | 10.19 mm | success |

The light-object regression confirms that the retracted tray does not break
the original parcel path. The two previously failing objects now complete
grasp, transport, tray unload, release, and placement.

## Real video evidence

The heavy-package evidence run completed:

- `grasp_success=true`
- `payload_lost_during_transport=false`
- `place_success=true`
- `transport_success=true`
- 5,914 recorded control steps
- 528 video frames
- 66 s, H.264, 1280 × 720
- final horizontal placement error: 10.15 mm

Video:
[`mobile_mjcf_pipeline.mp4`](experiments/20260730-mobile-mjcf-supported-carry-video/mobile_mjcf_pipeline.mp4)

Key frames:

- [physical lift](experiments/20260730-mobile-mjcf-supported-carry-video/04_physical_lift.png)
- [low supported carry pose](experiments/20260730-mobile-mjcf-supported-carry-video/05_verified_carry_pose.png)
- [delivery dock](experiments/20260730-mobile-mjcf-supported-carry-video/06_delivery_dock.png)
- [released and settled](experiments/20260730-mobile-mjcf-supported-carry-video/08_released_and_settled.png)

Structured result:
[`mobile_mjcf_pipeline_result.json`](experiments/20260730-mobile-mjcf-supported-carry-video/mobile_mjcf_pipeline_result.json)

## Iteration evidence

The successful design followed several retained failures:

- large airborne hand-following corrections caused complete payload loss;
- 5 mm corrections still broke tall-carton contact;
- stationary regrip could arrest one slip but repeated regrip remained fragile;
- a fixed tray intersected the pickup object before grasp;
- the retractable tray solved transport, but direct lateral unloading caused
  the heavy package to miss the bowl;
- vertical unload plus live relative-pose compensation produced the final
  successful result.

These failures were used to change the physical strategy rather than select
only a favorable run.

## Honest limitations

- The tray provides physical support, so this is no longer a gripper-only
  suspended transport claim.
- The tray slide is position controlled; it is not a modeled commercial
  deployment mechanism.
- Continuous slip recovery is implemented, but the final supported runs did
  not require a slip-stop event because the tray prevented the drift.
- A fully dropped object is not yet reacquired within the same continuous
  scene.
- Final supported-carry results currently cover one seed per object. The next
  evaluation should run at least three seeds for all five profiles.
