#!/usr/bin/env python3
"""奶糖可灵商业版 v4.3 —— 双造型强反差四端爆款封面生成器（内置《广告法》极限词硬拦截门禁）

一次输出 4 张零豆腐块高清封面（Playwright 调用本机 Chrome 渲染），覆盖抖音/小红书/视频号/B站四端全部槽位：
1. cover_dy_sph_3x4.jpg  (1080×1440): 抖音竖封面 & 微信视频号主页竖版（上下闪电分屏反差 + 磨砂黑金角标防透字）
2. cover_xhs_3x4.jpg     (1080×1440): 小红书安全竖版（上下闪电分屏反差 + 高点击短句如「开一家 火一家！」）
3. cover_sph_4x3.jpg     (1440×1080): 微信视频号原生 4:3 防裁切分享卡 & B 站 4:3 首页推荐封面 & 抖音 4:3 横封面
4. cover_bili_16x9.jpg   (1920×1080): B 站 16:9 个人空间横版封面（双比例零裁切）
"""
import argparse
import asyncio
import base64
import json
import re
from pathlib import Path
from PIL import Image
from playwright.async_api import async_playwright

FORBIDDEN_LIMIT_WORDS = [
    r"全球首款", r"全网首款", r"全国首款", r"中国首款", r"业内首款",
    r"全网第一", r"全球第一", r"全国第一", r"行业第一", r"史上第一",
    r"全网唯一", r"全球唯一", r"唯一不", r"国家级", r"最高级", r"顶级",
]


def check_limit_words(texts: list[str]) -> None:
    joined = "\n".join(texts)
    hits = [pat for pat in FORBIDDEN_LIMIT_WORDS if re.search(pat, joined)]
    if hits:
        raise ValueError(
            f"[广告法极限词门禁拦截] 封面文案命中高风险限流词 {hits}！"
            "请替换为「传说中的」「首秀」「真正」「开一家 火一家」等零风险爆款词后再渲染。"
        )


def b64(p: Path) -> str:
    return "data:image/jpeg;base64," + base64.b64encode(p.read_bytes()).decode()


FONT_CSS = 'font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Heiti SC", sans-serif;'


