#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Convert 16:9 (1920x1080) Naitang Master MP4 -> Premium Editorial 9:16 (1080x1920) Xiaohongshu Vertical MP4.
- ZERO ugly black bars: live motion-synced blurred festive bokeh background fills 1080x1920
- ZERO chart/PiP/subtitle cropping: full 1080x608 16:9 cinema window centered at y=636..1244 with luminous gold rim
- High-contrast 2-line editorial hook headline in top safe zone (y=190..560)
- Sleek frosted glass series/source badge in lower safe zone (y=1290..1460, cleanly above Xiaohongshu bottom UI)
- Exact audio stream preservation (zero A/V drift!) + BT.709 30fps H.264 high-bitrate output
"""
import argparse, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
WIN_W, WIN_H = 1080, 608
WIN_Y = 636  # 636..1244

FONT_BOLD_CANDIDATES = [
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/Library/Fonts/Arial Unicode.ttf",
]

def load_font(size: int, index: int = 0):
    for fp in FONT_BOLD_CANDIDATES:
        if Path(fp).is_file():
            try:
                return ImageFont.truetype(fp, size=size, index=index)
            except Exception:
                try:
                    return ImageFont.truetype(fp, size=size)
                except Exception:
                    pass
    return ImageFont.load_default()

def split_two_lines(title: str, max_chars_per_line: int = 12):
    t = title.replace("\\n", "\n").strip()
    if "\n" in t:
        parts = [p.strip() for p in t.split("\n") if p.strip()]
        return parts[:2]
    if len(t) <= max_chars_per_line:
        return [t]
    # Try splitting cleanly at punctuation near middle
    mid = len(t) // 2
    best = None
    for sep in ["？", "！", "，", "：", " ", "、"]:
        for idx, ch in enumerate(t):
            if ch == sep and 4 <= idx <= len(t) - 4:
                if best is None or abs(idx - mid) < abs(best - mid):
                    best = idx
    if best is not None:
        return [t[:best + 1].strip(), t[best + 1:].strip()]
    return [t[:mid], t[mid:]]

def build_overlay_png(out_png: Path, title: str, badge: str, footer: str, accent_rgb=(245, 199, 108)):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)

    # Soft vertical gradient scrim top & bottom so editorial text always pops
    for y in range(0, WIN_Y):
        a = int(175 * (1.0 - (y / WIN_Y) * 0.45))
        draw.line([(0, y), (W, y)], fill=(8, 10, 18, a))
    for y in range(WIN_Y + WIN_H, H):
        t = (y - (WIN_Y + WIN_H)) / max(1, H - (WIN_Y + WIN_H))
        a = int(130 + 85 * t)
        draw.line([(0, y), (W, y)], fill=(8, 10, 18, min(220, a)))

    # Top eyebrow pill (y=215..278)
    f_badge = load_font(30)
    bb = draw.textbbox((0, 0), badge, font=f_badge)
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    px, py = (W - (bw + 56)) // 2, 215
    draw.rounded_rectangle([px, py, px + bw + 56, py + 58], radius=29,
                           fill=(20, 24, 38, 195), outline=(*accent_rgb, 230), width=2)
    draw.text((px + 28, py + (58 - bh) // 2 - 4), badge, font=f_badge, fill=(*accent_rgb, 255))

    # Main 2-line editorial hook headline (y=312..545)
    lines = split_two_lines(title, max_chars_per_line=13)
    f_size = 68 if max(len(l) for l in lines) <= 13 else 58
    f_title = load_font(f_size)
    line_heights = []
    line_widths = []
    for ln in lines:
        tb = draw.textbbox((0, 0), ln, font=f_title)
        line_widths.append(tb[2] - tb[0])
        line_heights.append(tb[3] - tb[1])
    total_h = sum(line_heights) + (len(lines) - 1) * 28
    cy = 310 + max(0, (240 - total_h) // 2)
    for i, ln in enumerate(lines):
        lx = (W - line_widths[i]) // 2
        # Soft drop shadow
        draw.text((lx + 3, cy + 5), ln, font=f_title, fill=(0, 0, 0, 200))
        color = (255, 255, 255, 255) if i == 0 else (*accent_rgb, 255)
        draw.text((lx, cy), ln, font=f_title, fill=color)
        cy += line_heights[i] + 28

    # Subtle accent bar right above cinema window
    draw.rectangle([W // 2 - 64, WIN_Y - 28, W // 2 + 64, WIN_Y - 24], fill=(*accent_rgb, 235))

    # Luminous hairline borders framing the 16:9 cinema stage
    draw.rectangle([0, WIN_Y - 3, W, WIN_Y], fill=(*accent_rgb, 240))
    draw.rectangle([0, WIN_Y + WIN_H, W, WIN_Y + WIN_H + 3], fill=(*accent_rgb, 240))

    # Bottom safe-zone frosted pill (y=1300..1366, well above XHS bottom caption/action bar!)
    if footer:
        f_foot = load_font(28)
        fb = draw.textbbox((0, 0), footer, font=f_foot)
        fw, fh = fb[2] - fb[0], fb[3] - fb[1]
        fx, fy = (W - (fw + 52)) // 2, 1304
        draw.rounded_rectangle([fx, fy, fx + fw + 52, fy + 56], radius=28,
                               fill=(18, 22, 34, 185), outline=(255, 255, 255, 70), width=1)
        draw.text((fx + 26, fy + (56 - fh) // 2 - 4), footer, font=f_foot, fill=(238, 242, 250, 235))

    im.save(str(out_png))

def convert_video(in_mp4: Path, out_mp4: Path, title: str, badge: str, footer: str):
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="xhs9x16_") as td:
        ov_png = Path(td) / "editorial_9x16_overlay.png"
        build_overlay_png(ov_png, title=title, badge=badge, footer=footer)
        fc = (
            f"[0:v]split=2[bg_src][fg_src];"
            f"[bg_src]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"gblur=sigma=32,eq=brightness=-0.12:saturation=1.22[bg];"
            f"[fg_src]scale={WIN_W}:{WIN_H}:flags=lanczos[fg];"
            f"[bg][1:v]overlay=0:0[bg_ov];"
            f"[bg_ov][fg]overlay=0:{WIN_Y},format=yuv420p[outv]"
        )
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(in_mp4),
            "-i", str(ov_png),
            "-filter_complex", fc,
            "-map", "[outv]", "-map", "0:a",
            "-r", "30",
            "-c:v", "libx264", "-preset", "fast", "-crf", "17",
            "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:a", "copy",
            "-movflags", "+faststart",
            str(out_mp4),
        ]
        subprocess.check_call(cmd)
    sz = out_mp4.stat().st_size / (1024 * 1024)
    print(f"[XHS 9:16 OK] {out_mp4} ({sz:.2f} MB)", flush=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in-mp4", required=True)
    ap.add_argument("--out-mp4", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--badge", default="总裁陛下 · 圣诞硬核科技特辑")
    ap.add_argument("--footer", default="全屏画质无损精装竖版 · 欢迎评论区聊聊")
    args = ap.parse_args()
    convert_video(Path(args.in_mp4), Path(args.out_mp4), args.title, args.badge, args.footer)

if __name__ == "__main__":
    main()
