#!/usr/bin/env python3
"""Generate a Template-D 3:4 (1080x1440) talking-head cover with shrink-only auto-fit.

Defaults match template.json:
- Canvas: 1080x1440 (3:4), 72 px horizontal safe margin
- Main title: bold, x=72, y=38, font_size=110, line_gap=109, stroke_width=1
- Bottom subtitle: bold, centered x=540, y=1036, font_size=76, line_gap=89, stroke_width=1
- Business card: pure-text single-column (no box), x=74, y=280, font_size=22,
  line_gap=31, stroke_width=0, name=#FFE568, credentials=#FAF9F6
"""

import argparse
import io
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps

SIZE = (1080, 1440)
DEFAULT_LAYOUT = {
    "safe_margin": 72,
    "min_font_size": 12,
    "title": {"x": 72, "y": 38, "font_size": 110, "line_gap": 109, "stroke_width": 1},
    "subtitle": {"x": 540, "y": 1036, "font_size": 76, "line_gap": 89, "stroke_width": 1, "alignment": "center"},
    "card": {"x": 74, "y": 280, "font_size": 22, "line_gap": 31, "stroke_width": 0},
}
COLORS = {
    "white": (250, 249, 246, 255),
    "yellow": (255, 229, 104, 255),
}

TITLE_FONT_CANDIDATES = [
    ("/System/Library/Fonts/Hiragino Sans GB.ttc", 2),
    ("/System/Library/Fonts/PingFang.ttc", 8),
    ("/System/Library/Fonts/STHeiti Medium.ttc", 0),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0),
]
CARD_FONT_CANDIDATES = [
    ("/System/Library/Fonts/PingFang.ttc", 5),
    ("/System/Library/Fonts/Hiragino Sans GB.ttc", 0),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 0),
]
CARD_NAME_FONT_CANDIDATES = [
    ("/System/Library/Fonts/PingFang.ttc", 8),
    ("/System/Library/Fonts/Hiragino Sans GB.ttc", 2),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0),
]


def resolve_font(custom_path, custom_index, candidates):
    if custom_path:
        p = Path(custom_path).expanduser()
        if not p.is_file():
            raise FileNotFoundError(f"Font not found: {p}")
        return str(p), custom_index
    for path, idx in candidates:
        if Path(path).is_file():
            return path, idx
    raise FileNotFoundError("No suitable CJK font found; pass title_font / card_font in cover-layout.json")


def extract_frame(video_path, seconds):
    data = subprocess.check_output([
        "ffmpeg", "-hide_banner", "-loglevel", "error",
        "-ss", str(seconds), "-i", str(video_path),
        "-frames:v", "1", "-f", "image2pipe", "-vcodec", "mjpeg", "pipe:1",
    ])
    return Image.open(io.BytesIO(data)).convert("RGB")


def normalize_runs(line):
    """Accept either a plain string, or a list of [text, color] pairs."""
    if isinstance(line, str):
        return [(line, "white")]
    return [(item[0], item[1] if len(item) > 1 else "white") for item in line]


def fit_font(draw, runs, font_path, base_size, max_width, *, index=0, min_size=12):
    size = int(base_size)
    while size > min_size:
        fnt = ImageFont.truetype(font_path, size, index=index)
        if sum(draw.textlength(text, font=fnt) for text, _ in runs) <= max_width:
            return fnt
        size -= 1
    return ImageFont.truetype(font_path, min_size, index=index)


def draw_runs(draw, runs, fnt, y, *, centered=False, x=72, stroke_width=0):
    width = sum(draw.textlength(text, font=fnt) for text, _ in runs)
    if centered:
        x = (SIZE[0] - width) / 2
    for text, color_key in runs:
        rgba = COLORS.get(color_key, COLORS["white"])
        draw.text((x + 2, y + 3), text, font=fnt, fill=(0, 0, 0, 170))
        draw.text((x, y), text, font=fnt, fill=rgba, stroke_width=stroke_width, stroke_fill=rgba)
        x += draw.textlength(text, font=fnt)


def merge_layout(user_layout):
    merged = json.loads(json.dumps(DEFAULT_LAYOUT))
    if not user_layout:
        return merged
    for key, val in user_layout.items():
        if isinstance(val, dict) and isinstance(merged.get(key), dict):
            merged[key].update(val)
        else:
            merged[key] = val
    return merged


