#!/usr/bin/env bash
# Run the matched-seed RadeonHome carry/slip ablation on Radeon Cloud.
set -euo pipefail

PROJECT_DIR="/persistent/projects/radeon-home"
REFERENCE_DIR="/persistent/projects/reference-franka"
OUTPUT_DIR="${PROJECT_DIR}/outputs/ablation-20260802"
PYTHON_BIN="/opt/venv/bin/python"

mkdir -p "${OUTPUT_DIR}"
cd "${PROJECT_DIR}"

run_condition() {
  local condition_name="$1"
  local carry_mode="$2"
  local slip_mode="$3"
  local condition_dir="${OUTPUT_DIR}/${condition_name}"
  local log_path="${OUTPUT_DIR}/${condition_name}.log"
  local command=(
    "${PYTHON_BIN}" -m radeon_home.mjcf_batch_evaluation
    --reference-root "${REFERENCE_DIR}"
    --seeds 20260730 20260731
    --object-profiles package_heavy
    --navigation-steps 25
    --transport-steps 80
    --carry-mode "${carry_mode}"
    --output-dir "${condition_dir}"
    --resume
  )
  if [[ "${slip_mode}" == "off" ]]; then
    command+=(--disable-slip-monitoring)
  fi
  printf '[ablation] starting %s\n' "${condition_name}"
  "${command[@]}" >"${log_path}" 2>&1
  printf '[ablation] completed %s\n' "${condition_name}"
}

run_condition "A_gripper_only" "lifted" "on"
run_condition "B_support_tray_slip_on" "body_centered" "on"
run_condition "C_support_tray_slip_off" "body_centered" "off"

"${PYTHON_BIN}" -m radeon_home.ablation_summary \
  --root "${OUTPUT_DIR}" \
  --output-json "${OUTPUT_DIR}/ablation_comparison.json" \
  --output-markdown "${OUTPUT_DIR}/ablation_comparison.md"

printf '[ablation] all conditions complete: %s\n' "${OUTPUT_DIR}"
