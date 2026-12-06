#!/usr/bin/env python3
"""
「奶盐和朋友」高赞爆款封面升级引擎 — Viral Blockbuster 4-Platform Cover Generator (naitang-kling v5.6.0)

Core Viral DNA (benchmarked directly against 40+ 1k–41k-like viral finance/tech covers):
  1. ZERO empty flat studio voids! Hero image MUST be a rich story-telling cinematic collage
     (landmarks/products/charts/arrows/props behind both shoulders + expressive pose + head high at top 2–5%).
  2. True Ultra-Black Display Font (NotoSansSC-Black 900) with energetic -10deg oblique forward slant,
     3D stacked dark-ink extrusion shadow, specular metallic gold / electric cyan gradients.
  3. Authentic rough dry-ink splatter crimson/obsidian brush slashes + hand-drawn yellow accent doodles
     (/// emphasis strokes, ?? question doodles, optional tilted top-corner callout pill).
  4. Native support for BOTH vertical hero (--hero) and dedicated landscape hero (--hero-wide) across all 4 slots:
     - <prefix>_cover_dy_sph_3x4.jpg (1080x1440)
     - <prefix>_cover_xhs_3x4.jpg    (1080x1440)
     - <prefix>_cover_sph_4x3.jpg    (1440x1080)
     - <prefix>_cover_bili_16x9.jpg  (1920x1080)
  5. Hard Advertising Law superlative guard (blocks 最/第一/唯一/首个/顶级 etc.).
"""
import argparse, asyncio, base64, os, sys
from pathlib import Path
from PIL import Image
from playwright.async_api import async_playwright

BANNED = [
    "全球首款", "全网首款", "全网第一", "全球第一", "世界第一", "行业第一",
    "史上最强", "首个", "唯一", "顶级", "最",
]

def find_font_b64() -> str:
    candidates = [
        Path.home() / "Library/Fonts/NotoSansSC-Black.otf",
        Path("/Library/Fonts/NotoSansSC-Black.otf"),
    ]
    for p in candidates:
        if p.exists():
            return f"""@font-face {{
  font-family: 'ViralBlack';
  src: url('file://{p}') format('opentype');
  font-weight: 900;
  font-style: normal;
}}"""
    return ""

# Organic jagged dry-ink splatter brush (crimson red hero slash)
RED_SPLATTER_SVG = """<svg viewBox="0 0 1100 250" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="crimsonGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#8A0418"/>
      <stop offset="14%" stop-color="#E50924"/>
      <stop offset="50%" stop-color="#FF1736"/>
      <stop offset="86%" stop-color="#D90429"/>
      <stop offset="100%" stop-color="#6B0212"/>
    </linearGradient>
  </defs>
  <path d="M52,36 L14,48 L72,66 L6,94 L62,118 L18,152 L82,168 L34,202 Q390,224 720,210 L1042,190 L998,160 L1088,132 L1018,100 L1094,64 L1026,42 Q690,14 350,24 Z" fill="url(#crimsonGrad)" opacity="0.97"/>
  <path d="M2,126 L108,106 L86,132 Z M992,84 L1098,70 L1022,104 Z M110,204 L290,192 L248,220 Z M780,26 L945,16 L918,38 Z" fill="#FF1E3C" opacity="0.88"/>
  <circle cx="44" cy="214" r="7" fill="#FF1E3C"/><circle cx="1058" cy="186" r="8" fill="#E50924"/>
  <circle cx="1076" cy="46" r="5" fill="#FF1E3C"/><circle cx="26" cy="30" r="5" fill="#D90429"/>
</svg>"""

# Ripped charcoal-ink banner brush
DARK_BRUSH_SVG = """<svg viewBox="0 0 1100 180" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M28,28 Q220,8 550,16 T1056,14 L1094,40 L1048,58 L1086,96 L1054,148 Q790,170 500,164 T42,168 L8,134 L40,102 L4,66 Z" fill="#070B14" opacity="0.94"/>
  <path d="M62,8 L260,2 L232,18 L44,22 Z M830,158 L1060,146 L1038,168 L802,172 Z" fill="#070B14" opacity="0.86"/>
</svg>"""

