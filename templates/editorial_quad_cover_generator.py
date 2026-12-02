#!/usr/bin/env python3
"""奶糖可灵商业版 v4.3 —— 老钱街拍 / 品牌探店四端全尺寸爆款封面生成器（内置《广告法》极限词硬拦截门禁）

适用场景：时尚穿搭实测、消费新品牌拆解、线下门店排队探店（如 EP03 Fabrique 上海安福路实穿 + 南京德基排长队）。
核心规范：
- 人物主图必须由「奶糖波浪版.jpg + 奶糖多平台官方头像_外滩蓝调版.jpg」双母版严格锁脸，睁眼自信直视镜头 + 经典温柔闭口微笑（严禁张嘴露齿大笑导致五官漂移）！
- 右侧悬浮真实门店排队/火爆实拍拍立得证物贴纸（避开五官与包袋）。
- 一次输出 4 张四端全槽位封面：
  1. cover_dy_sph_3x4.jpg (1080×1440): 抖音竖封面 & 微信视频号个人主页卡片
  2. cover_xhs_3x4.jpg    (1080×1440): 小红书高点击竖版封面（如「开一家 火一家！」）
  3. cover_sph_4x3.jpg    (1440×1080): 微信视频号原生 4:3 防裁切分享卡 & B 站 4:3 首页推荐封面 & 抖音 4:3 横封面
  4. cover_bili_16x9.jpg  (1920×1080): B 站 16:9 个人空间横版封面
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
    r"全网唯一", r"全球唯一", r"唯一", r"首个", r"国家级", r"最高级", r"顶级", r"最",
]

FONT_CSS = 'font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Heiti SC", sans-serif;'
NUM_CSS = 'font-family: "DIN Alternate", "Helvetica Neue", "PingFang SC", sans-serif;'


def check_limit_words(text: str) -> None:
    hits = [pat for pat in FORBIDDEN_LIMIT_WORDS if re.search(pat, text)]
    if hits:
        raise ValueError(f"[广告法极限词门禁拦截] 命中高危词 {hits}，请替换为非极限表述后再渲染！")


def b64(p: Path) -> str:
    return "data:image/jpeg;base64," + base64.b64encode(p.read_bytes()).decode()


def html_3x4(hero_b64: str, pola_b64: str, c: dict) -> str:
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1440px;overflow:hidden;background:#0d0a08;{FONT_CSS}position:relative;color:#fff;}}
.hero{{position:absolute;top:0;left:0;width:1080px;height:1120px;overflow:hidden;}}
.hero img{{width:100%;height:100%;object-fit:cover;object-position:{c.get("hero_pos","50% 6%")};filter:contrast(1.05) saturate(1.10) brightness(1.02);}}
.hero::before{{content:"";position:absolute;inset:0;z-index:2;
  background:linear-gradient(180deg,rgba(14,10,8,0.44) 0%,rgba(14,10,8,0) 22%,rgba(14,10,8,0) 58%,rgba(13,10,8,0.92) 94%,#0d0a08 100%);}}
.masthead{{position:absolute;top:24px;left:32px;z-index:10;}}
.loc-tag{{background:rgba(15,11,9,0.82);backdrop-filter:blur(8px);border:2px solid #F3CF8A;border-radius:12px;
  padding:8px 18px;font-size:24px;font-weight:900;color:#FFE9B0;letter-spacing:2px;box-shadow:0 8px 22px rgba(0,0,0,0.45);}}
.brand{{position:absolute;top:22px;right:28px;text-align:right;z-index:12;
  background:rgba(12,10,10,0.82);backdrop-filter:blur(8px);padding:8px 18px 9px 18px;border-radius:14px;
  border:1.5px solid rgba(243,207,138,0.55);box-shadow:0 8px 24px rgba(0,0,0,0.55);}}
.brand .main{{font-size:35px;font-weight:900;letter-spacing:2px;color:#fff;line-height:1.1;}}
.brand .sub{{font-size:18px;font-weight:700;color:#F6DFA6;margin-top:3px;letter-spacing:1px;}}
.pola{{position:absolute;right:26px;top:470px;width:306px;background:#fffdf8;padding:10px 10px 44px 10px;
  border-radius:10px;transform:rotate(3.5deg);z-index:11;
  box-shadow:0 20px 50px rgba(0,0,0,0.72),0 0 0 3px rgba(243,207,138,0.85);}}
.pola img{{width:286px;height:262px;object-fit:cover;border-radius:5px;display:block;}}
.pola .cap{{position:absolute;bottom:8px;left:0;right:0;text-align:center;font-size:22px;font-weight:900;color:#1b1512;}}
.pola .hot{{position:absolute;top:-16px;right:-10px;background:#FF2E43;color:#fff;font-size:22px;font-weight:900;
  padding:5px 14px;border-radius:999px;border:3px solid #FFE121;transform:rotate(-5deg);}}
.stat-pill{{position:absolute;left:28px;top:114px;z-index:11;
  background:linear-gradient(135deg,rgba(255,46,67,0.95),rgba(198,18,44,0.95));
  border:2.5px solid #FFE121;border-radius:14px;padding:10px 18px;box-shadow:0 12px 30px rgba(0,0,0,0.55);}}
.stat-pill .k{{font-size:20px;font-weight:800;color:#FFE9B0;letter-spacing:1px;}}
.stat-pill .v{{{NUM_CSS}font-size:44px;font-weight:900;color:#fff;line-height:1.05;margin-top:2px;}}
.stat-pill .v span{{font-size:24px;color:#FFE121;margin-left:3px;}}
.bot-grad{{position:absolute;bottom:0;left:0;right:0;height:560px;
  background:linear-gradient(0deg,#0c0908 0%,#0c0908 70%,rgba(12,9,8,0.82) 84%,rgba(12,9,8,0) 100%);z-index:9;}}
.eyebrow{{position:absolute;top:886px;left:50%;transform:translateX(-50%) rotate(-1.8deg);z-index:15;
  background:linear-gradient(90deg,#FFE121,#FFC933);color:#140e06;font-size:38px;font-weight:900;
  padding:9px 32px;border-radius:16px;border:5px solid #FF2E43;box-shadow:0 12px 30px rgba(0,0,0,0.75);white-space:nowrap;}}
.title-card{{position:absolute;bottom:34px;left:34px;right:34px;z-index:13;
  background:linear-gradient(165deg,rgba(24,18,15,0.96),rgba(11,8,7,0.98));
  border:3px solid rgba(246,223,166,0.72);border-radius:26px;padding:46px 20px 24px 20px;text-align:center;transform:rotate(-1deg);}}
.l1{{font-size:88px;font-weight:900;line-height:1.12;letter-spacing:2px;text-shadow:0 6px 0 #000;white-space:nowrap;}}
.l1 .y{{color:#FFE121;}}
.l1 .r{{display:inline-block;background:linear-gradient(180deg,#FF4255,#E01830);color:#fff;padding:2px 20px 6px 20px;border-radius:16px;margin-left:10px;}}
.l2{{font-size:94px;font-weight:900;color:#FFFFFF;line-height:1.14;margin-top:10px;letter-spacing:2px;text-shadow:0 7px 0 #000;white-space:nowrap;}}
.l2 .gold{{color:#FFE121;text-shadow:0 7px 0 #000,0 0 26px rgba(255,225,33,0.42);}}
.foot-pill{{display:inline-block;margin-top:16px;background:rgba(246,223,166,0.14);border:1.5px solid rgba(246,223,166,0.45);
  padding:8px 24px;border-radius:999px;font-size:24px;font-weight:800;color:#FFF4D6;white-space:nowrap;}}
</style></head><body>
  <div class="hero"><img src="{hero_b64}" /></div>
  <div class="masthead"><div class="loc-tag">{c["loc_tag"]}</div></div>
  <div class="stat-pill"><div class="k">{c["stat_k"]}</div><div class="v">{c["stat_v"]}<span>{c.get("stat_sub","")}</span></div></div>
  <div class="brand"><div class="main">{c["brand_main"]}</div><div class="sub">{c["brand_sub"]}</div></div>
  <div class="pola"><div class="hot">{c["pola_hot"]}</div><img src="{pola_b64}" /><div class="cap">{c["pola_cap"]}</div></div>
  <div class="bot-grad"></div>
  <div class="eyebrow">{c["eyebrow"]}</div>
  <div class="title-card">
    <div class="l1"><span class="y">{c["l1_y"]}</span><span class="r">{c["l1_r"]}</span></div>
    <div class="l2">{c["l2_a"]}<span class="gold">{c["l2_gold"]}</span>{c.get("l2_c","")}</div>
    <div class="foot-pill">{c["sub"]}</div>
  </div>
</body></html>"""


