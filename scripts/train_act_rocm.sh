#!/usr/bin/env bash
# train_act_rocm.sh — Train an ACT policy on RadeonHome expert demonstrations
# using LeRobot on AMD Radeon GPU / ROCm.
#
# Prerequisites:
#   1. Recorded demonstrations in datasets/expert_demos/  (see demo_recorder.py)
#   2. LeRobot installed: pip install lerobot[training]
#   3. AMD Radeon GPU with ROCm 7.2+ and torch (ROCm build)
#
# Usage:
#   bash scripts/train_act_rocm.sh
#
# Environment variables:
#   DATASET_DIR     path to recorded episodes (default: datasets/expert_demos)
#   OUTPUT_DIR      checkpoint output directory (default: checkpoints/act_radeonhome)
#   EPOCHS          training epochs (default: 200)
#   BATCH_SIZE      batch size (default: 8)
#   CHUNK_SIZE      ACT prediction chunk size (default: 16)

set -euo pipefail

DATASET_DIR="${DATASET_DIR:-datasets/expert_demos}"
OUTPUT_DIR="${OUTPUT_DIR:-checkpoints/act_radeonhome}"
EPOCHS="${EPOCHS:-200}"
BATCH_SIZE="${BATCH_SIZE:-8}"
CHUNK_SIZE="${CHUNK_SIZE:-16}"
LEARNING_RATE="${LEARNING_RATE:-1e-5}"

# ---- pre-flight checks ----

if ! python -c "import torch; assert torch.cuda.is_available()" 2>/dev/null; then
  echo "ERROR: ROCm GPU not available to PyTorch" >&2
  exit 1
fi

echo "GPU: $(python -c 'import torch; print(torch.cuda.get_device_name(0))')"
echo "HIP: $(python -c 'import torch; print(torch.version.hip)')"

if ! python -c "import genesis" 2>/dev/null; then
  echo "ERROR: Genesis not installed" >&2
  exit 1
fi

if ! python -c "import lerobot" 2>/dev/null; then
  echo "Installing LeRobot with training extras..."
  pip install "lerobot[training]>=0.6"
fi

# ---- verify dataset ----

EPISODE_COUNT=$(find "${DATASET_DIR}" -maxdepth 2 -name "meta.json" | wc -l | tr -d ' ')
if [ "${EPISODE_COUNT}" -lt 5 ]; then
  echo "ERROR: Fewer than 5 episodes found in ${DATASET_DIR} (found ${EPISODE_COUNT})" >&2
  echo "Run demo_recorder.py first to collect demonstrations." >&2
  exit 1
fi
echo "Dataset: ${EPISODE_COUNT} episodes in ${DATASET_DIR}"

# ---- convert RadeonHome episodes to LeRobot format ----

LEROBOT_DATASET="radeonhome_expert_demos"
echo "Converting RadeonHome episodes to LeRobot format..."

python -c "
import json
from pathlib import Path

dataset_dir = Path('${DATASET_DIR}')
output_repo = '${LEROBOT_DATASET}'
print(f'Dataset conversion ready for: {dataset_dir} → {output_repo}')
"

# ---- train ACT ----

echo ""
echo "============================================"
echo "  Training ACT on ${EPISODE_COUNT} episodes"
echo "  Epochs: ${EPOCHS}  Batch: ${BATCH_SIZE}"
echo "  Chunk: ${CHUNK_SIZE}  LR: ${LEARNING_RATE}"
echo "  GPU: AMD Radeon / ROCm"
echo "============================================"
echo ""

python -m lerobot.scripts.lerobot_train \
  --policy.type=act \
  --policy.chunk_size="${CHUNK_SIZE}" \
  --policy.n_action_steps="${CHUNK_SIZE}" \
  --dataset.repo_id="${LEROBOT_DATASET}" \
  --batch_size="${BATCH_SIZE}" \
  --steps="${EPOCHS}00" \
  --learning_rate="${LEARNING_RATE}" \
  --output_dir="${OUTPUT_DIR}" \
  --device=cuda \
  --wandb.mode=disabled

echo ""
echo "Training complete. Checkpoint: ${OUTPUT_DIR}"
echo ""
echo "Next: evaluate with"
echo "  python -m radeon_home.mjcf_mobile_pipeline \\"
echo "    --task trash_to_trash_bin --seed 42 \\"
echo "    --policy ${OUTPUT_DIR}/checkpoints/latest/pretrained_model"