# Hand-drawn yellow viral emphasis doodles (like 奶盐和朋友 /// & ??)
DOODLE_LEFT_SVG = """<svg width="78" height="92" viewBox="0 0 78 92" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M18 14 L52 34" stroke="#FFE135" stroke-width="9" stroke-linecap="round"/>
  <path d="M8 44 L48 52" stroke="#FFE135" stroke-width="9" stroke-linecap="round"/>
  <path d="M22 76 L54 68" stroke="#FFE135" stroke-width="9" stroke-linecap="round"/>
</svg>"""

DOODLE_RIGHT_SVG = """<svg width="78" height="92" viewBox="0 0 78 92" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M60 14 L26 34" stroke="#FFE135" stroke-width="9" stroke-linecap="round"/>
  <path d="M70 44 L30 52" stroke="#FFE135" stroke-width="9" stroke-linecap="round"/>
  <path d="M56 76 L24 68" stroke="#FFE135" stroke-width="9" stroke-linecap="round"/>
</svg>"""

DOODLE_QQ_SVG = """<svg width="150" height="145" viewBox="0 0 150 145" fill="none" xmlns="http://www.w3.org/2000/svg">
  <g transform="rotate(14 75 72)" filter="drop-shadow(0 6px 10px rgba(0,0,0,0.65))">
    <text x="12" y="102" font-family="ViralBlack, Impact, sans-serif" font-size="96" font-weight="900" font-style="italic" fill="#FFE63B" stroke="#080B14" stroke-width="14" paint-order="stroke fill">?</text>
    <text x="72" y="124" font-family="ViralBlack, Impact, sans-serif" font-size="78" font-weight="900" font-style="italic" fill="#FFFFFF" stroke="#080B14" stroke-width="12" paint-order="stroke fill">?</text>
  </g>
</svg>"""

def check_ok(s: str, tag: str, extra_banned: list[str] | None = None):
    words = BANNED + (extra_banned or [])
    hits = [w for w in words if w in s]
    if hits:
        print(f"[BLOCKED - Advertising Law Guard] {tag}: {hits}", file=sys.stderr)
        sys.exit(1)

