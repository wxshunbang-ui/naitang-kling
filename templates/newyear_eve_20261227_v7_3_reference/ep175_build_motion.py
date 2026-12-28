#!/usr/bin/env python3
"""
EP175 Bespoke Editorial RGBA Motion Overlay Builder (FINANCIAL TIMES · Classic Salmon-Pink Broadsheet, Claret & Ink Robotics Scale Edition)
- 100% Real Official Dec 27 Xinhuanet / CCTV-13 / CCID 2027 Embodied AI Outlook Report Screenshots & Robot Factory Photos (Iron Rules 4 & 17)
- 100% Instant-Locked Numbers (ZERO 0-roll, Iron Rule 3)
- 100% Verbatim Locked Subtitles from script.txt (Iron Rule 5 & 53)
- Physical destination-out cutout at (1680, 420, r=158.5)
"""
import base64
import json
import re
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

EP = Path("/Users/jiangshun/Desktop/claude/agy/zongcai-nio-ip/ep175_china_humanoid_100k_ccid_90pct")
(EP / "overlay").mkdir(parents=True, exist_ok=True)
SEG_META = json.loads((EP / "audio/segments_meta.json").read_text(encoding="utf-8"))
LOCKED = json.loads((EP / "audio/vo_words_locked.json").read_text(encoding="utf-8"))
DUR = float(SEG_META["duration"])
FPS = 30
TOTAL_FRAMES = int(round(DUR * FPS))

SHOT_0 = EP / "assets/clean_ccid_headline.png"
SHOT_1 = EP / "assets/clean_ccid_cctv_robots.png"
SHOT_2 = EP / "assets/clean_ccid_outlook.png"

SEGMENTS = {s["name"]: [s["t0"], s["t1"]] for s in SEG_META["segments"]}

CLAUSE_PAIRS = [
    ["一年造出 10万台 智能机器人，", "一年造出十万台智能机器人"],
    ["全球每 10台 里就有 9台 来自这里！", "全球每十台里就有九台来自这里"],
    ["整机款式直接冲破 400种，", "整机款式直接冲破四百种"],
    ["前 9个月 海外订单超过 14亿元！", "前九个月海外订单超过十四亿元"],
    ["随着核心器件全面实现自研，", "随着核心器件全面实现自研"],
    ["整机制造成本正在快速下降！", "整机制造成本正在快速下降"],
    ["根据赛迪研究院发布的《2027年我国具身智能产业发展形势展望》，", "根据赛迪研究院发布的二零二七年我国具身智能产业发展形势展望"],
    ["今年我国人形机器人整机突破 400款，", "今年我国人形机器人整机突破四百款"],
    ["上半年超 4万台，全年产量突破 10万台！", "上半年超四万台全年产量突破十万台"],
    ["整体出货量占全球九成以上，", "整体出货量占全球九成以上"],
    ["伺服电机与精密减速器加速国产化，", "伺服电机与精密减速器加速国产化"],
    ["前 9个月 智能仿生机器人出口近 1.7万台，", "前九个月智能仿生机器人出口近一点七万台"],
    ["出口额达 14.17亿元！", "出口额达十四点一七亿元"],
    ["报告指出，2027年 产业将正式进入“算经济账”的新阶段，", "报告指出二零二七年产业将正式进入算经济账的新阶段"],
    ["工业制造与仓储物流场景有望率先实现商业盈利！", "工业制造与仓储物流场景有望率先实现商业盈利"],
    ["从早期样机展示迈向 10万台 量产，", "从早期样机展示迈向十万台量产"],
    ["智能机器人正加速走进日常！", "智能机器人正加速走进日常"],
    ["智能机器人加速普及，", "智能机器人加速普及"],
    ["更偏爱工厂物流路线选1，居家生活路线选2！", "更偏爱工厂物流路线选一居家生活路线选二"],
]

SPOKEN_CLAUSES = [(disp, len(re.sub(r"[^\u4e00-\u9fff]", "", zh))) for disp, zh in CLAUSE_PAIRS]
assert sum(n for _, n in SPOKEN_CLAUSES) == len(LOCKED), f"Clause sum {sum(n for _, n in SPOKEN_CLAUSES)} != {len(LOCKED)}"

SUBTITLES = []
pos = 0
for display_txt, n_spoken in SPOKEN_CLAUSES:
    s = float(LOCKED[pos]["start"])
    e = float(LOCKED[pos + n_spoken - 1]["end"])
    SUBTITLES.append({"text": display_txt, "start": round(s, 3), "end": round(e, 3)})
    pos += n_spoken

