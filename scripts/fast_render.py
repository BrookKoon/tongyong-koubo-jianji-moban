#!/usr/bin/env python3
"""Fast segmented-cached, parallel VideoToolbox FFmpeg renderer for talking-head videos.

Key speedups over ad-hoc scripts:
1. macOS defaults to -hwaccel videotoolbox + h264_videotoolbox (or hevc_videotoolbox).
2. Splits timeline along B-roll cut boundaries + fixed N-second chunks with per-segment SHA-256
   caching, so editing one title or B-roll shot only re-renders the affected segment(s).
3. Renders uncached segments in parallel across multiple FFmpeg workers (great on M2-M6).
4. Integrates optional 1.2 s 3:4 cover directly into segment 0 (no second full re-encode).
5. Concatenates video segments with -c:v copy and muxes original audio in one fast pass.
"""

import argparse
import concurrent.futures
import hashlib
import json
import math
import os
import shlex
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

from PIL import Image, ImageDraw


def probe(path):
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_streams", "-show_format",
            "-of", "json", str(path),
        ],
        text=True,
    )
    return json.loads(out)


def file_fingerprint(path):
    p = Path(path)
    st = p.stat()
    return f"{p.resolve()}:{st.st_size}:{st.st_mtime_ns}"


def ensure_circle_mask(mask_path, diameter):
    mask_path.parent.mkdir(parents=True, exist_ok=True)
    if mask_path.is_file():
        return mask_path
    scale = 4
    big = diameter * scale
    img = Image.new("L", (big, big), 0)
    draw = ImageDraw.Draw(img)
    draw.ellipse((0, 0, big - 1, big - 1), fill=255)
    img = img.resize((diameter, diameter), Image.Resampling.LANCZOS)
    img.save(mask_path)
    return mask_path


def ensure_circle_border(border_path, diameter, color_hex="#FFE7A0", width=4):
    border_path.parent.mkdir(parents=True, exist_ok=True)
    if border_path.is_file():
        return border_path
    pad = width + 2
    size = diameter + pad * 2
    scale = 4
    big = size * scale
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    hex_clean = color_hex.lstrip("#")
    rgb = tuple(int(hex_clean[i : i + 2], 16) for i in (0, 2, 4))
    inset = pad * scale
    draw.ellipse(
        (inset, inset, big - inset - 1, big - inset - 1),
        outline=(*rgb, 240),
        width=width * scale,
    )
    img = img.resize((size, size), Image.Resampling.LANCZOS)
    img.save(border_path)
    return border_path


def resolve_codec(requested, bitrate, maxrate):
    if requested == "auto":
        requested = "h264_videotoolbox" if sys.platform == "darwin" else "libx264"
    if requested in ("h264_videotoolbox", "hevc_videotoolbox"):
        args = [
            "-c:v", requested,
            "-b:v", bitrate,
            "-maxrate", maxrate,
            "-allow_sw", "1",
        ]
        if requested == "h264_videotoolbox":
            args += ["-profile:v", "high"]
        else:
            args += ["-tag:v", "hvc1"]
        return requested, args
    return requested, ["-c:v", "libx264", "-preset", "medium", "-crf", "18"]


