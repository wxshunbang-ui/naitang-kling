#!/usr/bin/env python3
"""
EP146 Editorial RGBA Motion Overlay Builder — Style 6 TIME Iconic Crimson-Red (#E11D2E) & Deep-Obsidian (#0D1117) / Crisp Gallery-White (#FFFFFF) Luxury Quantum Clock Edition!
Topic: 清华大学丁世谦团队在国际上率先研制成功固态“钍-229核光钟”（148纳米连续波真空紫外激光 + 仅1.4微克钍-229生长高质量氟化钙晶体，发表于《自然》Nature），入选《科技日报》2026年国内十大科技新闻！
100% Instant-Locked Numbers (ZERO 0-roll!), r=158.5 Physical Cutout PIP (opaque #000000 destination-out!), 100% Verbatim Locked Subtitles (316 chars)!
"""
import base64
import json
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

EP = Path("/Users/jiangshun/Desktop/claude/agy/zongcai-nio-ip/ep146_tsinghua_thorium229_nuclear_clock")
(EP / "overlay").mkdir(parents=True, exist_ok=True)
SEG_META = json.loads((EP / "audio/segments_meta.json").read_text(encoding="utf-8"))
LOCKED = json.loads((EP / "audio/vo_words_locked.json").read_text(encoding="utf-8"))
DUR = float(SEG_META["duration"])
FPS = 30
TOTAL_FRAMES = int(round(DUR * FPS))

SHOT_TSINGHUA = EP / "assets/crop_tsinghua_nuclear_clock.png"
SHOT_NSFC = EP / "assets/crop_nsfc_nuclear_clock.png"
SHOT_STDAILY = EP / "assets/crop_stdaily_top10_thorium.png"

SEGMENTS = {s["name"]: [s["t0"], s["t1"]] for s in SEG_META["segments"]}

SPOKEN_CLAUSES = [
    ("只用 1.4微克 晶体材料，", 11),
    ("居然造出了新一代超准光学时钟！", 14),
    ("以往钟表看电子频率变化，", 11),
    ("新方案看微观稳态更不容易受影响！", 15),
    ("这可不是科幻电影，", 8),
    ("这项前沿成果刚登上今年十大科技榜单！", 17),
    ("根据《科技日报》揭晓的2026年国内十大科技新闻", 22),
    ("与清华大学官网通报，", 9),
    ("物理系丁世谦团队联合国内科研机构，", 16),
    ("率先实现“钍-229核光钟”稳定闭环运行！", 17),
    ("团队自主攻克 148纳米 连续波真空紫外激光难题，", 24),
    ("仅用 1.4微克 稀缺材料就生长出高质量氟化钙晶体，", 23),
    ("单次用量约为同期欧洲团队的 1/200！", 18),
    ("相关成果登上国际顶刊《自然》，", 12),
    ("秒级频率稳定度领先同期欧洲团队近1个数量级，", 21),
    ("为卫星高精度导航、深空探测与暗物质搜寻打开全新大门！", 24),
    ("当精密测量迈入全新维度，", 11),
    ("基础科研的底气越来越足了！", 12),
    ("这项突破你更期待用在毫米级卫星导航选1，", 19),
    ("还是深空探测选2！", 8),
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
const IMG_TSINGHUA = new Image(); IMG_TSINGHUA.src = "{b64_img(SHOT_TSINGHUA)}";
const IMG_NSFC = new Image(); IMG_NSFC.src = "{b64_img(SHOT_NSFC)}";
const IMG_STDAILY = new Image(); IMG_STDAILY.src = "{b64_img(SHOT_STDAILY)}";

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

function drawTimeRedBorderBg() {{
  const g = ctx.createLinearGradient(0, 0, 1920, 1080);
  g.addColorStop(0, "#0B0F19");
  g.addColorStop(0.55, "#111827");
  g.addColorStop(1, "#090D16");
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 1920, 1080);

  ctx.save();
  ctx.strokeStyle = "rgba(255, 255, 255, 0.05)";
  ctx.lineWidth = 1;
  for (let x = 240; x <= 1680; x += 240) {{
    ctx.beginPath(); ctx.moveTo(x, 96); ctx.lineTo(x, 895); ctx.stroke();
  }}
  for (let y = 195; y <= 840; y += 165) {{
    ctx.beginPath(); ctx.moveTo(48, y); ctx.lineTo(1872, y); ctx.stroke();
  }}
  // Iconic TIME Magazine thick crimson outer frame + inner white hairline
  ctx.strokeStyle = "#E11D2E";
  ctx.lineWidth = 18.0;
  ctx.strokeRect(9, 9, 1902, 1062);
  ctx.strokeStyle = "#FFFFFF";
  ctx.lineWidth = 2.0;
  ctx.strokeRect(24, 24, 1872, 1032);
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
  ctx.strokeStyle = "#E11D2E";
  ctx.lineWidth = 5.5;
  ctx.stroke();

  ctx.beginPath();
  ctx.arc(cx, cy, r + 11, 0, Math.PI * 2);
  ctx.strokeStyle = "#FFFFFF";
  ctx.lineWidth = 2.0;
  ctx.stroke();

  rr(cx - 160, cy + r + 20, 320, 38, 19);
  ctx.fillStyle = "#E11D2E";
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 17px 'Helvetica Neue', -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("TIME · 意大利科莫湖石栏露台观察", cx, cy + r + 39);
  ctx.restore();
}}