META = {
    "duration": DUR,
    "fps": FPS,
    "total_frames": TOTAL_FRAMES,
    "segments": SEGMENTS,
    "pip_circle": {"cx": 1680, "cy": 420, "r": 158.5},
    "subtitle_chunks": SUBTITLES,
}
(EP / "overlay/timeline_meta.json").write_text(json.dumps(META, ensure_ascii=False, indent=2), encoding="utf-8")


def b64_img(p: Path) -> str:
    mime = "image/jpeg" if p.suffix.lower() in (".jpg", ".jpeg") else "image/png"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")


SPEC = {
    "ep_num": 175,
    "style_badge": "FINANCIAL TIMES",
    "pip_label": "FT · 巴黎左岸铁塔露台",
    "top_banner": "FT GLOBAL INDUSTRY · EP175 · 赛迪研究院权威展望：我国人形机器人年产突破10万台 · 出货占全球超九成",
    "hook_kicker": "XINHUANET / CCID REPORT · 2026全年产量突破10万台 · 整机超400款",
    "hook_main": "年产破10万台！占全球超九成",
    "hook_sub": "前9个月智能仿生机器人出口近1.7万台（14.17亿元）· 2027正式进入“算经济账”盈利阶段",
    "theme": {
        "bg0": "#FFF1E5",
        "bg1": "#FCE6D4",
        "bg2": "#F5D0B5",
        "grid": "rgba(153, 15, 61, 0.11)",
        "frame": "#990F3D",
        "card_bg": "#FFF9F4",
        "card_alt": "#231918",
        "ink": "#1C1514",
        "ink_muted": "#990F3D",
        "accent": "#990F3D",
        "accent2": "#0F5499",
        "gold": "#FBBF24",
        "ring1": "#990F3D",
        "ring2": "#0F5499",
        "sub_bg": "rgba(26, 19, 18, 0.95)",
        "sub_border": "#990F3D",
    },
    "talk2a": {
        "eyebrow": "CCID EMBODIED AI OUTLOOK · 新华网/央视网12月27日权威报道赛迪研究院最新数据",
        "title": "全年产量突破 10万台 · 出货量占全球 90%以上！",
        "shot_tag": "新华网权威原件",
        "shot_cap": "新华网12月27日《2026年我国人形机器人产量再创新高 出货量占到全球九成以上》",
        "metric_kicker": "2026年我国人形机器人全年产量规模",
        "metric_big": "10万台+",
        "metric_sub": "上半年产量超4万台 · 整机产品突破400款",
        "pill": "全球出货量占比超 90% · 前9月出口 14.17亿元",
        "bullets": [
            "● 整机大爆发：上半年整机款式已突破 400款",
            "● 海外抢订单：前9个月出口近 1.7万台（14.17亿元）",
            "● 核心件国产：伺服电机、精密减速器、传感器加速自研",
        ],
    },
    "talk2b": {
        "eyebrow": "SUPPLY CHAIN COST CURVE · 核心零部件国产化带动制造成本快速下探",
        "title": "整机破 400款 批量爬坡 · 前9月出口额达 14.17亿元！",
        "shot_tag": "央视新闻实拍产线",
        "shot_cap": "CCTV-13 新闻频道实拍：国产人形机器人规模化总装测试与出货现场",
        "box1_kicker": "前9个月智能仿生机器人海外出口实绩",
        "box1_big": "14.17亿元",
        "box1_sub": "前9个月累计出口近 1.7万台 · 海外商业交付提速",
        "box2_kicker": "2027年具身智能产业演进核心拐点",
        "box2_big": "算经济账",
        "box2_sub": "工业制造与仓储物流高价值场景有望率先实现商业盈利",
    },
    "cine1": (
        "100,000+ ANNUAL OUTPUT · 整机突破400款 · 全年产量冲破10万台大关",
        "新华网与央视新闻联合披露：上半年产量超4万台，全年突破10万台，全球占比超九成！",
    ),
    "cine2": (
        "1.7W UNITS EXPORTED · 核心电机减速器国产化 · 前9月出口14.17亿元",
        "伺服电机与精密减速器加速国产替代，推动整机硬件成本随批量化快速下降！",
    ),
    "checklist": {
        "badge": "★ FT 具身智能产业真账卡",
        "title": "一张图存好“中国人形机器人年产破10万台” · 3 大核心数据",
        "shot_tag": "赛迪2027形势展望",
        "shot_cap": "赛迪研究院《2027年我国具身智能产业发展形势展望》：2027进入“算经济账”新阶段",
        "items": [
            [
                "01 · 年产破10万台",
                "全年产量突破 10万台 · 整体出货量占全球九成以上",
                "上半年整机款式已突破400款、产量超4万台，全年规模跨入十万台级工业量产门槛",
            ],
            [
                "02 · 出口14.17亿元",
                "前9个月出口近 1.7万台 · 伺服电机与减速器加速国产化",
                "核心零部件供应链成熟带动硬件成本下探，海外订单前9个月贡献14.17亿元真金白银",
            ],
            [
                "03 · 2027算经济账",
                "从“秀技能”转向“算投入产出账” · 工厂物流有望率先盈利",
                "赛迪研究院指出2027年工业制造与仓储物流等高价值场景将率先跑通商业盈利闭环",
            ],
        ],
        "footer": "产业结论：当全球每10台人形机器人就有9台产自中国供应链，2027年将迎来真正算得过账的商用拐点！",
    },
    "vote": ("工厂物流派", "更偏爱工厂物流路线", "居家生活派", "更偏爱居家生活路线"),
}

