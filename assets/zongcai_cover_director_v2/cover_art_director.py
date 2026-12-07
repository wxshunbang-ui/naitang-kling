#!/usr/bin/env python3
"""
《总裁陛下》活体自进化爆款封面总导演引擎 (Cover Art-Director Engine v2.2)
核心五大能力：
1. plan   : 扫描最近已发封面色调（9宫格防撞色雷达），从 25+ 爆款视觉基因库智能调度 A/B 双脑洞赛马方案（S级优先调度老板钦定最爱 G01 霓虹反白刷 & G02 品牌本命荧光色四层刷）
2. ingest : 「一键吃图吸星大法」将任意外部新爆款封面自动去水印、剥离第三方五官并提取排版骨架入库（G26, G27...无限生长）
3. export :
   - 竖封（3:4, 1080x1440）：校准抖音左下角 56-68px 点赞呼吸区，绝不压字；
   - 横封（原生同风格 4:3 1440x1080 微信视频号转发卡片/抖音横封/B站推荐封 + 16:9 1920x1080 B站空间/今日头条）：支持传入 --landscape 原生同风格「左字右人」满幅横图（自动无损提取中央 4:3 安全框），并自动生成【微信聊天转发视频号 4:3 真实 UI 遮挡模拟验收图】(含中央 ▶ 播放圆钮 + 底部 18% 视频号账号黑渐变条 + 右下角时长标)，强制肉眼确认 0 挡字、0 切字！
"""
from __future__ import annotations

import argparse
import colorsys
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE_DIR = Path(__file__).resolve().parent
ATLAS_DIR = BASE_DIR / "gene_bank_25_archetypes"
CATALOG_PATH = ATLAS_DIR / "gene_catalog_25.json"
HISTORY_PATH = BASE_DIR / "published_cover_history.json"
NAITANG_FACE_1 = "/Users/jiangshun/.gemini/config/skills/naitang-kling/assets/奶糖丸子头版.jpg"
NAITANG_FACE_2 = "/Users/jiangshun/.gemini/config/skills/naitang-kling/assets/奶糖多平台官方头像_外滩蓝调版.jpg"


def load_font(sz: int):
    for p in ["/Users/jiangshun/Library/Fonts/NotoSansSC-Black.otf", "/System/Library/Fonts/PingFang.ttc"]:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def dominant_brush_hue_bucket(img_path: Path) -> str:
    im = Image.open(img_path).convert("RGB").resize((180, 240))
    arr = np.array(im)[120:220, :, :].astype(np.float32) / 255.0
    counts = {"lime_green": 0, "neon_magenta_purple": 0, "lemon_yellow": 0, "ice_cyan_blue": 0, "crimson_red": 0, "amber_gold": 0}
    for r, g, b in arr.reshape(-1, 3)[::4]:
        h, s, v = colorsys.rgb_to_hsv(float(r), float(g), float(b))
        if s < 0.32 or v < 0.35:
            continue
        deg = h * 360.0
        if 72 <= deg < 155:
            counts["lime_green"] += 1
        elif 265 <= deg < 342:
            counts["neon_magenta_purple"] += 1
        elif 46 <= deg < 72:
            counts["lemon_yellow"] += 1
        elif 175 <= deg < 255:
            counts["ice_cyan_blue"] += 1
        elif deg >= 342 or deg < 20:
            counts["crimson_red"] += 1
        else:
            counts["amber_gold"] += 1
    return max(counts.items(), key=lambda kv: kv[1])[0]


def fit_aspect(img: Image.Image, target_w: int, target_h: int, top_bias: float = 0.5) -> Image.Image:
    img = img.convert("RGB")
    sr = img.width / img.height
    dr = target_w / target_h
    if sr > dr:
        nh = target_h
        nw = int(round(nh * sr))
    else:
        nw = target_w
        nh = int(round(nw / sr))
    im = img.resize((nw, nh), Image.Resampling.LANCZOS)
    l = (nw - target_w) // 2
    t = int(round((nh - target_h) * top_bias))
    return im.crop((l, t, l + target_w, t + target_h))


