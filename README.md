# 3D Shorts Factory

An original, cloud-runnable production pipeline for cinematic vertical 3D curiosity and storytelling videos.

## Project status

**Milestone 0 — foundation**

This repository starts clean. The goal is to prove visual quality with one short before scaling production.

### Design principles

- Original scripts, characters, scenes, and sound design.
- Prefer procedural Blender scenes and reusable assets over paid text-to-video services.
- Render in the cloud where practical; do not require a powerful local PC.
- Keep dependencies and model downloads optional until tested.
- Preserve asset attribution and license records.
- Produce reviewable MP4 artifacts only. No automatic YouTube publishing.

## Roadmap

1. **Foundation:** CI checks, project conventions, reproducible environment.
2. **Visual prototype:** one short Blender scene with camera animation, lighting, materials, and a character/subject test.
3. **Narration and edit:** TTS, audio mix, subtitles, FFmpeg assembly.
4. **Quality gate:** duration, dimensions, frame rate, audio, and artifact checks.
5. **Content pipeline:** research, script, storyboard, render package.
6. **Scale:** benchmark runtime and cost before targeting 2–3 videos/day.

## Current constraints

The creator's computer has 8 GB RAM and integrated graphics. Heavy rendering must not be assumed to work locally. GitHub-hosted runner hardware, job timeouts, artifact size limits, and usage terms must be measured. A public repository's standard GitHub-hosted Actions use is currently free, but this is not unlimited compute.

## Repository layout

- `src/` — pipeline code
- `blender/` — Blender scene scripts and reusable scene components
- `content/` — original, source-linked episode briefs
- `assets/` — license records and lightweight project assets (no large models)
- `tests/` — automated tests
- `.github/workflows/` — CI and manual render workflows
- `docs/` — architecture, setup, and quality criteria

## First milestone

Render a short, original procedural 3D scene to a vertical MP4 using Blender in background mode, then validate it with FFmpeg/ffprobe. Do not claim Zack D. Films-level quality until visual comparisons have been reviewed.

## License

Project code is released under the MIT License unless a file or dependency states otherwise. Third-party assets and models retain their own licenses; see `THIRD_PARTY_NOTICES.md`.
