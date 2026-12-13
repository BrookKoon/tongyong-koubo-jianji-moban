#!/usr/bin/env python3
"""Place an optional 3:4 cover over the opening of a finished portrait video."""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from fractions import Fraction


def probe(path):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,avg_frame_rate",
            "-of", "json", str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    streams = json.loads(result.stdout).get("streams", [])
    if not streams:
        raise ValueError(f"No video stream found: {path}")
    return streams[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="rendered 9:16 video")
    parser.add_argument("--cover", required=True, type=Path, help="3:4 cover image")
    parser.add_argument("--output", required=True, type=Path, help="new MP4 output path")
    parser.add_argument("--duration", type=float, default=1.2, help="opening cover duration in seconds")
    parser.add_argument("--matte", default="#121417", help="background color around the 3:4 cover")
    parser.add_argument("--overwrite", action="store_true", help="replace the output file if it exists")
    args = parser.parse_args()

    source = args.input.expanduser().resolve()
    cover = args.cover.expanduser().resolve()
    output = args.output.expanduser().resolve()
    if not source.is_file() or not cover.is_file():
        parser.error("input video and cover image must both exist")
    if source == output:
        parser.error("output must be a new path so the source video is preserved")
    if args.duration <= 0:
        parser.error("duration must be greater than zero")
    if output.exists() and not args.overwrite:
        parser.error(f"output exists (pass --overwrite to replace it): {output}")

    video = probe(source)
    width = int(video["width"])
    height = int(video["height"])
    frame_rate = video.get("avg_frame_rate", "25/1")
    fps_value = float(Fraction(frame_rate))
    output.parent.mkdir(parents=True, exist_ok=True)

    matte = args.matte.lstrip("#")
    if len(matte) != 6 or any(c not in "0123456789abcdefABCDEF" for c in matte):
        parser.error("matte must be a six-digit hex color, such as #121417")
    matte = "0x" + matte
    graph = (
        f"[1:v]loop=loop=-1:size=1:start=0,setpts=N/({fps_value:.8f}*TB),"
        f"scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
        f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color={matte},setsar=1,format=yuv420p[poster];"
        f"[0:v]scale={width}:{height}:in_range=auto:out_range=tv:flags=bilinear,format=yuv420p,setsar=1[base];"
        f"[base][poster]overlay=0:0:eof_action=pass:repeatlast=0:enable='lt(t,{args.duration})'[v]"
    )

    codec_args = (
        ["-c:v", "h264_videotoolbox", "-b:v", "10M", "-maxrate", "14M", "-allow_sw", "1"]
        if sys.platform == "darwin"
        else ["-c:v", "libx264", "-crf", "18", "-preset", "medium"]
    )
    command = [
        "ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "warning",
        "-y" if args.overwrite else "-n",
        "-i", str(source),
        "-framerate", frame_rate,
        "-i", str(cover),
        "-filter_complex", graph,
        "-map", "[v]", "-map", "0:a?", "-map_metadata", "0",
        *codec_args,
        "-pix_fmt", "yuv420p", "-r", frame_rate,
        "-c:a", "copy", "-movflags", "+faststart", str(output),
    ]
    subprocess.run(command, check=True)
    print(output)


if __name__ == "__main__":
    main()
