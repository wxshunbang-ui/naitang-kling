#!/usr/bin/env python3
"""
EP233 Bespoke VFX #41 — GQ Aerospace Midnight Telemetry Radar, Orbital 66/99 Arc & Mechanical-Arm Sea-Catch Blueprint
(100% unique visual universe per Iron Rule 59: zero reuse of Swiss paper dossier or 3-row PPT templates!
Features: Split Launch-Tower Opening Gate, 270-degree 99-Tick Orbital Launch Gauge, Tilted 3D Xinhua & Science-Daily Glass Tablets,
Cryogenic LOX/CH4 Engine HUD with real CQ-20 engine photo, Live Animated Mid-Body Mechanical-Arm Sea Recovery Diagram,
and Rotating Azimuth Compass PiP Cutout!)
"""
import base64
import json
import subprocess
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

EP = Path("/Users/jiangshun/Desktop/claude/agy/zongcai-nio-ip/ep233_china_space_99_launches_private_rockets_top10_cangqiong20")
ASSETS = EP / "assets"
OVERLAY = EP / "overlay"
QC = EP / "qc"
SEG_META = json.loads((EP / "audio/segments_meta.json").read_text(encoding="utf-8"))
TL_META = json.loads((OVERLAY / "timeline_meta.json").read_text(encoding="utf-8"))