def html_landscape(hero_4x3_b64: str, queue_b64: str, look2_b64: str, c: dict, w: int = 1440, h: int = 1080) -> str:
    is_16x9 = (w / h) > 1.55
    left_w = int(w * 0.59)
    right_w = int(w * 0.46)
    x_top = left_w - 2
    x_bot = int(left_w * 0.92)
    x_mid = (x_top + x_bot) // 2
    side_pad = 80 if is_16x9 else 124
    bot_just = "center" if is_16x9 else "flex-end"
    txt_align = "center" if is_16x9 else "right"
    left_pad = side_pad if is_16x9 else 300
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:{w}px;height:{h}px;overflow:hidden;background:#0d0a08;{FONT_CSS}position:relative;color:#fff;}}
.top-bar{{position:absolute;top:0;left:0;right:0;height:218px;background:linear-gradient(180deg,#120d0a 0%,#1a120d 100%);
  border-bottom:5px solid #FFE121;z-index:12;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:8px {side_pad}px;}}
.eb{{background:linear-gradient(90deg,#FFE121,#FFC933);color:#140e06;font-size:29px;font-weight:900;padding:5px 24px;border-radius:10px;border:3.5px solid #FF2E43;margin-bottom:8px;white-space:nowrap;}}
.mt{{font-size:82px;font-weight:900;line-height:1.06;letter-spacing:2px;text-shadow:0 5px 0 #000;white-space:nowrap;}}
.mt .y{{color:#FFE121;}}
.mt .r{{display:inline-block;background:#FF2E43;color:#fff;padding:1px 18px 5px 18px;border-radius:12px;margin:0 10px;}}
.mid{{position:absolute;top:218px;left:0;right:0;height:640px;overflow:hidden;}}
.left-p{{position:absolute;top:0;left:0;width:{left_w}px;height:640px;overflow:hidden;clip-path:polygon(0 0, 100% 0, 92% 100%, 0 100%);}}
.left-p img{{width:100%;height:100%;object-fit:cover;object-position:{c.get("left_pos","50% 16%")};filter:contrast(1.06) saturate(1.12);}}
.right-top{{position:absolute;top:0;right:0;width:{right_w}px;height:316px;overflow:hidden;clip-path:polygon(10% 0, 100% 0, 100% 100%, 5% 100%);}}
.right-top img{{width:100%;height:100%;object-fit:cover;object-position:50% 45%;}}
.right-bot{{position:absolute;bottom:0;right:0;width:{right_w}px;height:318px;overflow:hidden;clip-path:polygon(5% 0, 100% 0, 100% 100%, 0% 100%);}}
.right-bot img{{width:100%;height:100%;object-fit:cover;object-position:50% 16%;}}
.split-svg{{position:absolute;inset:0;z-index:8;pointer-events:none;}}
.pl{{position:absolute;top:238px;left:{side_pad}px;z-index:14;background:rgba(15,11,9,0.88);border:2.5px solid #F3CF8A;color:#FFE9B0;font-size:26px;font-weight:900;padding:7px 20px;border-radius:10px;}}
.pr{{position:absolute;top:468px;right:{side_pad}px;z-index:14;background:rgba(255,46,67,0.95);border:2px solid #FFE121;color:#fff;font-size:24px;font-weight:900;padding:6px 18px;border-radius:10px;}}
.bot-bar{{position:absolute;bottom:0;left:0;right:0;height:222px;background:linear-gradient(180deg,#16100c 0%,#0b0807 100%);
  border-top:5px solid #FF2E43;z-index:12;display:flex;align-items:center;justify-content:{bot_just};padding:0 {side_pad}px 12px {left_pad}px;}}
.bt{{text-align:{txt_align};}}
.bt .l1{{font-size:52px;font-weight:900;color:#FFE121;line-height:1.12;text-shadow:0 4px 0 #000;white-space:nowrap;}}
.bt .l2{{font-size:32px;font-weight:800;color:#FFF4D6;margin-top:10px;white-space:nowrap;}}
</style></head><body>
  <div class="top-bar">
    <div class="eb">{c["eyebrow"]}</div>
    <div class="mt"><span class="y">{c["t1"]}</span><span class="r">{c["t2"]}</span>{c["t3"]}</div>
  </div>
  <div class="mid">
    <div class="left-p"><img src="{hero_4x3_b64}" /></div>
    <div class="right-top"><img src="{queue_b64}" /></div>
    <div class="right-bot"><img src="{look2_b64}" /></div>
    <svg class="split-svg" viewBox="0 0 {w} 640" preserveAspectRatio="none">
      <line x1="{x_top}" y1="0" x2="{x_bot}" y2="640" stroke="#FFE121" stroke-width="10" />
      <line x1="{x_mid}" y1="319" x2="{w}" y2="319" stroke="#F3CF8A" stroke-width="6" />
    </svg>
  </div>
  <div class="pl">{c["pill_left"]}</div>
  <div class="pr">{c["pill_right"]}</div>
  <div class="bot-bar"><div class="bt"><div class="l1">{c["bot_l1"]}</div><div class="l2">{c["bot_l2"]}</div></div></div>
</body></html>"""


async def main() -> None:
    ap = argparse.ArgumentParser(description="Render 4 editorial street-style + storefront-queue covers across DY/XHS/WeChat/Bilibili")
    ap.add_argument("--hero-3x4", required=True, type=Path, help="Face-locked 3:4 portrait of Naitang")
    ap.add_argument("--hero-4x3", required=True, type=Path, help="Face-locked 4:3 horizontal portrait of Naitang")
    ap.add_argument("--queue-pola", required=True, type=Path, help="Real storefront queue photo for Polaroid")
    ap.add_argument("--queue-wide", required=True, type=Path, help="Real wide storefront queue photo for landscape top-right")
    ap.add_argument("--look2", required=True, type=Path, help="Secondary street-style photo for landscape bottom-right")
    ap.add_argument("--config", required=True, type=Path, help="JSON config with dy/xhs/landscape copy")
    ap.add_argument("--out-dir", required=True, type=Path, help="Output directory")
    args = ap.parse_args()

    raw_cfg = args.config.read_text(encoding="utf-8")
    check_limit_words(raw_cfg)
    cfg = json.loads(raw_cfg)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    h3, h4 = b64(args.hero_3x4), b64(args.hero_4x3)
    qp, qw, l2 = b64(args.queue_pola), b64(args.queue_wide), b64(args.look2)

    async with async_playwright() as pw:
        browser = await pw.chromium.launch(channel="chrome")
        for name, w, h, html in [
            ("cover_dy_sph_3x4.jpg", 1080, 1440, html_3x4(h3, qp, cfg["dy"])),
            ("cover_xhs_3x4.jpg", 1080, 1440, html_3x4(h3, qp, cfg["xhs"])),
            ("cover_sph_4x3.jpg", 1440, 1080, html_landscape(h4, qw, l2, cfg["landscape"], 1440, 1080)),
            ("cover_bili_16x9.jpg", 1920, 1080, html_landscape(h4, qw, l2, cfg["landscape"], 1920, 1080)),
        ]:
            page = await browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            await page.set_content(html, wait_until="load")
            await page.evaluate("async () => { for (const im of document.images) { await im.decode(); } }")
            png = args.out_dir / f"{name}.png"
            await page.screenshot(path=str(png), type="png")
            Image.open(png).convert("RGB").save(args.out_dir / name, quality=95)
            png.unlink()
            print(f"[OK] {args.out_dir / name} ({w}x{h})")
            await page.close()
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