function drawTopBanner(t) {{
  const p = easeOut(t / 0.35);
  ctx.save();
  ctx.globalAlpha = 0.98 * p;
  rr(48, 38, 1040, 52, 6);
  ctx.fillStyle = "rgba(11, 15, 25, 0.94)";
  ctx.fill();
  ctx.strokeStyle = "#E11D2E";
  ctx.lineWidth = 2.5;
  ctx.stroke();

  rr(58, 45, 128, 38, 4);
  ctx.fillStyle = "#E11D2E";
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 26px 'Georgia', 'Times New Roman', serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("TIME", 122, 65);

  ctx.fillStyle = "#F8FAFC";
  ctx.font = "800 18px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText("QUANTUM CLOCK · EP146 · 清华率先研制固态“钍-229核光钟”入选2026国内十大科技新闻", 202, 64);
  ctx.restore();
}}

// Iron Rule 16: High-impact 0.08s-1.86s TIME Crimson-Seal & Gold-Foil Opening Hook
function drawOpeningHook(t) {{
  if (t < 0.08 || t > 1.86) return;
  const pIn = easeOut((t - 0.08) / 0.20);
  const pOut = t > 1.56 ? (1 - easeOut((t - 1.56) / 0.30)) : 1;
  const alpha = pIn * pOut;
  const sc = 0.92 + 0.08 * pIn;

  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(960, 780);
  ctx.scale(sc, sc);

  rr(-665, -86, 1330, 172, 10);
  ctx.fillStyle = "rgba(11, 15, 25, 0.96)";
  ctx.shadowColor = "rgba(0,0,0,0.48)";
  ctx.shadowBlur = 36;
  ctx.fill();
  ctx.shadowBlur = 0;
  ctx.strokeStyle = "#E11D2E";
  ctx.lineWidth = 5.0;
  ctx.stroke();

  rr(-470, -108, 940, 38, 4);
  ctx.fillStyle = "#E11D2E";
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 19px 'Georgia', 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("TIME SPECIAL · 入选《科技日报》2026年国内十大科技新闻 × Nature正刊", 0, -89);

  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 54px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("仅用 1.4微克 材料 · 清华率先造出固态“钍-229核光钟”！", 0, -10);

  ctx.fillStyle = "#FBBF24";
  ctx.font = "900 26px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("148纳米连续波真空紫外激光突破 × 秒级稳定度领先欧洲团队近1个数量级", 0, 48);
  ctx.restore();
}}

function drawTimeProofCard(img, x, y, w, h, tag, caption, p, tLocal) {{
  ctx.save();
  ctx.globalAlpha = p;
  ctx.translate(0, (1 - p) * 24);

  rr(x, y, w, h, 8);
  ctx.fillStyle = "#FFFFFF";
  ctx.shadowColor = "rgba(0, 0, 0, 0.35)";
  ctx.shadowBlur = 24;
  ctx.fill();
  ctx.shadowBlur = 0;
  ctx.strokeStyle = "#E11D2E";
  ctx.lineWidth = 3.0;
  ctx.stroke();

  rr(x, y, w, 50, 8);
  ctx.fillStyle = "#111827";
  ctx.fill();
  ctx.fillRect(x, y + 25, w, 25);

  rr(x + 14, y + 10, 186, 30, 4);
  ctx.fillStyle = "#E11D2E";
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 15px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(tag, x + 107, y + 25);

  ctx.fillStyle = "#F8FAFC";
  ctx.font = "800 17px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText(caption, x + 212, y + 25);

  if (img.complete && img.naturalWidth > 0) {{
    const pad = 10;
    const iw = w - pad * 2;
    const ih = h - 50 - pad * 2;
    const zoom = 1.0 + 0.036 * Math.min(1, Math.max(0, tLocal / 5.5));
    const scale = Math.min(iw / img.naturalWidth, ih / img.naturalHeight) * zoom;
    const dw = img.naturalWidth * scale;
    const dh = img.naturalHeight * scale;
    ctx.save();
    ctx.beginPath();
    ctx.rect(x + pad, y + 50 + pad, iw, ih);
    ctx.clip();
    ctx.drawImage(img, x + pad + (iw - dw) / 2, y + 50 + pad + (ih - dh) / 2, dw, dh);
    ctx.restore();
  }}
  ctx.restore();
}}