HTML = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8" />
<style>
  html, body {{
    margin: 0; padding: 0; width: 1920px; height: 1080px;
    overflow: hidden; background: transparent;
    font-family: -apple-system, "PingFang SC", "Hiragino Sans GB", "Helvetica Neue", sans-serif;
  }}
  canvas {{ display: block; width: 1920px; height: 1080px; }}
</style>
</head>
<body>
<canvas id="c" width="1920" height="1080"></canvas>
<script>
const META = {json.dumps(META, ensure_ascii=False)};
const SPEC = {json.dumps(SPEC, ensure_ascii=False)};
const T = SPEC.theme;
const IMG_0 = new Image(); IMG_0.src = "{b64_img(SHOT_0)}";
const IMG_1 = new Image(); IMG_1.src = "{b64_img(SHOT_1)}";
const IMG_2 = new Image(); IMG_2.src = "{b64_img(SHOT_2)}";

const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const easeOut = t => 1 - Math.pow(1 - clamp(t, 0, 1), 3);

function rr(x, y, w, h, r) {{
  ctx.beginPath();
  ctx.moveTo(x+r, y);
  ctx.arcTo(x+w, y, x+w, y+h, r);
  ctx.arcTo(x+w, y+h, x, y+h, r);
  ctx.arcTo(x, y+h, x, y, r);
  ctx.arcTo(x, y, x+w, y, r);
  ctx.closePath();
}}

function drawEditorialBg() {{
  const g = ctx.createLinearGradient(0, 0, 1920, 1080);
  g.addColorStop(0, T.bg0);
  g.addColorStop(0.55, T.bg1);
  g.addColorStop(1, T.bg2);
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 1920, 1080);

  ctx.save();
  ctx.strokeStyle = T.grid;
  ctx.lineWidth = 1;
  for (let x = 160; x <= 1760; x += 160) {{
    ctx.beginPath(); ctx.moveTo(x, 96); ctx.lineTo(x, 895); ctx.stroke();
  }}
  for (let y = 180; y <= 840; y += 160) {{
    ctx.beginPath(); ctx.moveTo(48, y); ctx.lineTo(1872, y); ctx.stroke();
  }}
  // Signature FT salmon broadsheet double editorial rule border
  ctx.strokeStyle = T.frame;
  ctx.lineWidth = 5.0;
  ctx.strokeRect(20, 20, 1880, 1040);
  ctx.strokeStyle = "rgba(28, 21, 20, 0.35)";
  ctx.lineWidth = 1.4;
  ctx.strokeRect(28, 28, 1864, 1024);
  ctx.restore();
}}

function cutoutPipHole() {{
  const {{cx, cy, r}} = META.pip_circle;
  ctx.save();
  ctx.globalCompositeOperation = "destination-out";
  ctx.fillStyle = "#000000";
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  ctx.save();
  ctx.beginPath();
  ctx.arc(cx, cy, r + 4.5, 0, Math.PI * 2);
  ctx.strokeStyle = T.ring1;
  ctx.lineWidth = 5.5;
  ctx.stroke();

  ctx.beginPath();
  ctx.arc(cx, cy, r + 11, 0, Math.PI * 2);
  ctx.strokeStyle = T.ring2;
  ctx.lineWidth = 2.2;
  ctx.stroke();

  rr(cx - 178, cy + r + 20, 356, 38, 6);
  ctx.fillStyle = T.accent;
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 17px 'Georgia', -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(SPEC.pip_label, cx, cy + r + 39);
  ctx.restore();
}}

