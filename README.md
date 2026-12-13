# 通用口播剪辑模版

A Codex skill for creating and revising talking-head videos from supplied footage and scripts. It adapts a clean vertical editorial layout with speech-synchronized titles, figures, relevant source footage, and an optional cover.

## Install

Clone this repository into your Codex skills directory:

```sh
git clone https://github.com/BrookKoon/tongyong-koubo-jianji-moban.git ~/.codex/skills/tongyong-koubo-jianji-moban
```

Then invoke it with `$tongyong-koubo-jianji-moban`.

## Included

- `SKILL.md`: editing workflow and essential constraints
- `references/editing-spec.md`: adaptable visual system and timing rules
- `references/production.md`: production, preview, and delivery checks
- `template.json`: machine-readable defaults with no sample-specific timings
- `scripts/cover_intro.py`: optional FFmpeg cover helper
- `agents/openai.yaml`: Codex display name and starter prompt

## Notes

The visual defaults are a starting point. Adapt them to each source video and delivery target. The optional cover helper re-encodes the video stream and copies audio; it does not provide lossless output. Third-party footage remains subject to its source terms and reuse rights.
