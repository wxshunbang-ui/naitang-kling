#!/usr/bin/env python3
"""
EP121 Editorial RGBA Motion Overlay Builder — GQ · AUTO SPECIAL Warm Sunlit Cream, Burnt Terracotta (#C84B31) & Deep Espresso Editorial!
"""
import base64
import json
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

EP = Path("/Users/jiangshun/Desktop/claude/agy/zongcai-nio-ip/ep121_xiaomi_auto_2026_sales")
SEG_META = json.loads((EP / "audio/segments_meta.json").read_text(encoding="utf-8"))
LOCKED = json.loads((EP / "audio/vo_words_locked.json").read_text(encoding="utf-8"))
DUR = float(SEG_META["duration"])
FPS = 30
TOTAL_FRAMES = int(round(DUR * FPS))

SHOT_NEWS = EP / "assets/real_ithome_xiaomi_auto.png"
SHOT_DATA = EP / "assets/real_ithome_xiaomi_data.png"

SEG_MAP = {s["name"]: [s["t0"], s["t1"]] for s in SEG_META["segments"]}
SPLIT_GAL = round(SEG_MAP["cinema_m2"][0] + (SEG_MAP["cinema_m2"][1] - SEG_MAP["cinema_m2"][0]) * 0.54, 3)
SEGMENTS = {
    "talk1": SEG_MAP["talk1"],
    "talk2a": SEG_MAP["talk2a"],
    "talk2b": SEG_MAP["talk2b"],
    "cinema_m1": SEG_MAP["cinema_m1"],
    "cinema_m2": [SEG_MAP["cinema_m2"][0], SPLIT_GAL],
    "proof_gallery": [SPLIT_GAL, SEG_MAP["cinema_m2"][1]],
    "talk5a": SEG_MAP["talk5a"],
    "talk5b": SEG_MAP["talk5b"],
}

SPOKEN_CLAUSES = [
    ("小米汽车刚刚发长文复盘这一年，", 14),
    ("三款主力车型居然全都拿下销量第一！", 16),
    ("过去两个月，小米汽车单月交付连续突破5万辆，", 20),
    ("彻底站稳了高端新能源第一梯队！", 14),
    ("不管是运动轿车还是家用大车，", 13),
    ("现在都齐刷刷登场，选择比以前丰富多了！", 17),
    ("具体看这份成绩单，新一代SU7稳居20万以上轿车第一，", 23),
    ("YU7 GT更是创下纽北最速记录！", 12),
    ("而N90和N70分获大型与增程冠军，", 13),
    ("背后是2940辆测试车跑出4200万公里！", 22),
    ("就连黑河极寒冬测也从24辆涨到超200辆，", 20),
    ("这份硬实力你打几分呢？", 10),
    ("觉得这期干货不错记得点赞收藏，", 14),
    ("下期继续带你聊最新科技！", 11),
]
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
const IMG_NEWS = new Image(); IMG_NEWS.src = "{b64_img(SHOT_NEWS)}";
const IMG_DATA = new Image(); IMG_DATA.src = "{b64_img(SHOT_DATA)}";

const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');

const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const easeOut = t => 1 - Math.pow(1 - clamp(t, 0, 1), 3);
const easeInOut = t => {{ t = clamp(t, 0, 1); return t < 0.5 ? 4*t*t*t : 1 - Math.pow(-2*t+2, 3)/2; }};

function rr(x, y, w, h, r) {{
  ctx.beginPath();
  ctx.moveTo(x+r, y);
  ctx.arcTo(x+w, y, x+w, y+h, r);
  ctx.arcTo(x+w, y+h, x, y+h, r);
  ctx.arcTo(x, y+h, x, y, r);
  ctx.arcTo(x, y, x+w, y, r);
  ctx.closePath();
}}