def render_cover(cfg, base_dir):
    layout = merge_layout(cfg.get("layout"))
    safe = int(layout["safe_margin"])
    min_sz = int(layout["min_font_size"])

    if cfg.get("source_image"):
        img_path = (base_dir / cfg["source_image"]).resolve()
        src = Image.open(img_path).convert("RGB")
    elif cfg.get("source_video"):
        vid_path = (base_dir / cfg["source_video"]).resolve()
        src = extract_frame(vid_path, float(cfg.get("frame_time", 8.0)))
    else:
        raise ValueError("cover-layout.json requires either 'source_image' or 'source_video'")

    centering = tuple(cfg.get("centering", [0.5, 0.47]))
    image = ImageOps.fit(src, SIZE, Image.Resampling.LANCZOS, centering=centering)
    image = ImageEnhance.Brightness(image).enhance(float(cfg.get("brightness", 0.91))).convert("RGBA")

    shade = Image.new("RGBA", SIZE, (0, 0, 0, 0))
    shade_draw = ImageDraw.Draw(shade)
    for y in range(510):
        alpha = round(180 * (1 - y / 510) ** 1.35)
        shade_draw.line((0, y, SIZE[0], y), fill=(8, 10, 12, alpha))
    if cfg.get("subtitle"):
        shade_draw.rectangle((0, 1010, SIZE[0], 1245), fill=(9, 10, 12, 155))
    image.alpha_composite(shade)

    draw = ImageDraw.Draw(image)
    title_font_path, title_font_idx = resolve_font(
        cfg.get("title_font"), int(cfg.get("title_font_index", 2)), TITLE_FONT_CANDIDATES
    )
    card_font_path, card_font_idx = resolve_font(
        cfg.get("card_font"), int(cfg.get("card_font_index", 5)), CARD_FONT_CANDIDATES
    )
    name_font_path, name_font_idx = resolve_font(
        cfg.get("card_name_font"), int(cfg.get("card_name_font_index", 8)), CARD_NAME_FONT_CANDIDATES
    )

    title_cfg = layout["title"]
    for idx, line in enumerate(cfg.get("title", [])):
        runs = normalize_runs(line)
        fnt = fit_font(
            draw, runs, title_font_path, title_cfg["font_size"],
            SIZE[0] - safe - title_cfg["x"], index=title_font_idx, min_size=min_sz,
        )
        draw_runs(
            draw, runs, fnt, title_cfg["y"] + idx * title_cfg["line_gap"],
            x=title_cfg["x"], stroke_width=int(title_cfg["stroke_width"]),
        )

    card_data = cfg.get("business_card") or {}
    card_cfg = layout["card"]
    name = card_data.get("name", "")
    credentials = card_data.get("credentials", [])
    if name:
        name_fnt = fit_font(
            draw, [(name, "yellow")], name_font_path, card_cfg["font_size"] + 4,
            SIZE[0] - safe - card_cfg["x"], index=name_font_idx, min_size=min_sz,
        )
        draw.text((card_cfg["x"] + 1, card_cfg["y"] + 2), name, font=name_fnt, fill=(0, 0, 0, 150))
        draw.text(
            (card_cfg["x"], card_cfg["y"]), name, font=name_fnt, fill=COLORS["yellow"],
            stroke_width=int(card_cfg["stroke_width"]), stroke_fill=COLORS["yellow"],
        )
    for idx, text in enumerate(credentials):
        cred_fnt = fit_font(
            draw, [(text, "white")], card_font_path, card_cfg["font_size"],
            SIZE[0] - safe - card_cfg["x"], index=card_font_idx, min_size=min_sz,
        )
        y = card_cfg["y"] + (card_cfg["font_size"] + 14 if name else 0) + idx * card_cfg["line_gap"]
        draw.text((card_cfg["x"] + 2, y + 2), text, font=cred_fnt, fill=(0, 0, 0, 150))
        draw.text(
            (card_cfg["x"], y), text, font=cred_fnt, fill=COLORS["white"],
            stroke_width=int(card_cfg["stroke_width"]), stroke_fill=COLORS["white"],
        )

    sub_cfg = layout["subtitle"]
    centered = sub_cfg.get("alignment", "center") == "center"
    for idx, line in enumerate(cfg.get("subtitle", [])):
        runs = normalize_runs(line)
        max_w = (SIZE[0] - safe * 2) if centered else (SIZE[0] - safe - sub_cfg["x"])
        fnt = fit_font(
            draw, runs, title_font_path, sub_cfg["font_size"],
            max_w, index=title_font_idx, min_size=min_sz,
        )
        draw_runs(
            draw, runs, fnt, sub_cfg["y"] + idx * sub_cfg["line_gap"],
            centered=centered, x=sub_cfg["x"], stroke_width=int(sub_cfg["stroke_width"]),
        )

    if cfg.get("border", True):
        draw.rectangle((4, 4, SIZE[0] - 5, SIZE[1] - 5), outline=COLORS["white"], width=5)

    out_path = (base_dir / cfg.get("output", "cover_3x4.jpg")).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    image.convert("RGB").save(out_path, quality=94, optimize=True, subsampling=0)
    return out_path


def write_example(path):
    example = {
        "source_video": "raw/input.mp4",
        "frame_time": 8.0,
        "output": "out/cover_3x4.jpg",
        "title": [
            [["Main Title Line 1", "white"]],
            [["Highlighted Line 2", "yellow"]],
        ],
        "subtitle": [
            [["Bottom Subtitle Line 1", "white"]],
            [["Key Takeaway", "yellow"]],
        ],
        "business_card": {
            "name": "Speaker Name",
            "credentials": ["Role or Title 1", "Credential 2"],
        },
        "layout": DEFAULT_LAYOUT,
    }
    Path(path).write_text(json.dumps(example, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", nargs="?", type=Path, help="path to cover-layout.json")
    parser.add_argument("--init-config", type=Path, help="write a starter cover-layout.json and exit")
    args = parser.parse_args()

    if args.init_config:
        write_example(args.init_config)
        print(args.init_config.resolve())
        return
    if not args.config:
        parser.error("provide cover-layout.json or --init-config")

    cfg_path = args.config.expanduser().resolve()
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    output = render_cover(cfg, cfg_path.parent)
    print(output)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"render_cover error: {exc}", file=sys.stderr)
        sys.exit(1)