function drawTalk2aBoard(t, t0) {{
  drawTimeRedBorderBg();
  const lt = t - t0;
  const p1 = easeOut(lt / 0.28);

  ctx.save();
  ctx.globalAlpha = p1;
  ctx.fillStyle = "#FBBF24";
  ctx.font = "900 21px 'Helvetica Neue', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText("FROM ATOMIC SHELL TO NUCLEAR CORE · 从外层电子跃迁迈向原子核内部跃迁", 64, 136);
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 43px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("外层电子云天然电磁屏蔽 · 计时基准直接锁定原子核跃迁！", 64, 190);
  ctx.restore();

  drawTimeProofCard(IMG_TSINGHUA, 64, 218, 860, 464, "清华大学新闻网官网", "清华大学官网：物理系丁世谦团队在国际上率先实现钍-229核光钟运行并登顶《自然》", p1, lt);

  const p2 = easeOut((lt - 0.12) / 0.28);
  ctx.save();
  ctx.globalAlpha = p2;
  rr(952, 218, 514, 464, 8);
  ctx.fillStyle = "#1E293B";
  ctx.fill();
  ctx.strokeStyle = "#E11D2E";
  ctx.lineWidth = 3.2;
  ctx.stroke();

  ctx.fillStyle = "#CBD5E1";
  ctx.font = "800 21px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText("单次晶体生长稀缺钍-229核素用量仅", 984, 270);

  ctx.fillStyle = "#FBBF24";
  ctx.font = "900 64px 'Helvetica Neue', 'PingFang SC', sans-serif";
  ctx.fillText("1.4 微克", 982, 354);
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 24px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("约为同期欧洲团队用量的 1/200", 984, 406);

  rr(984, 436, 450, 50, 6);
  ctx.fillStyle = "#E11D2E";
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 21px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("148纳米连续波真空紫外激光 · 攻克全球瓶颈", 1209, 461);

  ctx.fillStyle = "#E2E8F0";
  ctx.font = "700 20px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText("● 传统原子钟：靠外层电子，易受电磁与温度扰动", 984, 536);
  ctx.fillText("● 固态核光钟：锁定原子核跃迁，抗干扰且易小型化", 984, 580);
  ctx.fillText("● 核心性能：秒级稳定度领先欧洲团队近1个数量级", 984, 624);
  ctx.restore();

  cutoutPipHole();
}}

function drawTalk2bBoard(t, t0) {{
  drawTimeRedBorderBg();
  const lt = t - t0;
  const p1 = easeOut(lt / 0.28);

  ctx.save();
  ctx.globalAlpha = p1;
  ctx.fillStyle = "#E11D2E";
  ctx.font = "900 21px 'Helvetica Neue', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText("2026 TOP 10 DOMESTIC SCIENCE & TECH NEWS · 科技日报社 × 两院院士权威评选", 64, 136);
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 43px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("重磅入选 2026年国内十大科技新闻 · 量子精密测量里程碑！", 64, 190);
  ctx.restore();

  drawTimeProofCard(IMG_NSFC, 64, 218, 860, 464, "国家自然科学基金委", "基金委官方通报：丁世谦团队发表Nature正刊论文（DOI: s41586-026-11122-1）", p1, lt);

  const p2 = easeOut((lt - 0.12) / 0.28);
  ctx.save();
  ctx.globalAlpha = p2;
  rr(952, 218, 514, 220, 8);
  ctx.fillStyle = "#E11D2E";
  ctx.fill();

  ctx.fillStyle = "#FFE4E6";
  ctx.font = "900 21px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("自主首创真空紫外连续波激光波长", 982, 262);
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 54px 'Helvetica Neue', 'PingFang SC', sans-serif";
  ctx.fillText("148 纳米", 982, 344);
  ctx.fillStyle = "#FEF08A";
  ctx.font = "900 20px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("金属镉蒸气四波混频 · 精准驱动8.4eV核跃迁", 982, 400);

  rr(952, 456, 514, 226, 8);
  ctx.fillStyle = "#1E293B";
  ctx.fill();
  ctx.strokeStyle = "#FBBF24";
  ctx.lineWidth = 2.5;
  ctx.stroke();

  ctx.fillStyle = "#CBD5E1";
  ctx.font = "900 21px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("固态掺钍氟化钙晶体闭环运行表现", 982, 500);
  ctx.fillStyle = "#FBBF24";
  ctx.font = "900 50px 'Helvetica Neue', 'PingFang SC', sans-serif";
  ctx.fillText("领先近 10倍", 982, 582);
  ctx.fillStyle = "#F8FAFC";
  ctx.font = "800 19px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("秒级频率稳定度优于同期国际竞争团队近一个数量级", 982, 640);
  ctx.restore();

  cutoutPipHole();
}}

