#!/usr/bin/env bash
# Start Qwen locally on the Radeon Cloud GPU. Run inside the cloud instance.
set -euo pipefail

MODEL_ID="${RADEONHOME_LLM_MODEL:-Qwen/Qwen3-4B}"
PORT="${RADEONHOME_LLM_PORT:-8000}"
CACHE_DIR="${HF_HOME:-/persistent/models/huggingface}"
mkdir -p "$CACHE_DIR"

export HF_HOME="$CACHE_DIR"
export TRANSFORMERS_CACHE="$CACHE_DIR"
# Radeon Cloud instances may not have direct Hugging Face egress. The mirror
# is only a download endpoint; model execution remains fully local.
export HF_ENDPOINT="${HF_ENDPOINT:-https://hf-mirror.com}"
export VLLM_NO_USAGE_STATS=1

# The preinstalled vLLM image currently imports CUDA-only FlashAttention on
# this Radeon instance. Transformers' eager attention uses the installed HIP
# PyTorch path and is adequate for low-rate task planning.
exec /opt/venv/bin/python -m uvicorn radeon_home.local_qwen_server:app \
  --host 127.0.0.1 --port "$PORT"
