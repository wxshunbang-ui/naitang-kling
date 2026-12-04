#!/usr/bin/env python3
"""
Reusable 「奶盐风」 Zero-Clutter Cinematic Brushstroke 4-Platform Viral Cover Generator
(naitang-kling v4.5.0 Default Top-CTR Cover Engine)

Formula:
  - ZERO corner badges, ZERO Polaroids, ZERO clutter boxes!
  - Full-bleed dark-blue/thematic rim-lit dual-master face-locked Naitang portrait
    + single glowing dial metric on the right (e.g. '3h+', '-11%', '23h')
  - Bottom massive 3-line slanted (-5.5deg) dry-brush typography:
      Line 1: Pure White bold over rough black-ink brush swipe + cyan outer glow
      Line 2: GIGANTIC Golden-Yellow bold over vivid crimson-red dry-brush slash
      Line 3: Pure White + Golden-Yellow punchy question over rough black-ink brush swipe
  - Hard Advertising-Law superlative guard (blocks 全球第一/最/唯一/首个/顶级 etc.)
  - Outputs all 4 zero-crop platform slots:
      1. <prefix>_cover_dy_sph_3x4.jpg (1080x1440) — Douyin vertical + WeChat Channels 3:4
      2. <prefix>_cover_xhs_3x4.jpg    (1080x1440) — Xiaohongshu 3:4
      3. <prefix>_cover_sph_4x3.jpg    (1440x1080) — WeChat Channels 4:3 + Bilibili 4:3 + Douyin 4:3 horizontal!
      4. <prefix>_cover_bili_16x9.jpg  (1920x1080) — Bilibili 16:9

Usage:
  uv run --with playwright --with pillow python3 naiyan_viral_cover_generator.py \
    --hero /abs/path/to/base_3x4.jpg --out-dir /abs/path/to/covers --prefix zc_ep07 \
    --dial "3h+" --l1 "黄仁勋脱掉皮衣" --l2 "硬扛3小时" --l3a "参议院围剿" --l3y "到底图什么？" \
    --xhs-l1 "黄仁勋穿西装上庭" --xhs-l2 "硬扛3小时" --xhs-l3a "万亿巨头" --xhs-l3y "怎么接招？"
"""
import argparse, asyncio, base64, sys
from pathlib import Path
from PIL import Image
from playwright.async_api import async_playwright

BANNED = [
    "全球首款", "全网首款", "全网第一", "全球第一", "世界第一", "行业第一",
    "史上最强", "首个", "唯一", "顶级", "最",
]

FONT_CSS = 'font-family: "PingFang SC", "Hiragino Sans GB", "Heiti SC", "Noto Sans CJK SC", sans-serif;'
NUM_CSS = 'font-family: "Impact", "Arial Black", "DIN Alternate", "PingFang SC", sans-serif;'

BLACK_BRUSH_SVG = """<svg viewBox="0 0 1000 170" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M24,36 Q180,12 480,20 T966,18 L992,42 L958,56 L986,88 L964,132 Q740,152 460,148 T36,154 L8,124 L34,98 L6,66 Z" fill="#050810" opacity="0.93"/>
  <path d="M55,14 L220,8 L195,22 L40,26 Z M780,144 L965,134 L948,154 L760,158 Z" fill="#050810" opacity="0.85"/>
</svg>"""

RED_BRUSH_SVG = """<svg viewBox="0 0 1000 220" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="rb" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#9B061C"/>
      <stop offset="18%" stop-color="#E1102D"/>
      <stop offset="82%" stop-color="#D90429"/>
      <stop offset="100%" stop-color="#7A0415"/>
    </linearGradient>
  </defs>
  <path d="M46,42 L18,54 L66,68 L10,92 L58,118 L24,148 L74,162 L42,188 Q360,204 680,192 L956,174 L922,148 L988,124 L934,96 L992,66 L944,44 Q640,22 320,30 Z" fill="url(#rb)" opacity="0.96"/>
  <path d="M2,112 L90,98 L72,118 Z M912,84 L998,74 L938,100 Z M86,182 L240,174 L210,196 Z" fill="#E1102D" opacity="0.82"/>
</svg>"""


