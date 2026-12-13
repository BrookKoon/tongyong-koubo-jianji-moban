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
- A circular presenter window is optional. When used, show the head, shoulders, and as much of the upper body as composition allows. Preserve headroom and a stable crop; do not enlarge the face to fill the circle.
- Keep horizontal source footage legible. Preserve important people, objects, and broadcaster marks when permitted; do not force a narrow crop that removes context. Review the actual portrait crop before using it.
- Keep source footage in natural color and speed by default. A still image may receive a subtle push-in. Do not repeat one shot merely to fill time.
- Identify archival, illustrative, stock, or still imagery accurately. Keep source credits close enough to the media to remain understandable.

## Titles, figures, and lists

- Default to designed editorial text instead of continuous subtitles. Place the main title near the upper-left safe area; the reference size is about 100 px on a 1440 x 2560 canvas.
- Use dark text over a light or natural presenter background and ivory text over a dark data background. Wrap long titles and reduce their rendered size as needed to stay within safe margins.
- A pale-yellow figure callout may sit in the upper-right when it does not cover the speaker. Keep the number's layout width stable while it counts; treat the reference 210 px number and 36 px label as starting sizes only.
- Put spoken ordinal labels below the title and above the supporting footage. Derive the number of items from the current narration; do not assume every list has three items.
- Stage multi-part phrases and concept graphics to match the actual spoken beats. Use motion with explicit start and end states so a frame can be previewed independently of playback history.
- Show axes, labels, or numeric values only when supported by the source data. A conceptual graphic must not look like a factual market chart.
- If subtitles are requested, use high-contrast text with a crisp outline and avoid blur or shadow that changes character shapes.

## Optional cover

- Cover creation is off by default and is selected per video. A 3:4 cover can be placed inside the opening 9:16 frame using contain-fit and a charcoal matte.
- Keep cover title, subtitle, and optional byline independently editable. Shrink text only as needed to fit the safe area; preserve the chosen base sizes and positions in the project.
- The reference opening lasts 1.2 seconds. Keep the original audio starting at zero and leave the underlying video timeline in place.
- `scripts/cover_intro.py` is an optional FFmpeg helper. It re-encodes the video stream and copies the original audio stream; use the normal project renderer when quality or codec constraints require different settings.

## Source and timing conventions

- Determine all title, figure, and footage times from the current recording. Reference examples and saved sample timings are not timing instructions for a new edit.
- For requested claims or current events, verify against appropriate primary or authoritative sources. Name the actual source; never substitute one broadcaster or institution for another.
- Store source URLs, creator or organization, original media range, narration range, and known usage terms with the project. Mark missing information as unknown.
- A source citation identifies the material used; it does not independently verify the whole narration or establish a license to reuse the source.