function drawCinemaOverlay(t, t0, badge, headline) {{
  const p = easeOut((t - t0) / 0.32);
  ctx.save();
  ctx.globalAlpha = p;

  rr(52, 100, 1440, 114, 8);
  ctx.fillStyle = "rgba(11, 15, 25, 0.94)";
  ctx.fill();
  ctx.strokeStyle = "#FFFFFF";
  ctx.lineWidth = 2.6;
  ctx.stroke();

  ctx.fillStyle = "#E11D2E";
  ctx.fillRect(52, 100, 16, 114);

  ctx.fillStyle = "#FBBF24";
  ctx.font = "900 19px 'Helvetica Neue', 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText(badge, 88, 136);

  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 31px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText(headline, 88, 184);
  ctx.restore();
}}

function drawSaveChecklistBoard(t, t0) {{
  drawTimeRedBorderBg();
  const lt = t - t0;
  const p = easeOut(lt / 0.28);

  ctx.save();
  ctx.globalAlpha = p;
  rr(64, 116, 1792, 738, 10);
  ctx.fillStyle = "#111827";
  ctx.shadowColor = "rgba(0,0,0,0.45)";
  ctx.shadowBlur = 28;
  ctx.fill();
  ctx.shadowBlur = 0;
  ctx.strokeStyle = "#FFFFFF";
  ctx.lineWidth = 2.8;
  ctx.stroke();

  rr(64, 116, 1792, 94, 10);
  ctx.fillStyle = "#E11D2E";
  ctx.fill();
  ctx.fillRect(64, 180, 1792, 30);

  rr(98, 138, 306, 48, 6);
  ctx.fillStyle = "#0B0F19";
  ctx.fill();
  ctx.fillStyle = "#FBBF24";
  ctx.font = "900 21px 'Georgia', -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("★ TIME 量子前沿收藏卡", 251, 162);

  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 35px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText("一张图看懂清华固态“钍-229核光钟” · 3 大颠覆级突破", 430, 163);

  const items = [
    ["01 · 光源破壁（148nm）", "国际首创 148纳米 连续波窄线宽真空紫外激光", "采用镉蒸气四波混频技术，攻克困扰全球数十年的核跃迁激光激励瓶颈"],
    ["02 · 极致晶体（1.4微克）", "仅用 1.4微克 钍-229一次长成毫米级氟化钙晶体", "单次核素用量仅为同期欧洲团队的约 1/200，为固态小型化工程应用铺路"],
    ["03 · 跨代领跑（Nature）", "秒级稳定度领先近 1个数量级 · 应用前景广阔", "赋能下一代卫星导航定位、深空探测、暗物质搜寻与基本物理常数检验"]
  ];

  items.forEach((it, idx) => {{
    const ip = easeOut((lt - idx * 0.10) / 0.28);
    const cy = 234 + idx * 156;
    ctx.save();
    ctx.globalAlpha = p * ip;
    rr(98, cy, 1004, 136, 8);
    ctx.fillStyle = idx === 0 ? "#1E293B" : "#172033";
    ctx.fill();
    ctx.strokeStyle = idx === 0 ? "#FBBF24" : "#334155";
    ctx.lineWidth = 2.4;
    ctx.stroke();

    rr(120, cy + 20, 232, 38, 4);
    ctx.fillStyle = idx === 0 ? "#E11D2E" : "#334155";
    ctx.fill();
    ctx.fillStyle = "#FFFFFF";
    ctx.font = "900 18px -apple-system, 'PingFang SC', sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(it[0], 236, cy + 39);

    ctx.fillStyle = "#FFFFFF";
    ctx.font = "900 25px -apple-system, 'PingFang SC', sans-serif";
    ctx.textAlign = "left";
    ctx.fillText(it[1], 368, cy + 39);

    ctx.fillStyle = "#CBD5E1";
    ctx.font = "700 20px -apple-system, 'PingFang SC', sans-serif";
    ctx.fillText(it[2], 122, cy + 96);
    ctx.restore();
  }});

  drawTimeProofCard(IMG_STDAILY, 1128, 234, 694, 448, "《科技日报》官方榜单", "科技日报12月25日官方解读：钍-229核光钟研制成功入选2026国内十大科技新闻", easeOut((lt - 0.16) / 0.28), lt);

  rr(98, 718, 1724, 96, 8);
  ctx.fillStyle = "#E11D2E";
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 29px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("前沿科技结论：从原子外层电子深入原子核跃迁，中国量子精密测量站上全球时间基准制高点！", 960, 766);
  ctx.restore();
}}

