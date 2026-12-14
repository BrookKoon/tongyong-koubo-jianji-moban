# 通用口播剪辑模版

A Codex / Antigravity skill for creating and revising talking-head videos from supplied footage and scripts. It adapts a clean vertical editorial layout (derived from Template D) with speech-synchronized titles, figures, relevant source footage, optional subtitles, an optional 3:4 cover template, and a fast macOS VideoToolbox parallel segmented renderer.

## Install

Clone this repository into your skills directory:

```sh
git clone https://github.com/BrookKoon/tongyong-koubo-jianji-moban.git ~/.codex/skills/tongyong-koubo-jianji-moban
```

Then invoke it with `$tongyong-koubo-jianji-moban`.

## Included

- `SKILL.md`: editing workflow, subtitle/cover rules, and performance constraints
- `references/editing-spec.md`: adaptable visual system, subtitle styling, 3:4 cover template, and timing rules
- `references/production.md`: fast VideoToolbox rendering, segmented caching, parallel B-roll fetching, and delivery checks
- `template.json`: machine-readable defaults (layout, captions, 3:4 cover, rendering) with no sample-specific timings
- `scripts/fast_render.py`: fast segmented-cached, parallel FFmpeg renderer (`h264_videotoolbox` / `hevc_videotoolbox` on macOS, `libx264` fallback)
- `scripts/render_cover.py`: 3:4 (`1080 x 1440`) cover generator with shrink-only auto-fit and `cover-layout.json`
- `scripts/cover_intro.py`: optional standalone FFmpeg cover helper for already-rendered videos
- `agents/openai.yaml`: display name and starter prompt

## Notes

The visual defaults are a starting point. Adapt them to each source video and delivery target. Prefer integrating the optional 1.2 s opening cover inside `scripts/fast_render.py` so the video is only encoded once; `scripts/cover_intro.py` re-encodes video and copies audio. Third-party footage remains subject to its source terms and reuse rights.