function drawTopBanner(t) {{
  const p = easeOut(t / 0.35);
  ctx.save();
  ctx.globalAlpha = 0.98 * p;
  rr(48, 36, 1380, 52, 6);
  ctx.fillStyle = T.sub_bg;
  ctx.fill();
  ctx.strokeStyle = T.accent;
  ctx.lineWidth = 2.6;
  ctx.stroke();

  rr(58, 44, 218, 36, 4);
  ctx.fillStyle = "#FCE6D4";
  ctx.fill();
  ctx.fillStyle = "#1C1514";
  ctx.font = "900 18px 'Georgia', 'Times New Roman', serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(SPEC.style_badge, 167, 63);

  ctx.fillStyle = "#FFFFFF";
  ctx.font = "800 18px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText(SPEC.top_banner, 290, 62);
  ctx.restore();
}}

function drawOpeningHook(t) {{
  if (t < 0.08 || t > 1.85) return;
  const pIn = easeOut((t - 0.08) / 0.20);
  const pOut = t > 1.55 ? (1 - easeOut((t - 1.55) / 0.30)) : 1;
  const alpha = pIn * pOut;
  const sc = 0.92 + 0.08 * pIn;

  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(960, 782);
  ctx.scale(sc, sc);

  rr(-695, -86, 1390, 172, 10);
  ctx.fillStyle = "#FFF1E5";
  ctx.shadowColor = "rgba(0,0,0,0.52)";
  ctx.shadowBlur = 32;
  ctx.fill();
  ctx.shadowBlur = 0;
  ctx.strokeStyle = T.accent;
  ctx.lineWidth = 5.0;
  ctx.stroke();

  rr(-490, -108, 980, 38, 6);
  ctx.fillStyle = T.accent;
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 18px 'Georgia', -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(SPEC.hook_kicker, 0, -89);

  ctx.fillStyle = "#1C1514";
  ctx.font = "900 50px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText(SPEC.hook_main, 0, -10);

  ctx.fillStyle = T.accent;
  ctx.font = "800 22px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText(SPEC.hook_sub, 0, 48);
  ctx.restore();
}}

function drawProofCard(img, x, y, w, h, tag, caption, p, tLocal) {{
  ctx.save();
  ctx.globalAlpha = p;
  ctx.translate(0, (1 - p) * 22);

  rr(x, y, w, h, 8);
  ctx.fillStyle = "#FFFFFF";
  ctx.shadowColor = "rgba(28, 21, 20, 0.22)";
  ctx.shadowBlur = 22;
  ctx.fill();
  ctx.shadowBlur = 0;
  ctx.strokeStyle = T.accent;
  ctx.lineWidth = 2.8;
  ctx.stroke();

  rr(x, y, w, 50, 8);
  ctx.fillStyle = T.sub_bg;
  ctx.fill();
  ctx.fillRect(x, y + 25, w, 25);

  rr(x + 14, y + 10, 186, 30, 4);
  ctx.fillStyle = T.accent;
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 15px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(tag, x + 107, y + 25);

  ctx.fillStyle = "#FFFFFF";
  ctx.font = "800 16px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText(caption, x + 212, y + 25);

  if (img.complete && img.naturalWidth > 0) {{
    const pad = 10;
    const iw = w - pad * 2;
    const ih = h - 50 - pad * 2;
    const zoom = 1.0 + 0.038 * Math.min(1, Math.max(0, tLocal / 5.2));
    const scale = Math.min(iw / img.naturalWidth, ih / img.naturalHeight) * zoom;
    const dw = img.naturalWidth * scale;
    const dh = img.naturalHeight * scale;
    ctx.save();
    ctx.beginPath();
    ctx.rect(x + pad, y + 50 + pad, iw, ih);
    ctx.clip();
    ctx.fillStyle = "#FFFFFF";
    ctx.fillRect(x + pad, y + 50 + pad, iw, ih);
    ctx.drawImage(img, x + pad + (iw - dw) / 2, y + 50 + pad + (ih - dh) / 2, dw, dh);
    ctx.restore();
  }}
  ctx.restore();
}}

