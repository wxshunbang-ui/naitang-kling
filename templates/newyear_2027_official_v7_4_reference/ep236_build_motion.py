#!/usr/bin/env python3
"""
EP236 Bespoke Code-VFX #44 (Iron Rule 59 — 100% Original Visual Architecture):
VOGUE Royal-Amethyst & Champagne-Gold Couture Neural-Token Stream:
  - Opening Hook (0.08s–1.88s): Sculpted Royal-Amethyst Velvet & Champagne-Gold Didot Foil Slash (y=708..896, zero face/bust occlusion)
  - talk2a (5.10s–10.15s): Asymmetric VOGUE Runway Spread — Tilted Couture Memo Folio (-1.2 deg) + 3-Ring Concentric Neural Orbit + r=158.5 Physical Cutout Halo
  - cinema_m1 (10.15s–25.38s): Giant Radial 100T+ (100万亿+) Daily Token Velocity Turbine + 4-Product Constellation HUD over real dynamic AI coding B-Roll
  - talk2b (25.38s–30.30s): VOGUE Pull-Quote Prism & "Past Experience vs New World" Starburst Arc + r=158.5 Physical Cutout Halo
  - cinema_m2 (30.30s–42.51s): 28-Year Mission Golden Suspension Bridge ("连接的普惠 -> 智能的普惠") + Shattering Departmental-Silo Crystalline Partitions
  - proof_gallery (42.51s–51.92s): VOGUE Executive Triptych Runway Pillars + Smooth Ken Burns Scroll over Real All-Hands Letter Full Text
  - talk5b (51.92s–56.43s): Floating Royal-Gold vs Electric-Amethyst Couture Duel Ribbon
"""
import base64
import json
import subprocess
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

EP = Path("/Users/jiangshun/Desktop/claude/agy/zongcai-nio-ip/ep236_breaking_tencent_newyear_letter_100t_tokens_ai_reentrepreneurship")
OVERLAY = EP / "overlay"
ASSETS = EP / "assets"
QC = EP / "qc"
OVERLAY.mkdir(parents=True, exist_ok=True)
QC.mkdir(parents=True, exist_ok=True)

TL_META = json.loads((OVERLAY / "timeline_meta.json").read_text(encoding="utf-8"))


def b64_png(p: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode("ascii")


def build_html() -> str:
    data_js = json.dumps(TL_META, ensure_ascii=False)
    im_top = b64_png(ASSETS / "236_clean_letter_top.png")
    im_mid = b64_png(ASSETS / "236_clean_letter_mid.png")

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{
    width: 1920px; height: 1080px; overflow: hidden;
    background: transparent;
    font-family: 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
  }}
  canvas {{ width: 1920px; height: 1080px; display: block; }}
</style>
</head>
<body>
<canvas id="c" width="1920" height="1080"></canvas>
<script>
const DATA = {data_js};
const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');

const IM_TOP = new Image(); IM_TOP.src = "{im_top}";
const IM_MID = new Image(); IM_MID.src = "{im_mid}";

const V_DEEP   = "#140726";
const V_ROYAL  = "#2E1065";
const V_PLUM   = "#4C1D95";
const V_VIOLET = "#8B5CF6";
const V_LILAC  = "#E9D5FF";
const V_GOLD   = "#FDE68A";
const V_AMBER  = "#F59E0B";
const V_CREAM  = "#FAF5FF";