function drawBinaryVoteCTA(t, t0) {{
  const p = easeOut((t - t0) / 0.35);
  ctx.save();
  ctx.globalAlpha = p;

  rr(56, 300, 464, 294, 10);
  ctx.fillStyle = "rgba(11, 15, 25, 0.95)";
  ctx.fill();
  ctx.strokeStyle = "#E11D2E";
  ctx.lineWidth = 4.5;
  ctx.stroke();

  rr(88, 330, 248, 42, 6);
  ctx.fillStyle = "#E11D2E";
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 22px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("精准导航定位派", 212, 351);

  ctx.textAlign = "left";
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 32px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("期待毫米级卫星导航", 88, 424);
  ctx.fillStyle = "#FBBF24";
  ctx.font = "900 58px 'Helvetica Neue', 'PingFang SC', sans-serif";
  ctx.fillText("评论区选 1", 88, 508);

  rr(1400, 300, 464, 294, 10);
  ctx.fillStyle = "rgba(255, 255, 255, 0.96)";
  ctx.fill();
  ctx.strokeStyle = "#111827";
  ctx.lineWidth = 4.5;
  ctx.stroke();

  rr(1432, 330, 248, 42, 6);
  ctx.fillStyle = "#111827";
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 22px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("宇宙深空前沿派", 1556, 351);

  ctx.textAlign = "left";
  ctx.fillStyle = "#111827";
  ctx.font = "900 32px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("期待深空与暗物质探索", 1432, 424);
  ctx.fillStyle = "#E11D2E";
  ctx.font = "900 58px 'Helvetica Neue', 'PingFang SC', sans-serif";
  ctx.fillText("评论区选 2", 1432, 508);
  ctx.restore();
}}

function drawSubtitles(t) {{
  let active = null;
  for (const s of META.subtitle_chunks) {{
    if (t >= s.start - 0.04 && t <= s.end + 0.08) {{ active = s; break; }}
  }}
  if (!active) return;

  ctx.save();
  ctx.font = "900 44px -apple-system, 'PingFang SC', 'Hiragino Sans GB', sans-serif";
  const txt = active.text;
  const w = ctx.measureText(txt).width;
  const padX = 34;
  const bw = Math.min(1760, w + padX * 2);
  const bx = (1920 - bw) / 2;
  const by = 920;

  rr(bx, by, bw, 76, 8);
  ctx.fillStyle = "rgba(11, 15, 25, 0.95)";
  ctx.fill();
  ctx.strokeStyle = "#E11D2E";
  ctx.lineWidth = 3.2;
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
    drawCinemaOverlay(t, S.cinema_m1[0], "NATURE MILESTONE · 清华大学物理系丁世谦团队 × 合作科研机构", "率先实现固态“钍-229核光钟”稳定闭环运行 · 入选2026年国内十大科技新闻！");
  }} else if (t >= S.cinema_m2[0] && t < S.cinema_m2[1]) {{
    drawCinemaOverlay(t, S.cinema_m2[0], "148NM VACUUM-UV LASER & 1.4μg CRYSTAL · 光源与稀缺晶体双重突破", "自主研制148纳米连续波真空紫外激光 · 仅用1.4微克钍-229（欧洲团队约1/200）！");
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
  new Promise(r => {{ if (IMG_TSINGHUA.complete) r(); else {{ IMG_TSINGHUA.onload = r; IMG_TSINGHUA.onerror = r; }} }}),
  new Promise(r => {{ if (IMG_NSFC.complete) r(); else {{ IMG_NSFC.onload = r; IMG_NSFC.onerror = r; }} }}),
  new Promise(r => {{ if (IMG_STDAILY.complete) r(); else {{ IMG_STDAILY.onload = r; IMG_STDAILY.onerror = r; }} }}),
]).then(() => {{ window.__ready = true; }});
</script>
</body>
</html>
"""

html_path = EP / "overlay/ep146_editorial.html"
html_path.write_text(HTML, encoding="utf-8")
out_mov = EP / "overlay/ep146_editorial_rgba.mov"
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
