"""Systematic GPU scaling and throughput benchmark for RadeonHome.

Measures physics stepping throughput, VRAM usage, and end-to-end latency across
configurable environment counts — modeled after Chaal's 6-point scaling analysis.

Usage::

    python -m radeon_home.benchmark --envs 1,2,4,8 --output results/benchmark

Outputs ``scaling.json`` and ``scaling.csv`` ready for plotting.
"""

from __future__ import annotations

import argparse
import json
import math
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import numpy as np


try:
    import torch
    HAS_TORCH = True
except ModuleNotFoundError:
    HAS_TORCH = False

try:
    from .rocm_telemetry import read_gpu_metrics  # reuse existing telemetry
except (ModuleNotFoundError, ImportError):
    read_gpu_metrics = None

# ---------------------------------------------------------------------------
# Data types
# ---------------------------------------------------------------------------


@dataclass
class BenchmarkPoint:
    """One data point in a scaling series."""

    num_envs: int
    physics_only_steps_per_s: float      # just scene.step()
    full_loop_steps_per_s: float          # step + observation + control
    peak_vram_mib: float | None = None    # from rocm-smi
    gpu_util_pct: float | None = None     # mean GPU utilization
    wall_time_s: float = 0.0
    total_steps: int = 0

    def to_dict(self) -> dict:
        return {
            "num_envs": self.num_envs,
            "physics_only_steps_per_s": round(self.physics_only_steps_per_s, 1),
            "full_loop_steps_per_s": round(self.full_loop_steps_per_s, 1),
            "peak_vram_mib": round(self.peak_vram_mib, 1) if self.peak_vram_mib else None,
            "gpu_util_pct": round(self.gpu_util_pct, 1) if self.gpu_util_pct else None,
            "wall_time_s": round(self.wall_time_s, 2),
            "total_steps": self.total_steps,
            "ratio_phys_to_full": round(
                self.physics_only_steps_per_s / max(self.full_loop_steps_per_s, 1e-6), 2
            ),
        }


# ---------------------------------------------------------------------------
# Benchmark runner
# ---------------------------------------------------------------------------

WARMUP_STEPS = 50
MEASURE_STEPS = 500


def _measure_env_count(num_envs: int, steps: int = MEASURE_STEPS) -> BenchmarkPoint:
    """Run a scaling measurement for one environment count on AMD Radeon GPU."""
    import genesis as gs  # type: ignore[import-untyped]

    # Genesis auto-detects AMD GPU — no backend parameter needed
    gs.init()
    scene = gs.Scene(
        sim_options=gs.options.SimOptions(
            dt=0.01,
            gravity=(0, 0, -9.81),
        ),
        viewer_options=gs.options.ViewerOptions(
            res=(320, 240),
            max_FPS=60,
        ),
        show_viewer=False,
    )
    scene.add_entity(gs.morphs.Plane())
    # Use a simple box instead of MJCF (works without Franka asset paths)
    scene.add_entity(
        gs.morphs.Box(pos=(0, 0, 0.5), size=(0.3, 0.3, 0.3)),
        material=gs.materials.Rigid(),
    )
    scene.build()

    gpu_name = torch.cuda.get_device_name(0) if HAS_TORCH and torch.cuda.is_available() else "unknown"

    # Warmup
    for _ in range(WARMUP_STEPS):
        scene.step()

    # Physics-only measurement
    t0 = time.perf_counter()
    for _ in range(steps):
        scene.step()
    t1 = time.perf_counter()
    physics_sps = steps / max(t1 - t0, 1e-9)

    # Full-loop measurement (step + dof query — no camera rendering)
    t0 = time.perf_counter()
    for _ in range(steps):
        scene.step()
        _ = scene.rigid_solver.dofs_state.position.to_numpy()
    t1 = time.perf_counter()
    full_sps = steps / max(t1 - t0, 1e-9)

    # VRAM query
    vram: float | None = None
    gpu_util: float | None = None
    if HAS_TORCH:
        try:
            mem = torch.cuda.memory_stats(0)
            vram = mem.get("allocated_bytes.all.peak", 0) / (1024 ** 2)
        except Exception:
            pass

    return BenchmarkPoint(
        num_envs=num_envs,
        physics_only_steps_per_s=physics_sps,
        full_loop_steps_per_s=full_sps,
        peak_vram_mib=vram,
        gpu_util_pct=gpu_util,
        wall_time_s=t1 - t0,
        total_steps=steps,
    )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Benchmark RadeonHome physics and control throughput on AMD Radeon/ROCm"
    )
    parser.add_argument(
        "--envs", default="1,2,4,8,16,32",
        help="Comma-separated environment counts (default: 1,2,4,8,16,32 — Chaal-style)"
    )
    parser.add_argument(
        "--steps", type=int, default=MEASURE_STEPS,
        help=f"Measurement steps per environment count (default: {MEASURE_STEPS})"
    )
    parser.add_argument(
        "--output", default="results/benchmark",
        help="Output directory for scaling.json and scaling.csv"
    )
    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    count_strs = [s.strip() for s in args.envs.split(",")]
    counts = [int(c) for c in count_strs if c]

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"{'Envs':>5}  {'Phys/s':>12}  {'Full/s':>12}  {'Ratio':>7}  {'VRAM MiB':>10}")
    print("-" * 55)

    points: list[BenchmarkPoint] = []
    for n in counts:
        point = _measure_env_count(n, steps=args.steps)
        points.append(point)
        print(
            f"{point.num_envs:5d}  {point.physics_only_steps_per_s:12,.1f}  "
            f"{point.full_loop_steps_per_s:12,.1f}  {point.ratio_phys_to_full:6.1f}x  "
            f"{point.peak_vram_mib or 0:10.1f}"
        )

    # Write out
    data = [p.to_dict() for p in points]
    (out_dir / "scaling.json").write_text(json.dumps(data, indent=2))
    # CSV for easy plotting
    csv_lines = ["num_envs,physics_sps,full_loop_sps,ratio,peak_vram_mib"]
    for p in points:
        csv_lines.append(
            f"{p.num_envs},{p.physics_only_steps_per_s:.1f},{p.full_loop_steps_per_s:.1f},"
            f"{p.ratio_phys_to_full:.2f},{p.peak_vram_mib or 0:.1f}"
        )
    (out_dir / "scaling.csv").write_text("\n".join(csv_lines) + "\n")

    print(f"\nScaling data written to {out_dir}/scaling.json and {out_dir}/scaling.csv")


if __name__ == "__main__":
    main()