function clamp(v, a, b) {{ return Math.max(a, Math.min(b, v)); }}
function easeOutCubic(x) {{ return 1 - Math.pow(1 - clamp(x, 0, 1), 3); }}
function easeOutBack(x) {{
  const c1 = 1.70158, c3 = c1 + 1;
  const t = clamp(x, 0, 1);
  return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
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

function drawCoverImg(im, x, y, w, h, syNorm, zoom) {{
  if (!im.complete || !im.naturalWidth) return;
  ctx.save();
  roundRect(x, y, w, h, 14);
  ctx.clip();
  ctx.fillStyle = "#FFFFFF";
  ctx.fillRect(x, y, w, h);
  const scale = (w / im.naturalWidth) * (zoom || 1.0);
  const dw = im.naturalWidth * scale;
  const dh = im.naturalHeight * scale;
  const dx = x + (w - dw) * 0.5;
  const maxScroll = Math.max(0, dh - h);
  const dy = y - maxScroll * clamp(syNorm, 0, 1);
  ctx.drawImage(im, dx, dy, dw, dh);
  ctx.restore();
}}

function drawCoutureBackdrop(t) {{
  const g = ctx.createLinearGradient(0, 0, 1920, 1080);
  g.addColorStop(0.0, "#120624");
  g.addColorStop(0.52, "#240B4C");
  g.addColorStop(1.0, "#16072E");
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 1920, 1080);

  // Subtle champagne-gold radial couture spotlight
  const rg = ctx.createRadialGradient(580 + Math.sin(t * 0.6) * 60, 320, 40, 620, 420, 920);
  rg.addColorStop(0, "rgba(253, 230, 138, 0.13)");
  rg.addColorStop(0.55, "rgba(139, 92, 246, 0.10)");
  rg.addColorStop(1, "rgba(18, 6, 36, 0)");
  ctx.fillStyle = rg;
  ctx.fillRect(0, 0, 1920, 1080);

  // Hairline VOGUE couture double frame
  ctx.strokeStyle = "rgba(253, 230, 138, 0.24)";
  ctx.lineWidth = 1.2;
  ctx.strokeRect(28, 24, 1864, 1032);

  // Giant sculptural serif watermark behind cards
  ctx.save();
  ctx.font = "italic 900 205px 'Didot', 'Bodoni MT', 'Georgia', serif";
  ctx.fillStyle = "rgba(233, 213, 255, 0.045)";
  ctx.textAlign = "left";
  ctx.textBaseline = "alphabetic";
  ctx.fillText("VOGUE · AI", 54, 235);
  ctx.restore();

  // Floating gold neural dust particles
  for (let i = 0; i < 22; i++) {{
    const px = (i * 173 + t * (22 + (i % 4) * 9)) % 1880 + 20;
    const py = (i * 97 + Math.sin(t * 0.9 + i) * 34) % 860 + 60;
    ctx.beginPath();
    ctx.arc(px, py, 1.6 + (i % 3) * 0.8, 0, Math.PI * 2);
    ctx.fillStyle = i % 2 === 0 ? "rgba(253, 230, 138, 0.28)" : "rgba(216, 180, 254, 0.24)";
    ctx.fill();
  }}
}}

function punchVogueHaloPip(t, tagText) {{
  const cx = 1680, cy = 420, r = 158.5;
  ctx.save();
  ctx.globalCompositeOperation = "destination-out";
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  ctx.save();
  // Outer rotating champagne-gold couture crown arcs
  ctx.translate(cx, cy);
  ctx.rotate(t * 0.42);
  for (let k = 0; k < 3; k++) {{
    ctx.beginPath();
    ctx.arc(0, 0, r + 11, k * (Math.PI * 2 / 3) + 0.14, (k + 1) * (Math.PI * 2 / 3) - 0.18);
    ctx.strokeStyle = k === 0 ? V_GOLD : "rgba(233, 213, 255, 0.65)";
    ctx.lineWidth = 3.0;
    ctx.stroke();
  }}
  ctx.restore();

  ctx.save();
  ctx.beginPath();
  ctx.arc(cx, cy, r + 3, 0, Math.PI * 2);
  ctx.strokeStyle = V_GOLD;
  ctx.lineWidth = 3.5;
  ctx.stroke();

  // Editorial nameplate pill below PiP
  roundRect(cx - 146, cy + r + 16, 292, 40, 20);
  ctx.fillStyle = "rgba(20, 7, 38, 0.94)";
  ctx.fill();
  ctx.lineWidth = 1.8;
  ctx.strokeStyle = V_GOLD;
  ctx.stroke();
  ctx.font = "700 18px 'PingFang SC', sans-serif";
  ctx.fillStyle = V_GOLD;
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(tagText, cx, cy + r + 36);
  ctx.restore();
}}

// 1. Opening Hook (0.08s..1.88s) — Sculpted VOGUE Royal-Amethyst & Gold Foil Slash (y=708..896)
function drawOpeningHook(t) {{
  const p = easeOutBack(clamp((t - 0.08) / 0.28, 0, 1));
  const out = clamp((1.88 - t) / 0.20, 0, 1);
  const a = Math.min(p, out);
  if (a <= 0.01) return;

  ctx.save();
  ctx.globalAlpha = a;
  ctx.translate(960, 804);
  ctx.scale(0.90 + 0.10 * p, 0.90 + 0.10 * p);
  ctx.rotate(-0.022);

  // Main couture velvet ribbon plaque
  roundRect(-560, -90, 1120, 180, 22);
  const bg = ctx.createLinearGradient(-560, -90, 560, 90);
  bg.addColorStop(0, "rgba(30, 11, 58, 0.96)");
  bg.addColorStop(0.5, "rgba(76, 29, 149, 0.96)");
  bg.addColorStop(1, "rgba(24, 8, 48, 0.96)");
  ctx.fillStyle = bg;
  ctx.fill();
  ctx.lineWidth = 3.5;
  ctx.strokeStyle = V_GOLD;
  ctx.stroke();

  // Top gold masthead ribbon
  roundRect(-240, -112, 480, 38, 19);
  ctx.fillStyle = V_GOLD;
  ctx.fill();
  ctx.font = "900 18px 'Didot', 'Georgia', serif";
  ctx.fillStyle = "#1E0B3A";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("VOGUE TECH  ·  12.31 突发全员信", 0, -93);

  // Main impact headline
  ctx.font = "900 60px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FFFFFF";
  ctx.shadowColor = "rgba(0,0,0,0.65)";
  ctx.shadowBlur = 14;
  ctx.fillText("28年腾讯突发信：全员重新创业！", 0, -10);

  ctx.shadowBlur = 0;
  ctx.font = "800 30px 'PingFang SC', sans-serif";
  ctx.fillStyle = V_GOLD;
  ctx.fillText("马化腾刘炽平联名 · 核心业务全线压上 AI 最前线", 0, 54);
  ctx.restore();
}}

// 2. talk2a (5.10s..10.15s) — Asymmetric VOGUE Runway Spread + Tilted Memo Folio + 3-Ring Neural Orbit
function drawTalk2a(t, segStart) {{
  const dt = t - segStart;
  drawCoutureBackdrop(t);

  // Top editorial asymmetric masthead strip
  ctx.save();
  ctx.font = "900 34px 'Didot', 'Bodoni MT', 'Georgia', serif";
  ctx.fillStyle = V_GOLD;
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText("VOGUE  BUSINESS  BRIEF", 60, 68);

  roundRect(548, 48, 342, 40, 20);
  ctx.fillStyle = "rgba(139, 92, 246, 0.32)";
  ctx.fill();
  ctx.strokeStyle = "rgba(253, 230, 138, 0.6)";
  ctx.lineWidth = 1.5;
  ctx.stroke();
  ctx.font = "700 18px 'PingFang SC', sans-serif";
  ctx.fillStyle = V_CREAM;
  ctx.textAlign = "center";
  ctx.fillText("2026.12.31 · 跨年全员邮件实锤", 719, 68);
  ctx.restore();

  // Left: Tilted 3D Couture Folio with real 236_clean_letter_top.png
  const p1 = easeOutCubic(clamp(dt / 0.45, 0, 1));
  ctx.save();
  ctx.globalAlpha = p1;
  ctx.translate(415, 495);
  ctx.rotate(-0.016);
  roundRect(-355, -365, 710, 730, 20);
  ctx.fillStyle = "rgba(255, 255, 255, 0.98)";
  ctx.fill();
  ctx.lineWidth = 3.5;
  ctx.strokeStyle = V_GOLD;
  ctx.stroke();

  drawCoverImg(IM_TOP, -337, -315, 674, 658, clamp(dt / 5.2, 0, 1) * 0.22, 1.0);

  // Top folio couture header bar
  roundRect(-337, -350, 674, 42, 10);
  ctx.fillStyle = "#1E0B3A";
  ctx.fill();
  ctx.font = "700 18px 'PingFang SC', sans-serif";
  ctx.fillStyle = V_GOLD;
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText("📄 权威报道原件 · 腾讯总办 12月31日联名全员邮件", -317, -329);

  // Animated gold highlight sweep over headline & first paragraph
  const hlW = 636 * easeOutCubic(clamp((dt - 0.35) / 0.7, 0, 1));
  ctx.fillStyle = "rgba(245, 158, 11, 0.19)";
  ctx.fillRect(-318, -222, hlW, 88);
  ctx.restore();

  // Center Column (x=805..1470): 3-Ring Concentric Neural Orbit Hub (100% unique visual geometry!)
  const p2 = easeOutCubic(clamp((dt - 0.2) / 0.5, 0, 1));
  ctx.save();
  ctx.globalAlpha = p2;
  const ocx = 1136, ocy = 486;

  // Title above orbit
  ctx.textAlign = "center";
  ctx.font = "900 42px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FFFFFF";
  ctx.fillText("所有核心业务压上 AI 最前线", ocx, 168);
  ctx.font = "700 22px 'PingFang SC', sans-serif";
  ctx.fillStyle = V_GOLD;
  ctx.fillText("Pony 马化腾 · Martin 刘炽平 & 全体总办联名发令", ocx, 214);

  // Concentric glowing orbit rings
  const radii = [115, 178, 240];
  for (let i = 0; i < radii.length; i++) {{
    ctx.beginPath();
    ctx.arc(ocx, ocy, radii[i], 0, Math.PI * 2);
    ctx.strokeStyle = i === 1 ? "rgba(253, 230, 138, 0.55)" : "rgba(196, 181, 253, 0.30)";
    ctx.lineWidth = i === 1 ? 2.4 : 1.5;
    ctx.setLineDash(i === 2 ? [8, 8] : []);
    ctx.stroke();
  }}
  ctx.setLineDash([]);

  // Center core sphere
  const cg = ctx.createRadialGradient(ocx - 16, ocy - 16, 10, ocx, ocy, 88);
  cg.addColorStop(0, "#7C3AED");
  cg.addColorStop(1, "#2E1065");
  ctx.beginPath();
  ctx.arc(ocx, ocy, 86, 0, Math.PI * 2);
  ctx.fillStyle = cg;
  ctx.fill();
  ctx.lineWidth = 3;
  ctx.strokeStyle = V_GOLD;
  ctx.stroke();

  ctx.font = "900 28px 'PingFang SC', sans-serif";
  ctx.fillStyle = V_GOLD;
  ctx.textBaseline = "middle";
  ctx.fillText("新一轮", ocx, ocy - 16);
  ctx.fillStyle = "#FFFFFF";
  ctx.fillText("全员创业", ocx, ocy + 20);

  // 4 Orbiting Strategic Nodes
  const nodes = [
    {{ ang: -0.65 + dt * 0.20, r: 196, label: "核心业务全面参战" }},
    {{ ang: 0.72 + dt * 0.20,  r: 196, label: "AI 新业务关键突围" }},
    {{ ang: 2.38 + dt * 0.20,  r: 196, label: "技术×产品双线破局" }},
    {{ ang: 3.82 + dt * 0.20,  r: 196, label: "告别舒适区再出发" }},
  ];
  for (let i = 0; i < nodes.length; i++) {{
    const nx = ocx + Math.cos(nodes[i].ang) * nodes[i].r;
    const ny = ocy + Math.sin(nodes[i].ang) * (nodes[i].r * 0.84);
    ctx.beginPath();
    ctx.moveTo(ocx + Math.cos(nodes[i].ang) * 86, ocy + Math.sin(nodes[i].ang) * 86);
    ctx.lineTo(nx, ny);
    ctx.strokeStyle = "rgba(253, 230, 138, 0.42)";
    ctx.lineWidth = 1.8;
    ctx.stroke();

    roundRect(nx - 108, ny - 26, 216, 52, 26);
    ctx.fillStyle = "rgba(24, 9, 48, 0.94)";
    ctx.fill();
    ctx.lineWidth = 2;
    ctx.strokeStyle = i % 2 === 0 ? V_GOLD : V_LILAC;
    ctx.stroke();
    ctx.font = "800 20px 'PingFang SC', sans-serif";
    ctx.fillStyle = "#FFFFFF";
    ctx.fillText(nodes[i].label, nx, ny);
  }}

  // Bottom ribbon summary inside center column
  roundRect(826, 780, 620, 74, 16);
  ctx.fillStyle = "rgba(76, 29, 149, 0.72)";
  ctx.fill();
  ctx.strokeStyle = "rgba(253, 230, 138, 0.65)";
  ctx.lineWidth = 2;
  ctx.stroke();
  ctx.font = "800 23px 'PingFang SC', sans-serif";
  ctx.fillStyle = V_GOLD;
  ctx.fillText("✦ 信号极明确：AI 不再只是实验室支线，而是全集团主战场", ocx, 817);
  ctx.restore();

  punchVogueHaloPip(t, "✦ 奶糖 · 腾讯跨年全员信");
}}

// 3. cinema_m1 (10.15s..25.38s) — Giant 100T+ (100万亿+) Token Velocity Turbine & 4-Product Constellation HUD
// Exact VO timing inside cinema_m1:
//   10.32s..15.48s 马化腾刘炽平与全体总办署名跨年邮件交出成绩单
//   15.84s..18.30s 旗下大模型正式杀入国内第一梯队 ("第一梯队" onset 17.50s -> already on screen from 15.6s!)
//   18.60s..21.30s 每天词元调用量飙破一百万亿以上 ("一百万亿" onset 20.06s -> locked 100T / 100万亿+ from 18.4s, zero 0-roll!)
//   21.74s..25.26s 企业办公助手与融入微信的个人助理也在全面提速
function drawCinemaM1Hud(t, segStart) {{
  const dt = t - segStart;
  ctx.save();

  // Top sleek VOGUE amethyst glass telemetry bar
  roundRect(44, 28, 1832, 66, 16);
  ctx.fillStyle = "rgba(20, 7, 38, 0.84)";
  ctx.fill();
  ctx.lineWidth = 2;
  ctx.strokeStyle = "rgba(253, 230, 138, 0.65)";
  ctx.stroke();

  ctx.font = "900 24px 'Didot', 'PingFang SC', serif";
  ctx.fillStyle = V_GOLD;
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText("VOGUE AI SCORECARD  ·  腾讯全员信披露 2026 四大 AI 核心战果", 76, 61);

  ctx.font = "700 20px 'PingFang SC', sans-serif";
  ctx.fillStyle = V_LILAC;
  ctx.textAlign = "right";
  ctx.fillText("来源：Pony, Martin & 全体总办全员邮件（12月31日）", 1844, 61);

  // Left-side Tier-1 & 100T Token Velocity Turbine Panel (appears before numbers are spoken!)
  if (t >= 15.45) {{
    const pTurb = easeOutCubic(clamp((t - 15.45) / 0.40, 0, 1));
    ctx.save();
    ctx.globalAlpha = pTurb;
    roundRect(48, 124, 590, 444, 24);
    ctx.fillStyle = "rgba(20, 7, 38, 0.86)";
    ctx.fill();
    ctx.lineWidth = 2.6;
    ctx.strokeStyle = V_GOLD;
    ctx.stroke();

    // Tier-1 badge (100% locked BEFORE 17.50s onset of "第一梯队"!)
    roundRect(78, 148, 530, 64, 14);
    ctx.fillStyle = "rgba(124, 58, 237, 0.45)";
    ctx.fill();
    ctx.strokeStyle = V_LILAC;
    ctx.lineWidth = 1.8;
    ctx.stroke();
    ctx.font = "900 28px 'PingFang SC', sans-serif";
    ctx.fillStyle = "#FFFFFF";
    ctx.textAlign = "center";
    ctx.fillText("🏆 Hy 混元大模型 · 跻身国内第一梯队", 343, 180);

    // 100T / 100万亿+ Turbine Core (100% complete target digits locked from t=18.30s BEFORE 20.06s "一百万亿" onset!)
    const show100T = t >= 18.25;
    const tcx = 343, tcy = 390;
    // Rotating turbine blades
    for (let b = 0; b < 12; b++) {{
      const a0 = b * (Math.PI / 6) + t * 1.4;
      ctx.beginPath();
      ctx.arc(tcx, tcy, 150, a0, a0 + 0.30);
      ctx.strokeStyle = b % 2 === 0 ? V_GOLD : V_VIOLET;
      ctx.lineWidth = 7;
      ctx.stroke();
    }}
    ctx.beginPath();
    ctx.arc(tcx, tcy, 134, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(30, 11, 58, 0.96)";
    ctx.fill();

    if (show100T) {{
      const pulse = 1.0 + 0.025 * Math.sin(t * 7.0);
      ctx.save();
      ctx.translate(tcx, tcy);
      ctx.scale(pulse, pulse);
      ctx.font = "900 52px 'Didot', 'Arial Black', sans-serif";
      ctx.fillStyle = V_GOLD;
      ctx.textAlign = "center";
      ctx.fillText("100T+", 0, -28);
      ctx.font = "900 26px 'PingFang SC', sans-serif";
      ctx.fillStyle = "#FFFFFF";
      ctx.fillText("日均 100万亿+ 词元", 0, 18);
      ctx.font = "600 16px 'PingFang SC', sans-serif";
      ctx.fillStyle = V_LILAC;
      ctx.fillText("每天 Token 调用量跃升规模", 0, 54);
      ctx.restore();
    }} else {{
      ctx.font = "800 26px 'PingFang SC', sans-serif";
      ctx.fillStyle = V_GOLD;
      ctx.textAlign = "center";
      ctx.fillText("高性价比驱动算力狂飙", tcx, tcy - 8);
      ctx.font = "600 19px 'PingFang SC', sans-serif";
      ctx.fillStyle = V_LILAC;
      ctx.fillText("里程碑突破 · 全线推理加速", tcx, tcy + 26);
    }}
    ctx.restore();
  }}

  // Right-side Product Matrix Constellation Cards (21.4s..25.38s)
  const prods = [
    {{ t0: 21.40, tag: "AI ToB 办公新范式", name: "WorkBuddy 企业办公助手", desc: "全员信披露：打造企业办公新范式 · 行业领跑" }},
    {{ t0: 22.70, tag: "融入微信超级生态", name: "小微 · 全民个人智能助理", desc: "深度结合微信场景 · 朝全民 AI 私人助理迈进" }},
    {{ t0: 23.65, tag: "C端主力应用进化", name: "腾讯元宝 · 体验留存双升", desc: "产品交互持续打磨 · 用户留存率稳步攀升" }},
  ];
  for (let i = 0; i < prods.length; i++) {{
    if (t < prods[i].t0) continue;
    const p = easeOutCubic(clamp((t - prods[i].t0) / 0.35, 0, 1));
    const x = 1282, y = 132 + i * 134, w = 590, h = 116;
    ctx.save();
    ctx.globalAlpha = p;
    ctx.translate(28 * (1 - p), 0);
    roundRect(x, y, w, h, 18);
    ctx.fillStyle = "rgba(24, 9, 48, 0.88)";
    ctx.fill();
    ctx.lineWidth = 2.2;
    ctx.strokeStyle = i === 1 ? V_GOLD : "rgba(216, 180, 254, 0.65)";
    ctx.stroke();

    roundRect(x + 20, y + 16, 198, 30, 15);
    ctx.fillStyle = i === 1 ? V_GOLD : "rgba(139, 92, 246, 0.45)";
    ctx.fill();
    ctx.font = "800 16px 'PingFang SC', sans-serif";
    ctx.fillStyle = i === 1 ? "#1E0B3A" : "#FFFFFF";
    ctx.textAlign = "center";
    ctx.fillText(prods[i].tag, x + 119, y + 31);

    ctx.textAlign = "left";
    ctx.font = "900 26px 'PingFang SC', sans-serif";
    ctx.fillStyle = "#FFFFFF";
    ctx.fillText(prods[i].name, x + 234, y + 34);

    ctx.font = "600 19px 'PingFang SC', sans-serif";
    ctx.fillStyle = V_LILAC;
    ctx.fillText(prods[i].desc, x + 24, y + 82);
    ctx.restore();
  }}
  ctx.restore();
}}

// 4. talk2b (25.38s..30.30s) — VOGUE Pull-Quote Prism & "Past Experience vs New World" Starburst Arc
function drawTalk2b(t, segStart) {{
  const dt = t - segStart;
  drawCoutureBackdrop(t);

  // Editorial pull-quote header
  ctx.save();
  ctx.font = "italic 900 32px 'Didot', 'Georgia', serif";
  ctx.fillStyle = V_GOLD;
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText("VOGUE  SELF-REFLECTION  ·  巨头最清醒的一句自我剖析", 60, 68);
  ctx.restore();

  // Left: Focused zoom on the self-reflection paragraph in 236_clean_letter_top.png
  const p1 = easeOutCubic(clamp(dt / 0.42, 0, 1));
  ctx.save();
  ctx.globalAlpha = p1;
  roundRect(58, 126, 650, 742, 20);
  ctx.fillStyle = "#FFFFFF";
  ctx.fill();
  ctx.lineWidth = 3;
  ctx.strokeStyle = V_GOLD;
  ctx.stroke();

  drawCoverImg(IM_TOP, 74, 178, 618, 672, 0.92, 1.04);

  roundRect(74, 140, 618, 42, 10);
  ctx.fillStyle = "#2E1065";
  ctx.fill();
  ctx.font = "700 18px 'PingFang SC', sans-serif";
  ctx.fillStyle = V_GOLD;
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText("🔍 全员信原话直击：直面大厂惯性与思维枷锁", 94, 161);

  // Gold highlight box over the self-reflection paragraph
  ctx.strokeStyle = "#D97706";
  ctx.lineWidth = 3.5;
  roundRect(88, 562, 590, 146, 12);
  ctx.stroke();
  ctx.fillStyle = "rgba(245, 158, 11, 0.14)";
  ctx.fill();
  ctx.restore();

  // Center-Right (x=746..1476): Prism Breakthrough Visualization (Old Experience Cage -> New World Starburst)
  const p2 = easeOutCubic(clamp((dt - 0.18) / 0.5, 0, 1));
  ctx.save();
  ctx.globalAlpha = p2;
  roundRect(746, 126, 728, 742, 24);
  ctx.fillStyle = "rgba(24, 9, 48, 0.88)";
  ctx.fill();
  ctx.lineWidth = 2.4;
  ctx.strokeStyle = "rgba(253, 230, 138, 0.55)";
  ctx.stroke();

  // Giant VOGUE quotation marks
  ctx.font = "900 110px 'Georgia', serif";
  ctx.fillStyle = "rgba(253, 230, 138, 0.25)";
  ctx.textAlign = "left";
  ctx.fillText("“", 776, 232);

  ctx.font = "900 36px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FFFFFF";
  ctx.fillText("过去成功的经验，", 830, 224);
  ctx.fillStyle = V_GOLD;
  ctx.fillText("反而可能限制对新世界的想象力。", 830, 278);

  // Animated Glass Cage vs Expanding Starburst Horizon
  const splitProg = easeOutCubic(clamp((dt - 0.5) / 1.8, 0, 1));
  const leftCx = 935, rightCx = 1285, midY = 515;

  // Left: Cracking Old Experience Cube
  ctx.save();
  ctx.translate(leftCx, midY);
  ctx.strokeStyle = "rgba(148, 163, 184, 0.65)";
  ctx.lineWidth = 2.5;
  ctx.setLineDash([8, 6]);
  ctx.strokeRect(-115, -105, 230, 210);
  ctx.setLineDash([]);
  ctx.font = "800 24px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#CBD5E1";
  ctx.textAlign = "center";
  ctx.fillText("过去成功经验", 0, -24);
  ctx.font = "600 19px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#94A3B8";
  ctx.fillText("路径依赖 · 流程惯性", 0, 18);
  ctx.fillStyle = "#FCA5A5";
  ctx.fillText("⚠ 限制新事物想象力", 0, 58);
  ctx.restore();

  // Golden arrow breakthrough beam
  ctx.beginPath();
  ctx.moveTo(1065, midY);
  ctx.lineTo(1065 + 88 * splitProg, midY);
  ctx.strokeStyle = V_GOLD;
  ctx.lineWidth = 5;
  ctx.stroke();

  // Right: Expanding Champagne-Gold Starburst
  ctx.save();
  ctx.translate(rightCx, midY);
  for (let r = 0; r < 12; r++) {{
    const ang = r * (Math.PI / 6) + t * 0.5;
    const len = 114 + 24 * splitProg + 7 * Math.sin(t * 3 + r);
    ctx.beginPath();
    ctx.moveTo(Math.cos(ang) * 98, Math.sin(ang) * 98);
    ctx.lineTo(Math.cos(ang) * len, Math.sin(ang) * len);
    ctx.strokeStyle = r % 2 === 0 ? V_GOLD : V_VIOLET;
    ctx.lineWidth = 2.8;
    ctx.stroke();
  }}
  ctx.beginPath();
  ctx.arc(0, 0, 96, 0, Math.PI * 2);
  ctx.fillStyle = "rgba(59, 7, 100, 0.94)";
  ctx.fill();
  ctx.strokeStyle = V_GOLD;
  ctx.lineWidth = 3;
  ctx.stroke();
  ctx.font = "900 25px 'PingFang SC', sans-serif";
  ctx.fillStyle = V_GOLD;
  ctx.textAlign = "center";
  ctx.fillText("到新的世界去", 0, -14);
  ctx.font = "700 18px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FFFFFF";
  ctx.fillText("保持谦逊 · 超越自己", 0, 22);
  ctx.restore();

  // Bottom editorial caption inside card
  roundRect(784, 718, 652, 112, 16);
  ctx.fillStyle = "rgba(15, 5, 29, 0.85)";
  ctx.fill();
  ctx.font = "700 22px 'PingFang SC', sans-serif";
  ctx.fillStyle = V_LILAC;
  ctx.textAlign = "center";
  ctx.fillText("全员信金句：“真正的自信，不是相信自己永远正确，", 1110, 756);
  ctx.fillStyle = V_GOLD;
  ctx.fillText("而是始终保持对未知的谦逊，以及不断超越自己的勇气。”", 1110, 796);
  ctx.restore();

  punchVogueHaloPip(t, "✦ 奶糖 · 打破经验枷锁");
}}

// 5. cinema_m2 (30.30s..42.51s) — 28-Year Mission Golden Suspension Bridge & Shattering Silo Walls
// Exact VO timing inside cinema_m2:
//   30.48s "二十八年" onset -> "28年" crest already visible at 30.30s (frame 0 of cinema_m2)!
//   32.90s..35.66s "从连接的普惠升级为智能的普惠"
//   35.86s..42.44s "不是在内部再造一家新公司，而是打破部门壁垒，让每个成熟业务都重新创业"
function drawCinemaM2Hud(t, segStart) {{
  const dt = t - segStart;
  ctx.save();

  // Top 28-Year Mission Upgrade Crest (100% locked at 30.30s BEFORE 30.48s "二十八年" onset!)
  roundRect(44, 28, 1832, 72, 16);
  ctx.fillStyle = "rgba(20, 7, 38, 0.86)";
  ctx.fill();
  ctx.lineWidth = 2.2;
  ctx.strokeStyle = V_GOLD;
  ctx.stroke();

  roundRect(64, 42, 232, 44, 22);
  ctx.fillStyle = V_GOLD;
  ctx.fill();
  ctx.font = "900 22px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#1E0B3A";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("28年使命大跃迁", 180, 64);

  ctx.font = "800 25px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FFFFFF";
  ctx.textAlign = "left";
  ctx.fillText("1998–2026 降低连接门槛  ➔  2027 新使命：降低获取知识、运用智能与创造门槛", 320, 64);

  // Lower-Middle Architectural Bridge & Silo-Shatter HUD Band (y=656..896, above subtitle)
  roundRect(64, 654, 1792, 238, 22);
  ctx.fillStyle = "rgba(18, 6, 36, 0.86)";
  ctx.fill();
  ctx.lineWidth = 2.4;
  ctx.strokeStyle = "rgba(253, 230, 138, 0.65)";
  ctx.stroke();

  if (t < 36.10) {{
    // Phase A (30.30s..36.10s): Golden Suspension Bridge ("连接的普惠" ===> "智能的普惠")
    const bridgeP = easeOutCubic(clamp((t - 32.6) / 1.8, 0.15, 1));
    roundRect(110, 704, 470, 140, 18);
    ctx.fillStyle = "rgba(76, 29, 149, 0.55)";
    ctx.fill();
    ctx.strokeStyle = V_LILAC;
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.textAlign = "center";
    ctx.font = "700 20px 'PingFang SC', sans-serif";
    ctx.fillStyle = V_LILAC;
    ctx.fillText("过去 28 年护城河", 345, 744);
    ctx.font = "900 38px 'PingFang SC', sans-serif";
    ctx.fillStyle = "#FFFFFF";
    ctx.fillText("连接的普惠", 345, 798);

    // Animated golden arc cables across center (x=600..1320)
    const endX = 610 + 690 * bridgeP;
    ctx.beginPath();
    ctx.moveTo(610, 780);
    ctx.quadraticCurveTo(960, 675, endX, 780);
    ctx.strokeStyle = V_GOLD;
    ctx.lineWidth = 5;
    ctx.stroke();

    for (let k = 0; k < 6; k++) {{
      const px = 620 + ((t * 240 + k * 115) % Math.max(80, 680 * bridgeP));
      ctx.beginPath();
      ctx.arc(px, 745, 5, 0, Math.PI * 2);
      ctx.fillStyle = V_GOLD;
      ctx.fill();
    }}
    ctx.font = "800 22px 'PingFang SC', sans-serif";
    ctx.fillStyle = V_GOLD;
    ctx.fillText("全员信新使命升级 ➔", 960, 815);

    roundRect(1340, 704, 470, 140, 18);
    ctx.fillStyle = "rgba(245, 158, 11, 0.22)";
    ctx.fill();
    ctx.strokeStyle = V_GOLD;
    ctx.lineWidth = 3;
    ctx.stroke();
    ctx.font = "700 20px 'PingFang SC', sans-serif";
    ctx.fillStyle = V_GOLD;
    ctx.fillText("AI 时代全新定位", 1575, 744);
    ctx.font = "900 40px 'PingFang SC', sans-serif";
    ctx.fillStyle = "#FFFFFF";
    ctx.fillText("智能的普惠", 1575, 798);
  }} else {{
    // Phase B (36.10s..42.51s): Shattering Departmental-Silo Walls -> Free Cross-Org Flow
    const shatter = easeOutCubic(clamp((t - 38.6) / 1.1, 0, 1));
    ctx.textAlign = "left";
    ctx.font = "900 30px 'PingFang SC', sans-serif";
    ctx.fillStyle = V_GOLD;
    ctx.fillText("✕ 不是在内部再造一家孤立 AI 公司", 112, 718);
    ctx.fillStyle = "#FFFFFF";
    ctx.fillText("✓ 打破部门壁垒 · 每个成熟业务全线重新创业！", 112, 766);
    ctx.font = "600 21px 'PingFang SC', sans-serif";
    ctx.fillStyle = V_LILAC;
    ctx.fillText("减少不必要层级与流程 · 让技术、知识、人才、资源跨组织自由流动", 112, 818);

    // Right side visual: 4 Departmental Silo Walls shattering open as golden stream flows behind boxes
    const wx0 = 1120;
    if (shatter > 0.15) {{
      ctx.beginPath();
      ctx.moveTo(wx0 + 20, 775);
      ctx.lineTo(wx0 + 660 * shatter, 775);
      ctx.strokeStyle = "rgba(253, 230, 138, 0.85)";
      ctx.lineWidth = 5;
      ctx.stroke();
    }}
    const depts = ["社交生态", "混元大模型", "企业办公", "核心业务"];
    for (let i = 0; i < 4; i++) {{
      const bx = wx0 + i * 176;
      roundRect(bx, 708, 146, 134, 14);
      ctx.fillStyle = "rgba(46, 16, 101, 0.96)";
      ctx.fill();
      ctx.strokeStyle = V_GOLD;
      ctx.lineWidth = 2.2;
      ctx.stroke();
      ctx.textAlign = "center";
      ctx.font = "800 22px 'PingFang SC', sans-serif";
      ctx.fillStyle = "#FFFFFF";
      ctx.fillText(depts[i], bx + 73, 775);

      // Partition wall between boxes cracks & slides apart when shatter > 0
      if (i < 3) {{
        const wallX = bx + 161;
        const gap = 52 * shatter;
        ctx.fillStyle = `rgba(248, 113, 113, ${{1 - 0.82 * shatter}})`;
        ctx.fillRect(wallX - 4, 696 - gap, 8, 56 * (1 - shatter));
        ctx.fillRect(wallX - 4, 796 + gap, 8, 56 * (1 - shatter));
      }}
    }}
  }}
  ctx.restore();
}}

// 6. proof_gallery (42.51s..51.92s) — VOGUE Executive Triptych Runway Pillars (Collectible Bookmark Screen!)
function drawProofGallery(t, segStart) {{
  const dt = t - segStart;
  drawCoutureBackdrop(t);

  // Top couture masthead
  ctx.save();
  ctx.font = "900 34px 'Didot', 'Georgia', serif";
  ctx.fillStyle = V_GOLD;
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText("VOGUE  EXECUTIVE  DOSSIER  ·  2027 互联网大厂变局三大风向标", 58, 66);

  roundRect(1490, 44, 372, 44, 22);
  ctx.fillStyle = V_GOLD;
  ctx.fill();
  ctx.font = "900 19px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#1E0B3A";
  ctx.textAlign = "center";
  ctx.fillText("★ 建议截图收藏 · 职场清醒参照", 1676, 66);
  ctx.restore();

  // Left Pillar (x=58..718): Real 236_clean_letter_mid.png with continuous smooth Ken Burns scroll
  const p0 = easeOutCubic(clamp(dt / 0.4, 0, 1));
  ctx.save();
  ctx.globalAlpha = p0;
  roundRect(58, 118, 660, 780, 22);
  ctx.fillStyle = "#FFFFFF";
  ctx.fill();
  ctx.lineWidth = 3.2;
  ctx.strokeStyle = V_GOLD;
  ctx.stroke();

  const scrollNorm = clamp(dt / 9.2, 0, 1) * 0.85;
  drawCoverImg(IM_MID, 76, 174, 624, 706, scrollNorm, 1.0 + 0.025 * clamp(dt / 9.2, 0, 1));

  roundRect(76, 132, 624, 42, 10);
  ctx.fillStyle = "#1E0B3A";
  ctx.fill();
  ctx.font = "700 18px 'PingFang SC', sans-serif";
  ctx.fillStyle = V_GOLD;
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText("📜 全员信三大战略原文 · Pony, Martin & 全体总办署名", 96, 153);
  ctx.restore();

  // Middle & Right Vertical Couture Runway Pillars (2 tall architectural arches, zero 01/02/03 horizontal bars!)
  const pillars = [
    {{
      x: 754, w: 536, delay: 0.18,
      roman: "PILLAR I · 组织革命",
      title: "拆掉层级与部门高墙",
      badge: "从守护城河 ➔ 全员二次创业",
      pts: [
        "不再满足用新技术把旧事做快一点",
        "减少不必要审批层级，好想法直通一线",
        "技术、知识、人才跨组织边界自由流动",
        "成熟业务与 AI 新业务联合作战共同进化"
      ],
      foot: "巨头底牌：日均 100T+ 调用量只是起点"
    }},
    {{
      x: 1324, w: 538, delay: 0.36,
      roman: "PILLAR II · 打工人启示",
      title: "老经验再也躺不平了",
      badge: "2027 职场生存分水岭",
      pts: [
        "连28年巨头都承认“旧经验会锁死想象力”",
        "守着单一部门老流程的人最先遭遇冲击",
        "懂业务又能驾驭智能工具的人跨界吃红利",
        "把 AI 当全天候个人搭档才能跑赢新一轮洗牌"
      ],
      foot: "清醒真相：巨头都在自我革命，个人更要破局"
    }}
  ];

  for (let i = 0; i < pillars.length; i++) {{
    const pl = pillars[i];
    const p = easeOutCubic(clamp((dt - pl.delay) / 0.45, 0, 1));
    ctx.save();
    ctx.globalAlpha = p;
    ctx.translate(0, 26 * (1 - p));

    roundRect(pl.x, 118, pl.w, 780, 24);
    const pg = ctx.createLinearGradient(pl.x, 118, pl.x, 898);
    pg.addColorStop(0, i === 0 ? "rgba(46, 16, 101, 0.92)" : "rgba(59, 7, 100, 0.92)");
    pg.addColorStop(1, "rgba(20, 7, 38, 0.95)");
    ctx.fillStyle = pg;
    ctx.fill();
    ctx.lineWidth = 2.6;
    ctx.strokeStyle = i === 1 ? V_GOLD : "rgba(216, 180, 254, 0.72)";
    ctx.stroke();

    // Top arch crest
    ctx.font = "800 18px 'Didot', 'PingFang SC', serif";
    ctx.fillStyle = V_GOLD;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(pl.roman, pl.x + pl.w / 2, 164);

    ctx.font = "900 36px 'PingFang SC', sans-serif";
    ctx.fillStyle = "#FFFFFF";
    ctx.fillText(pl.title, pl.x + pl.w / 2, 218);

    roundRect(pl.x + 56, 256, pl.w - 112, 44, 22);
    ctx.fillStyle = i === 1 ? V_GOLD : "rgba(139, 92, 246, 0.48)";
    ctx.fill();
    ctx.font = "800 20px 'PingFang SC', sans-serif";
    ctx.fillStyle = i === 1 ? "#1E0B3A" : "#FFFFFF";
    ctx.fillText(pl.badge, pl.x + pl.w / 2, 278);

    // Diamond bullet list
    ctx.textAlign = "left";
    for (let k = 0; k < pl.pts.length; k++) {{
      const py = 368 + k * 96;
      roundRect(pl.x + 30, py - 30, pl.w - 60, 68, 14);
      ctx.fillStyle = "rgba(255, 255, 255, 0.065)";
      ctx.fill();
      ctx.font = "700 22px 'PingFang SC', sans-serif";
      ctx.fillStyle = V_GOLD;
      ctx.fillText("◆", pl.x + 48, py + 4);
      ctx.fillStyle = "#F8FAFC";
      ctx.fillText(pl.pts[k], pl.x + 82, py + 4);
    }}

    // Footer gold bar
    roundRect(pl.x + 30, 812, pl.w - 60, 56, 14);
    ctx.fillStyle = "rgba(253, 230, 138, 0.15)";
    ctx.fill();
    ctx.textAlign = "center";
    ctx.font = "800 20px 'PingFang SC', sans-serif";
    ctx.fillStyle = V_GOLD;
    ctx.fillText(pl.foot, pl.x + pl.w / 2, 840);
    ctx.restore();
  }}
}}

// 7. talk5b (51.92s..56.43s) — Floating Couture Duel Poll Ribbon (leaves Naitang 100% unobstructed)
function drawTalk5bVote(t, segStart) {{
  const dt = t - segStart;
  const p = easeOutCubic(clamp(dt / 0.40, 0, 1));
  ctx.save();
  ctx.globalAlpha = p;
  ctx.translate(0, 22 * (1 - p));

  // Left option pill
  roundRect(140, 842, 790, 74, 37);
  ctx.fillStyle = "rgba(30, 11, 58, 0.92)";
  ctx.fill();
  ctx.lineWidth = 3;
  ctx.strokeStyle = V_GOLD;
  ctx.stroke();
  ctx.font = "900 27px 'PingFang SC', sans-serif";
  ctx.fillStyle = V_GOLD;
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("👑 看好28年老牌大厂二次创业 → 评论区扣 1", 535, 879);

  // Right option pill
  roundRect(990, 842, 790, 74, 37);
  ctx.fillStyle = "rgba(76, 29, 149, 0.92)";
  ctx.fill();
  ctx.lineWidth = 3;
  ctx.strokeStyle = V_LILAC;
  ctx.stroke();
  ctx.fillStyle = "#FFFFFF";
  ctx.fillText("⚡ 看好AI原生新锐颠覆老巨头 → 评论区扣 2", 1385, 879);
  ctx.restore();
}}

function drawKaraokeSubtitle(t) {{
  let active = null;
  for (let i = 0; i < DATA.subtitles.length; i++) {{
    const s = DATA.subtitles[i];
    if (t >= s.start - 0.06 && t <= s.end + 0.16) {{
      active = s;
      break;
    }}
  }}
  if (!active) return;
  const chars = active.words || active.chars || [];
  if (!chars.length) return;

  ctx.save();
  ctx.font = "900 46px 'PingFang SC', sans-serif";
  ctx.textBaseline = "middle";
  ctx.textAlign = "left";

  const widths = chars.map(c => ctx.measureText(c.char).width);
  const totalW = widths.reduce((a, b) => a + b, 0);
  const padX = 40, boxH = 74, cy = 988;

  // VOGUE Royal-Amethyst & Champagne-Gold Couture Subtitle Capsule
  roundRect(960 - totalW / 2 - padX, cy - boxH / 2, totalW + padX * 2, boxH, 37);
  ctx.fillStyle = "rgba(20, 7, 38, 0.92)";
  ctx.fill();
  ctx.lineWidth = 2.4;
  ctx.strokeStyle = V_GOLD;
  ctx.stroke();

  let curX = 960 - totalW / 2;
  for (let i = 0; i < chars.length; i++) {{
    const ch = chars[i].char;
    const cw = widths[i];
    const lit = t >= chars[i].start - 0.02;
    ctx.lineWidth = 5;
    ctx.strokeStyle = "rgba(0, 0, 0, 0.92)";
    ctx.strokeText(ch, curX, cy);
    ctx.fillStyle = lit ? V_GOLD : "#FFFFFF";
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

  if (t >= 0.08 && t <= 1.88) {{
    drawOpeningHook(t);
  }} else {{
    drawKaraokeSubtitle(t);
  }}
}};

Promise.all([IM_TOP, IM_MID].map(im => im.decode().catch(() => {{}}))).then(() => {{
  window.__ready = true;
}});
</script>
</body>
</html>"""


def main():
    preview_only = "--preview" in sys.argv
    html_path = OVERLAY / "ep236_motion.html"
    html_path.write_text(build_html(), encoding="utf-8")
    total_frames = int(TL_META["total_frames"])
    out_mov = OVERLAY / "ep236_editorial_rgba.mov"

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        page.goto(html_path.as_uri(), wait_until="load")
        page.wait_for_function("window.__ready === true", timeout=15000)

        if preview_only:
            for tag, sec in [("hook", 0.9), ("talk2a", 7.4), ("m1", 23.9), ("talk2b", 28.0), ("m2_a", 34.5), ("m2_b", 40.5), ("proof", 47.0), ("talk5b", 54.0)]:
                f = min(total_frames - 1, int(round(sec * 30)))
                page.evaluate(f"window.renderFrame({f})")
                page.screenshot(path=str(QC / f"_vfx44_preview_{tag}.png"), omit_background=False)
            browser.close()
            print("Saved VFX #44 preview PNGs in", QC)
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
                print(f"  [VFX #44] Rendered frame {f+1}/{total_frames}", flush=True)

        proc.stdin.close()
        rc = proc.wait()
        browser.close()
        assert rc == 0 and out_mov.exists(), "FFmpeg qtrle RGBA encode failed!"
        print(f"DONE: {out_mov} ({out_mov.stat().st_size/1e6:.1f} MB)", flush=True)


if __name__ == "__main__":
    main()
