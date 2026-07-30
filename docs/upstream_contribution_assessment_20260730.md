# Upstream Contribution Assessment

Date: 2026-07-30

Upstream reviewed:
[`wangxunx/franka_fruit_pick_demo`](https://github.com/wangxunx/franka_fruit_pick_demo),
tested locally at commit `64ae838`.

## Conclusion

RadeonHome has produced reusable technical work that could benefit the upstream
project, but it has **not yet contributed to upstream** because no upstream
issue or pull request has been submitted or merged.

The strongest contribution candidates are the physical evaluation utilities
and the opt-in Franka planar-root adapter. The room-scale task narrative,
semantic household layout, and A* navigation belong in RadeonHome rather than
in the upstream beginner fruit-picking reference.

## Candidate contributions

| Candidate | Upstream value | Readiness |
|---|---|---|
| Structured physical outcome metrics: grasp, retention, placement, failure stage | Replaces single-video evidence with machine-readable evaluation | High after removing RadeonHome-specific names |
| Resumable multi-seed runner with Wilson confidence interval | Complements upstream checkpoint evaluation with scripted-policy physical regression | High |
| `--no-video` evaluation mode | Makes large evaluation sweeps faster and cheaper | High |
| Official Franka MJCF planar-root generator | Enables mobile-manipulation extensions while preserving official finger collisions | Medium; requires a generic interface and clearer collision assumptions |
| Physical transport failure evidence | Gives maintainers reproducible cases for acceleration-induced slip and smooth-object loss | Medium; best submitted as an issue with minimal reproduction |
| Five controlled primitive packages | Useful as a dynamics regression fixture | Medium; upstream already focuses on YCB fruit, so this should be optional test data |
| Radeon/ROCm benchmark record | Confirms the reference works on the intended AMD backend | Medium; useful as documentation or CI evidence |

## Work that should remain in RadeonHome

- the 6 m × 6 m household room and semantic furniture zones;
- arbitrary-start A* navigation and inflated mobile footprint;
- the RadeonHome/RadeonSort product story and bilingual submission assets;
- competition dashboards, video editing, and scoring-specific reports;
- the current holonomic, position-controlled base policy.

These features solve a broader mobile-manipulation problem and would make the
compact upstream learning reference harder to understand.

## Current blockers

1. The upstream repository currently exposes no top-level license through
   GitHub. Before redistributing or upstreaming derived code/assets, the
   maintainer should clarify the repository license and contribution terms.
2. The planar base is not yet a wheel-contact dynamics model. It must be
   described as an opt-in planar mobile adapter, not as a realistic wheeled
   robot implementation.
3. The adapter disables collision on the original fixed mounting link while
   preserving arm, hand, fingertip, object, and furniture collisions. This
   assumption needs a focused test and maintainer review.
4. The cloud checkout contains macOS AppleDouble `._*` files and a locally
   modified `build_scene.py`; it is not a clean basis for an upstream patch.
   A fresh fork/clone should be used.

## Recommended upstream sequence

1. Open a concise issue asking whether the maintainer accepts external
   contributions and requesting a license clarification.
2. Submit a small first PR containing only generic evaluation improvements:
   structured outcomes, resumable multi-seed execution, Wilson interval, and
   no-video mode.
3. Submit the planar-root adapter as a separate optional PR only if the
   maintainer wants mobile-manipulation scope.
4. Link RadeonHome's real videos, successful JSON, and retained failure cases
   as evidence, without copying the room-specific application into upstream.

No upstream write action was taken during this assessment.