function drawTalk2aBoard(t, t0) {{
  drawEditorialBg();
  const lt = t - t0;
  const p1 = easeOut(lt / 0.26);
  const D = SPEC.talk2a;

  ctx.save();
  ctx.globalAlpha = p1;
  ctx.fillStyle = T.accent;
  ctx.font = "900 20px 'Georgia', 'Helvetica Neue', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText(D.eyebrow, 64, 134);
  ctx.fillStyle = T.ink;
  ctx.font = "900 40px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText(D.title, 64, 188);
  ctx.restore();

  drawProofCard(IMG_0, 64, 216, 856, 468, D.shot_tag, D.shot_cap, p1, lt);

  const p2 = easeOut((lt - 0.10) / 0.26);
  ctx.save();
  ctx.globalAlpha = p2;
  rr(948, 216, 518, 468, 10);
  ctx.fillStyle = T.card_alt;
  ctx.fill();
  ctx.strokeStyle = T.accent;
  ctx.lineWidth = 3.2;
  ctx.stroke();

  ctx.fillStyle = "#FCE6D4";
  ctx.font = "800 19px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText(D.metric_kicker, 980, 266);

  ctx.fillStyle = T.gold;
  ctx.font = "900 60px 'Georgia', 'Helvetica Neue', 'PingFang SC', sans-serif";
  ctx.fillText(D.metric_big, 978, 346);

  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 20px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText(D.metric_sub, 980, 398);

  rr(980, 428, 454, 48, 6);
  ctx.fillStyle = T.accent;
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 19px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(D.pill, 1207, 452);

  ctx.fillStyle = "#FFF1E5";
  ctx.font = "700 18px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  D.bullets.forEach((b, idx) => {{
    ctx.fillText(b, 980, 526 + idx * 46);
  }});
  ctx.restore();

  cutoutPipHole();
}}

function drawTalk2bBoard(t, t0) {{
  drawEditorialBg();
  const lt = t - t0;
  const p1 = easeOut(lt / 0.26);
  const D = SPEC.talk2b;

  ctx.save();
  ctx.globalAlpha = p1;
  ctx.fillStyle = T.accent;
  ctx.font = "900 20px 'Georgia', 'Helvetica Neue', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText(D.eyebrow, 64, 134);
  ctx.fillStyle = T.ink;
  ctx.font = "900 40px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText(D.title, 64, 188);
  ctx.restore();

  drawProofCard(IMG_1, 64, 216, 856, 468, D.shot_tag, D.shot_cap, p1, lt);

  const p2 = easeOut((lt - 0.10) / 0.26);
  ctx.save();
  ctx.globalAlpha = p2;
  rr(948, 216, 518, 222, 10);
  ctx.fillStyle = T.accent;
  ctx.fill();

  ctx.fillStyle = "#FFF1E5";
  ctx.font = "900 19px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText(D.box1_kicker, 980, 260);
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 52px 'Georgia', 'Helvetica Neue', 'PingFang SC', sans-serif";
  ctx.fillText(D.box1_big, 978, 340);
  ctx.font = "800 18px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText(D.box1_sub, 980, 398);

  rr(948, 456, 518, 228, 10);
  ctx.fillStyle = T.card_alt;
  ctx.fill();
  ctx.strokeStyle = T.accent2;
  ctx.lineWidth = 3.0;
  ctx.stroke();

  ctx.fillStyle = "#FCE6D4";
  ctx.font = "900 18px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText(D.box2_kicker, 980, 500);
  ctx.fillStyle = T.gold;
  ctx.font = "900 48px 'Helvetica Neue', 'PingFang SC', sans-serif";
  ctx.fillText(D.box2_big, 978, 578);
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "800 18px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText(D.box2_sub, 980, 638);
  ctx.restore();

  cutoutPipHole();
}}

function drawCinemaOverlay(t, t0, badge, headline) {{
  const p = easeOut((t - t0) / 0.30);
  ctx.save();
  ctx.globalAlpha = p;

  rr(52, 98, 1540, 114, 8);
  ctx.fillStyle = T.sub_bg;
  ctx.fill();
  ctx.strokeStyle = T.accent;
  ctx.lineWidth = 3.0;
  ctx.stroke();

  ctx.fillStyle = T.accent;
  ctx.fillRect(52, 98, 16, 114);

  ctx.fillStyle = "#FCE6D4";
  ctx.font = "900 19px 'Georgia', 'Helvetica Neue', 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText(badge, 88, 134);

  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 29px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText(headline, 88, 182);
  ctx.restore();
}}

