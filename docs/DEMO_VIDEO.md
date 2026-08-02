# RadeonHome Track 3 Demo Video

[Watch or download the final 4:58 bilingual demo](../output/video/RadeonHome_Track3_Demo_20260802.mp4)

- Team: `lake`
- Team member: `王苏湖`
- Recording and human-voice instructions: [VIDEO_RECORDING_GUIDE.md](VIDEO_RECORDING_GUIDE.md)

## Delivery specification

- Duration: 298.25 seconds (4 minutes 58 seconds)
- Video: H.264, 1280x720, 30 fps
- Audio: English neural narration, AAC mono, 48 kHz
- Captions: burned-in English and Simplified Chinese, 34 cues
- File size: approximately 11.1 MB
- SHA-256: `3ca0c624a931ab4858f16861374c81f34e4eb524129431c3331d9ee0fd78d90b`

## Storyboard

1. Application and system architecture
2. Local Qwen safety boundary and deterministic task schema
3. Radeon Cloud terminal proof, ROCm device output, and runtime versions
4. Live control center, semantic map, and planned route
5. Latest real Genesis run: navigation, physical grasp, transport, and place
6. Task-consistent RGB, depth, contact, placement, and JSON evidence
7. Final Radeon/ROCm video-on and video-off benchmark
8. Matched carry/slip ablation, including the retained negative result
9. Limitations, open-source materials, and conclusion

## Evidence provenance

The primary simulator clip is the Radeon Cloud dashboard run
`run-1785654326-5d6780b9`, seed `20260707`. Its retained structured result has:

- `backend: gpu`
- `pipeline: single_scene_planar_mjcf_physical_contact`
- `grasp_success: true`
- `payload_lost_during_transport: false`
- `place_success: true`
- `transport_success: true`
- 3,569 control steps and 333 recorded frames
- 15.52 mm final horizontal placement error

The source MP4, JSON, RGB frames, and depth visualizations used in the final
edit are retained under `docs/demo/latest_dashboard_run/`. Dashboard captures
are retained under `docs/demo/`. The early RadeonSort terminal recording was
not used because it belonged to a different project stage and contained black
frames.

## Rebuild

With FFmpeg and Pillow available, plus Edge TTS for the preferred neural voice:

```bash
python scripts/build_submission_video.py
```

The build script validates that the retained physical source run succeeded,
uses the local system voice only as a fallback, and rejects an output outside
the required three-to-five-minute duration.
