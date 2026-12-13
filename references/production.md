# Production and Delivery

## Start a new edit

1. Create a separate project directory and preserve all user-provided originals.
2. Inspect source duration, dimensions, frame rate, rotation metadata, color, and audio streams. Decide the working canvas from the delivery target and source quality; do not assume every input is 9:16 or 30 fps.
3. Review or transcribe the narration and align the script to the original audio. Make an edit map for each speaking beat, title, number, list item, source clip, and transition.
4. Verify current claims and selected source footage when the subject requires fact checking. Maintain a source log with URL, creator/organization, original in/out points, corresponding narration time, and known license or usage terms.
5. Build the edit with continuous presenter footage and correctly synchronized audio. Insert supporting footage without shifting the original voice or lip-sync timeline. Keep graphic layers and source media editable when the project format supports it.
6. Render a short, audio-on preview that includes each distinct graphic treatment, a presenter-to-footage transition, and any crop or timing risk. Check frame timing and readability, then revise.
7. Render the full video using a codec and quality setting appropriate to the delivery. Avoid repeated encode/decode cycles. When the user asks for minimal quality loss, compare the output with the source and explain any re-encoding; do not call a lossy render lossless.

## Final checks

- Confirm the exported file opens and decodes through its end; check duration, frame rate, frame size, and audio stream.
- Check that narration remains intelligible and synchronized with the presenter's mouth, including across edits and source-footage changes.
- Review title, list, and number timing against the spoken words. Check that no later phrase appears early.
- Inspect crop, aspect ratio, rotation, color, safe margins, face visibility, graphic overlap, and source credits.
- Confirm footage is genuinely present in the render, sources are labeled accurately, and images are distinguished from video where relevant.
- If rendering only changed intervals and joining them to the original, inspect each join for frame, audio, and timestamp continuity.
- State what was checked and disclose what could not be tested, such as playback in a particular editor.

## Deliverables

When available, provide:

- final MP4 or the requested delivery format
- editable project or timeline data and required source code
- source log and asset list, including known license information
- a short preview when requested or useful for reviewing motion
- a concise quality-check note covering frame size, duration, codec, audio synchronization, and known limitations

Never include credentials, private environment files, or unrelated source media in a published skill package.