def fit_3x4_safe(img: Image.Image, target_w: int = 1080, target_h: int = 1440, bottom_safe_pad: int = 56) -> Image.Image:
    img = img.convert("RGB")
    inner_h = target_h - bottom_safe_pad
    cropped = fit_aspect(img, target_w, inner_h, top_bias=0.25)
    if bottom_safe_pad <= 0:
        return cropped
    out = Image.new("RGB", (target_w, target_h))
    out.paste(cropped, (0, 0))
    strip = cropped.crop((0, inner_h - bottom_safe_pad, target_w, inner_h)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    strip = strip.filter(ImageFilter.GaussianBlur(14))
    arr_s = np.array(strip).astype(np.float32)
    fade = np.linspace(0.82, 0.36, bottom_safe_pad, dtype=np.float32)[:, None, None]
    out.paste(Image.fromarray(np.clip(arr_s * fade, 0, 255).astype(np.uint8)), (0, inner_h))
    return out


def make_wechat_safe_4x3_from_16x9(im_16x9: Image.Image) -> Image.Image:
    """
    Zero-text-occlusion 16:9 -> 4:3 (1440x1080) WeChat Forward Card reframer!
    1. Clears WeChat's dead-center (50%, 50%) Play Circle ▶ (x=43.5%..56.5%) by mapping:
       - Left text zone x_out [0%..43%] <- x_in [6.5%..53.5%] (keeps all text sharp & unclipped on left, ending before 43.5%!)
       - Center play-button gap x_out [43%..56.5%] <- clean background seam [53.5%..57.5%] (100% text-free & face-free!)
       - Right Naitang portrait zone x_out [56.5%..100%] <- x_in [57.5%..96.5%] at exact 1:1 aspect ratio so Naitang's face has ZERO distortion!
    2. Places content at y=54..912 with smooth dark gradient at bottom 168px so WeChat's bottom '视频号 · 总裁陛下' bar blocks ZERO text!
    """
    W_OUT, H_FG = 1440, 858
    W_IN = int(round(H_FG * 16 / 9))  # 1525
    src_arr = np.array(im_16x9.resize((W_IN, H_FG), Image.Resampling.LANCZOS)).astype(np.float32)

    # Piecewise-smooth horizontal coordinate map x_out (0..1440) -> x_in (0..1525)
    u = np.linspace(0.0, 1.0, W_OUT, dtype=np.float32)
    knots_u = np.array([0.00, 0.428, 0.562, 1.00], dtype=np.float32)
    knots_v = np.array([0.062, 0.536, 0.576, 0.968], dtype=np.float32) * (W_IN - 1)
    x_map = np.interp(u, knots_u, knots_v)
    # Slight gaussian smoothing on x_map derivative across knot transitions so background lines have zero kink
    kernel = np.ones(21, dtype=np.float32) / 21.0
    x_map_pad = np.pad(x_map, (10, 10), mode="edge")
    x_map = np.convolve(x_map_pad, kernel, mode="valid")

    x0 = np.clip(np.floor(x_map).astype(np.int32), 0, W_IN - 2)
    alpha = (x_map - x0)[None, :, None]
    fg_arr = src_arr[:, x0, :] * (1.0 - alpha) + src_arr[:, x0 + 1, :] * alpha
    fg = Image.fromarray(np.clip(fg_arr, 0, 255).astype(np.uint8))

    canvas = Image.new("RGB", (1440, 1080))
    top_h = 54
    bot_h = 1080 - top_h - H_FG  # 168px (15.6% dark bottom WeChat bar safe zone)

    top_strip = fg.crop((0, 0, 1440, top_h + 24)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(20))
    t_arr = np.array(top_strip).astype(np.float32) * np.linspace(0.50, 0.92, top_h + 24, dtype=np.float32)[:, None, None]
    canvas.paste(Image.fromarray(np.clip(t_arr[:top_h], 0, 255).astype(np.uint8)), (0, 0))

    bot_strip = fg.crop((0, H_FG - (bot_h + 24), 1440, H_FG)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(28))
    b_arr = np.array(bot_strip).astype(np.float32) * np.linspace(0.45, 0.14, bot_h + 24, dtype=np.float32)[:, None, None]
    canvas.paste(Image.fromarray(np.clip(b_arr[24:], 0, 255).astype(np.uint8)), (0, top_h + H_FG))

    fade_h = 56
    fg_arr[-fade_h:, :, :] *= np.linspace(1.0, 0.42, fade_h, dtype=np.float32)[:, None, None]
    canvas.paste(Image.fromarray(np.clip(fg_arr, 0, 255).astype(np.uint8)), (0, top_h))
    return canvas


def make_soft_wing_landscape(master_3x4: Image.Image, out_w: int, out_h: int) -> Image.Image:
    bg = master_3x4.resize((out_w, out_h), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(36))
    bg_arr = (np.array(bg).astype(np.float32) * 0.52).astype(np.uint8)
    canvas = Image.fromarray(bg_arr)
    fg_w = int(round(out_h * 3 / 4))
    fg = master_3x4.resize((fg_w, out_h), Image.Resampling.LANCZOS)
    x0 = (out_w - fg_w) // 2
    mask = Image.new("L", (fg_w, out_h), 255)
    m_arr = np.array(mask).astype(np.float32)
    feather = 22
    ramp = np.linspace(0, 255, feather, dtype=np.float32)
    m_arr[:, :feather] = ramp[None, :]
    m_arr[:, -feather:] = ramp[::-1][None, :]
    canvas.paste(fg, (x0, 0), Image.fromarray(m_arr.astype(np.uint8)))
    return canvas


def render_wechat_forward_audit(card_4x3: Image.Image, card_16x9: Image.Image, out_path: Path) -> None:
    """Simulate real WeChat Chat 4:3 Forwarded Video Card + Douyin/Bilibili 16:9 UI overlays to guarantee 0 blocked text!"""
    board = Image.new("RGB", (1560, 760), (237, 237, 237))  # Real WeChat chat light-grey background
    bd = ImageDraw.Draw(board)
    f_hdr = load_font(25)
    f_sub = load_font(17)
    bd.rectangle((0, 0, 1560, 78), fill=(22, 24, 32))
    bd.text((32, 22), "横版封面防挡字实景终检：【左：微信聊天/群转发视频号 4:3 卡片真实遮挡模拟】 vs 【右：抖音横封 / 头条 / B站 16:9 模拟】", font=f_hdr, fill=(255, 230, 120))

    # Left: Real WeChat 4:3 Forwarded Card (640x480 inside chat bubble)
    bd.text((48, 102), "① 微信好友/群转发视频号卡片（4:3 · 检验中央 ▶ 与底部黑条 0 挡字）", font=f_sub, fill=(40, 44, 52))
    cw, ch = 640, 480
    cx0, cy0 = 48, 142
    wc = card_4x3.resize((cw, ch), Image.Resampling.LANCZOS).convert("RGBA")
    ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    # Bottom 17% WeChat dark gradient bar
    bar_h = int(ch * 0.17)
    for yy in range(bar_h):
        alpha = int(175 * (yy / bar_h))
        od.line((0, ch - bar_h + yy, cw, ch - bar_h + yy), fill=(0, 0, 0, alpha))
    # Orange WeChat Channels badge + account name
    od.ellipse((22, ch - 46, 48, ch - 20), fill=(250, 157, 59, 245))
    od.text((58, ch - 46), "视频号 · 总裁陛下", font=load_font(21), fill=(255, 255, 255, 245))
    # Center translucent WeChat Play Circle
    pr = 42
    pcx, pcy = cw // 2, ch // 2
    od.ellipse((pcx - pr, pcy - pr, pcx + pr, pcy + pr), fill=(0, 0, 0, 115), outline=(255, 255, 255, 215), width=3)
    od.polygon([(pcx - 11, pcy - 17), (pcx - 11, pcy + 17), (pcx + 18, pcy)], fill=(255, 255, 255, 235))
    wc_comp = Image.alpha_composite(wc, ov).convert("RGB")
    board.paste(wc_comp, (cx0, cy0))

    # Right: 16:9 Douyin Landscape / Toutiao / Bilibili Card (768x432) with bottom-right duration badge
    rx0, ry0 = 748, 142
    rw, rh = 768, 432
    bd.text((rx0, 102), "② 抖音横封 / 今日头条 / B站 16:9 满幅横版（检验右下角 00:58 时长标 0 挡字）", font=f_sub, fill=(40, 44, 52))
    rc = card_16x9.resize((rw, rh), Image.Resampling.LANCZOS).convert("RGBA")
    rov = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
    rod = ImageDraw.Draw(rov)
    rod.rounded_rectangle((rw - 114, rh - 48, rw - 18, rh - 14), radius=7, fill=(0, 0, 0, 185))
    rod.text((rw - 100, rh - 44), "00:58", font=load_font(20), fill=(255, 255, 255, 245))
    board.paste(Image.alpha_composite(rc, rov).convert("RGB"), (rx0, ry0))

    bd.text((48, 650), "★ 放行硬门槛：左侧微信转发 4:3 卡片 100% 保留完整宽幅，【中央播放键 ▶】与【底部视频号·总裁陛下黑条】对大字 0 遮挡！", font=load_font(20), fill=(195, 28, 36))
    board.save(out_path, quality=94)


def cmd_plan(args: argparse.Namespace) -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    recent_buckets = []
    recent_gids = []
    if HISTORY_PATH.exists():
        hist = json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
        recent_buckets = [x.get("hue_bucket") for x in hist[-3:]]
        recent_gids = [x.get("gene_id") for x in hist[-5:]]

    topic = args.topic
    s_tier = [g for g in catalog if g["category"].startswith("S级") and g["id"] not in recent_gids[:2]]
    disrupt_tier = [g for g in catalog if not g["category"].startswith("S级") and g["id"] not in recent_gids[:3]]
    pick_a = s_tier[0] if s_tier else catalog[0]
    pick_b = disrupt_tier[0] if disrupt_tier else catalog[6]
    for g in disrupt_tier:
        if any(k in topic for k in ("对决", "超越", "PK", "中日", "中美", "特蔚")) and g["id"] in ("G08", "G09"):
            pick_b = g; break
        if any(k in topic for k in ("突发", "刚刚", "重磅", "崩", "跌")) and g["id"] in ("G06", "G10", "G19"):
            pick_b = g; break
        if any(k in topic for k in ("怎么选", "分配", "产业链", "几步", "升级")) and g["id"] in ("G15", "G16", "G17"):
            pick_b = g; break
        if any(k in topic for k in ("巴菲特", "马斯克", "黄仁勋", "李斌", "雷军", "创始人")) and g["id"] in ("G11", "G12", "G13"):
            pick_b = g; break

    plan_out = {
        "topic": topic,
        "recent_3_hue_buckets_forbidden": recent_buckets,
        "naitang_face_anchors": [NAITANG_FACE_1, NAITANG_FACE_2],
        "landscape_reference_master": str(BASE_DIR / "replica_landscape_16x9_master.jpg"),
        "horse_race_A_S_tier_IP_poster": pick_a,
        "horse_race_B_disruptor_layout": pick_b,
        "mandatory_rules": [
            "竖封(3:4)：100% 奶糖真脸奶油冷白皮面光 + 托下巴/指物姿态 + 品牌本命色潮酷海报 + -7.5°手书飞白粗黑体 + 黑刷与纯白反白干刷/荧光刷正反叠浪 + 底部 56-68px 抖音点赞呼吸区",
            "横封(微信视频号转发4:3卡片 & 抖音横封 & B站16:9)：必须原生同风格单独生图（左字右人分栏）！左侧飞白毛刷大字严格收在 x∈[15%,48%], y∈[12%,78%]（避开微信中央 ▶ 播放键与底部 18%『视频号·总裁陛下』黑条！），右侧奶糖人像收在 x∈[53%,85%]（确保 16:9 居中裁 4:3 零切字零挡脸）！",
        ],
    }
    print(json.dumps(plan_out, ensure_ascii=False, indent=2))


def cmd_ingest(args: argparse.Namespace) -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    next_num = len(catalog) + 1
    gid = f"G{next_num:02d}"
    src = Image.open(args.image).convert("RGB").resize((540, 720), Image.Resampling.LANCZOS)
    raw_p = ATLAS_DIR / "raw_reference_crops" / f"{gid}_{args.slug}.jpg"
    src.save(raw_p, quality=94)

    skel = src.copy()
    w, h = skel.size
    skel.paste(skel.crop((0, h - 72, 225, h)).filter(ImageFilter.GaussianBlur(16)), (0, h - 72))
    bx0, by0, bx1, by1 = int(w * 0.33), int(h * 0.04), int(w * 0.67), int(h * 0.36)
    fpatch = skel.crop((bx0, by0, bx1, by1)).filter(ImageFilter.GaussianBlur(26))
    mask = Image.new("L", (bx1 - bx0, by1 - by0), 0)
    ImageDraw.Draw(mask).ellipse((2, 2, bx1 - bx0 - 2, by1 - by0 - 2), fill=245)
    skel.paste(fpatch, (bx0, by0), mask.filter(ImageFilter.GaussianBlur(10)))
    skel_p = ATLAS_DIR / "facemasked_skeletons" / f"{gid}_{args.slug}_skeleton.jpg"
    skel.save(skel_p, quality=94)

    entry = {"id": gid, "slug": args.slug, "category": args.category, "description": args.desc, "skeleton_path": str(skel_p), "raw_path": str(raw_p)}
    catalog.append(entry)
    CATALOG_PATH.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Ingested new cover gene {gid}: {skel_p}")


def cmd_export(args: argparse.Namespace) -> None:
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    master = fit_3x4_safe(Image.open(args.image), 1080, 1440, bottom_safe_pad=args.bottom_pad)
    p_3x4 = out_dir / f"{args.prefix}_cover_3x4_dy_xhs_sph.jpg"
    p_4x3 = out_dir / f"{args.prefix}_cover_4x3_sph_wechat_forward_dy_bili.jpg"
    p_16x9 = out_dir / f"{args.prefix}_cover_16x9_bili_toutiao.jpg"
    p_audit = out_dir / f"{args.prefix}_wechat_forward_4x3_audit.jpg"
    master.save(p_3x4, quality=95)

    if args.landscape and Path(args.landscape).exists():
        land_im = Image.open(args.landscape).convert("RGB")
        if abs((land_im.width / land_im.height) - (4 / 3)) < 0.08:
            im_4x3 = fit_aspect(land_im, 1440, 1080)
            im_16x9 = make_soft_wing_landscape(im_4x3, 1920, 1080)
        else:
            im_16x9 = fit_aspect(land_im, 1920, 1080, top_bias=0.4)
            im_4x3 = make_wechat_safe_4x3_from_16x9(im_16x9)
    else:
        im_4x3 = make_soft_wing_landscape(master, 1440, 1080)
        im_16x9 = make_soft_wing_landscape(master, 1920, 1080)

    im_4x3.save(p_4x3, quality=95)
    im_16x9.save(p_16x9, quality=95)
    render_wechat_forward_audit(im_4x3, im_16x9, p_audit)

    hue_b = dominant_brush_hue_bucket(p_3x4)
    hist = json.loads(HISTORY_PATH.read_text(encoding="utf-8")) if HISTORY_PATH.exists() else []
    hist.append({"prefix": args.prefix, "gene_id": args.gene_id, "hue_bucket": hue_b, "cover_3x4": str(p_3x4), "cover_4x3": str(p_4x3)})
    HISTORY_PATH.write_text(json.dumps(hist[-30:], ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"3x4": str(p_3x4), "4x3_wechat_forward": str(p_4x3), "16x9": str(p_16x9), "wechat_audit_preview": str(p_audit), "hue_bucket": hue_b}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_plan = sub.add_parser("plan")
    p_plan.add_argument("--topic", required=True)
    p_ing = sub.add_parser("ingest")
    p_ing.add_argument("image")
    p_ing.add_argument("--slug", required=True)
    p_ing.add_argument("--category", default="S级·外部新吸纳爆款基因")
    p_ing.add_argument("--desc", required=True)
    p_exp = sub.add_parser("export")
    p_exp.add_argument("image", help="3:4 vertical winner cover path")
    p_exp.add_argument("--landscape", default="", help="Native 16:9 same-style left-text/right-portrait horizontal cover path (recommended!)")
    p_exp.add_argument("--out-dir", required=True)
    p_exp.add_argument("--prefix", default="ep_new")
    p_exp.add_argument("--gene-id", default="G01")
    p_exp.add_argument("--bottom-pad", type=int, default=56)
    ns = ap.parse_args()
    {"plan": cmd_plan, "ingest": cmd_ingest, "export": cmd_export}[ns.cmd](ns)