function drawSaveChecklistBoard(t, t0) {{
  drawEditorialBg();
  const lt = t - t0;
  const p = easeOut(lt / 0.26);
  const C = SPEC.checklist;

  ctx.save();
  ctx.globalAlpha = p;
  rr(60, 114, 1800, 742, 10);
  ctx.fillStyle = T.card_bg;
  ctx.shadowColor = "rgba(28, 21, 20, 0.20)";
  ctx.shadowBlur = 24;
  ctx.fill();
  ctx.shadowBlur = 0;
  ctx.strokeStyle = T.accent;
  ctx.lineWidth = 3.2;
  ctx.stroke();

  rr(60, 114, 1800, 92, 10);
  ctx.fillStyle = T.card_alt;
  ctx.fill();

  rr(92, 136, 336, 48, 6);
  ctx.fillStyle = T.accent;
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 20px 'Georgia', 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(C.badge, 260, 160);

  ctx.fillStyle = "#FFF1E5";
  ctx.font = "900 33px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText(C.title, 448, 161);

  C.items.forEach((it, idx) => {{
    const ip = easeOut((lt - idx * 0.09) / 0.26);
    const cy = 230 + idx * 156;
    ctx.save();
    ctx.globalAlpha = p * ip;
    rr(92, cy, 1014, 136, 8);
    ctx.fillStyle = "#FFF1E5";
    ctx.fill();
    ctx.strokeStyle = idx === 1 ? T.accent2 : T.accent;
    ctx.lineWidth = 2.4;
    ctx.stroke();

    rr(114, cy + 20, 236, 38, 4);
    ctx.fillStyle = idx === 1 ? T.accent2 : T.accent;
    ctx.fill();
    ctx.fillStyle = "#FFFFFF";
    ctx.font = "900 18px -apple-system, 'PingFang SC', sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(it[0], 232, cy + 39);

    ctx.fillStyle = "#1C1514";
    ctx.font = "900 22px -apple-system, 'PingFang SC', sans-serif";
    ctx.textAlign = "left";
    ctx.fillText(it[1], 366, cy + 39);

    ctx.fillStyle = "#3E2E2B";
    ctx.font = "700 18px -apple-system, 'PingFang SC', sans-serif";
    ctx.fillText(it[2], 116, cy + 96);
    ctx.restore();
  }});

  drawProofCard(IMG_2, 1130, 230, 698, 452, C.shot_tag, C.shot_cap, easeOut((lt - 0.14) / 0.26), lt);

  rr(92, 716, 1736, 98, 8);
  ctx.fillStyle = T.accent;
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 23px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(C.footer, 960, 765);
  ctx.restore();
}}

function drawBinaryVoteCTA(t, t0) {{
  const p = easeOut((t - t0) / 0.32);
  const V = SPEC.vote;
  ctx.save();
  ctx.globalAlpha = p;

  rr(56, 300, 468, 294, 10);
  ctx.fillStyle = T.sub_bg;
  ctx.fill();
  ctx.strokeStyle = T.accent;
  ctx.lineWidth = 4.2;
  ctx.stroke();

  rr(88, 330, 244, 42, 6);
  ctx.fillStyle = "#FCE6D4";
  ctx.fill();
  ctx.fillStyle = "#1C1514";
  ctx.font = "900 22px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(V[0], 210, 351);

  ctx.textAlign = "left";
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 32px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText(V[1], 88, 424);
  ctx.fillStyle = T.gold;
  ctx.font = "900 58px 'Helvetica Neue', 'PingFang SC', sans-serif";
  ctx.fillText("评论区选 1", 88, 508);

  rr(1396, 300, 468, 294, 10);
  ctx.fillStyle = T.sub_bg;
  ctx.fill();
  ctx.strokeStyle = T.accent2;
  ctx.lineWidth = 4.2;
  ctx.stroke();

  rr(1428, 330, 244, 42, 6);
  ctx.fillStyle = T.accent2;
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 22px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(V[2], 1550, 351);

  ctx.textAlign = "left";
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 32px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText(V[3], 1428, 424);
  ctx.fillStyle = "#93C5FD";
  ctx.font = "900 58px 'Helvetica Neue', 'PingFang SC', sans-serif";
  ctx.fillText("评论区选 2", 1428, 508);
  ctx.restore();
}}