def check_ok(s: str, tag: str, extra_banned: list[str] | None = None):
    words = BANNED + (extra_banned or [])
    hits = [w for w in words if w in s]
    if hits:
        print(f"[BLOCKED - Advertising Law / Compliance Guard] {tag}: {hits}", file=sys.stderr)
        sys.exit(1)


def html_3x4(hero_b64: str, dial: str, l1: str, l2: str, l3a: str, l3y: str) -> str:
    r1_sz = 104 if len(l1) <= 7 else 94
    r2_sz = 174 if len(l2) <= 5 else 150
    r3_sz = 92 if len(l3a + l3y) >= 11 else 98
    r3_ysz = 104 if len(l3a + l3y) >= 11 else 112
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1440px;overflow:hidden;background:#040812;{FONT_CSS}position:relative;color:#fff;}}
.bg{{position:absolute;inset:0;}}
.bg img{{width:100%;height:100%;object-fit:cover;object-position:50% 4%;filter:contrast(1.06) saturate(1.12);}}
.dial-num{{
  position:absolute;right:74px;top:368px;z-index:8;
  {NUM_CSS}font-size:118px;font-weight:900;font-style:italic;letter-spacing:-2px;color:#FFFFFF;
  text-shadow:0 0 28px rgba(56,189,248,0.95), 0 0 60px rgba(14,165,233,0.75), 0 6px 12px rgba(0,0,0,0.85);
  transform:rotate(-8deg);
}}
.fade{{
  position:absolute;left:0;right:0;bottom:0;height:660px;z-index:9;
  background:linear-gradient(180deg,rgba(4,8,18,0) 0%,rgba(4,8,18,0.45) 30%,rgba(4,8,18,0.92) 72%,#040812 100%);
}}
.typo{{
  position:absolute;left:0;right:0;bottom:52px;z-index:15;
  display:flex;flex-direction:column;align-items:center;transform:rotate(-5.5deg);
}}
.row{{position:relative;display:flex;align-items:center;justify-content:center;}}
.row .brush{{position:absolute;inset:0;z-index:1;pointer-events:none;}}
.row .brush svg{{width:100%;height:100%;}}
.row .txt{{position:relative;z-index:2;white-space:nowrap;}}
.r1{{width:1020px;height:142px;margin-bottom:-14px;}}
.r1 .txt{{
  font-size:{r1_sz}px;font-weight:900;font-style:italic;letter-spacing:2px;color:#FFFFFF;
  -webkit-text-stroke:16px #060a14;paint-order:stroke fill;
  filter:drop-shadow(0 0 16px rgba(56,189,248,0.75)) drop-shadow(0 8px 0 rgba(0,0,0,0.9));
}}
.r2{{width:980px;height:218px;margin-bottom:-16px;}}
.r2 .txt{{
  font-size:{r2_sz}px;font-weight:900;font-style:italic;letter-spacing:2px;
  background:linear-gradient(180deg,#FFF380 0%,#FFD60A 48%,#FF9500 100%);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;
  filter:drop-shadow(0 0 2px #000) drop-shadow(5px 8px 0 #1a0408) drop-shadow(0 0 28px rgba(255,180,0,0.5));
}}
.r2 .txt-stroke{{
  position:absolute;z-index:2;white-space:nowrap;
  font-size:{r2_sz}px;font-weight:900;font-style:italic;letter-spacing:2px;color:transparent;
  -webkit-text-stroke:22px #140508;
}}
.r3{{width:1030px;height:146px;}}
.r3 .txt{{
  font-size:{r3_sz}px;font-weight:900;font-style:italic;letter-spacing:1px;color:#FFFFFF;
  -webkit-text-stroke:15px #050810;paint-order:stroke fill;
  filter:drop-shadow(0 8px 0 rgba(0,0,0,0.92));
}}
.r3 .y{{color:#FFD60A;font-size:{r3_ysz}px;text-shadow:0 0 22px rgba(255,214,10,0.55);}}
</style></head><body>
  <div class="bg"><img src="{hero_b64}" /></div>
  <div class="dial-num">{dial}</div>
  <div class="fade"></div>
  <div class="typo">
    <div class="row r1"><div class="brush">{BLACK_BRUSH_SVG}</div><div class="txt">{l1}</div></div>
    <div class="row r2"><div class="brush">{RED_BRUSH_SVG}</div><div class="txt-stroke">{l2}</div><div class="txt">{l2}</div></div>
    <div class="row r3"><div class="brush">{BLACK_BRUSH_SVG}</div><div class="txt">{l3a}<span class="y">{l3y}</span></div></div>
  </div>
</body></html>"""


def html_landscape(hero_b64: str, w: int, h: int, dial: str, l1: str, l2: str, l3a: str, l3y: str) -> str:
    is_16x9 = (w / h) > 1.55
    hero_w = int(w * (0.48 if is_16x9 else 0.50))
    typo_right = 76 if is_16x9 else 112
    typo_w = 960 if is_16x9 else 790
    s1 = 100 if is_16x9 else 82
    s2 = 162 if is_16x9 else 130
    s3 = 86 if is_16x9 else 70
    s3y = 98 if is_16x9 else 80
    dial_sz = 112 if is_16x9 else 94
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:{w}px;height:{h}px;overflow:hidden;background:#040814;{FONT_CSS}position:relative;color:#fff;}}
.backdrop{{
  position:absolute;inset:0;
  background:
    radial-gradient(circle at 75% 32%, rgba(14,165,233,0.34) 0%, transparent 48%),
    radial-gradient(circle at 78% 76%, rgba(225,16,45,0.22) 0%, transparent 45%),
    linear-gradient(125deg, #030712 0%, #091834 55%, #050b18 100%);
}}
.grid{{
  position:absolute;inset:0;
  background-image:linear-gradient(rgba(56,189,248,0.08) 1px,transparent 1px),linear-gradient(90deg,rgba(56,189,248,0.08) 1px,transparent 1px);
  background-size:56px 56px;
}}
.hero{{
  position:absolute;left:0;top:0;width:{hero_w + 120}px;height:{h}px;overflow:hidden;z-index:4;
  -webkit-mask-image:linear-gradient(90deg, #000 0%, #000 74%, transparent 98%);
  mask-image:linear-gradient(90deg, #000 0%, #000 74%, transparent 98%);
}}
.hero img{{width:100%;height:100%;object-fit:cover;object-position:44% 12%;filter:contrast(1.06) saturate(1.1);}}
.dial-badge{{position:absolute;right:{typo_right + 12}px;top:64px;z-index:10;display:flex;align-items:center;}}
.dial-ring{{
  padding:8px 34px;border-radius:999px;border:4px solid #38BDF8;background:rgba(6,16,38,0.72);
  box-shadow:0 0 32px rgba(56,189,248,0.6), inset 0 0 20px rgba(255,90,31,0.35);
  {NUM_CSS}font-size:{dial_sz}px;font-weight:900;font-style:italic;color:#FFFFFF;
  text-shadow:0 0 24px rgba(56,189,248,0.9);transform:rotate(-5deg);
}}
.typo{{
  position:absolute;right:{typo_right}px;bottom:118px;width:{typo_w}px;z-index:15;
  display:flex;flex-direction:column;align-items:center;transform:rotate(-4.5deg);
}}
.row{{position:relative;display:flex;align-items:center;justify-content:center;width:100%;}}
.row .brush{{position:absolute;inset:0;z-index:1;}}
.row .brush svg{{width:100%;height:100%;}}
.row .txt{{position:relative;z-index:2;white-space:nowrap;}}
.r1{{height:{int(s1*1.38)}px;margin-bottom:-10px;}}
.r1 .txt{{
  font-size:{s1}px;font-weight:900;font-style:italic;color:#FFFFFF;
  -webkit-text-stroke:14px #060a14;paint-order:stroke fill;
  filter:drop-shadow(0 0 14px rgba(56,189,248,0.7)) drop-shadow(0 7px 0 #000);
}}
.r2{{height:{int(s2*1.28)}px;margin-bottom:-12px;}}
.r2 .txt{{
  font-size:{s2}px;font-weight:900;font-style:italic;
  background:linear-gradient(180deg,#FFF380 0%,#FFD60A 48%,#FF9500 100%);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;
  filter:drop-shadow(5px 8px 0 #1a0408) drop-shadow(0 0 26px rgba(255,180,0,0.45));
}}
.r2 .txt-stroke{{
  position:absolute;z-index:2;white-space:nowrap;
  font-size:{s2}px;font-weight:900;font-style:italic;color:transparent;
  -webkit-text-stroke:20px #140508;
}}
.r3{{height:{int(s3*1.45)}px;}}
.r3 .txt{{
  font-size:{s3}px;font-weight:900;font-style:italic;color:#FFFFFF;
  -webkit-text-stroke:13px #050810;paint-order:stroke fill;
  filter:drop-shadow(0 7px 0 #000);
}}
.r3 .y{{color:#FFD60A;font-size:{s3y}px;text-shadow:0 0 20px rgba(255,214,10,0.55);}}
</style></head><body>
  <div class="backdrop"></div>
  <div class="grid"></div>
  <div class="hero"><img src="{hero_b64}" /></div>
  <div class="dial-badge"><div class="dial-ring">{dial}</div></div>
  <div class="typo">
    <div class="row r1"><div class="brush">{BLACK_BRUSH_SVG}</div><div class="txt">{l1}</div></div>
    <div class="row r2"><div class="brush">{RED_BRUSH_SVG}</div><div class="txt-stroke">{l2}</div><div class="txt">{l2}</div></div>
    <div class="row r3"><div class="brush">{BLACK_BRUSH_SVG}</div><div class="txt">{l3a}<span class="y">{l3y}</span></div></div>
  </div>
</body></html>"""


async def render_all(args):
    hero_path = Path(args.hero)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    mime = "image/png" if hero_path.suffix.lower() == ".png" else "image/jpeg"
    hero_b64 = f"data:{mime};base64," + base64.b64encode(hero_path.read_bytes()).decode()

    xl1 = args.xhs_l1 or args.l1
    xl2 = args.xhs_l2 or args.l2
    xl3a = args.xhs_l3a or args.l3a
    xl3y = args.xhs_l3y or args.l3y
    extra = [w.strip() for w in args.extra_banned.split(",") if w.strip()]

    check_ok(args.dial + args.l1 + args.l2 + args.l3a + args.l3y, "main_cover", extra)
    check_ok(args.dial + xl1 + xl2 + xl3a + xl3y, "xhs_cover", extra)

    jobs = [
        (f"{args.prefix}_cover_dy_sph_3x4.jpg", 1080, 1440, html_3x4(hero_b64, args.dial, args.l1, args.l2, args.l3a, args.l3y)),
        (f"{args.prefix}_cover_xhs_3x4.jpg",    1080, 1440, html_3x4(hero_b64, args.dial, xl1, xl2, xl3a, xl3y)),
        (f"{args.prefix}_cover_sph_4x3.jpg",    1440, 1080, html_landscape(hero_b64, 1440, 1080, args.dial, args.l1, args.l2, args.l3a, args.l3y)),
        (f"{args.prefix}_cover_bili_16x9.jpg",  1920, 1080, html_landscape(hero_b64, 1920, 1080, args.dial, args.l1, args.l2, args.l3a, args.l3y)),
    ]
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(channel="chrome")
        for name, w, h, html in jobs:
            page = await browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            await page.set_content(html, wait_until="load")
            await page.evaluate("async () => { for (const im of document.images) { await im.decode(); } }")
            png = out_dir / (name + ".png")
            await page.screenshot(path=str(png), type="png")
            dst = out_dir / name
            Image.open(png).convert("RGB").save(dst, quality=95)
            png.unlink()
            print(f"[OK] {dst} ({w}x{h})")
            await page.close()
        await browser.close()


def main():
    ap = argparse.ArgumentParser(description="Naiyan-style zero-clutter 4-platform viral cover generator")
    ap.add_argument("--hero", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--prefix", default="zc_ep")
    ap.add_argument("--dial", required=True)
    ap.add_argument("--l1", required=True)
    ap.add_argument("--l2", required=True)
    ap.add_argument("--l3a", required=True)
    ap.add_argument("--l3y", required=True)
    ap.add_argument("--xhs-l1", default="")
    ap.add_argument("--xhs-l2", default="")
    ap.add_argument("--xhs-l3a", default="")
    ap.add_argument("--xhs-l3y", default="")
    ap.add_argument("--extra-banned", default="")
    asyncio.run(render_all(ap.parse_args()))


if __name__ == "__main__":
    main()
