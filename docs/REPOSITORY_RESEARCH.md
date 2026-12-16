# Initial component research

This is a shortlist, not an instruction to vendor entire repositories.

## Procedural Blender shorts — candidate

- Repository: https://github.com/kvothesson/procedural-anime
- Reported approach: Blender Python builds vertical shots from JSON descriptions; deterministic post-processing and sound synthesis are included.
- Useful ideas: shot descriptions as data, deterministic effects, draft-frame mode, render only approved shots.
- Important limitation stated by the project: it has no characters/faces and is tuned to one modest-GPU machine; reported render time is about 2 seconds per frame on that setup.
- Decision: study the scene schema and deterministic post workflow. Do not copy the project wholesale or assume it produces Zack-style character animation.

## Blender command-line rendering

- Official manual: https://docs.blender.org/manual/en/latest/advanced/command_line/render.html
- Background rendering is supported via `blender -b`; rendering can be driven remotely/headlessly.
- Decision: use headless Blender in CI for a tiny prototype; measure the actual runner.

## Kokoro TTS — candidate

- Upstream: https://github.com/hexgrad/kokoro
- Model card: https://huggingface.co/hexgrad/Kokoro-82M
- Model card lists Apache-2.0.
- Community deployment notes indicate CPU use is possible, but dependencies/model downloads add significant setup and storage.
- Decision: optional later voice backend. First prototype can use a simple configurable TTS adapter; don't download model weights during CI.

## GitHub Actions

- Official docs: https://docs.github.com/en/billing/concepts/product-billing/github-actions
- GitHub documents standard hosted Actions use as free for public repositories, subject to its terms and platform limits.
- Decision: use Actions for tests and small proof-of-concept renders; do not treat it as unlimited production GPU compute.

## Not selected yet

- Large text-to-video models (e.g. Wan/Veo): not core dependencies. Their compute needs, licensing/terms, and any free hosted quota would make a strict zero-budget production dependency unreliable.
- Stock assets: each exact file requires individual license and attribution review.

## Research status

Initial desk research only. Before adopting code, inspect its exact license, dependencies, recent maintenance, sample outputs, and performance. Keep a third-party notice for all adopted components.
