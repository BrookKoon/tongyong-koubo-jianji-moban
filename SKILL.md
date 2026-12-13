---
name: tongyong-koubo-jianji-moban
description: Create or revise talking-head videos from supplied footage and scripts, using a clean editorial layout with speech-synchronized titles, data callouts, relevant B-roll, and an optional cover. Use for spoken-to-camera video editing, especially vertical explainers and news-style clips.
---

# 通用口播剪辑模版

Use this skill to turn a talking-head recording and its script or transcript into a clear, editable video. The default visual direction is a restrained vertical editorial style; adapt the layout to the source footage, topic, platform, and user's stated preferences. This is a reusable editing guide, not a one-click rendering engine.

## Workflow

1. **Inspect the inputs.** Identify the original video, script or transcript, requested duration and aspect ratio, platform, desired captions, cover preference, and available editing project. Probe the source dimensions, frame rate, rotation, duration, audio, and color information before choosing crops or render settings. Ask only for missing decisions that materially change the edit.
2. **Protect the source.** Keep the original media unchanged and create a separate project/output path. Preserve the speaker's continuous motion, original voice, speaking order, and lip sync. Do not stretch faces, replace motion with still frames, or let B-roll shift the narration timeline.
3. **Map speech to the edit.** Transcribe or review the script against the recording. Build phrase- or word-level timing for headings, key phrases, numbers, and enumerated points. If the supplied script uses `《...》` to mark section headings, treat those strings as on-screen headings rather than spoken copy; verify against the audio and only remove them from the recording when they were actually spoken and the user wants that correction.
4. **Plan visuals and sources.** Create a compact edit map linking each spoken beat to the presenter, title, graphic, or B-roll. Choose footage that depicts the stated subject. Record source, creator or organization, URL, source time range, intended narration range, and known usage terms. Mark unknowns clearly; a source label does not prove a claim or grant reuse rights.
5. **Apply the visual system.** Use the defaults in [editing-spec.md](references/editing-spec.md) as a starting point and scale them to the actual canvas. Keep typography, title, data callout, ordinal, footage, presenter window, and credit visually distinct. Do not reuse a sample's person, claims, numbers, events, footage, or timecodes as facts for a new video.
6. **Preview before final export.** Render a short preview with original audio that covers the most complex timing and compositing. Check it, revise the edit, then render the full version and follow [production.md](references/production.md) for delivery checks. If the user requests a cover, the optional helper is `scripts/cover_intro.py`; it re-encodes video and is not a lossless operation.

## Editing rules

- Default to no continuous sentence-by-sentence subtitles. Show designed headings, key phrases, figures, ordinal labels, and source credits. Add readable subtitles when requested or needed for accessibility.
- Reveal words and figures when they are spoken. Do not show a later phrase or list item before the narration reaches it.
- Use real, relevant source footage and label illustrative, archival, or stock footage honestly. Do not fabricate a broadcaster logo, live market data, event footage, or a source credit.
- Keep original voices clear. Retain existing approved music; do not add loud music or dramatic effects by default.
- Preserve the best available source quality and avoid unnecessary generations. A render that re-encodes video may reduce image quality; describe the codec and settings accurately and never promise mathematical losslessness.
- Keep prior exports and user media. Save revisions under new filenames unless the user explicitly requests replacement.
- Do not upload or publish the finished video, contact people, or incur paid generation costs unless the user explicitly requests that action.

## References

- Read [editing-spec.md](references/editing-spec.md) when designing the composition or motion graphics.
- Read [production.md](references/production.md) when preparing a new edit, rendering, or checking deliverables.