function drawTopBanner(t) {{
  ctx.save();
  rr(48, 34, 650, 44, 22);
  ctx.fillStyle = "rgba(38, 28, 22, 0.86)";
  ctx.fill();
  ctx.strokeStyle = "rgba(214, 152, 114, 0.58)";
  ctx.lineWidth = 1.5;
  ctx.stroke();

  ctx.beginPath();
  ctx.arc(72, 56, 5.5, 0, Math.PI * 2);
  ctx.fillStyle = "#E06143";
  ctx.fill();

  ctx.font = "800 17px Georgia, 'Times New Roman', serif";
  ctx.fillStyle = "#F4C29F";
  ctx.fillText("GQ · AUTO SPECIAL", 90, 62);
  ctx.fillStyle = "rgba(255,250,245,0.92)";
  ctx.font = "600 17px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("  |  2026 小米汽车年度复盘 · 三冠王成绩单", 268, 62);
  ctx.restore();
}}

function drawOpeningHook(t) {{
  if (t < 0.08 || t > 2.25) return;
  const enter = easeOut((t - 0.08) / 0.24);
  const exit = t > 1.85 ? 1 - easeInOut((t - 1.85) / 0.35) : 1;
  const alpha = enter * exit;
  const dy = (1 - enter) * 26;

  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(960, 770 + dy);
  ctx.rotate(-0.016);

  // Warm parchment & terracotta luxury magazine banner
  rr(-475, -76, 950, 148, 18);
  ctx.fillStyle = "rgba(250, 245, 238, 0.96)";
  ctx.fill();
  ctx.strokeStyle = "#C84B31";
  ctx.lineWidth = 3.5;
  ctx.stroke();

  // Top terracotta pill
  rr(-215, -96, 430, 38, 19);
  ctx.fillStyle = "#C84B31";
  ctx.fill();
  ctx.font = "800 20px Georgia, 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FFFDF9";
  ctx.textAlign = "center";
  ctx.fillText("GQ AUTO · 2026 年度实绩复盘", 0, -70);

  ctx.font = "900 54px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillStyle = "#261C16";
  ctx.fillText("SU7 · N90 · N70 全拿销量第一！", 0, -8);

  ctx.font = "700 26px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillStyle = "#C84B31";
  ctx.fillText("连续 2 个月交付破 5 万辆  ·  4200 万公里实测", 0, 42);
  ctx.restore();
}}

function drawWarmEditorialBackdrop() {{
  const g = ctx.createLinearGradient(0, 0, 1920, 1080);
  g.addColorStop(0, "#F6EFE6");
  g.addColorStop(0.55, "#EFE5D8");
  g.addColorStop(1, "#E7D9C8");
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 1920, 1080);

  // Subtle architectural sunbeam stripes
  ctx.save();
  ctx.fillStyle = "rgba(255, 255, 255, 0.28)";
  ctx.beginPath();
  ctx.moveTo(0, 0); ctx.lineTo(520, 0); ctx.lineTo(240, 1080); ctx.lineTo(0, 1080);
  ctx.closePath();
  ctx.fill();

  ctx.strokeStyle = "rgba(62, 44, 34, 0.08)";
  ctx.lineWidth = 1;
  for (let x = 64; x < 1920; x += 96) {{
    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, 1080); ctx.stroke();
  }}
  ctx.restore();
}}

function drawPipHoleAndRing() {{
  const {{cx, cy, r}} = META.pip_circle;
  ctx.save();
  ctx.globalCompositeOperation = "destination-out";
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  ctx.save();
  ctx.beginPath();
  ctx.arc(cx, cy, r + 2.5, 0, Math.PI * 2);
  ctx.strokeStyle = "#C84B31";
  ctx.lineWidth = 5;
  ctx.stroke();

  ctx.beginPath();
  ctx.arc(cx, cy, r + 11, 0, Math.PI * 2);
  ctx.strokeStyle = "rgba(38, 28, 22, 0.22)";
  ctx.lineWidth = 1.5;
  ctx.stroke();

  rr(cx - 88, cy + r - 18, 176, 36, 18);
  ctx.fillStyle = "#261C16";
  ctx.fill();
  ctx.font = "700 17px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillStyle = "#F4C29F";
  ctx.textAlign = "center";
  ctx.fillText("奶糖 · 新能源解读", cx, cy + r + 6);
  ctx.restore();
}}

