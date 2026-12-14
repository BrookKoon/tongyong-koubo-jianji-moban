---
name: tongyong-koubo-jianji-moban
description: Create or revise talking-head videos from supplied footage and scripts, using a clean editorial layout with speech-synchronized titles, data callouts, relevant B-roll, optional subtitles, and an optional 3:4 cover. Includes a fast macOS VideoToolbox parallel segmented renderer. Use for spoken-to-camera video editing, especially vertical explainers and news-style clips.
---

# 通用口播剪辑模版

Use this skill to turn a talking-head recording and its script or transcript into a clear, editable video. The default visual direction is a restrained vertical editorial style (derived from Template D); adapt the layout to the source footage, topic, platform, and user's stated preferences.

## Workflow

1. **Inspect the inputs.** Identify the original video, script or transcript, requested duration and aspect ratio, platform, desired captions, cover preference, and available editing project. Probe the source dimensions, frame rate, rotation, duration, audio, and color information before choosing crops or render settings. Ask only for missing decisions that materially change the edit.
2. **Protect the source.** Keep the original media unchanged and create a separate project/output path. Preserve the speaker's continuous motion, original voice, speaking order, and lip sync. Do not stretch faces, replace motion with still frames, or let B-roll shift the narration timeline.
3. **Map speech to the edit.** Transcribe or review the script against the recording. Build phrase- or word-level timing for headings, key phrases, numbers, and enumerated points. If the supplied script uses `《...》` to mark section headings, treat those strings as on-screen headings rather than spoken copy; verify against the audio and only remove them from the recording when they were actually spoken and the user wants that correction.
4. **Plan and fetch visuals in parallel.** Create a compact edit map (`edit_map.json`) linking each spoken beat to the presenter, title, graphic, or B-roll. Download multiple B-roll candidates concurrently rather than one by one. Prefer native portrait, high-resolution footage; record source, creator or organization, URL, source time range, intended narration range, and known usage terms.
5. **Apply the visual system & optional cover.** Use the defaults in [editing-spec.md](references/editing-spec.md) and `template.json` as a starting point and scale them to the actual canvas. If a cover is requested, generate the 3:4 cover with `scripts/render_cover.py` (saving `cover-layout.json`) and attach it directly to the main render.
6. **Render fast with VideoToolbox + segmented caching.** Pre-render static graphic overlays as PNGs with Pillow and run `scripts/fast_render.py` (macOS defaults to `-hwaccel videotoolbox` + `h264_videotoolbox`, 8 s segmented SHA-256 caching, parallel segment workers, and `-c copy` concat). Render a short preview (`--preview`) or contact sheet first, revise only changed segments, then render the full version and follow [production.md](references/production.md) for delivery checks.

## Editing rules

- **Subtitles:** Off by default (show designed headings, key phrases, figures, ordinal labels, and source credits). When subtitles are requested, use clean white text with a crisp `1 px` black outline, **no blurred shadow or ghosting**, and render `一` vertically centered on the subtitle line's visual midline **without an outline**, so it does not look like `二`.
- **Optional 3:4 cover:** Off by default; selectable per video (`1080 x 1440` reference). Bold main title (`x72/y38, 110 px, lineGap 109, stroke 1 px`), bold centered subtitle (`x540/y1036, 76 px, lineGap 89, stroke 1 px`), pure-text single-column business card (`x74/y280, 22 px, lineGap 31, stroke 0 px`, `#FFE568` name + `#FAF9F6` credentials, no box), shrink-only auto-fit within `72 px` safe margin. Placed for `1.2 s` at opening (contain-fit on `#121417`) with original audio starting at `0.0 s`.
- **Circular presenter window:** When used, show head, shoulders, and upper body (down toward the waist when source allows); never show only shoulders or a face-only close-up. Check every circle-window interval before delivery.
- **Timing:** Reveal words and figures when they are spoken. Do not show a later phrase or list item before the narration reaches it.
- **Footage integrity:** Use real, relevant source footage and label illustrative, archival, or stock footage honestly. Do not fabricate a broadcaster logo, live market data, event footage, or a source credit.
- **Audio & quality:** Keep original voices clear and retain existing approved music. On macOS, always use VideoToolbox hardware encoding unless explicitly overridden; avoid unnecessary full-video re-encodes.
- **Safety:** Keep prior exports and user media. Save revisions under new filenames unless the user explicitly requests replacement. Do not upload or publish the finished video, contact people, or incur paid generation costs unless the user explicitly requests that action.

## Bundled scripts

- `scripts/fast_render.py`: Fast segmented-cached, parallel VideoToolbox FFmpeg renderer driven by `edit_map.json` (supports B-roll video/photo, circle PIP, timed PNG overlays, ASS subtitles, and integrated 1.2 s opening cover).
- `scripts/render_cover.py`: Generates the 3:4 (`1080 x 1440`) Template D cover from a video frame or image and saves editable `cover-layout.json`.
- `scripts/cover_intro.py`: Optional standalone helper to overlay a 3:4 cover onto an already-rendered 9:16 MP4 (re-encodes video, copies audio).

## References

- Read [editing-spec.md](references/editing-spec.md) when designing the composition, subtitles, cover, or motion graphics.
- Read [production.md](references/production.md) when preparing a new edit, rendering, or checking deliverables.
