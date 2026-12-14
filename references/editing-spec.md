# Editing Specification

This is the reusable default visual system derived from the supplied Template D reference. Treat measurements as a design reference, not fixed coordinates. Adapt them to the actual source, aspect ratio, platform UI safe areas, and the user's preferences.

## Canvas and hierarchy

- Default to portrait 9:16 for short-form spoken video. Keep the source aspect ratio undistorted; select a crop only after checking the speaker and important source details.
- The reference canvas is 1440 x 2560. Use a 72 px outer safe margin as a starting point and scale layout values by the output dimensions.
- Default palette: charcoal `#121417`, warm ivory `#F4F1E8`, pale yellow `#FFE7A0`, source gray `#B5B9BF`, and muted gold `#9A7A4A`.
- Use a Chinese serif such as Noto Serif SC for display titles and large figures; use a clear sans serif such as Noto Sans SC for supporting copy and credits. Use a mono font only for compact technical labels.
- Keep sections unframed and uncluttered. The speaker and relevant footage are the main visual content; titles and graphics should not obscure faces, captions, logos, or critical details.

## Presenter and source footage

- Alternate the full-frame speaker with relevant supporting footage when it helps explain the current line.
- A circular presenter window is optional. When used, show the head, shoulders, and upper body (down toward the waist when source framing allows). Preserve headroom and a stable crop; never show only shoulders/chest or an enlarged face-only close-up. Check every circle-window interval visually before delivery.
- Prefer native portrait, high-resolution source footage. Keep horizontal source footage legible; preview the portrait crop before using it, and if cropping removes key details or causes visible upscaling blur, either choose a sharper portrait clip or keep the original aspect ratio intact.
- Keep source footage in natural color and speed by default. A still image may receive a subtle push-in. Do not repeat one shot merely to fill time.
- Identify archival, illustrative, stock, or still imagery accurately. Keep source credits close enough to the media to remain understandable.

## Titles, figures, lists, and subtitles

- Default to designed editorial text instead of continuous subtitles. Place the main title near the upper-left safe area; the reference size is about 100 px on a 1440 x 2560 canvas.
- Use dark text over a light or natural presenter background and ivory text over a dark data background. Wrap long titles and reduce their rendered size as needed to stay within safe margins.
- A pale-yellow figure callout may sit in the upper-right when it does not cover the speaker. Keep the number's layout width stable while it counts; treat the reference 210 px number and 36 px label as starting sizes only.
- Put spoken ordinal labels below the title and above the supporting footage. Derive the number of items from the current narration; do not assume every list has three items.
- Stage multi-part phrases and concept graphics to match the actual spoken beats. Use motion with explicit start and end states so a frame can be previewed independently of playback history.
- Show axes, labels, or numeric values only when supported by the source data. A conceptual graphic must not look like a factual market chart.
- **Subtitles (optional, enabled per video):**
  - Off by default; enable only when requested or needed for accessibility.
  - Use clean white text (`#FFFFFF`) with a crisp `1 px` black outline (`#000000`).
  - **No blurred shadow or ghosting** (`shadow = 0`).
  - Keep the character `一` vertically centered on the subtitle line's visual midline **without an outline or shadow**, so it never renders like `二`.

## Optional 3:4 cover template

- Cover creation is off by default and selected per video.
- **Aspect ratio and canvas:** 3:4, reference `1080 x 1440`.
- **Typography and default layout** (editable per project and saved to `cover-layout.json`):
  - **Main title:** bold (`Hiragino Sans GB W6` / weight 800), default `x = 72`, `y = 38`, `fontSize = 110 px`, `lineGap = 109 px`, `strokeWidth = 1 px`, white/yellow highlight runs; avoid covering the speaker's face.
  - **Bottom subtitle:** bold (`Hiragino Sans GB W6` / weight 800), centered at `x = 540`, `y = 1036`, `fontSize = 76 px`, `lineGap = 89 px`, `strokeWidth = 1 px`.
  - **Pure-text single-column business card:** no background box (`background = none`), default `x = 74`, `y = 280`, `fontSize = 22 px`, `lineGap = 31 px`, `strokeWidth = 0 px`; name in pale yellow `#FFE568`, credentials in warm white `#FAF9F6`, single column.
- **Shrink-only auto-fit:** if any text line exceeds the `72 px` horizontal safe margin, shrink only its rendered font size (down to a minimum of `12 px`) while keeping the saved base sizes and manual coordinates intact in `cover-layout.json`.
- **Opening placement:** when enabled, place the 3:4 cover as the first visual for `1.2 s` (configurable) using contain-fit inside the 9:16 canvas with charcoal matte `#121417`. Start the original audio at `0.0 s` continuously without shifting the underlying video timeline or adding transitions/SFX.
- Generate covers with `scripts/render_cover.py` and composite the opening cover inside the main render (`scripts/fast_render.py`) to avoid an extra full-video re-encode. Use `scripts/cover_intro.py` only when adding a cover to an already-rendered MP4.

## Source and timing conventions

- Determine all title, figure, and footage times from the current recording. Reference examples and saved sample timings are not timing instructions for a new edit.
- For requested claims or current events, verify against appropriate primary or authoritative sources. Name the actual source; never substitute one broadcaster or institution for another.
- Store source URLs, creator or organization, original media range, narration range, and known usage terms with the project. Mark missing information as unknown.
- A source citation identifies the material used; it does not independently verify the whole narration or establish a license to reuse the source.