function drawTalk2aBoard(t, t0) {{
  drawWarmEditorialBackdrop();
  const p = easeOut((t - t0) / 0.35);

  ctx.save();
  ctx.globalAlpha = p;
  ctx.translate(0, (1 - p) * 22);

  // Left Real IT之家 Article Proof Card
  rr(64, 118, 780, 730, 22);
  ctx.fillStyle = "#FFFFFF";
  ctx.fill();
  ctx.strokeStyle = "rgba(38, 28, 22, 0.14)";
  ctx.lineWidth = 2;
  ctx.stroke();

  ctx.font = "800 18px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillStyle = "#C84B31";
  ctx.fillText("● 权威媒体实录 · IT之家 2026-12-26 原件截图", 92, 156);

  if (IMG_NEWS.complete && IMG_NEWS.naturalWidth > 0) {{
    ctx.save();
    rr(84, 176, 740, 606, 14);
    ctx.clip();
    ctx.drawImage(IMG_NEWS, 84, 176, 740, 606);
    ctx.restore();
  }}
  ctx.font = "600 16px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillStyle = "#6B574B";
  ctx.fillText("来源：IT之家 12月26日 08:51 援引小米雷军 2026 年度长微博", 92, 822);

  // Right KPI Hero Card (Instant exact numbers — ZERO rolling from 0!)
  rr(880, 118, 590, 350, 22);
  ctx.fillStyle = "#261C16";
  ctx.fill();
  ctx.strokeStyle = "#C84B31";
  ctx.lineWidth = 2.5;
  ctx.stroke();

  ctx.font = "700 18px Georgia, serif";
  ctx.fillStyle = "#F4C29F";
  ctx.fillText("MONTHLY DELIVERY MILESTONE", 914, 162);

  ctx.font = "900 88px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FFFDF9";
  ctx.fillText("50,000+", 910, 272);

  ctx.font = "800 32px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillStyle = "#E86A4D";
  ctx.fillText("连续 2 个月单月交付破 5 万辆", 914, 336);

  ctx.font = "600 22px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillStyle = "rgba(255,250,245,0.82)";
  ctx.fillText("正式站稳高端新能源第一梯队", 914, 392);

  // Bottom Right Tri-Crown Card
  rr(880, 496, 590, 352, 22);
  ctx.fillStyle = "#FFFFFF";
  ctx.fill();
  ctx.strokeStyle = "rgba(200, 75, 49, 0.35)";
  ctx.lineWidth = 2;
  ctx.stroke();

  ctx.font = "800 22px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillStyle = "#C84B31";
  ctx.fillText("三大细分市场「销量第一」", 914, 544);

  const items = [
    ["新一代 SU7", "20万元以上轿车 销量第一"],
    ["小米 N90", "大型 SUV 销量第一"],
    ["小米 N70", "中大型增程 SUV 销量第一"],
  ];
  items.forEach((it, idx) => {{
    const yy = 582 + idx * 80;
    rr(912, yy, 526, 62, 12);
    ctx.fillStyle = idx === 0 ? "rgba(200, 75, 49, 0.10)" : "#F8F3EC";
    ctx.fill();
    ctx.font = "800 24px -apple-system, 'PingFang SC', sans-serif";
    ctx.fillStyle = "#261C16";
    ctx.fillText(it[0], 932, yy + 40);
    ctx.font = "700 22px -apple-system, 'PingFang SC', sans-serif";
    ctx.fillStyle = "#C84B31";
    ctx.textAlign = "right";
    ctx.fillText(it[1], 1418, yy + 40);
    ctx.textAlign = "left";
  }});
  ctx.restore();

  drawPipHoleAndRing();
}}

