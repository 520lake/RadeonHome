"""Execute and verify a mobile Franka pick-and-lift on AMD Genesis."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import imageio.v2 as imageio
import numpy as np
import genesis as gs
from genesis.utils.geom import euler_to_quat

from .large_room_scene import _build_large_room, _configure_robot, _measured_xy
from .spatial_tasks import SEMANTIC_DOCKS, build_room_grid, generate_task, plan_transport


OPEN = 0.04
CLOSE_FORCE = -12.0
LINK7_TO_GRASP_TARGET_M = 0.212


def _entity_pos(entity) -> np.ndarray:
    return entity.get_pos().detach().cpu().numpy().reshape(-1)[:3]


def _tcp_pos(link, local_point: np.ndarray) -> np.ndarray:
    pos = link.get_pos().detach().cpu().numpy().reshape(-1)[:3]
    w, x, y, z = link.get_quat().detach().cpu().numpy().reshape(-1)[:4]
    rotation = np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
        ]
    )
    return pos + rotation @ local_point


def _move_arm(
    scene,
    robot,
    *,
    arm_indices: list[int],
    finger_indices: list[int],
    hand,
    local_point: np.ndarray,
    target: np.ndarray,
    quat: np.ndarray,
    steps: int,
    close: bool,
):
    q_goal = robot.inverse_kinematics(
        link=hand,
        pos=target,
        quat=quat,
        local_point=local_point,
        dofs_idx_local=arm_indices,
        max_samples=80,
        max_solver_iters=50,
    )
    q_goal = q_goal.detach().cpu().numpy().reshape(-1)
    arm_start = (
        robot.get_dofs_position(arm_indices).detach().cpu().numpy().reshape(-1)
    )
    arm_goal = q_goal[arm_indices]
    for alpha in np.linspace(0.0, 1.0, steps):
        arm = arm_start * (1.0 - alpha) + arm_goal * alpha
        robot.control_dofs_position(arm, arm_indices)
        if close:
            robot.control_dofs_force(
                np.array([CLOSE_FORCE, CLOSE_FORCE]), finger_indices
            )
        else:
            robot.control_dofs_position(np.array([OPEN, OPEN]), finger_indices)
        scene.step()
    measured = _tcp_pos(hand, local_point)
    return {
        "commanded_tcp_xyz": target.tolist(),
        "measured_tcp_xyz": measured.tolist(),
        "tcp_error_m": float(np.linalg.norm(measured - target)),
    }


def run_mobile_grasp(*, seed: int, output_dir: Path) -> dict:
    grid = build_room_grid()
    task = generate_task(seed, grid)
    plan = plan_transport(task, grid)
    scene, robot, camera, grasp_camera, pick_object = _build_large_room(
        start_xy=task.start_xy,
        generated_asset_dir=output_dir / "generated_assets",
        pick_zone=task.source_zone,
    )
    if pick_object is None:
        raise RuntimeError("pick object was not created")
    qpos, base_indices = _configure_robot(robot)
    arm_indices = [
        robot.get_joint(f"panda_joint{i}").dof_idx_local for i in range(1, 8)
    ]
    finger_indices = [
        robot.get_joint(name).dof_idx_local
        for name in ("panda_finger_joint1", "panda_finger_joint2")
    ]
    # Genesis 1.2's legacy URDF parser merges the fixed panda_hand and
    # panda_grasptarget links into panda_link7. Their combined tool-center offset
    # is 0.107 + 0.105 m along link7's local z axis.
    hand = robot.get_link("panda_link7")
    local_point = np.array([0.0, 0.0, LINK7_TO_GRASP_TARGET_M])
    output_dir.mkdir(parents=True, exist_ok=True)
    frames = [camera.render(rgb=True)[0]]
    start = np.asarray(task.start_xy)

    # Navigate to the pickup dock and deliberately face the source furniture.
    current = grid.cell_to_world(plan.pickup_path[0])
    for cell in plan.pickup_path[1:]:
        nxt = grid.cell_to_world(cell)
        delta = np.asarray(nxt) - np.asarray(current)
        yaw = float(np.arctan2(delta[1], delta[0]))
        for alpha in np.linspace(0.0, 1.0, 25):
            world = np.asarray(current) * (1.0 - alpha) + np.asarray(nxt) * alpha
            qpos[base_indices[0]] = world[0] - start[0]
            qpos[base_indices[1]] = world[1] - start[1]
            qpos[base_indices[2]] = yaw
            robot.control_dofs_position(qpos)
            scene.step()
        current = nxt
        frames.append(camera.render(rgb=True)[0])
    dock = np.asarray(SEMANTIC_DOCKS[task.source_zone])
    source_sign = 1.0 if dock[1] > 0 else -1.0
    qpos[base_indices[2]] = source_sign * np.pi / 2
    for _ in range(250):
        robot.control_dofs_position(qpos)
        scene.step()
    frames.extend([grasp_camera.render(rgb=True)[0]] * 5)

    object_before = _entity_pos(pick_object)
    # The fixed hand transform contributes -45 degrees yaw relative to link7.
    quat = euler_to_quat(np.array([180.0, 0.0, 45.0]))
    pregrasp = np.array([object_before[0], object_before[1], object_before[2] + 0.18])
    grasp = np.array([object_before[0], object_before[1], object_before[2]])
    lift = np.array([object_before[0], object_before[1], object_before[2] + 0.24])

    phase_metrics = {}
    phase_metrics["pregrasp"] = _move_arm(
        scene, robot, arm_indices=arm_indices, finger_indices=finger_indices,
        hand=hand, local_point=local_point, target=pregrasp, quat=quat,
        steps=160, close=False,
    )
    frames.extend([grasp_camera.render(rgb=True)[0]] * 5)
    phase_metrics["descend"] = _move_arm(
        scene, robot, arm_indices=arm_indices, finger_indices=finger_indices,
        hand=hand, local_point=local_point, target=grasp, quat=quat,
        steps=100, close=False,
    )
    frames.extend([grasp_camera.render(rgb=True)[0]] * 5)
    phase_metrics["close"] = _move_arm(
        scene, robot, arm_indices=arm_indices, finger_indices=finger_indices,
        hand=hand, local_point=local_point, target=grasp, quat=quat,
        steps=100, close=True,
    )
    frames.extend([grasp_camera.render(rgb=True)[0]] * 5)
    phase_metrics["lift"] = _move_arm(
        scene, robot, arm_indices=arm_indices, finger_indices=finger_indices,
        hand=hand, local_point=local_point, target=lift, quat=quat,
        steps=180, close=True,
    )
    for _ in range(100):
        robot.control_dofs_force(
            np.array([CLOSE_FORCE, CLOSE_FORCE]), finger_indices
        )
        scene.step()
    frames.extend([grasp_camera.render(rgb=True)[0]] * 10)

    object_after = _entity_pos(pick_object)
    lift_m = float(object_after[2] - object_before[2])
    dock_error = float(np.linalg.norm(_measured_xy(robot) - dock))
    retry_count = 0
    if lift_m < 0.10:
        # Reobserve after a miss instead of blindly driving to the destination.
        retry_count = 1
        retry_object = _entity_pos(pick_object)
        retry_pregrasp = retry_object + np.array([0.0, 0.0, 0.18])
        retry_grasp = retry_object.copy()
        retry_lift = retry_object + np.array([0.0, 0.0, 0.20])
        phase_metrics["retry_pregrasp"] = _move_arm(
            scene, robot, arm_indices=arm_indices, finger_indices=finger_indices,
            hand=hand, local_point=local_point, target=retry_pregrasp, quat=quat,
            steps=180, close=False,
        )
        phase_metrics["retry_descend"] = _move_arm(
            scene, robot, arm_indices=arm_indices, finger_indices=finger_indices,
            hand=hand, local_point=local_point, target=retry_grasp, quat=quat,
            steps=120, close=False,
        )
        phase_metrics["retry_close"] = _move_arm(
            scene, robot, arm_indices=arm_indices, finger_indices=finger_indices,
            hand=hand, local_point=local_point, target=retry_grasp, quat=quat,
            steps=120, close=True,
        )
        phase_metrics["retry_lift"] = _move_arm(
            scene, robot, arm_indices=arm_indices, finger_indices=finger_indices,
            hand=hand, local_point=local_point, target=retry_lift, quat=quat,
            steps=220, close=True,
        )
        object_after = _entity_pos(pick_object)
        lift_m = float(object_after[2] - retry_object[2])
        frames.extend([grasp_camera.render(rgb=True)[0]] * 10)

    # Retract the grasped object toward the mobile base before driving.
    carry = np.array([dock[0], dock[1] + source_sign * 0.30, 1.12])
    phase_metrics["retract"] = _move_arm(
        scene, robot, arm_indices=arm_indices, finger_indices=finger_indices,
        hand=hand, local_point=local_point, target=carry, quat=quat,
        steps=180, close=True,
    )
    object_carried = _entity_pos(pick_object)
    frames.extend([grasp_camera.render(rgb=True)[0]] * 8)

    # Carry the object along the second A* leg while holding arm pose and grip force.
    arm_hold = (
        robot.get_dofs_position(arm_indices).detach().cpu().numpy().reshape(-1)
    )
    current = grid.cell_to_world(plan.delivery_path[0])
    for cell in plan.delivery_path[1:]:
        nxt = grid.cell_to_world(cell)
        delta = np.asarray(nxt) - np.asarray(current)
        yaw = float(np.arctan2(delta[1], delta[0]))
        for alpha in np.linspace(0.0, 1.0, 35):
            world = np.asarray(current) * (1.0 - alpha) + np.asarray(nxt) * alpha
            base_command = np.array(
                [world[0] - start[0], world[1] - start[1], yaw]
            )
            robot.control_dofs_position(base_command, base_indices)
            robot.control_dofs_position(arm_hold, arm_indices)
            robot.control_dofs_force(
                np.array([CLOSE_FORCE, CLOSE_FORCE]), finger_indices
            )
            scene.step()
        current = nxt
        frames.append(camera.render(rgb=True)[0])

    delivery_dock = np.asarray(SEMANTIC_DOCKS[task.target_zone])
    delivery_sign = 1.0 if delivery_dock[1] > 0 else -1.0
    base_command = np.array(
        [
            delivery_dock[0] - start[0],
            delivery_dock[1] - start[1],
            delivery_sign * np.pi / 2,
        ]
    )
    for _ in range(250):
        robot.control_dofs_position(base_command, base_indices)
        robot.control_dofs_position(arm_hold, arm_indices)
        robot.control_dofs_force(
            np.array([CLOSE_FORCE, CLOSE_FORCE]), finger_indices
        )
        scene.step()
    delivery_dock_error = float(
        np.linalg.norm(_measured_xy(robot) - delivery_dock)
    )
    frames.extend([camera.render(rgb=True)[0]] * 6)

    # Lower the grasp target onto the destination surface, then release.
    place_xy = np.array(
        [delivery_dock[0], delivery_dock[1] + delivery_sign * 0.58]
    )
    place_above = np.array([place_xy[0], place_xy[1], 0.72])
    place = np.array([place_xy[0], place_xy[1], 0.51])
    phase_metrics["place_above"] = _move_arm(
        scene, robot, arm_indices=arm_indices, finger_indices=finger_indices,
        hand=hand, local_point=local_point, target=place_above, quat=quat,
        steps=180, close=True,
    )
    phase_metrics["place"] = _move_arm(
        scene, robot, arm_indices=arm_indices, finger_indices=finger_indices,
        hand=hand, local_point=local_point, target=place, quat=quat,
        steps=120, close=True,
    )
    arm_release = (
        robot.get_dofs_position(arm_indices).detach().cpu().numpy().reshape(-1)
    )
    for _ in range(120):
        robot.control_dofs_position(arm_release, arm_indices)
        robot.control_dofs_position(np.array([OPEN, OPEN]), finger_indices)
        scene.step()
    object_placed = _entity_pos(pick_object)
    frames.extend([camera.render(rgb=True)[0]] * 12)

    grasp_success = lift_m >= 0.10
    place_xy_error = float(np.linalg.norm(object_placed[:2] - place_xy))
    released_drop_m = float(object_carried[2] - object_placed[2])
    place_success = place_xy_error <= 0.20 and released_drop_m >= 0.10
    result = {
        "backend": "gpu",
        "seed": seed,
        "object_id": task.object_id,
        "source_zone": task.source_zone,
        "target_zone": task.target_zone,
        "start_xy": task.start_xy,
        "dock_target_xy": dock.tolist(),
        "dock_error_m": dock_error,
        "delivery_dock_error_m": delivery_dock_error,
        "object_before_xyz": object_before.tolist(),
        "object_after_xyz": object_after.tolist(),
        "object_lift_m": lift_m,
        "retry_count": retry_count,
        "object_carried_xyz": object_carried.tolist(),
        "object_placed_xyz": object_placed.tolist(),
        "place_target_xy": place_xy.tolist(),
        "place_xy_error_m": place_xy_error,
        "released_drop_m": released_drop_m,
        "phase_metrics": phase_metrics,
        "grasp_success": grasp_success,
        "place_success": place_success,
        "transport_success": grasp_success and place_success,
    }
    imageio.imwrite(output_dir / "mobile_grasp_final.png", frames[-1])
    imageio.mimsave(output_dir / "mobile_grasp.mp4", frames, fps=8)
    (output_dir / "mobile_grasp_result.json").write_text(
        json.dumps(result, indent=2), encoding="utf-8"
    )
    print(json.dumps(result, indent=2))
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Run mobile pick-and-lift")
    parser.add_argument("--seed", type=int, default=20260729)
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/mobile-grasp"))
    args = parser.parse_args()
    gs.init(backend=gs.gpu)
    run_mobile_grasp(seed=args.seed, output_dir=args.output_dir)


if __name__ == "__main__":
    main()