def build_segment(
    cfg,
    base_dir,
    work_dir,
    first_frame,
    last_frame,
    fps,
    width,
    height,
    codec_name,
    codec_args,
    mask_path,
    border_path,
    target_path,
):
    start = first_frame / fps
    end = last_frame / fps
    seg_frames = last_frame - first_frame
    source = (base_dir / cfg["source"]).resolve()

    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y"]
    if sys.platform == "darwin" and "videotoolbox" in codec_name:
        cmd += ["-hwaccel", "videotoolbox"]

    input_idx = 0
    tracked_files = [source]

    def add_video_input(path, seek_sec=0.0, loop=False):
        nonlocal input_idx
        if loop:
            cmd.extend(["-stream_loop", "-1"])
        if seek_sec > 0:
            cmd.extend(["-ss", f"{seek_sec:.6f}"])
        cmd.extend(["-i", str(path)])
        tracked_files.append(Path(path))
        idx = input_idx
        input_idx += 1
        return idx

    def add_still_input(path):
        nonlocal input_idx
        cmd.extend(["-loop", "1", "-framerate", f"{fps:.6f}", "-i", str(path)])
        tracked_files.append(Path(path))
        idx = input_idx
        input_idx += 1
        return idx

    src_idx = add_video_input(source, seek_sec=start)
    graph = [
        f"[{src_idx}:v]fps={fps:.6f},setpts=PTS-STARTPTS,"
        f"scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height},setsar=1,format=yuv420p[base]"
    ]
    current = "base"
    serial = 0

    # Active B-roll for this segment (cut boundaries guarantee at most one active B-roll)
    active_shot = None
    for shot in cfg.get("broll", []):
        if shot["start"] <= start + 1e-4 and shot["end"] >= end - 1e-4:
            active_shot = shot
            break

    if active_shot:
        broll_path = (base_dir / active_shot["file"]).resolve()
        fit = active_shot.get("fit", "cover")
        is_image = active_shot.get("type") == "image" or broll_path.suffix.lower() in (
            ".png", ".jpg", ".jpeg", ".webp",
        )
        if is_image:
            b_idx = add_still_input(broll_path)
        else:
            offset = max(0.0, float(active_shot.get("source_in", 0.0)) + (start - float(active_shot["start"])))
            b_idx = add_video_input(broll_path, seek_sec=offset, loop=bool(active_shot.get("loop", True)))

        if fit == "contain":
            matte = active_shot.get("matte", "#121417").lstrip("#")
            b_filter = (
                f"[{b_idx}:v]fps={fps:.6f},setpts=PTS-STARTPTS,"
                f"scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
                f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=0x{matte},setsar=1,format=yuv420p[broll]"
            )
        else:
            b_filter = (
                f"[{b_idx}:v]fps={fps:.6f},setpts=PTS-STARTPTS,"
                f"scale={width}:{height}:force_original_aspect_ratio=increase,"
                f"crop={width}:{height},setsar=1,format=yuv420p[broll]"
            )
        graph.append(b_filter)
        current = "broll"

        pw = cfg.get("presenter_window")
        if pw and active_shot.get("show_presenter_window", True):
            cw, ch, cx, cy = pw["crop"]
            diam = int(pw.get("diameter", 310))
            px = int(pw.get("x", width - diam - 54))
            py = int(pw.get("y", int(height * 0.42)))
            pip_src = add_video_input(source, seek_sec=start)
            mask_idx = add_still_input(mask_path)
            graph.append(
                f"[{pip_src}:v]fps={fps:.6f},setpts=PTS-STARTPTS,"
                f"crop={cw}:{ch}:{cx}:{cy},scale={diam}:{diam}:flags=lanczos,setsar=1,format=rgba[pip_raw]"
            )
            graph.append(f"[{mask_idx}:v]setpts=PTS-STARTPTS,format=gray[pip_mask]")
            graph.append("[pip_raw][pip_mask]alphamerge[pip]")
            graph.append(f"[{current}][pip]overlay={px}:{py}:shortest=1[with_pip]")
            current = "with_pip"
            if border_path:
                bw = int(pw.get("border_width", 4)) + 2
                bdr_idx = add_still_input(border_path)
                graph.append(f"[{bdr_idx}:v]setpts=PTS-STARTPTS,format=rgba[pip_bdr]")
                graph.append(f"[{current}][pip_bdr]overlay={px - bw}:{py - bw}:shortest=1[with_pip_bdr]")
                current = "with_pip_bdr"

    # Timed static PNG overlays
    for ov in cfg.get("overlays", []):
        o_start = float(ov["start"])
        o_end = float(ov["end"])
        if o_end <= start + 1e-5 or o_start >= end - 1e-5:
            continue
        ov_path = (base_dir / ov["file"]).resolve()
        ov_idx = add_still_input(ov_path)
        local_s = max(0.0, o_start - start)
        local_e = min(end - start, o_end - start)
        x = int(ov.get("x", 0))
        y = int(ov.get("y", 0))
        tag = f"ov{serial}"
        out_tag = f"comp{serial}"
        serial += 1
        ov_filters = ["format=rgba", "setpts=PTS-STARTPTS"]
        if ov.get("fade"):
            ov_filters.append(f"fade=t=in:st={local_s:.6f}:d=0.12:alpha=1")
            ov_filters.append(f"fade=t=out:st={max(0.0, local_e - 0.12):.6f}:d=0.12:alpha=1")
        graph.append(f"[{ov_idx}:v]{','.join(ov_filters)}[{tag}]")
        graph.append(
            f"[{current}][{tag}]overlay={x}:{y}:eof_action=pass:repeatlast=0:"
            f"enable='gte(t,{local_s:.6f})*lt(t,{local_e:.6f})'[{out_tag}]"
        )
        current = out_tag

    # Optional ASS subtitles (shifted to segment start via setpts)
    if cfg.get("subtitles_ass"):
        ass_path = (base_dir / cfg["subtitles_ass"]).resolve()
        tracked_files.append(ass_path)
        escaped = str(ass_path).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
        graph.append(
            f"[{current}]setpts=PTS+{start:.6f}/TB,ass='{escaped}',setpts=PTS-STARTPTS[with_sub]"
        )
        current = "with_sub"

    # Optional 3:4 opening cover integrated into segment 0 (no second full re-encode)
    cover_image = cfg.get("cover_image")
    cover_dur = float(cfg.get("cover_duration", 1.2))
    if cover_image and start < cover_dur - 1e-5:
        cov_path = (base_dir / cover_image).resolve()
        cov_idx = add_still_input(cov_path)
        matte = cfg.get("cover_matte", "#121417").lstrip("#")
        local_cov_end = min(end - start, cover_dur - start)
        graph.append(
            f"[{cov_idx}:v]setpts=PTS-STARTPTS,"
            f"scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=0x{matte},setsar=1,format=rgba[cover]"
        )
        graph.append(
            f"[{current}][cover]overlay=0:0:eof_action=pass:repeatlast=0:"
            f"enable='lt(t,{local_cov_end:.6f})'[covered]"
        )
        current = "covered"

    graph.append(f"[{current}]format=yuv420p[vout]")
    graph_text = ";\n".join(graph)
    graph_path = work_dir / f"seg_{first_frame:06d}_{last_frame:06d}.ffgraph"
    graph_path.write_text(graph_text, encoding="utf-8")

    gop = max(1, round(fps * 2))
    cmd.extend([
        "-filter_complex_script", str(graph_path),
        "-map", "[vout]", "-an",
        "-frames:v", str(seg_frames),
        "-r", f"{fps:.6f}",
        *codec_args,
        "-pix_fmt", "yuv420p",
        "-g", str(gop),
        "-video_track_timescale", "12800",
        "-movflags", "+faststart",
        str(target_path),
    ])

    sig_hash = hashlib.sha256()
    sig_hash.update(graph_text.encode("utf-8"))
    sig_hash.update(shlex.join(codec_args).encode("utf-8"))
    for fp in sorted({file_fingerprint(p) for p in tracked_files}):
        sig_hash.update(fp.encode("utf-8"))
    return cmd, sig_hash.hexdigest()