function drawTalk2bBoard(t, t0) {{
  drawWarmEditorialBackdrop();
  const p = easeOut((t - t0) / 0.35);

  ctx.save();
  ctx.globalAlpha = p;
  ctx.translate(0, (1 - p) * 22);

  // Left Real IT之家 Data Screenshot
  rr(64, 118, 780, 730, 22);
  ctx.fillStyle = "#FFFFFF";
  ctx.fill();
  ctx.strokeStyle = "rgba(38, 28, 22, 0.14)";
  ctx.lineWidth = 2;
  ctx.stroke();

  ctx.font = "800 18px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillStyle = "#C84B31";
  ctx.fillText("● 实绩原件 · 两大产品系列 + 测试投入全公开", 92, 156);

  if (IMG_DATA.complete && IMG_DATA.naturalWidth > 0) {{
    ctx.save();
    rr(84, 176, 740, 606, 14);
    ctx.clip();
    ctx.drawImage(IMG_DATA, 84, 176, 740, 606);
    ctx.restore();
  }}
  ctx.font = "600 16px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillStyle = "#6B574B";
  ctx.fillText("实拍原文：SU7 / YU7 驾驶系列 × 澎程 N90 / N70 系列全面开花", 92, 822);

  // Right Dual Product Matrix Card
  rr(880, 118, 590, 730, 22);
  ctx.fillStyle = "#261C16";
  ctx.fill();
  ctx.strokeStyle = "#C84B31";
  ctx.lineWidth = 2.5;
  ctx.stroke();

  ctx.font = "700 18px Georgia, serif";
  ctx.fillStyle = "#F4C29F";
  ctx.fillText("DUAL LINEUP ARCHITECTURE · 2026", 916, 166);

  ctx.font = "900 42px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FFFDF9";
  ctx.fillText("两大产品系列齐头并进", 916, 228);

  // Series 1
  rr(916, 268, 518, 240, 18);
  ctx.fillStyle = "rgba(255, 250, 245, 0.08)";
  ctx.fill();
  ctx.strokeStyle = "rgba(244, 194, 159, 0.35)";
  ctx.lineWidth = 1.5;
  ctx.stroke();

  rr(940, 292, 196, 36, 18);
  ctx.fillStyle = "#C84B31";
  ctx.fill();
  ctx.font = "800 18px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FFFDF9";
  ctx.textAlign = "center";
  ctx.fillText("运动驾驶系列", 1038, 317);
  ctx.textAlign = "left";

  ctx.font = "900 34px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FFFFFF";
  ctx.fillText("SU7  ×  YU7 GT", 940, 382);
  ctx.font = "600 22px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillStyle = "rgba(255,250,245,0.82)";
  ctx.fillText("• 新一代 SU7：20万+轿车销量第一", 940, 434);
  ctx.fillText("• YU7 GT：一举斩获纽北最速 SUV", 940, 474);

  // Series 2
  rr(916, 540, 518, 264, 18);
  ctx.fillStyle = "rgba(255, 250, 245, 0.08)";
  ctx.fill();
  ctx.strokeStyle = "rgba(244, 194, 159, 0.35)";
  ctx.lineWidth = 1.5;
  ctx.stroke();

  rr(940, 564, 210, 36, 18);
  ctx.fillStyle = "#F4C29F";
  ctx.fill();
  ctx.font = "800 18px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillStyle = "#261C16";
  ctx.textAlign = "center";
  ctx.fillText("澎程家用大空间系列", 1045, 589);
  ctx.textAlign = "left";

  ctx.font = "900 34px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FFFFFF";
  ctx.fillText("N90  ×  N70", 940, 654);
  ctx.font = "600 22px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillStyle = "rgba(255,250,245,0.82)";
  ctx.fillText("• N90：大型 SUV 细分市场销量第一", 940, 706);
  ctx.fillText("• N70：中大型增程 SUV 销量第一", 940, 746);
  ctx.fillText("• 精准覆盖家庭长途与多元出行需求", 940, 786);

  ctx.restore();
  drawPipHoleAndRing();
}}

