# Production and Delivery

## Fast rendering and performance rules

To keep turnaround fast and consistent across Apple Silicon Macs (M1–M6) and other machines:

1. **Always use hardware encoding on macOS:**
   - Default to `-hwaccel videotoolbox` and `-c:v h264_videotoolbox` (or `hevc_videotoolbox` for 1440p/4K deliveries) with sufficient bitrate (`8M`–`14M` for 1080p, `14M`–`20M` for 1440p) and `-allow_sw 1`.
   - Do **not** fall back to CPU `libx264` on macOS unless the user explicitly asks for software encoding or VideoToolbox fails.
2. **Use the bundled fast renderer (`scripts/fast_render.py`) instead of rewriting FFmpeg scripts from scratch:**
   - Pre-render static text/header/card/callout overlays once as transparent PNGs with Pillow (`PIL`).
   - Do **not** use frame-by-frame headless browser screenshots or MoviePy for standard editorial overlays.
   - `scripts/fast_render.py` splits the timeline along B-roll cut boundaries and 8-second intervals, hashes each segment (`sha256`), renders uncached segments **in parallel**, and concatenates them with `-c copy` + original audio. Revising one B-roll shot or title only re-renders the affected segment(s).
3. **Fetch B-roll in parallel:**
   - When sourcing multiple B-roll clips or images, download candidates concurrently (e.g. parallel HTTP requests / worker pool) instead of one by one.
4. **Minimize back-and-forth preview turns:**
   - Generate a single contact sheet of key timestamps (plus a short 8–12 s audio-on preview clip when motion/timing is complex) instead of inspecting one frame per turn.
5. **Composite optional covers in the main render:**
   - Pass `"cover_image"` into `scripts/fast_render.py` so the 1.2 s 3:4 cover is burned into segment 0 during the primary render, avoiding a second full-video re-encode.

## Start a new edit

1. Create a separate project directory and preserve all user-provided originals.
2. Inspect source duration, dimensions, frame rate, rotation metadata, color, and audio streams. Decide the working canvas from the delivery target and source quality; do not assume every input is 9:16 or 30 fps.
3. Review or transcribe the narration and align the script to the original audio. Make an edit map (`edit_map.json`) for each speaking beat, title, number, list item, source clip, and transition.
4. Verify current claims and selected source footage when the subject requires fact checking. Maintain a source log with URL, creator/organization, original in/out points, corresponding narration time, and known license or usage terms.
5. Build the edit with continuous presenter footage and correctly synchronized audio. Insert supporting footage without shifting the original voice or lip-sync timeline. Keep graphic layers and source media editable when the project format supports it.
6. If the video uses a cover, generate the 3:4 cover via `scripts/render_cover.py` (saving `cover-layout.json`) and attach it to `edit_map.json`.
7. Render a short, audio-on preview (`scripts/fast_render.py edit_map.json --preview`) that covers the key graphic treatment, presenter-to-footage transition, circle-window framing, and any timing risk. Check it, revise, then run the full render (`scripts/fast_render.py edit_map.json`).

## Final checks

- Confirm the exported file opens and decodes through its end; check duration, frame rate, frame size, and audio stream.
- Check that narration remains intelligible and synchronized with the presenter's mouth, including across edits and source-footage changes.
- Review title, list, and number timing against the spoken words. Check that no later phrase appears early.
- If subtitles are enabled, verify crisp `1 px` black outline, no blurred shadow/ghosting, and that `一` is vertically centered without an outline.
- Inspect crop, aspect ratio, rotation, color, safe margins, circle-window framing (head + shoulders + upper body), graphic overlap, and source credits.
- Confirm footage is genuinely present in the render, sources are labeled accurately, and images are distinguished from video where relevant.
- When using segmented rendering + `-c copy` concat, verify exact frame count per segment and clean audio/video continuity across joins.
- State what was checked and disclose what could not be tested, such as playback in a particular editor.

## Deliverables

When available, provide:

- final MP4 or the requested delivery format
- editable project or timeline data (`edit_map.json`, `cover-layout.json`) and required source code
- source log and asset list, including known license information
- a short preview or contact sheet when requested or useful for reviewing motion
- a concise quality-check note covering frame size, duration, codec, audio synchronization, and known limitations

Never include credentials, private environment files, or unrelated source media in a published skill package.