def b64_png(p: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode("ascii")


def build_html() -> str:
    im_xinhua = b64_png(ASSETS / "233_clean_xinhua_crop.png")
    im_stdaily = b64_png(ASSETS / "233_clean_stdaily_crop.png")
    im_engine = b64_png(ASSETS / "233_clean_cangqiong20_engine_real.png")
    data_js = json.dumps({
        "fps": 30,
        "duration": TL_META["duration"],
        "total_frames": TL_META["total_frames"],
        "segments": TL_META["segments"],
        "subtitles": TL_META["subtitles"],
    }, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  html, body {{
    margin: 0; padding: 0; width: 1920px; height: 1080px;
    background: transparent; overflow: hidden;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Helvetica Neue", sans-serif;
  }}
  canvas {{ display: block; width: 1920px; height: 1080px; }}
</style>
</head>
<body>
<canvas id="c" width="1920" height="1080"></canvas>
<script>
const DATA = {data_js};
const IM_XH = new Image(); IM_XH.src = "{im_xinhua}";
const IM_ST = new Image(); IM_ST.src = "{im_stdaily}";
const IM_ENG = new Image(); IM_ENG.src = "{im_engine}";

const canvas = document.getElementById("c");
const ctx = canvas.getContext("2d");

function clamp(v, a, b) {{ return Math.max(a, Math.min(b, v)); }}
function easeOutCubic(x) {{ x = clamp(x, 0, 1); return 1 - Math.pow(1 - x, 3); }}
function easeOutBack(x) {{
  x = clamp(x, 0, 1);
  const c1 = 1.70158, c3 = c1 + 1;
  return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
}}

function roundRect(x, y, w, h, r) {{
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}}

function drawImgContain(img, x, y, w, h, bg="#FFFFFF", rad=12) {{
  ctx.save();
  roundRect(x, y, w, h, rad);
  ctx.fillStyle = bg;
  ctx.fill();
  ctx.clip();
  if (img.complete && img.naturalWidth > 0) {{
    const ir = img.naturalWidth / img.naturalHeight;
    const br = w / h;
    let dw, dh, dx, dy;
    if (ir > br) {{
      dw = w * 0.97; dh = dw / ir;
      dx = x + (w - dw) / 2; dy = y + (h - dh) / 2;
    }} else {{
      dh = h * 0.97; dw = dh * ir;
      dx = x + (w - dw) / 2; dy = y + (h - dh) / 2;
    }}
    ctx.drawImage(img, dx, dy, dw, dh);
  }}
  ctx.restore();
}}

function drawImgCover(img, x, y, w, h, rad=14) {{
  ctx.save();
  roundRect(x, y, w, h, rad);
  ctx.clip();
  if (img.complete && img.naturalWidth > 0) {{
    const ir = img.naturalWidth / img.naturalHeight;
    const br = w / h;
    let dw, dh, dx, dy;
    if (ir > br) {{
      dh = h; dw = dh * ir;
      dx = x + (w - dw) / 2; dy = y;
    }} else {{
      dw = w; dh = dw / ir;
      dx = x; dy = y + (h - dh) / 2;
    }}
    ctx.drawImage(img, dx, dy, dw, dh);
  }}
  ctx.restore();
}}

function drawAerospaceBg(t) {{
  const g = ctx.createLinearGradient(0, 0, 1920, 1080);
  g.addColorStop(0, "#050D15");
  g.addColorStop(0.55, "#091826");
  g.addColorStop(1, "#06131D");
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 1920, 1080);

  // Subtle orbital latitude/longitude arcs
  ctx.save();
  ctx.strokeStyle = "rgba(16, 185, 129, 0.11)";
  ctx.lineWidth = 1.2;
  for (let r = 260; r <= 1460; r += 200) {{
    ctx.beginPath();
    ctx.arc(420, 1180, r + Math.sin(t * 0.4) * 6, -Math.PI * 0.85, -Math.PI * 0.08);
    ctx.stroke();
  }}
  // Polar coordinate ticks
  ctx.strokeStyle = "rgba(234, 179, 8, 0.08)";
  for (let x = 80; x < 1880; x += 120) {{
    ctx.beginPath();
    ctx.moveTo(x, 82);
    ctx.lineTo(x, 960);
    ctx.stroke();
  }}
  ctx.restore();

  // Top GQ Aerospace Telemetry Masthead
  ctx.fillStyle = "rgba(8, 22, 34, 0.92)";
  ctx.fillRect(0, 0, 1920, 74);
  ctx.fillStyle = "#EAB308";
  ctx.fillRect(0, 72, 1920, 2.5);

  ctx.fillStyle = "#EAB308";
  roundRect(48, 15, 170, 44, 6);
  ctx.fill();
  ctx.font = "900 24px 'Helvetica Neue', serif";
  ctx.fillStyle = "#050D15";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("GQ SPACE", 133, 38);

  ctx.textAlign = "left";
  ctx.font = "700 20px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#E2E8F0";
  ctx.fillText("2026 CHINA AEROSPACE TELEMETRY · 国家航天局 / 新华社 / 科技日报 一手权威实锤", 242, 38);

  // Live blinking orbital clock on top right
  const blink = Math.sin(t * 6) > 0 ? "#10B981" : "#34D399";
  ctx.beginPath();
  ctx.arc(1630, 37, 6, 0, Math.PI * 2);
  ctx.fillStyle = blink;
  ctx.fill();
  ctx.font = "700 18px 'Helvetica Neue', monospace";
  ctx.fillStyle = "#10B981";
  ctx.fillText("ORBITAL TRACK // T+" + t.toFixed(1) + "s", 1648, 38);
}}

function punchOrbitalPipHole(t) {{
  const cx = 1680, cy = 420, r = 158.5;
  // MUST reset fillStyle to opaque solid before destination-out (EP218 Evolution rule!)
  ctx.save();
  ctx.globalCompositeOperation = "destination-out";
  ctx.fillStyle = "#000000";
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  // Bespoke Rotating Aerospace Azimuth Ring + Satellite Node
  ctx.save();
  ctx.strokeStyle = "#EAB308";
  ctx.lineWidth = 4.0;
  ctx.beginPath();
  ctx.arc(cx, cy, r + 4, 0, Math.PI * 2);
  ctx.stroke();

  ctx.strokeStyle = "rgba(16, 185, 129, 0.65)";
  ctx.lineWidth = 2.2;
  ctx.setLineDash([14, 10]);
  ctx.beginPath();
  ctx.arc(cx, cy, r + 15, t * 0.65, t * 0.65 + Math.PI * 1.65);
  ctx.stroke();
  ctx.setLineDash([]);

  // Orbiting satellite beacon dot
  const ang = t * 0.95;
  const sx = cx + Math.cos(ang) * (r + 15);
  const sy = cy + Math.sin(ang) * (r + 15);
  ctx.beginPath();
  ctx.arc(sx, sy, 6, 0, Math.PI * 2);
  ctx.fillStyle = "#10B981";
  ctx.fill();

  // Clean telemetry caption plate below PiP
  roundRect(cx - 134, cy + r + 20, 268, 38, 19);
  ctx.fillStyle = "#091E2C";
  ctx.fill();
  ctx.strokeStyle = "#10B981";
  ctx.lineWidth = 1.8;
  ctx.stroke();
  ctx.font = "800 17px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#F8FAFC";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("✦ 奶糖 · 文昌海岸观测台", cx, cy + r + 39);
  ctx.restore();
}}

// Golden 0.10s-1.85s Opening Hook (Iron Rule 16: Split Launch-Tower Clamp Gate at y=724..892, zero face/bust occlusion!)
function drawOpeningHook(t) {{
  if (t < 0.08 || t > 1.88) return;
  const enter = easeOutBack((t - 0.08) / 0.28);
  const exit = t > 1.58 ? clamp(1 - (t - 1.58) / 0.28, 0, 1) : 1.0;
  const a = clamp(enter, 0, 1.1) * exit;
  if (a <= 0.01) return;

  ctx.save();
  ctx.globalAlpha = clamp(exit, 0, 1);
  const cx = 960, cy = 804;
  ctx.translate(cx, cy);
  ctx.scale(0.86 + 0.14 * clamp(enter, 0, 1.08), 0.86 + 0.14 * clamp(enter, 0, 1.08));

  // Main obsidian-brass aerospace telemetry banner
  roundRect(-520, -76, 1040, 148, 20);
  ctx.fillStyle = "rgba(6, 18, 28, 0.93)";
  ctx.fill();
  ctx.lineWidth = 4;
  ctx.strokeStyle = "#EAB308";
  ctx.stroke();

  // Left & Right mechanical launch clamp brackets
  ctx.fillStyle = "#10B981";
  ctx.fillRect(-520, -76, 20, 148);
  ctx.fillRect(500, -76, 20, 148);

  // Top gold pill
  roundRect(-230, -98, 460, 38, 19);
  ctx.fillStyle = "#EAB308";
  ctx.fill();
  ctx.font = "900 19px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#050D15";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("国家航天局年度重磅 · 2026 发射纪录刷新", 0, -79);

  // Instant-locked hero numbers: 99次!
  ctx.font = "900 60px 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  const s1 = "全年 ", s2 = "99 次", s3 = " 发射再破纪录！";
  const tw = ctx.measureText(s1).width + ctx.measureText(s2).width + ctx.measureText(s3).width;
  let hx = -tw / 2;
  ctx.fillStyle = "#FFFFFF";
  ctx.fillText(s1, hx, -4); hx += ctx.measureText(s1).width;
  ctx.fillStyle = "#EAB308";
  ctx.fillText(s2, hx, -4); hx += ctx.measureText(s2).width;
  ctx.fillStyle = "#FFFFFF";
  ctx.fillText(s3, hx, -4);
  ctx.textAlign = "center";

  ctx.font = "800 24px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#34D399";
  ctx.fillText("商业航天狂占三分之二 · 多家中国民企杀进全球前十", 0, 46);
  ctx.restore();
}}

// talk2a (4.99s..9.93s): 270-degree 99-Tick Orbital Gauge + Tilted 3D Xinhua Official Dispatch
function drawTalk2a(t, segT0) {{
  const dt = t - segT0;
  drawAerospaceBg(t);

  // Left: 99-Tick Orbital Ring Gauge (x=70..710, y=110..900)
  const gcx = 385, gcy = 485, gr = 248;
  ctx.save();
  // Outer glass radar plate
  roundRect(58, 108, 654, 786, 24);
  ctx.fillStyle = "rgba(11, 30, 45, 0.86)";
  ctx.fill();
  ctx.strokeStyle = "rgba(16, 185, 129, 0.45)";
  ctx.lineWidth = 2;
  ctx.stroke();

  ctx.font = "900 26px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#EAB308";
  ctx.textAlign = "center";
  ctx.fillText("2026 中国航天年度发射全景", gcx, 156);

  // Draw 99 discrete launch ticks along 280-degree arc (66 emerald-gold commercial + 33 cyan state)
  const startA = Math.PI * 0.72;
  const spanA = Math.PI * 1.56;
  for (let i = 0; i < 99; i++) {{
    const frac = i / 98;
    const ang = startA + frac * spanA;
    const isComm = i < 66;
    const r0 = gr - (isComm ? 26 : 18);
    const r1 = gr + (i % 10 === 0 ? 8 : 0);
    ctx.beginPath();
    ctx.moveTo(gcx + Math.cos(ang) * r0, gcy + Math.sin(ang) * r0);
    ctx.lineTo(gcx + Math.cos(ang) * r1, gcy + Math.sin(ang) * r1);
    ctx.strokeStyle = isComm ? (i < 11 ? "#EAB308" : "#10B981") : "rgba(148, 163, 184, 0.55)";
    ctx.lineWidth = isComm ? 4.2 : 3.0;
    ctx.stroke();
  }}

  // Center instant-locked numbers (99次 & 66次 = 2/3 — 100% locked before spoken, ZERO "0" roll-up!)
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.font = "800 21px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#94A3B8";
  ctx.fillText("年度总发射（再创新高）", gcx, gcy - 86);

  ctx.font = "900 84px 'Helvetica Neue', sans-serif";
  ctx.fillStyle = "#FFFFFF";
  ctx.fillText("99", gcx - 24, gcy - 18);
  ctx.font = "900 34px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#EAB308";
  ctx.fillText("次", gcx + 58, gcy - 8);

  // Commercial 66次 (2/3) glowing emerald capsule inside ring
  roundRect(gcx - 178, gcy + 44, 356, 76, 16);
  ctx.fillStyle = "rgba(16, 185, 129, 0.20)";
  ctx.fill();
  ctx.strokeStyle = "#10B981";
  ctx.lineWidth = 2.4;
  ctx.stroke();

  ctx.font = "900 34px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#34D399";
  ctx.fillText("商业航天 66 次（占 2/3）", gcx, gcy + 82);

  // Bottom legend inside radar plate
  ctx.font = "700 20px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#E2E8F0";
  ctx.fillText("陆海协同新格局 · 预计 2027 全年突破 100 次", gcx, 838);
  ctx.restore();

  // Center-Right (left of PiP): Tilted 3D Xinhua Official Dispatch Tablet (x=742..1474, y=134..878)
  ctx.save();
  const kb = 1.0 + 0.018 * Math.sin(dt * 0.9);
  ctx.translate(1108, 496);
  ctx.rotate(-0.016);
  ctx.scale(kb, kb);

  roundRect(-360, -356, 720, 712, 20);
  ctx.fillStyle = "#0D2233";
  ctx.fill();
  ctx.lineWidth = 3;
  ctx.strokeStyle = "#EAB308";
  ctx.stroke();

  // Tablet header bar
  roundRect(-360, -356, 720, 54, 18);
  ctx.fillStyle = "#EAB308";
  ctx.fill();
  ctx.font = "900 21px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#050D15";
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText("新华网 · 国家航天局官方原件直截（0 伪造）", -332, -329);

  drawImgContain(IM_XH, -338, -284, 676, 420, "#FFFFFF", 12);

  // Sweeping emerald highlight box over 99次 / 66次 / 11次海上发射
  const sweepW = 630 * easeOutCubic(dt / 0.9);
  ctx.fillStyle = "rgba(16, 185, 129, 0.19)";
  ctx.fillRect(-316, -68, sweepW, 56);

  // Bottom dual metric callouts inside tablet
  roundRect(-338, 160, 326, 164, 14);
  ctx.fillStyle = "rgba(16, 185, 129, 0.14)";
  ctx.fill();
  ctx.strokeStyle = "#10B981";
  ctx.lineWidth = 2;
  ctx.stroke();
  ctx.font = "800 20px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#34D399";
  ctx.fillText("商业发射主力占比", -314, 198);
  ctx.font = "900 46px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FFFFFF";
  ctx.fillText("66 次 · 2/3", -314, 258);

  roundRect(12, 160, 326, 164, 14);
  ctx.fillStyle = "rgba(234, 179, 8, 0.14)";
  ctx.fill();
  ctx.strokeStyle = "#EAB308";
  ctx.lineWidth = 2;
  ctx.stroke();
  ctx.font = "800 20px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FACC15";
  ctx.fillText("陆海协同 · 海上发射", 36, 198);
  ctx.font = "900 46px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FFFFFF";
  ctx.fillText("11 次出海", 36, 258);
  ctx.restore();

  punchOrbitalPipHole(t);
}}

// cinema_m1 (9.93s..20.84s): Full-bleed real rocket liftoff video + Floating Telemetry HUD rails
function drawCinemaM1Hud(t, segT0) {{
  const dt = t - segT0;
  // Top-left transparent HUD telemetry badge (keeps center 100% open for real rocket ignition & liftoff!)
  ctx.save();
  roundRect(46, 40, 560, 96, 16);
  ctx.fillStyle = "rgba(5, 13, 21, 0.78)";
  ctx.fill();
  ctx.strokeStyle = "#EAB308";
  ctx.lineWidth = 2.5;
  ctx.stroke();

  ctx.font = "800 18px 'Helvetica Neue', sans-serif";
  ctx.fillStyle = "#EAB308";
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText("CNSA & FLIGHT ATLAS 2026 // SEA & LAND LAUNCH", 72, 68);
  ctx.font = "900 30px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FFFFFF";
  ctx.fillText("海上发射 11 次 · 陆海回收双突破", 72, 106);

  // Right vertical floating Private-Rocket Top-10 Constellation Chips (appears smoothly as Leda names them at t>=13.6s)
  if (t >= 13.4) {{
    const e = easeOutCubic((t - 13.4) / 0.55);
    ctx.globalAlpha = e;
    roundRect(1366, 44, 508, 306, 18);
    ctx.fillStyle = "rgba(5, 15, 25, 0.82)";
    ctx.fill();
    ctx.strokeStyle = "#10B981";
    ctx.lineWidth = 2.4;
    ctx.stroke();

    ctx.font = "900 22px 'PingFang SC', sans-serif";
    ctx.fillStyle = "#34D399";
    ctx.fillText("★ 杀进 2026 全球民营火箭发射前十强", 1392, 84);

    const firms = [
      "01 · 中科宇航（力箭系列高密组网）",
      "02 · 蓝箭航天（朱雀液氧甲烷突破）",
      "03 · 星河动力（谷神星 / 智神星梯队）"
    ];
    firms.forEach((fm, idx) => {{
      const fy = 122 + idx * 68;
      roundRect(1392, fy, 456, 52, 10);
      ctx.fillStyle = "rgba(16, 185, 129, 0.18)";
      ctx.fill();
      ctx.font = "800 22px 'PingFang SC', sans-serif";
      ctx.fillStyle = "#F8FAFC";
      ctx.fillText(fm, 1412, fy + 27);
    }});
  }}
  ctx.restore();
}}

// talk2b (20.84s..26.13s): CQ-20 Cryogenic Methalox Engine Blueprint + Real Engine Photo + Science Daily Report
function drawTalk2b(t, segT0) {{
  const dt = t - segT0;
  drawAerospaceBg(t);

  // Left: Real CQ-20 Engine Photo inside Cryogenic Test-Stand HUD (x=58..770, y=108..892)
  ctx.save();
  roundRect(58, 108, 712, 784, 22);
  ctx.fillStyle = "rgba(10, 27, 42, 0.90)";
  ctx.fill();
  ctx.strokeStyle = "#10B981";
  ctx.lineWidth = 2.6;
  ctx.stroke();

  roundRect(84, 132, 360, 40, 20);
  ctx.fillStyle = "#10B981";
  ctx.fill();
  ctx.font = "900 19px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#050D15";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("12月30日安徽池州整机下线实拍", 264, 152);

  const z = 1.0 + 0.025 * Math.sin(dt * 0.8);
  ctx.save();
  ctx.translate(414, 434);
  ctx.scale(z, z);
  drawImgCover(IM_ENG, -326, -238, 652, 476, 16);
  ctx.restore();

  // Animated cryogenic telemetry corner brackets over real engine photo
  ctx.strokeStyle = "#EAB308";
  ctx.lineWidth = 3.5;
  ctx.strokeRect(88, 196, 652, 476);

  ctx.textAlign = "left";
  ctx.font = "900 34px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FFFFFF";
  ctx.fillText("苍穹-20（CQ-20）液氧甲烷发动机", 88, 728);
  ctx.font = "700 22px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#34D399";
  ctx.fillText("星河动力自主研制 · 智神星二号大型可回收火箭主动力", 88, 778);
  ctx.fillStyle = "#FACC15";
  ctx.fillText("正式转入整机试车验证阶段 · 瞄准大运力海上回收", 88, 824);
  ctx.restore();

  // Center-Right (left of PiP): Science Daily (2026-12-31) Official Report Tablet (x=802..1474, y=126..880)
  ctx.save();
  roundRect(802, 126, 672, 754, 20);
  ctx.fillStyle = "#0D2233";
  ctx.fill();
  ctx.strokeStyle = "#EAB308";
  ctx.lineWidth = 2.6;
  ctx.stroke();

  roundRect(802, 126, 672, 52, 18);
  ctx.fillStyle = "#EAB308";
  ctx.fill();
  ctx.font = "900 20px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#050D15";
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText("科技日报 2026-12-31 官方原件直截", 828, 152);

  drawImgContain(IM_ST, 824, 196, 628, 660, "#FFFFFF", 12);
  ctx.restore();

  punchOrbitalPipHole(t);
}}

// cinema_m2 (26.13s..36.61s): Full-bleed supersonic engine hot-fire video + 4 Instant-Locked Telemetry Gauges
function drawCinemaM2Hud(t, segT0) {{
  // Iron Rule 3: EVERY target number (12.5吨, ≥5次, 20-58吨, 25次) is 100% COMPLETE on frame 1 of appearance — ZERO "0" roll-up!
  const cards = [
    {{ tAppear: 26.13, label: "苍穹-20 真空推力", val: "12.5 吨", sub: "真空比冲 350 秒 · 液氧甲烷", col: "#EAB308" }},
    {{ tAppear: 29.40, label: "在轨多次起动能力", val: "≥ 5 次", sub: "支持复杂变轨与再入减速点火", col: "#10B981" }},
    {{ tAppear: 31.60, label: "智神星二号低轨运力", val: "20–58 吨", sub: "覆盖大型星座高密组网与深空探测", col: "#38BDF8" }},
    {{ tAppear: 34.60, label: "设计重复使用寿命", val: "约 25 次", sub: "助推器+芯一级机械臂海上回收", col: "#F43F5E" }}
  ];

  ctx.save();
  // Top telemetry header pill
  roundRect(46, 36, 560, 62, 14);
  ctx.fillStyle = "rgba(5, 13, 21, 0.80)";
  ctx.fill();
  ctx.strokeStyle = "#10B981";
  ctx.lineWidth = 2;
  ctx.stroke();
  ctx.font = "900 24px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FFFFFF";
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText("🔥 苍穹-20 × 智神星二号 核心硬指标实锤", 72, 67);

  // Right-side 2x2 HUD Telemetry Pods (leaves left/center rocket exhaust shock-diamonds 100% visible!)
  cards.forEach((c, idx) => {{
    if (t < c.tAppear) return;
    const e = easeOutBack((t - c.tAppear) / 0.32);
    const col = idx % 2;
    const row = Math.floor(idx / 2);
    const x = 1136 + col * 372;
    const y = 44 + row * 198;

    ctx.save();
    ctx.globalAlpha = clamp(e, 0, 1);
    ctx.translate(x + 174, y + 88);
    ctx.scale(0.88 + 0.12 * clamp(e, 0, 1.06), 0.88 + 0.12 * clamp(e, 0, 1.06));
    roundRect(-174, -88, 348, 176, 18);
    ctx.fillStyle = "rgba(6, 18, 30, 0.86)";
    ctx.fill();
    ctx.lineWidth = 2.8;
    ctx.strokeStyle = c.col;
    ctx.stroke();

    ctx.textAlign = "left";
    ctx.font = "800 19px 'PingFang SC', sans-serif";
    ctx.fillStyle = c.col;
    ctx.fillText(c.label, -148, -50);

    ctx.font = "900 50px 'PingFang SC', sans-serif";
    ctx.fillStyle = "#FFFFFF";
    ctx.fillText(c.val, -148, 8);

    ctx.font = "600 16px 'PingFang SC', sans-serif";
    ctx.fillStyle = "#CBD5E1";
    ctx.fillText(c.sub, -148, 56);
    ctx.restore();
  }});
  ctx.restore();
}}

// proof_gallery (36.61s..45.40s): Live Animated Mid-Body Mechanical-Arm Sea-Catch Diagram + 3-Pillar Saveable Hard-Truth Board
function drawProofGallery(t, segT0) {{
  const dt = t - segT0;
  drawAerospaceBg(t);

  ctx.font = "900 38px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#F8FAFC";
  ctx.textAlign = "left";
  ctx.textBaseline = "top";
  ctx.fillText("★ 一张图收藏中国商业航天降本密码 · 从“单发定制礼花”迈向“海上机械臂夹持回收”", 58, 98);

  // Left: Live Animated Mechanical-Arm Sea-Catch Blueprint Canvas (x=58..858, y=166..896)
  ctx.save();
  roundRect(58, 166, 800, 730, 22);
  ctx.fillStyle = "rgba(8, 25, 39, 0.94)";
  ctx.fill();
  ctx.strokeStyle = "#EAB308";
  ctx.lineWidth = 2.6;
  ctx.stroke();

  ctx.font = "900 25px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#EAB308";
  ctx.fillText("智神星二号 · 中位夹持机械臂海上回收示意", 90, 200);

  // Animated sea waves inside blueprint
  const seaY = 770;
  ctx.strokeStyle = "#38BDF8";
  ctx.lineWidth = 3;
  for (let row = 0; row < 3; row++) {{
    ctx.beginPath();
    for (let x = 90; x <= 826; x += 16) {{
      const wy = seaY + row * 26 + Math.sin(x * 0.03 + t * 3.2 + row) * 7;
      if (x === 90) ctx.moveTo(x, wy); else ctx.lineTo(x, wy);
    }}
    ctx.stroke();
  }}

  // Sea recovery platform hull & gantry towers
  ctx.fillStyle = "#1E293B";
  roundRect(210, 716, 496, 46, 8);
  ctx.fill();
  ctx.strokeStyle = "#94A3B8";
  ctx.lineWidth = 2;
  ctx.stroke();

  // Left & Right recovery catch towers
  ctx.fillStyle = "#334155";
  ctx.fillRect(256, 360, 26, 356);
  ctx.fillRect(634, 360, 26, 356);

  // Animated descending first-stage booster (smooth descent + hover lock at mid-body catch point!)
  const descProg = easeOutCubic(clamp(dt / 3.2, 0, 1));
  const rocketY = 250 + descProg * 96; // settles cleanly at y=346
  const rx = 458;

  // Retro-propulsion exhaust flame (softens once caught!)
  const flameH = (1 - descProg * 0.65) * (68 + 14 * Math.sin(t * 18));
  const fg = ctx.createLinearGradient(rx, rocketY + 290, rx, rocketY + 290 + flameH);
  fg.addColorStop(0, "#38BDF8");
  fg.addColorStop(0.5, "#EAB308");
  fg.addColorStop(1, "rgba(234,179,8,0)");
  ctx.fillStyle = fg;
  ctx.beginPath();
  ctx.moveTo(rx - 18, rocketY + 290);
  ctx.lineTo(rx + 18, rocketY + 290);
  ctx.lineTo(rx, rocketY + 290 + flameH);
  ctx.closePath();
  ctx.fill();

  // Rocket booster cylinder
  roundRect(rx - 34, rocketY, 68, 290, 12);
  ctx.fillStyle = "#F8FAFC";
  ctx.fill();
  ctx.strokeStyle = "#0F172A";
  ctx.lineWidth = 2.5;
  ctx.stroke();
  // Mid-body catch lugs on rocket
  ctx.fillStyle = "#EAB308";
  ctx.fillRect(rx - 44, rocketY + 132, 88, 16);

  // Twin Mechanical Catch Arms closing inward onto mid-body lugs!
  const armClose = easeOutCubic(clamp((dt - 1.4) / 1.6, 0, 1));
  const gap = 82 - armClose * 40; // closes cleanly onto rx±42!
  ctx.strokeStyle = "#10B981";
  ctx.lineWidth = 10;
  ctx.beginPath();
  ctx.moveTo(282, 486);
  ctx.lineTo(rx - gap, rocketY + 140);
  ctx.moveTo(634, 486);
  ctx.lineTo(rx + gap, rocketY + 140);
  ctx.stroke();

  // Lock status badge
  roundRect(310, 826, 296, 44, 22);
  ctx.fillStyle = armClose > 0.85 ? "#10B981" : "#EAB308";
  ctx.fill();
  ctx.font = "900 20px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#050D15";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(armClose > 0.85 ? "✓ 中位机械臂海上夹持锁定" : "▼ 助推器再入减速对准中", 458, 848);
  ctx.restore();

  // Right: 3 Saveable Hard-Truth Aerospace Pillars (x=894..1862, y=166..896)
  const pillars = [
    {{
      tag: "硬核实锤 01 · 发射频次质变",
      title: "全年 99 次发射破纪录 · 商业占 66 次（2/3）",
      desc: "完成 11 次海上发射，中科宇航、蓝箭航天、星河动力等多家民企杀进全球民营火箭发射前十强！",
      accent: "#EAB308"
    }},
    {{
      tag: "硬核实锤 02 · 液氧甲烷新心脏",
      title: "苍穹-20 整机下线 · 12.5 吨真空推力 × ≥5 次点火",
      desc: "12月30日安徽池州顺利下线转入试车，真空比冲 350 秒，专为高轨组网与可回收再入点火打造。",
      accent: "#10B981"
    }},
    {{
      tag: "硬核实锤 03 · 太空组网成本跳水",
      title: "智神星二号最高 58 吨运力 · 设计复用约 25 次",
      desc: "告别一次性“定制礼花”，助推器与芯一级采用中位夹持机械臂海上回收，把入轨成本一层层打下来！",
      accent: "#38BDF8"
    }}
  ];

  pillars.forEach((p, idx) => {{
    const e = easeOutCubic((dt - idx * 0.16) / 0.45);
    const py = 166 + idx * 250;
    ctx.save();
    ctx.globalAlpha = e;
    ctx.translate((1 - e) * 26, 0);
    roundRect(894, py, 968, 228, 20);
    ctx.fillStyle = "rgba(11, 31, 48, 0.92)";
    ctx.fill();
    ctx.lineWidth = 2.6;
    ctx.strokeStyle = p.accent;
    ctx.stroke();

    roundRect(924, py + 22, 340, 36, 18);
    ctx.fillStyle = p.accent;
    ctx.fill();
    ctx.font = "900 18px 'PingFang SC', sans-serif";
    ctx.fillStyle = "#050D15";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(p.tag, 1094, py + 40);

    ctx.textAlign = "left";
    ctx.font = "900 32px 'PingFang SC', sans-serif";
    ctx.fillStyle = "#FFFFFF";
    ctx.fillText(p.title, 924, py + 102, 910);

    ctx.font = "600 22px 'PingFang SC', sans-serif";
    ctx.fillStyle = "#CBD5E1";
    ctx.fillText(p.desc, 924, py + 162, 910);
    ctx.restore();
  }});
}}

// talk5b (45.40s..50.398s): Clean dual-choice interactive vote pills above subtitle
function drawTalk5bVote(t, segT0) {{
  const dt = t - segT0;
  if (dt < 0.25) return;
  const e = easeOutBack((dt - 0.25) / 0.38);
  ctx.save();
  ctx.globalAlpha = clamp(e, 0, 1);

  // Left vote pill: 扣 1 超大运力
  roundRect(250, 822, 660, 74, 37);
  ctx.fillStyle = "rgba(6, 20, 32, 0.88)";
  ctx.fill();
  ctx.lineWidth = 3;
  ctx.strokeStyle = "#EAB308";
  ctx.stroke();
  ctx.font = "900 30px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FACC15";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("🚀 选先冲超大运力 ➔ 评论区扣 1", 580, 859);

  // Right vote pill: 扣 2 低价回收
  roundRect(1010, 822, 660, 74, 37);
  ctx.fillStyle = "rgba(6, 20, 32, 0.88)";
  ctx.fill();
  ctx.lineWidth = 3;
  ctx.strokeStyle = "#10B981";
  ctx.stroke();
  ctx.fillStyle = "#34D399";
  ctx.fillText("♻️ 选先攻低价回收 ➔ 评论区扣 2", 1340, 859);
  ctx.restore();
}}

// Karaoke Subtitles (100% locked verbatim from script.txt via timeline_meta.json, zero typos!)
function drawKaraokeSubtitle(t) {{
  let active = null;
  for (const s of DATA.subtitles) {{
    if (t >= s.start - 0.04 && t <= s.end + 0.08) {{
      active = s;
      break;
    }}
  }}
  if (!active) return;

  ctx.save();
  ctx.font = "900 46px 'PingFang SC', sans-serif";
  ctx.textBaseline = "middle";
  const chars = active.chars || [];
  const fullText = active.text;
  const totalW = ctx.measureText(fullText).width;
  const padX = 38;
  const boxW = Math.min(1800, totalW + padX * 2);
  const bx = (1920 - boxW) / 2;
  const by = 948;

  roundRect(bx, by, boxW, 82, 22);
  ctx.fillStyle = "rgba(5, 13, 22, 0.86)";
  ctx.fill();
  ctx.lineWidth = 2.2;
  ctx.strokeStyle = "rgba(234, 179, 8, 0.72)";
  ctx.stroke();

  let curX = 960 - totalW / 2;
  const cy = by + 42;
  for (let i = 0; i < fullText.length; i++) {{
    const ch = fullText[i];
    const cw = ctx.measureText(ch).width;
    const cMeta = chars[i];
    const lit = cMeta ? (t >= cMeta.start - 0.02) : (t >= active.start);
    ctx.lineWidth = 5;
    ctx.strokeStyle = "rgba(0, 0, 0, 0.9)";
    ctx.strokeText(ch, curX, cy);
    ctx.fillStyle = lit ? "#FACC15" : "#F8FAFC";
    ctx.fillText(ch, curX, cy);
    curX += cw;
  }}
  ctx.restore();
}}

window.renderFrame = function(f) {{
  const t = f / DATA.fps;
  ctx.clearRect(0, 0, 1920, 1080);
  const S = DATA.segments;

  if (t >= S.talk2a[0] && t < S.talk2a[1]) {{
    drawTalk2a(t, S.talk2a[0]);
  }} else if (t >= S.cinema_m1[0] && t < S.cinema_m1[1]) {{
    drawCinemaM1Hud(t, S.cinema_m1[0]);
  }} else if (t >= S.talk2b[0] && t < S.talk2b[1]) {{
    drawTalk2b(t, S.talk2b[0]);
  }} else if (t >= S.cinema_m2[0] && t < S.cinema_m2[1]) {{
    drawCinemaM2Hud(t, S.cinema_m2[0]);
  }} else if (t >= S.proof_gallery[0] && t < S.proof_gallery[1]) {{
    drawProofGallery(t, S.proof_gallery[0]);
  }} else if (t >= S.talk5b[0]) {{
    drawTalk5bVote(t, S.talk5b[0]);
  }}

  // Opening hook on talk1 (0.10s..1.85s); hide duplicate bottom karaoke during 0.10s..1.85s per Iron Rule 25.5!
  if (t >= 0.08 && t <= 1.88) {{
    drawOpeningHook(t);
  }} else {{
    drawKaraokeSubtitle(t);
  }}
}};

Promise.all([IM_XH, IM_ST, IM_ENG].map(im => im.decode().catch(() => {{}}))).then(() => {{
  window.__ready = true;
}});
</script>
</body>
</html>"""


def main():
    preview_only = "--preview" in sys.argv
    html_path = OVERLAY / "ep233_motion.html"
    html_path.write_text(build_html(), encoding="utf-8")
    total_frames = int(TL_META["total_frames"])
    out_mov = OVERLAY / "ep233_editorial_rgba.mov"

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        page.goto(html_path.as_uri(), wait_until="load")
        page.wait_for_function("window.__ready === true", timeout=15000)

        if preview_only:
            for tag, sec in [("hook", 0.9), ("talk2a", 7.6), ("m1", 15.5), ("talk2b", 23.2), ("m2", 35.2), ("proof", 41.2), ("talk5b", 47.6)]:
                f = min(total_frames - 1, int(round(sec * 30)))
                page.evaluate(f"window.renderFrame({f})")
                page.screenshot(path=str(QC / f"_vfx41_preview_{tag}.png"), omit_background=False)
            browser.close()
            print("Saved VFX #41 preview PNGs in", QC)
            return

        proc = subprocess.Popen([
            "ffmpeg", "-y", "-v", "error",
            "-f", "image2pipe", "-vcodec", "png", "-r", "30", "-i", "-",
            "-c:v", "qtrle", "-pix_fmt", "argb",
            str(out_mov)
        ], stdin=subprocess.PIPE)

        for f in range(total_frames):
            page.evaluate(f"window.renderFrame({f})")
            png_bytes = page.screenshot(type="png", omit_background=True)
            proc.stdin.write(png_bytes)
            if f % 150 == 0 or f == total_frames - 1:
                print(f"  [VFX #41] Rendered frame {f+1}/{total_frames}", flush=True)

        proc.stdin.close()
        rc = proc.wait()
        browser.close()
        assert rc == 0 and out_mov.exists(), "FFmpeg qtrle RGBA encode failed!"
        print(f"DONE: {out_mov} ({out_mov.stat().st_size/1e6:.1f} MB)", flush=True)


if __name__ == "__main__":
    main()