function drawCinemaHud(t, segName) {{
  const [t0, t1] = META.segments[segName];
  const p = easeOut((t - t0) / 0.30);
  ctx.save();
  ctx.globalAlpha = p;

  if (segName === "cinema_m1") {{
    rr(54, 108, 630, 156, 18);
    ctx.fillStyle = "rgba(38, 28, 22, 0.84)";
    ctx.fill();
    ctx.strokeStyle = "#E86A4D";
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.font = "800 18px Georgia, serif";
    ctx.fillStyle = "#F4C29F";
    ctx.fillText("PERFORMANCE & SALES · 2026", 82, 144);
    ctx.font = "900 36px -apple-system, 'PingFang SC', sans-serif";
    ctx.fillStyle = "#FFFFFF";
    ctx.fillText("新一代 SU7 20万+轿车第一", 82, 198);
    ctx.font = "700 24px -apple-system, 'PingFang SC', sans-serif";
    ctx.fillStyle = "#F4C29F";
    ctx.fillText("YU7 GT 勇夺纽北最速 SUV 纪录", 82, 240);
  }} else {{
    rr(54, 108, 660, 156, 18);
    ctx.fillStyle = "rgba(38, 28, 22, 0.84)";
    ctx.fill();
    ctx.strokeStyle = "#F4C29F";
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.font = "800 18px Georgia, serif";
    ctx.fillStyle = "#F4C29F";
    ctx.fillText("EXTREME ENDURANCE · HEIHE -30°C", 82, 144);
    ctx.font = "900 36px -apple-system, 'PingFang SC', sans-serif";
    ctx.fillStyle = "#FFFFFF";
    ctx.fillText("2940 辆测试车 · 4200 万公里", 82, 198);
    ctx.font = "700 24px -apple-system, 'PingFang SC', sans-serif";
    ctx.fillStyle = "#F4C29F";
    ctx.fillText("黑河冬测车队：24 辆 → 超 200 辆 / 300+ 工程师", 82, 240);
  }}
  ctx.restore();
}}

function drawProofGallery(t, t0) {{
  drawWarmEditorialBackdrop();
  const p = easeOut((t - t0) / 0.30);
  ctx.save();
  ctx.globalAlpha = p;
  ctx.translate(0, (1 - p) * 18);

  ctx.font = "900 44px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillStyle = "#261C16";
  ctx.fillText("小米汽车 2026 硬核测试与交付台账", 78, 168);

  ctx.font = "700 22px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillStyle = "#C84B31";
  ctx.fillText("一手来源：IT之家 2026-12-26 原文实录 · 全程零水分", 78, 208);

  // 4 instant KPI cards across top
  const kpis = [
    ["5万+", "连续2月单月交付", "站稳第一梯队"],
    ["2940 辆", "累计投入测试车", "全天候严苛路试"],
    ["4200 万km", "累计路测总里程", "绕地球超1000圈"],
    ["200+ 辆", "黑河极寒冬测车", "300+工程师/5个月"],
  ];
  kpis.forEach((k, i) => {{
    const bx = 78 + i * 448;
    rr(bx, 248, 420, 210, 18);
    ctx.fillStyle = i === 0 ? "#261C16" : "#FFFFFF";
    ctx.fill();
    ctx.strokeStyle = i === 0 ? "#C84B31" : "rgba(38, 28, 22, 0.14)";
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.font = "900 54px -apple-system, 'PingFang SC', sans-serif";
    ctx.fillStyle = i === 0 ? "#F4C29F" : "#C84B31";
    ctx.fillText(k[0], bx + 28, 336);
    ctx.font = "800 24px -apple-system, 'PingFang SC', sans-serif";
    ctx.fillStyle = i === 0 ? "#FFFFFF" : "#261C16";
    ctx.fillText(k[1], bx + 28, 392);
    ctx.font = "600 18px -apple-system, 'PingFang SC', sans-serif";
    ctx.fillStyle = i === 0 ? "rgba(255,250,245,0.75)" : "#6B574B";
    ctx.fillText(k[2], bx + 28, 428);
  }});

  // Bottom twin real IT之家 screenshots
  if (IMG_NEWS.complete && IMG_NEWS.naturalWidth > 0) {{
    ctx.save();
    rr(78, 492, 860, 365, 16);
    ctx.clip();
    ctx.drawImage(IMG_NEWS, 78, 492, 860, 520);
    ctx.restore();
    rr(78, 492, 860, 365, 16);
    ctx.strokeStyle = "rgba(38, 28, 22, 0.18)"; ctx.lineWidth = 2; ctx.stroke();
  }}
  if (IMG_DATA.complete && IMG_DATA.naturalWidth > 0) {{
    ctx.save();
    rr(982, 492, 860, 365, 16);
    ctx.clip();
    ctx.drawImage(IMG_DATA, 982, 492, 860, 520);
    ctx.restore();
    rr(982, 492, 860, 365, 16);
    ctx.strokeStyle = "rgba(200, 75, 49, 0.55)"; ctx.lineWidth = 2.5; ctx.stroke();
  }}
  ctx.restore();
}}

