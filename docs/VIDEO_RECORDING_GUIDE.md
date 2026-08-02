# Final video recording guide

RadeonHome does not train a robot policy in the final submission. It runs a
deterministic navigation and physical-contact control pipeline, with local Qwen
used only for constrained intent interpretation. The video must therefore say
"environment verification", "experiment execution", and "evaluation" rather
than "model training".

## Radeon Cloud terminal shot

Keep this section to roughly 10-15 seconds. Record the JupyterLab URL, the
`/persistent/projects/radeon-home` folder, and these two verification commands:

```bash
cd /persistent/projects/radeon-home
rocm-smi --showproductname --showdriverversion --showmeminfo vram
```

```bash
/opt/venv/bin/python -c "import torch, genesis as gs; print('PyTorch:',torch.__version__); print('HIP:',torch.version.hip); print('GPU:',torch.cuda.get_device_name(0)); print('Genesis:',gs.__version__)"
```

Then show, but do not wait on screen for, the real experiment command:

```bash
/opt/venv/bin/python -m radeon_home.mjcf_mobile_pipeline \
  --reference-root /persistent/projects/reference-franka \
  --output-dir outputs/final-video-run \
  --seed 20260707 \
  --object-profile parcel_small \
  --carry-mode lifted \
  --navigation-steps 25 \
  --transport-steps 80
```

Cut directly from this command to the live dashboard RGB/depth stream. After
the simulation, briefly show the completed result card or verify the retained
JSON. Long dependency installation, Git clone, and pip logs should not appear
in the final demo.

## Human narration

For a genuinely human voice, record a real speaker instead of cloning or
generating one. A quiet room, a phone placed 15-20 cm from the speaker, and a
single conversational English take are sufficient. Export WAV, M4A, or MP3
without music. Leave short pauses between paragraphs so the narration can be
split and aligned to the existing bilingual captions. Keep the delivery calm
and explanatory rather than reading every metric with identical emphasis.

The existing neural narration remains a complete fallback draft. Once a human
recording is supplied, replace only the narration track; keep the real Genesis
video, terminal evidence, captions, and measured results unchanged.
