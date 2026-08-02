# RadeonHome Track 3 Demo Video

[Watch or download the final 4:17 bilingual demo](../output/video/RadeonHome_Track3_Demo_20260802.mp4)

## Delivery specification

- Duration: 256.94 seconds (4 minutes 17 seconds)
- Video: H.264, 1280x720, 30 fps
- Audio: English narration, AAC mono, 48 kHz
- Captions: burned-in English and Simplified Chinese, 31 cues
- File size: approximately 9 MB
- SHA-256: `bf32fdd32bd0d9aaa501f3fe6d451fc4b9a966a326e5c7a6bcc955aac44fdccf`

## Storyboard

1. Application and system architecture
2. Local Qwen safety boundary and deterministic task schema
3. Live control center, semantic map, and planned route
4. Latest real Genesis run: navigation, physical grasp, transport, and place
5. Task-consistent RGB, depth, contact, placement, and JSON evidence
6. Final Radeon/ROCm video-on and video-off benchmark
7. Matched carry/slip ablation, including the retained negative result
8. Limitations, open-source materials, and conclusion

## Evidence provenance

The primary simulator clip is the Radeon Cloud dashboard run
`run-1785654326-5d6780b9`, seed `20260707`. Its retained structured result has:

- `backend: gpu`
- `pipeline: single_scene_planar_mjcf_physical_contact`
- `grasp_success: true`
- `payload_lost_during_transport: false`
- `place_success: true`
- `transport_success: true`
- 3,541 control steps and 331 recorded frames
- 16.27 mm final horizontal placement error

The source MP4, JSON, RGB frames, and depth visualizations used in the final
edit are retained under `docs/demo/latest_dashboard_run/`. Dashboard captures
are retained under `docs/demo/`. The early RadeonSort terminal recording was
not used because it belonged to a different project stage and contained black
frames.

## Rebuild

On macOS with FFmpeg, Pillow, and the Samantha system voice available:

```bash
python scripts/build_submission_video.py
```

The build script validates that the retained physical source run succeeded and
rejects an output outside the required three-to-five-minute duration.