def build_html(hero_b64: str, w: int, h: int, l1: str, l2: str, l3a: str, l3y: str,
               pill: str = "", show_qq: bool = True, accent: str = "gold", bg_pos: str = "50% 4%") -> str:
    is_land = w > h
    font_css = find_font_b64()
    if accent == "cyan":
        l2_grad = "linear-gradient(180deg, #FFFFFF 0%, #7DD3FC 45%, #0EA5E9 100%)"
        l2_glow = "rgba(56,189,248,0.65)"
    else:
        l2_grad = "linear-gradient(180deg, #FFF9A6 0%, #FFE01B 46%, #FF9900 100%)"
        l2_glow = "rgba(255,204,0,0.62)"

    if not is_land:
        # 3:4 Vertical (1080x1440) — Naiyan-pro full-bleed dense viral layout
        r1_sz = 102 if len(l1) <= 8 else (92 if len(l1) <= 10 else 82)
        r2_sz = 178 if len(l2) <= 5 else (152 if len(l2) <= 7 else 128)
        r3_len = len(l3a + l3y)
        r3_sz = 96 if r3_len <= 9 else (86 if r3_len <= 11 else 78)
        r3_ysz = r3_sz + 14
        pill_html = f'<div class="top-pill">{pill}</div>' if pill else ""
        qq_html = f'<div class="doodle-qq">{DOODLE_QQ_SVG}</div>' if show_qq else ""
        return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
{font_css}
*{{box-sizing:border-box;margin:0;padding:0;}}
body{{
  width:{w}px;height:{h}px;overflow:hidden;background:#050812;position:relative;
  font-family:'ViralBlack','Noto Sans CJK SC','PingFang SC','Heiti SC',sans-serif;color:#fff;
}}
.bg{{position:absolute;inset:0;}}
.bg img{{width:100%;height:100%;object-fit:cover;object-position:{bg_pos};filter:contrast(1.07) saturate(1.14);}}
.vig{{
  position:absolute;inset:0;z-index:5;
  background:
    radial-gradient(ellipse at 50% 34%, transparent 38%, rgba(4,7,16,0.45) 100%),
    linear-gradient(180deg, rgba(4,7,16,0.12) 0%, rgba(4,7,16,0) 28%, rgba(4,7,16,0.22) 52%, rgba(4,7,16,0.88) 76%, rgba(4,7,16,0.98) 100%);
}}
.top-pill{{
  position:absolute;left:42px;top:46px;z-index:16;
  padding:14px 32px;border-radius:16px;transform:rotate(-6deg) skewX(-8deg);
  background:linear-gradient(135deg,#FF1E3C 0%,#C8001E 100%);
  border:4px solid #FFF4B0;box-shadow:0 12px 30px rgba(0,0,0,0.65), 0 0 26px rgba(255,30,60,0.65);
  font-size:48px;font-weight:900;letter-spacing:2px;color:#FFF;
  text-shadow:0 4px 0 rgba(0,0,0,0.75);
}}
.doodle-qq{{position:absolute;right:26px;top:46px;z-index:16;}}
.typo{{
  position:absolute;left:0;right:0;bottom:48px;z-index:20;
  display:flex;flex-direction:column;align-items:center;
  transform:rotate(-5.2deg);
}}
.row{{position:relative;display:flex;align-items:center;justify-content:center;}}
.row .brush{{position:absolute;inset:0;z-index:1;}}
.row .brush svg{{width:100%;height:100%;}}
.txt-wrap{{position:relative;z-index:3;transform:skewX(-9deg);white-space:nowrap;}}
.d-left{{position:absolute;left:-26px;top:50%;transform:translateY(-50%);z-index:5;}}
.d-right{{position:absolute;right:-26px;top:50%;transform:translateY(-50%);z-index:5;}}

.r1{{width:1030px;height:146px;margin-bottom:-20px;}}
.r1 .txt{{
  font-size:{r1_sz}px;font-weight:900;letter-spacing:1px;color:#FFFFFF;
  -webkit-text-stroke:18px #070B14;paint-order:stroke fill;
  filter:drop-shadow(0 0 18px rgba(56,189,248,0.65)) drop-shadow(5px 9px 0 #04060C);
}}

.r2{{width:1040px;height:236px;margin-bottom:-20px;}}
.r2 .txt-3d{{
  position:absolute;inset:0;z-index:2;
  font-size:{r2_sz}px;font-weight:900;letter-spacing:1px;color:#120306;
  -webkit-text-stroke:26px #0D0306;paint-order:stroke fill;
  transform:translate(8px, 11px);
}}
.r2 .txt-stroke{{
  position:absolute;inset:0;z-index:3;
  font-size:{r2_sz}px;font-weight:900;letter-spacing:1px;color:transparent;
  -webkit-text-stroke:22px #140407;
}}
.r2 .txt{{
  position:relative;z-index:4;
  font-size:{r2_sz}px;font-weight:900;letter-spacing:1px;
  background:{l2_grad};
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;
  filter:drop-shadow(0 0 26px {l2_glow});
}}

.r3{{width:1045px;height:152px;}}
.r3 .txt{{
  font-size:{r3_sz}px;font-weight:900;letter-spacing:0.5px;color:#FFFFFF;
  -webkit-text-stroke:17px #070B14;paint-order:stroke fill;
  filter:drop-shadow(5px 9px 0 #04060C);
}}
.r3 .y{{
  font-size:{r3_ysz}px;color:#FFE01B;
  text-shadow:0 0 24px rgba(255,224,27,0.65);
}}
</style></head><body>
  <div class="bg"><img src="{hero_b64}"/></div>
  <div class="vig"></div>
  {pill_html}
  {qq_html}
  <div class="typo">
    <div class="row r1">
      <div class="brush">{DARK_BRUSH_SVG}</div>
      <div class="d-left">{DOODLE_LEFT_SVG}</div>
      <div class="d-right">{DOODLE_RIGHT_SVG}</div>
      <div class="txt-wrap"><div class="txt">{l1}</div></div>
    </div>
    <div class="row r2">
      <div class="brush">{RED_SPLATTER_SVG}</div>
      <div class="txt-wrap">
        <div class="txt-3d">{l2}</div>
        <div class="txt-stroke">{l2}</div>
        <div class="txt">{l2}</div>
      </div>
    </div>
    <div class="row r3">
      <div class="brush">{DARK_BRUSH_SVG}</div>
      <div class="txt-wrap"><div class="txt">{l3a}<span class="y">{l3y}</span></div></div>
    </div>
  </div>
</body></html>"""
    else:
        # Landscape 4:3 (1440x1080) or 16:9 (1920x1080) — Host left, blockbuster typography right (zero crop!)
        is_169 = (w == 1920)
        col_w = 1040 if is_169 else 880
        right_pad = 64 if is_169 else 46
        r1_sz = (92 if len(l1) <= 8 else 80) if is_169 else (76 if len(l1) <= 8 else 68)
        r2_sz = (158 if len(l2) <= 5 else 134) if is_169 else (134 if len(l2) <= 5 else 112)
        r3_len = len(l3a + l3y)
        r3_sz = (84 if r3_len <= 10 else 74) if is_169 else (70 if r3_len <= 10 else 62)
        r3_ysz = r3_sz + 12
        pill_html = f'<div class="top-pill">{pill}</div>' if pill else ""
        qq_html = f'<div class="doodle-qq">{DOODLE_QQ_SVG}</div>' if show_qq else ""
        return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
{font_css}
*{{box-sizing:border-box;margin:0;padding:0;}}
body{{
  width:{w}px;height:{h}px;overflow:hidden;background:#050812;position:relative;
  font-family:'ViralBlack','Noto Sans CJK SC','PingFang SC','Heiti SC',sans-serif;color:#fff;
}}
.bg{{position:absolute;inset:0;}}
.bg img{{width:100%;height:100%;object-fit:cover;object-position:{bg_pos};filter:contrast(1.07) saturate(1.14);}}
.vig{{
  position:absolute;inset:0;z-index:5;
  background:linear-gradient(90deg, rgba(4,7,16,0.06) 0%, rgba(4,7,16,0.12) 38%, rgba(4,7,16,0.72) 66%, rgba(4,7,16,0.92) 100%),
             linear-gradient(180deg, rgba(4,7,16,0.10) 0%, rgba(4,7,16,0) 40%, rgba(4,7,16,0.68) 100%);
}}
.top-pill{{
  position:absolute;right:{right_pad+22}px;top:52px;z-index:16;
  padding:12px 30px;border-radius:16px;transform:rotate(-4deg) skewX(-8deg);
  background:linear-gradient(135deg,#FF1E3C 0%,#C8001E 100%);
  border:4px solid #FFF4B0;box-shadow:0 12px 28px rgba(0,0,0,0.65), 0 0 24px rgba(255,30,60,0.65);
  font-size:44px;font-weight:900;letter-spacing:2px;color:#FFF;
}}
.doodle-qq{{position:absolute;left:34px;top:34px;z-index:16;transform:scale(0.85);}}
.typo{{
  position:absolute;right:{right_pad}px;bottom:84px;width:{col_w}px;z-index:20;
  display:flex;flex-direction:column;align-items:center;
  transform:rotate(-4.5deg);
}}
.row{{position:relative;display:flex;align-items:center;justify-content:center;width:100%;}}
.row .brush{{position:absolute;inset:0;z-index:1;}}
.row .brush svg{{width:100%;height:100%;}}
.txt-wrap{{position:relative;z-index:3;transform:skewX(-9deg);white-space:nowrap;}}

.r1{{height:{int(r1_sz*1.45)}px;margin-bottom:-16px;}}
.r1 .txt{{
  font-size:{r1_sz}px;font-weight:900;color:#FFFFFF;
  -webkit-text-stroke:16px #070B14;paint-order:stroke fill;
  filter:drop-shadow(0 0 16px rgba(56,189,248,0.6)) drop-shadow(4px 8px 0 #04060C);
}}
.r2{{height:{int(r2_sz*1.38)}px;margin-bottom:-16px;}}
.r2 .txt-3d{{
  position:absolute;inset:0;z-index:2;
  font-size:{r2_sz}px;font-weight:900;color:#120306;
  -webkit-text-stroke:24px #0D0306;paint-order:stroke fill;
  transform:translate(7px, 10px);
}}
.r2 .txt-stroke{{
  position:absolute;inset:0;z-index:3;
  font-size:{r2_sz}px;font-weight:900;color:transparent;
  -webkit-text-stroke:20px #140407;
}}
.r2 .txt{{
  position:relative;z-index:4;
  font-size:{r2_sz}px;font-weight:900;
  background:{l2_grad};
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;
  filter:drop-shadow(0 0 24px {l2_glow});
}}
.r3{{height:{int(r3_sz*1.58)}px;}}
.r3 .txt{{
  font-size:{r3_sz}px;font-weight:900;color:#FFFFFF;
  -webkit-text-stroke:15px #070B14;paint-order:stroke fill;
  filter:drop-shadow(4px 8px 0 #04060C);
}}
.r3 .y{{font-size:{r3_ysz}px;color:#FFE01B;text-shadow:0 0 22px rgba(255,224,27,0.65);}}
</style></head><body>
  <div class="bg"><img src="{hero_b64}"/></div>
  <div class="vig"></div>
  {pill_html}
  {qq_html}
  <div class="typo">
    <div class="row r1"><div class="brush">{DARK_BRUSH_SVG}</div><div class="txt-wrap"><div class="txt">{l1}</div></div></div>
    <div class="row r2"><div class="brush">{RED_SPLATTER_SVG}</div><div class="txt-wrap"><div class="txt-3d">{l2}</div><div class="txt-stroke">{l2}</div><div class="txt">{l2}</div></div></div>
    <div class="row r3"><div class="brush">{DARK_BRUSH_SVG}</div><div class="txt-wrap"><div class="txt">{l3a}<span class="y">{l3y}</span></div></div></div>
  </div>
</body></html>"""

async def render_all(args):
    def to_b64(p: Path) -> str:
        mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
        return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()

    hero_v = to_b64(Path(args.hero))
    hero_w = to_b64(Path(args.hero_wide)) if args.hero_wide else hero_v
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    xl1, xl2, xl3a, xl3y = args.xhs_l1 or args.l1, args.xhs_l2 or args.l2, args.xhs_l3a or args.l3a, args.xhs_l3y or args.l3y
    extra = [w.strip() for w in args.extra_banned.split(",") if w.strip()]
    check_ok(args.pill + args.l1 + args.l2 + args.l3a + args.l3y, "main_cover", extra)
    check_ok(args.pill + xl1 + xl2 + xl3a + xl3y, "xhs_cover", extra)

    jobs = [
        (f"{args.prefix}_cover_dy_sph_3x4.jpg", 1080, 1440, build_html(hero_v, 1080, 1440, args.l1, args.l2, args.l3a, args.l3y, args.pill, not args.no_qq, args.accent, "50% 4%")),
        (f"{args.prefix}_cover_xhs_3x4.jpg",    1080, 1440, build_html(hero_v, 1080, 1440, xl1, xl2, xl3a, xl3y, args.pill, not args.no_qq, args.accent, "50% 4%")),
        (f"{args.prefix}_cover_sph_4x3.jpg",    1440, 1080, build_html(hero_w, 1440, 1080, args.l1, args.l2, args.l3a, args.l3y, args.pill, not args.no_qq, args.accent, "32% 8%")),
        (f"{args.prefix}_cover_bili_16x9.jpg",  1920, 1080, build_html(hero_w, 1920, 1080, args.l1, args.l2, args.l3a, args.l3y, args.pill, not args.no_qq, args.accent, "28% 8%")),
    ]
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(channel="chrome")
        for name, w, h, html in jobs:
            page = await browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            await page.set_content(html, wait_until="load")
            await page.evaluate("async () => { await document.fonts.ready; for (const im of document.images) { await im.decode(); } }")
            png = out_dir / (name + ".png")
            await page.screenshot(path=str(png), type="png")
            dst = out_dir / name
            Image.open(png).convert("RGB").save(dst, quality=95)
            png.unlink()
            print(f"[OK] {dst} ({w}x{h})")
            await page.close()
        await browser.close()

def main():
    ap = argparse.ArgumentParser(description="naitang-kling v5.6.0 Viral Blockbuster Cover Engine (Naiyan-Pro)")
    ap.add_argument("--hero", required=True, help="Rich story-collage vertical 3:4 hero image")
    ap.add_argument("--hero-wide", default="", help="Dedicated rich story-collage 16:9/4:3 hero image (host on left)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--prefix", default="zc_ep")
    ap.add_argument("--pill", default="", help="Optional tilted corner callout pill e.g. '突发！' or '实测！'")
    ap.add_argument("--l1", required=True)
    ap.add_argument("--l2", required=True)
    ap.add_argument("--l3a", required=True)
    ap.add_argument("--l3y", required=True)
    ap.add_argument("--xhs-l1", default="")
    ap.add_argument("--xhs-l2", default="")
    ap.add_argument("--xhs-l3a", default="")
    ap.add_argument("--xhs-l3y", default="")
    ap.add_argument("--accent", choices=["gold", "cyan"], default="gold")
    ap.add_argument("--no-qq", action="store_true")
    ap.add_argument("--extra-banned", default="")
    asyncio.run(render_all(ap.parse_args()))

if __name__ == "__main__":
    main()