def render_one_segment(job):
    idx, total, cmd, signature, target, stamp, log_path, expected_frames, use_cache = job
    if use_cache and target.is_file() and stamp.is_file() and stamp.read_text(encoding="utf-8").strip() == signature:
        return idx, total, target, True

    with log_path.open("w", encoding="utf-8") as log_file:
        result = subprocess.run(cmd, stderr=log_file, timeout=300)
    if result.returncode != 0:
        tail = log_path.read_text(encoding="utf-8", errors="replace")[-4000:]
        raise RuntimeError(f"Segment {target.name} failed:\n{tail}")

    meta = probe(target)
    vstream = next(s for s in meta["streams"] if s["codec_type"] == "video")
    actual_frames = int(vstream.get("nb_frames", expected_frames))
    if actual_frames != expected_frames:
        raise RuntimeError(f"Segment {target.name}: expected {expected_frames} frames, got {actual_frames}")
    stamp.write_text(signature, encoding="utf-8")
    return idx, total, target, False


def write_example(path):
    example = {
        "source": "raw/input.mp4",
        "output": "out/final_video.mp4",
        "width": 1080,
        "height": 1920,
        "cover_image": "out/cover_3x4.jpg",
        "cover_duration": 1.2,
        "cover_matte": "#121417",
        "presenter_window": {
            "crop": [720, 720, 180, 320],
            "diameter": 310,
            "x": 716,
            "y": 800,
            "border_color": "#FFE7A0",
            "border_width": 4,
        },
        "broll": [
            {
                "start": 8.0,
                "end": 14.5,
                "file": "broll/clip1.mp4",
                "type": "video",
                "fit": "cover",
                "source_in": 0.0,
                "show_presenter_window": True,
            }
        ],
        "overlays": [
            {
                "start": 1.2,
                "end": 8.0,
                "file": "work/title_card.png",
                "x": 0,
                "y": 0,
                "fade": False,
            }
        ],
        "subtitles_ass": "",
        "audio_filter": "",
    }
    Path(path).write_text(json.dumps(example, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edit_map", nargs="?", type=Path, help="path to edit_map.json")
    parser.add_argument("--init-example", type=Path, help="write a starter edit_map.json and exit")
    parser.add_argument("--preview", action="store_true", help="render only the opening preview")
    parser.add_argument("--preview-seconds", type=float, default=12.0, help="preview length in seconds")
    parser.add_argument("--segment-seconds", type=float, default=8.0, help="max segment chunk length")
    parser.add_argument("--workers", type=int, default=min(4, max(1, os.cpu_count() or 2)), help="parallel FFmpeg workers")
    parser.add_argument("--codec", default="auto", choices=["auto", "h264_videotoolbox", "hevc_videotoolbox", "libx264"])
    parser.add_argument("--bitrate", default="10M", help="target bitrate for VideoToolbox")
    parser.add_argument("--maxrate", default="14M", help="max bitrate for VideoToolbox")
    parser.add_argument("--no-cache", action="store_true", help="ignore cached segment hashes")
    args = parser.parse_args()

    if args.init_example:
        write_example(args.init_example)
        print(args.init_example.resolve())
        return
    if not args.edit_map:
        parser.error("provide edit_map.json or --init-example")

    map_path = args.edit_map.expanduser().resolve()
    base_dir = map_path.parent
    cfg = json.loads(map_path.read_text(encoding="utf-8"))

    source = (base_dir / cfg["source"]).resolve()
    if not source.is_file():
        raise FileNotFoundError(f"Source video not found: {source}")

    info = probe(source)
    vstream = next(s for s in info["streams"] if s["codec_type"] == "video")
    src_fps = float(Fraction(vstream.get("avg_frame_rate") or vstream.get("r_frame_rate") or "30/1"))
    fps = float(cfg.get("fps") or src_fps)
    duration = float(vstream.get("duration") or info["format"]["duration"])
    total_frames = int(round(duration * fps))
    final_frame = min(total_frames, int(round(args.preview_seconds * fps))) if args.preview else total_frames

    width = int(cfg.get("width", 1080))
    height = int(cfg.get("height", 1920))
    codec_name, codec_args = resolve_codec(args.codec, args.bitrate, args.maxrate)

    out_path = (base_dir / cfg["output"]).resolve()
    if args.preview:
        out_path = out_path.with_name(out_path.stem + "_preview" + out_path.suffix)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    work_dir = base_dir / ".fast_render_cache" / out_path.stem
    seg_dir = work_dir / "segments"
    seg_dir.mkdir(parents=True, exist_ok=True)

    mask_path = border_path = None
    if cfg.get("presenter_window"):
        pw = cfg["presenter_window"]
        diam = int(pw.get("diameter", 310))
        mask_path = ensure_circle_mask(work_dir / f"circle_mask_{diam}.png", diam)
        if pw.get("border_width", 4) > 0:
            border_path = ensure_circle_border(
                work_dir / f"circle_border_{diam}.png",
                diam,
                pw.get("border_color", "#FFE7A0"),
                int(pw.get("border_width", 4)),
            )

    # Split along B-roll boundaries + cover end + fixed segment-seconds intervals
    boundaries = {0, final_frame}
    if cfg.get("cover_image"):
        boundaries.add(min(final_frame, round(float(cfg.get("cover_duration", 1.2)) * fps)))
    for shot in cfg.get("broll", []):
        boundaries.add(round(float(shot["start"]) * fps))
        boundaries.add(round(float(shot["end"]) * fps))
    step = max(1, round(args.segment_seconds * fps))
    boundaries.update(range(step, final_frame, step))
    sorted_bounds = sorted(b for b in boundaries if 0 <= b <= final_frame)

    jobs = []
    manifest_lines = []
    total_segs = len(sorted_bounds) - 1
    for idx, (f0, f1) in enumerate(zip(sorted_bounds, sorted_bounds[1:]), 1):
        if f1 <= f0:
            continue
        seg_file = seg_dir / f"{f0:06d}_{f1:06d}.mp4"
        stamp_file = seg_file.with_suffix(".sha256")
        log_file = work_dir / f"seg_{f0:06d}_{f1:06d}.log"
        cmd, sig = build_segment(
            cfg, base_dir, work_dir, f0, f1, fps, width, height,
            codec_name, codec_args, mask_path, border_path, seg_file,
        )
        jobs.append((idx, total_segs, cmd, sig, seg_file, stamp_file, log_file, f1 - f0, not args.no_cache))
        manifest_lines.append(f"file '{seg_file}'")

    print(f"fast_render: {total_segs} segments, codec={codec_name}, workers={args.workers}", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = [pool.submit(render_one_segment, job) for job in jobs]
        for fut in concurrent.futures.as_completed(futures):
            idx, total, seg_file, cached = fut.result()
            status = "cached" if cached else "rendered"
            print(f"  [{idx}/{total}] {seg_file.name} ({status})", flush=True)

    concat_path = work_dir / "concat.txt"
    concat_path.write_text("\n".join(manifest_lines) + "\n", encoding="utf-8")

    audio_args = ["-c:a", "copy"]
    if cfg.get("audio_filter"):
        audio_args = ["-af", cfg["audio_filter"], "-c:a", "aac", "-b:a", "192k"]

    mux_cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "warning", "-nostdin", "-y",
        "-f", "concat", "-safe", "0", "-i", str(concat_path),
        "-i", str(source),
        "-map", "0:v:0", "-map", "1:a?",
        "-c:v", "copy", *audio_args,
        "-t", f"{final_frame / fps:.6f}",
        "-movflags", "+faststart",
        str(out_path),
    ]
    subprocess.run(mux_cmd, check=True)
    print(f"DONE: {out_path}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"fast_render error: {exc}", file=sys.stderr)
        sys.exit(1)