function drawSubtitles(t) {{
  let cur = null;
  for (const s of META.subtitle_chunks) {{
    if (t >= s.start - 0.04 && t <= s.end + 0.14) {{ cur = s; break; }}
  }}
  if (!cur) return;

  ctx.save();
  ctx.font = "800 40px -apple-system, 'PingFang SC', sans-serif";
  const tw = ctx.measureText(cur.text).width;
  const padX = 36;
  const bw = Math.min(1760, tw + padX * 2);
  const bx = (1920 - bw) / 2;
  const by = 928;

  rr(bx, by, bw, 78, 16);
  ctx.fillStyle = "rgba(38, 28, 22, 0.88)";
  ctx.fill();
  ctx.strokeStyle = "rgba(244, 194, 159, 0.48)";
  ctx.lineWidth = 1.5;
  ctx.stroke();

  ctx.textAlign = "center";
  ctx.fillStyle = "#FFFDF9";
  ctx.fillText(cur.text, 960, by + 53);
  ctx.restore();
}}

window.renderFrame = function(f) {{
  const t = f / META.fps;
  ctx.clearRect(0, 0, 1920, 1080);

  const S = META.segments;
  if (t >= S.talk2a[0] && t < S.talk2a[1]) {{
    drawTalk2aBoard(t, S.talk2a[0]);
  }} else if (t >= S.talk2b[0] && t < S.talk2b[1]) {{
    drawTalk2bBoard(t, S.talk2b[0]);
  }} else if (t >= S.cinema_m1[0] && t < S.cinema_m1[1]) {{
    drawCinemaHud(t, "cinema_m1");
  }} else if (t >= S.cinema_m2[0] && t < S.cinema_m2[1]) {{
    drawCinemaHud(t, "cinema_m2");
  }} else if (t >= S.proof_gallery[0] && t < S.proof_gallery[1]) {{
    drawProofGallery(t, S.proof_gallery[0]);
  }}

  drawTopBanner(t);
  drawOpeningHook(t);
  drawSubtitles(t);
}};
</script>
</body>
</html>
"""

html_path = EP / "overlay/ep121_editorial.html"
html_path.write_text(HTML, encoding="utf-8")
out_mov = EP / "overlay/ep121_editorial_rgba.mov"

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width": 1920, "height": 1080})
    page.goto(f"file://{html_path.resolve()}", wait_until="load")
    page.wait_for_timeout(400)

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
