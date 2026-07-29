# Radeon Cloud environment notes

Verified on 2026-07-29:

- AMD GPU architecture: `gfx1100`
- VRAM: 51,522,830,336 bytes
- PyTorch: `2.9.1+gitff65f5b`
- HIP: `7.2.53211-e1a6bc5663`
- Genesis: `1.2.3`
- Persistent project root: `/persistent/projects`
- Current image Python: `/opt/venv/bin/python`

The project directory survives instance replacement, while `/opt/venv`,
`/workspace`, running processes, SSH configuration, and packages installed into
the image do not. Run `bootstrap_cloud.sh` after creating a replacement instance.

The 2026-07-29 base image contained `scikit-image 0.22` alongside NumPy 2.1,
which caused a binary ABI error while Genesis created a scene. The bootstrap
script detects this import failure and upgrades `scikit-image`.
