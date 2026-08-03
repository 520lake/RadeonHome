# RadeonHome — AMD Radeon GPU + ROCm container for Track 3 Physical AI
#
# Build:
#   docker build -t radeon-home .
#
# Run (interactive with GPU):
#   docker run --rm -it \
#     --device=/dev/kfd --device=/dev/dri \
#     --group-add video \
#     -p 8080:8080 \
#     radeon-home
#
# Run the full pipeline (non-interactive):
#   docker run --rm \
#     --device=/dev/kfd --device=/dev/dri \
#     --group-add video \
#     radeon-home \
#     python -m radeon_home.mjcf_reference \
#       --pick 014_lemon --place 024_bowl
#
# Start the web dashboard:
#   docker run --rm \
#     --device=/dev/kfd --device=/dev/dri \
#     --group-add video \
#     -p 8080:8080 \
#     radeon-home dashboard

FROM rocm/pytorch:latest

LABEL org.opencontainers.image.title="RadeonHome"
LABEL org.opencontainers.image.description="Language-guided, failure-aware household mobile manipulation on AMD Radeon GPUs"
LABEL org.opencontainers.image.authors="Wang Suhu (王苏湖)"
LABEL org.opencontainers.image.licenses="Apache-2.0"
LABEL org.opencontainers.image.source="https://github.com/520lake/RadeonHome"

# ── System dependencies for headless Genesis rendering ──────────────────────
RUN apt-get update && apt-get install -y --no-install-recommends \
    libegl1 \
    libegl1-mesa \
    libegl1-mesa-dev \
    libgl1-mesa-glx \
    libgles2 \
    libglvnd0 \
    libglx0 \
    libosmesa6 \
    libosmesa6-dev \
    libx11-6 \
    libxext6 \
    mesa-utils \
    git \
    curl \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# ── Headless rendering configuration ────────────────────────────────────────
ENV EGL_PLATFORM=surfaceless
ENV MESA_GL_VERSION_OVERRIDE=4.5
ENV PYOPENGL_PLATFORM=egl
ENV QT_QPA_PLATFORM=offscreen
ENV DISPLAY=:99

# ── Python environment path (match Radeon Cloud convention) ─────────────────
ENV RADEONHOME_PYTHON=/opt/conda/bin/python

# ── Install Genesis and Python dependencies ─────────────────────────────────
# Match the verified environment from the Track 3 reproducibility guide:
#   Genesis 1.3.0, NumPy 2.x, FastAPI, Uvicorn, Transformers, imageio
RUN pip install --no-cache-dir \
    genesis-world>=1.3.0 \
    numpy>=2.0 \
    fastapi>=0.135.0 \
    "uvicorn[standard]>=0.42" \
    transformers>=4.57 \
    imageio>=2.37 \
    "imageio-ffmpeg>=0.5" \
    "scikit-image>=0.25" \
    pytest>=9.0

# ── Clone and pin the Track 3 reference project (Franka assets) ────────────
# Provenance: https://github.com/wangxunx/franka_fruit_pick_demo
# Tested commit: 64ae838
# The reference project provides Franka MJCF meshes, YCB object assets, and
# scene-building utilities that RadeonHome wraps with its own navigation,
# failure-recovery, and language-guided orchestration layers.
ARG REFERENCE_DIR=/persistent/projects/reference-franka
RUN git clone https://github.com/wangxunx/franka_fruit_pick_demo.git "${REFERENCE_DIR}" \
    && cd "${REFERENCE_DIR}" \
    && git checkout 64ae838 \
    && pip install --no-cache-dir -e "${REFERENCE_DIR}"

# ── Install RadeonHome ─────────────────────────────────────────────────────
ARG PROJECT_DIR=/persistent/projects/radeon-home
COPY . "${PROJECT_DIR}"
RUN cd "${PROJECT_DIR}" \
    && pip install --no-cache-dir -e .

# ── Fix scikit-image / NumPy ABI compatibility (Radeon Cloud known issue) ───
# The base rocm/pytorch image may bundle scikit-image 0.22 with NumPy 2.x,
# which causes "numpy.dtype size changed" during Genesis scene building.
# Upgrade only when the import fails, matching the bootstrap_cloud.sh pattern.
RUN python -c "import skimage" 2>/dev/null || \
    pip install --no-cache-dir --upgrade "scikit-image>=0.25"

# ── Run unit tests to verify the installation ───────────────────────────────
RUN cd "${PROJECT_DIR}" && python -m pytest -q --tb=short

# ── Verify ROCm GPU runtime ─────────────────────────────────────────────────
RUN python -c "import torch; assert torch.cuda.is_available(), 'GPU not detected'; print(f'GPU: {torch.cuda.get_device_name(0)}')" \
    && python -c "import genesis; print(f'Genesis: {genesis.__version__}')"

# ── Default entry point ─────────────────────────────────────────────────────
# By default, print environment info and available commands.
# Use `docker run ... radeon-home dashboard` for the web UI,
# or `docker run ... radeon-home python -m radeon_home.mjcf_reference ...`
# for a full physical pipeline run.

WORKDIR "${PROJECT_DIR}"

COPY <<'ENTRY' /usr/local/bin/radeon-home-entry
#!/usr/bin/env bash
set -euo pipefail

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║  RadeonHome — Language-guided failure-aware manipulation    ║"
echo "║  AMD Radeon GPU + ROCm + Genesis                           ║"
echo "╚══════════════════════════════════════════════════════════════╝"

python - <<'PY'
import torch, genesis as gs
print(f"PyTorch:  {torch.__version__}")
print(f"HIP:      {torch.version.hip}")
print(f"Genesis:  {gs.__version__}")
print(f"GPU:      {torch.cuda.get_device_name(0)}")
PY

echo ""
echo "Available commands inside the container:"
echo ""
echo "  # Quick smoke test (desktop scene, no mobile base)"
echo "  python -m radeon_home.scene --steps 100 --output-dir /tmp/test"
echo ""
echo "  # Full physical pipeline (MJCF reference, one pick-and-place)"
echo "  python -m radeon_home.mjcf_reference --pick 014_lemon --place 024_bowl"
echo ""
echo "  # Mobile manipulation pipeline (6×6m room + navigation)"
echo "  python -m radeon_home.mjcf_mobile_pipeline"
echo ""
echo "  # Multi-seed batch evaluation"
echo "  python -m radeon_home.mjcf_batch_evaluation --start-seed 20260728 --count 5"
echo ""
echo "  # Language-guided task planning (LLM optional)"
echo "  python -m radeon_home.cli '把垃圾扔进垃圾桶'"
echo ""
echo "  # Web dashboard (port 8080)"
echo "  python -m radeon_home.dashboard"
echo ""

if [ $# -gt 0 ]; then
    case "$1" in
        dashboard)
            exec python -m radeon_home.dashboard
            ;;
        *)
            exec "$@"
            ;;
    esac
else
    echo "No command specified — showing help. Pass a command to run."
    echo "Example: docker run ... radeon-home dashboard"
fi
ENTRY
RUN chmod +x /usr/local/bin/radeon-home-entry

ENTRYPOINT ["/usr/local/bin/radeon-home-entry"]