def build_html_3x4(img_before: str, img_after: str, cfg: dict) -> str:
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1440px;overflow:hidden;background:#080c15;{FONT_CSS}position:relative;color:#fff;}}
.panel-top{{position:absolute;top:0;left:0;width:1080px;height:520px;overflow:hidden;}}
.panel-top img{{width:100%;height:100%;object-fit:cover;object-position:{cfg.get("top_pos","50% 24%")};filter:contrast(1.04) saturate(1.07) brightness(1.02);}}
.panel-top::after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(8,12,22,0.58) 0%,rgba(8,12,22,0) 32%,rgba(8,12,22,0.22) 100%);}}
.panel-mid{{position:absolute;top:528px;left:0;width:1080px;height:408px;overflow:hidden;}}
.panel-mid img{{width:100%;height:100%;object-fit:cover;object-position:{cfg.get("mid_pos","56% 62%")};filter:contrast(1.08) saturate(1.07) brightness(1.08);}}
.panel-mid::after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(8,12,22,0.28) 0%,rgba(8,12,22,0) 22%,rgba(8,12,22,0.72) 100%);}}
.split-bar{{position:absolute;top:518px;left:0;right:0;height:12px;background:linear-gradient(90deg,#FFE121 0%,#FF3B47 50%,#FFE121 100%);z-index:11;box-shadow:0 0 22px rgba(255,225,33,0.75);}}
.vs-pill{{position:absolute;top:496px;left:50%;transform:translateX(-50%) rotate(-1.5deg);z-index:13;
  background:#111520;border:4px solid #FFE121;color:#FFE121;font-size:27px;font-weight:900;
  padding:5px 24px;border-radius:999px;letter-spacing:2px;box-shadow:0 8px 24px rgba(0,0,0,0.85);white-space:nowrap;}}
.vs-pill span{{color:#FF3B47;margin:0 4px;}}
.brand{{position:absolute;top:24px;right:28px;text-align:right;z-index:12;
  background:rgba(8,12,22,0.78);backdrop-filter:blur(8px);padding:8px 18px 9px 18px;border-radius:14px;
  border:1.5px solid rgba(255,225,33,0.42);box-shadow:0 8px 22px rgba(0,0,0,0.55);}}
.brand .main{{font-size:36px;font-weight:900;letter-spacing:2px;color:#fff;line-height:1.1;}}
.brand .sub{{font-size:19px;font-weight:700;color:#FFE121;margin-top:3px;letter-spacing:1px;}}
.tag{{position:absolute;z-index:12;font-size:26px;font-weight:900;padding:8px 20px;border-radius:10px;letter-spacing:1px;box-shadow:0 8px 20px rgba(0,0,0,0.65);}}
.tag-top{{top:26px;left:30px;background:rgba(12,18,32,0.88);border:2.5px solid #FFE121;color:#FFE121;}}
.tag-mid{{top:556px;right:30px;background:rgba(255,59,71,0.95);border:2px solid #fff;color:#fff;}}
.grad-bot{{position:absolute;bottom:0;left:0;right:0;height:540px;background:linear-gradient(0deg,#080c15 0%,#080c15 76%,rgba(8,12,21,0) 100%);z-index:8;}}
.badge{{position:absolute;top:882px;left:50%;transform:translateX(-50%) rotate(-2.5deg);z-index:14;
  background:#FFE121;color:#111;font-size:40px;font-weight:900;padding:9px 34px;border-radius:16px;
  border:6px solid #FF3B47;box-shadow:0 10px 28px rgba(0,0,0,0.75);letter-spacing:2px;white-space:nowrap;}}
.title-box{{position:absolute;bottom:34px;left:38px;right:38px;z-index:12;
  background:rgba(10,13,20,0.94);border:3px solid rgba(255,225,33,0.52);border-radius:26px;
  padding:46px 22px 22px 22px;text-align:center;transform:rotate(-1.3deg);
  box-shadow:0 18px 44px rgba(0,0,0,0.8);}}
.l1{{font-size:84px;font-weight:900;color:#FFE121;line-height:1.1;letter-spacing:3px;text-shadow:0 6px 0 #000;}}
.l2{{font-size:90px;font-weight:900;color:#FFFFFF;line-height:1.15;margin-top:6px;letter-spacing:2px;text-shadow:0 6px 0 #000;}}
.l2 .hl{{display:inline-block;background:#FF3B47;color:#fff;padding:2px 18px 6px 18px;border-radius:14px;margin-right:8px;box-shadow:0 6px 18px rgba(255,59,71,0.55);}}
.l3{{font-size:66px;font-weight:900;color:#FF3B47;line-height:1.16;margin-top:12px;letter-spacing:1px;text-shadow:0 5px 0 #000;white-space:nowrap;}}
.foot-pill{{display:inline-block;margin-top:15px;background:rgba(255,255,255,0.12);border:1.5px solid rgba(255,255,255,0.28);
  padding:8px 22px;border-radius:999px;font-size:24px;font-weight:700;color:#EDF1F7;letter-spacing:0.4px;}}
</style></head><body>
  <div class="panel-top"><img src="{img_before}" /></div>
  <div class="panel-mid"><img src="{img_after}" /></div>
  <div class="split-bar"></div>
  <div class="vs-pill">⚡ {cfg.get("vs_left","画风突变")} <span>VS</span> {cfg.get("vs_right","现场翻车")} ⚡</div>
  <div class="brand"><div class="main">{cfg["brand_main"]}</div><div class="sub">{cfg["brand_sub"]}</div></div>
  <div class="tag tag-top">{cfg["tag_before"]}</div>
  <div class="tag tag-mid">{cfg["tag_after"]}</div>
  <div class="grad-bot"></div>
  <div class="badge">{cfg["badge"]}</div>
  <div class="title-box">
    <div class="l1">{cfg["line1"]}</div>
    <div class="l2"><span class="hl">{cfg["line2_hl"]}</span>{cfg["line2_rest"]}</div>
    <div class="l3">{cfg["line3"]}</div>
    <div class="foot-pill">{cfg["sub"]}</div>
  </div>
</body></html>"""


def build_html_landscape(img_before: str, img_after: str, cfg: dict, w: int = 1440, h: int = 1080) -> str:
    is_16x9 = (w / h) > 1.55
    left_w = int(w * (0.39 if is_16x9 else 0.38))
    right_w = w - left_w + int(w * 0.065)
    bolt_x = left_w - int(w * 0.04)
    side_pad = 80 if is_16x9 else 124
    bot_align = "center" if is_16x9 else "flex-end"
    txt_align = "center" if is_16x9 else "right"
    left_pad = side_pad if is_16x9 else 320
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:{w}px;height:{h}px;overflow:hidden;background:#080c15;{FONT_CSS}position:relative;color:#fff;}}
.top-stage{{position:absolute;top:0;left:0;right:0;height:218px;background:linear-gradient(180deg,#090d18 0%,#0d1322 100%);z-index:10;border-bottom:5px solid #FFE121;
  display:flex;flex-direction:column;align-items:center;justify-content:center;padding:8px {side_pad}px 6px {side_pad}px;}}
.eyebrow{{display:inline-block;background:#FFE121;color:#111;font-size:30px;font-weight:900;padding:5px 24px;border-radius:10px;border:4px solid #FF3B47;letter-spacing:2px;margin-bottom:8px;white-space:nowrap;}}
.main-title{{font-size:84px;font-weight:900;line-height:1.06;letter-spacing:2px;text-shadow:0 5px 0 #000;white-space:nowrap;}}
.main-title .y{{color:#FFE121;}}
.main-title .hl{{display:inline-block;background:#FF3B47;color:#fff;padding:1px 16px 5px 16px;border-radius:12px;margin:0 8px;}}
.mid-stage{{position:absolute;top:218px;left:0;right:0;height:638px;overflow:hidden;background:#080c15;}}
.left-col{{position:absolute;top:0;left:0;width:{left_w}px;height:638px;overflow:hidden;clip-path:polygon(0 0, 100% 0, 91% 100%, 0 100%);}}
.left-col img{{width:100%;height:100%;object-fit:cover;object-position:{cfg.get("left_pos","35% 24%")};filter:contrast(1.04) saturate(1.07);}}
.right-col{{position:absolute;top:0;right:0;width:{right_w}px;height:638px;overflow:hidden;clip-path:polygon(5.2% 0, 100% 0, 100% 100%, 0 100%);}}
.right-col img{{width:100%;height:100%;object-fit:cover;object-position:{cfg.get("right_pos","76% 56%")};filter:contrast(1.08) saturate(1.07) brightness(1.08);}}
.bolt{{position:absolute;top:0;left:{bolt_x}px;width:72px;height:638px;z-index:8;pointer-events:none;}}
.pill-l{{position:absolute;top:240px;left:{side_pad}px;z-index:12;background:rgba(12,18,32,0.88);border:2.5px solid #FFE121;color:#FFE121;font-size:28px;font-weight:900;padding:7px 20px;border-radius:10px;box-shadow:0 6px 16px rgba(0,0,0,0.65);}}
.pill-r{{position:absolute;top:240px;right:{side_pad}px;z-index:12;background:rgba(255,59,71,0.94);border:2px solid #fff;color:#fff;font-size:28px;font-weight:900;padding:7px 20px;border-radius:10px;box-shadow:0 6px 16px rgba(0,0,0,0.65);}}
.bot-stage{{position:absolute;bottom:0;left:0;right:0;height:224px;background:linear-gradient(180deg,#0c111d 0%,#060911 100%);z-index:10;border-top:5px solid #FF3B47;
  display:flex;align-items:center;justify-content:{bot_align};padding:0 {side_pad}px 12px {left_pad}px;}}
.bot-text{{text-align:{txt_align};}}
.bot-text .red{{font-size:66px;font-weight:900;color:#FF3B47;line-height:1.1;text-shadow:0 4px 0 #000;letter-spacing:1px;white-space:nowrap;}}
.bot-text .sub{{font-size:30px;font-weight:800;color:#FFE121;margin-top:8px;letter-spacing:1px;white-space:nowrap;}}
</style></head><body>
  <div class="top-stage">
    <div class="eyebrow">{cfg["eyebrow_4x3"]}</div>
    <div class="main-title"><span class="y">{cfg["line1"]}</span><span class="hl">{cfg["line2_hl"]}</span>{cfg["line2_rest"]}</div>
  </div>
  <div class="mid-stage">
    <div class="left-col"><img src="{img_before}" /></div>
    <div class="right-col"><img src="{img_after}" /></div>
    <svg class="bolt" viewBox="0 0 72 638" preserveAspectRatio="none">
      <line x1="60" y1="0" x2="10" y2="638" stroke="#FFE121" stroke-width="11" />
    </svg>
  </div>
  <div class="pill-l">{cfg["tag_before"]}</div>
  <div class="pill-r">{cfg["tag_after"]}</div>
  <div class="bot-stage">
    <div class="bot-text">
      <div class="red">{cfg["line3"]}</div>
      <div class="sub">{cfg["sub_4x3"]}</div>
    </div>
  </div>
</body></html>"""


async def render_all(before_path: Path, after_path: Path, cfg_path: Path, out_dir: Path) -> None:
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    check_limit_words([json.dumps(cfg, ensure_ascii=False)])
    out_dir.mkdir(parents=True, exist_ok=True)
    ib, ia = b64(before_path), b64(after_path)

    async with async_playwright() as pw:
        browser = await pw.chromium.launch(channel="chrome")
        jobs = [
            ("cover_dy_sph_3x4.jpg", 1080, 1440, build_html_3x4(ib, ia, cfg["dy"])),
            ("cover_xhs_3x4.jpg", 1080, 1440, build_html_3x4(ib, ia, cfg["xhs"])),
            ("cover_sph_4x3.jpg", 1440, 1080, build_html_landscape(ib, ia, cfg["sph"], 1440, 1080)),
            ("cover_bili_16x9.jpg", 1920, 1080, build_html_landscape(ib, ia, cfg["sph"], 1920, 1080)),
        ]
        for name, w, h, html in jobs:
            page = await browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            await page.set_content(html, wait_until="load")
            await page.evaluate("async () => { for (const im of document.images) { await im.decode(); } }")
            tmp_png = out_dir / f"{name}.png"
            await page.screenshot(path=str(tmp_png), type="png")
            Image.open(tmp_png).convert("RGB").save(out_dir / name, quality=95)
            tmp_png.unlink()
            print(f"[OK] {out_dir / name} ({w}x{h})")
            await page.close()
        await browser.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Render 4 dual-pose contrast covers across DY/XHS/WeChat/Bilibili")
    ap.add_argument("--before", required=True, type=Path, help="High-glam 'before' hero image")
    ap.add_argument("--after", required=True, type=Path, help="Dynamic comedic 'after' action frame")
    ap.add_argument("--config", required=True, type=Path, help="JSON config with dy/xhs/sph copy")
    ap.add_argument("--out-dir", required=True, type=Path, help="Output directory")
    args = ap.parse_args()
    asyncio.run(render_all(args.before, args.after, args.config, args.out_dir))