function drawSubtitles(t) {{
  let active = null;
  for (const s of META.subtitle_chunks) {{
    if (t >= s.start - 0.04 && t <= s.end + 0.08) {{ active = s; break; }}
  }}
  if (!active) return;

  ctx.save();
  ctx.font = "900 43px -apple-system, 'PingFang SC', 'Hiragino Sans GB', sans-serif";
  const txt = active.text;
  const w = ctx.measureText(txt).width;
  const padX = 34;
  const bw = Math.min(1780, w + padX * 2);
  const bx = (1920 - bw) / 2;
  const by = 920;

  rr(bx, by, bw, 76, 8);
  ctx.fillStyle = T.sub_bg;
  ctx.fill();
  ctx.strokeStyle = T.sub_border;
  ctx.lineWidth = 3.0;
  ctx.stroke();

  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillStyle = "#FFFFFF";
  ctx.fillText(txt, 960, by + 39);
  ctx.restore();
}}

window.renderFrame = function(frameIdx) {{
  const t = frameIdx / META.fps;
  ctx.clearRect(0, 0, 1920, 1080);

  const S = META.segments;
  if (t >= S.talk2a[0] && t < S.talk2a[1]) {{
    drawTalk2aBoard(t, S.talk2a[0]);
  }} else if (t >= S.talk2b[0] && t < S.talk2b[1]) {{
    drawTalk2bBoard(t, S.talk2b[0]);
  }} else if (t >= S.cinema_m1[0] && t < S.cinema_m1[1]) {{
    drawCinemaOverlay(t, S.cinema_m1[0], SPEC.cine1[0], SPEC.cine1[1]);
  }} else if (t >= S.cinema_m2[0] && t < S.cinema_m2[1]) {{
    drawCinemaOverlay(t, S.cinema_m2[0], SPEC.cine2[0], SPEC.cine2[1]);
  }} else if (t >= S.proof_gallery[0] && t < S.proof_gallery[1]) {{
    drawSaveChecklistBoard(t, S.proof_gallery[0]);
  }} else if (t >= S.talk5b[0] && t <= S.talk5b[1] + 0.5) {{
    drawBinaryVoteCTA(t, S.talk5b[0]);
  }}

  drawTopBanner(t);
  drawOpeningHook(t);
  drawSubtitles(t);
}};

window.__ready = false;
Promise.all([
  new Promise(r => {{ if (IMG_0.complete) r(); else {{ IMG_0.onload = r; IMG_0.onerror = r; }} }}),
  new Promise(r => {{ if (IMG_1.complete) r(); else {{ IMG_1.onload = r; IMG_1.onerror = r; }} }}),
  new Promise(r => {{ if (IMG_2.complete) r(); else {{ IMG_2.onload = r; IMG_2.onerror = r; }} }}),
]).then(() => {{ window.__ready = true; }});
</script>
</body>
</html>
"""

html_path = EP / "overlay/ep175_editorial.html"
html_path.write_text(HTML, encoding="utf-8")
out_mov = EP / "overlay/ep175_editorial_rgba.mov"
print(f"Rendering {TOTAL_FRAMES} RGBA frames ({DUR:.3f}s @ {FPS}fps) -> {out_mov} ...", flush=True)

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width": 1920, "height": 1080})
    page.goto(f"file://{html_path.resolve()}", wait_until="load")
    page.wait_for_function("window.__ready === true", timeout=15000)
    page.wait_for_timeout(300)

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "image2pipe", "-vcodec", "png", "-r", str(FPS), "-i", "-",
        "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le",
        str(out_mov),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(TOTAL_FRAMES):
        page.evaluate(f"window.renderFrame({f})")
        png = page.screenshot(type="png", omit_background=True)
        proc.stdin.write(png)
        if f % 150 == 0 or f == TOTAL_FRAMES - 1:
            print(f"  Rendered {f+1}/{TOTAL_FRAMES} ({100*(f+1)/TOTAL_FRAMES:.1f}%)", flush=True)
    proc.stdin.close()
    assert proc.wait() == 0
    browser.close()

print(f"OVERLAY READY -> {out_mov} ({out_mov.stat().st_size/1e6:.2f} MB)")
