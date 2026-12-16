# Architecture

## Target flow

Research brief -> original script -> timed storyboard -> Blender scene generation -> narration -> edit/mix -> automated validation -> downloadable MP4.

## Rendering strategy

- Blender runs headlessly using Python scene scripts.
- Use Eevee for the first cloud prototype; benchmark before selecting quality settings.
- Render a low-resolution preview and representative frames before the full animation.
- Use FFmpeg/ffprobe to assemble and validate outputs.
- Keep character assets modular and reusable.
- Prefer deterministic animation and seeded randomness so a render can be reproduced.

## Constraints

GitHub Actions is orchestration, not guaranteed GPU infrastructure. Standard hosted runners may be CPU-only, time-limited, and unsuitable for long high-resolution 3D renders. Benchmark with a small scene and stop if resource limits are reached. No paid services are required by default, but free quotas are not unlimited.

## Quality gates

1. Correct 9:16 aspect ratio.
2. Correct frame rate and duration.
3. No missing frames or black frames except intentional fades.
4. Audio present, peaks controlled, narration intelligible.
5. Subtitles readable inside mobile safe areas.
6. Original content and licensed assets documented.
7. Human review before upload.
