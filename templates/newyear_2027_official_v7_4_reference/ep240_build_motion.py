#!/usr/bin/env python3
"""
EP240 Bespoke Code-VFX #48 (Iron Rule 59 — 100% Original Visual Architecture):
TIME Signature Crimson-Obsidian (#0E0608 / #1A0B10) × TIME Red (#E11D24) × Burnished Gold (#F59E0B) × Emerald Shield (#10B981)
Cyber Forensic Chronograph & White-Hat Champion -> Black-Hat Hijack Duality Vault:
  - Opening Hook (0.08s–1.88s): TIME Double-Ruled Crimson Forensic Stamp Plaque (y=712..898, zero face/bust occlusion)
  - talk2a: 3D Floating NBD Press Plate + Live 540-Second (9-Minute) Exfiltration Chronograph Dial + r=158.5 Physical Cutout Rotating Bezel
  - cinema_m1: TIME Red-Border Telemetry Header + Bottom 4-Pillar Forensic Counter Dock (71个国家地区 / 12,551台公网主机 / 9分钟导1925万条 / 超50家支付直连受冲击 — 100% locked before VO onset!)
  - talk2b: White-Hat Champion Trophy (150+队总冠军) -> Black-Hat Hijack Duality Scale + Real Autumn-27 GitHub/NBD Evidence Plate + r=158.5 Physical Cutout
  - cinema_m2: Horizontal 4-Node Incident Reconstruction Rail (7月开源自查 -> 9月3日150+队夺冠 -> 10月8日紧急转闭源 -> 公开577个风险IP封禁名单)
  - proof_gallery: Bookmarkable TIME 3-Shield Enterprise AI Defense Blueprint + Smooth Ken Burns Scroll of Real NBD Report & ThreatBook CEO Xue Feng Stage Photo
  - talk5b: TIME Crimson vs Emerald Opposing Editorial Vote Plaques ("支持开源进化扣 1" vs "严格限制防滥用扣 2")
"""
import base64
import json
import subprocess
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

EP = Path("/Users/jiangshun/Desktop/claude/agy/zongcai-nio-ip/ep240_breaking_9min_1925w_financial_data_artex_ai_pentest_abuse")
OVERLAY = EP / "overlay"
ASSETS = EP / "assets"
QC = EP / "qc"
OVERLAY.mkdir(parents=True, exist_ok=True)
QC.mkdir(parents=True, exist_ok=True)


def b64_img(p: Path) -> str:
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")


def build_html(tl_meta: dict) -> str:
    data_js = json.dumps(tl_meta, ensure_ascii=False)
    im_top = b64_img(ASSETS / "240_clean_nbd_top.png")
    im_mid = b64_img(ASSETS / "240_clean_nbd_mid.png")
    im_bot = b64_img(ASSETS / "240_clean_nbd_bot.png")
    im_det = b64_img(ASSETS / "240_clean_nbd_detail.png")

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
const IM_BOT = new Image(); IM_BOT.src = "{im_bot}";
const IM_DET = new Image(); IM_DET.src = "{im_det}";

const T_BG     = "#0D0608";
const T_PANEL  = "#190B10";
const T_RED    = "#E11D24";
const T_GOLD   = "#F59E0B";
const T_CREAM  = "#FFF8F0";
const T_MINT   = "#10B981";
const T_SLATE  = "#CBD5E1";

function clamp(v, a, b) {{ return Math.max(a, Math.min(b, v)); }}
function easeOutCubic(x) {{ return 1 - Math.pow(1 - clamp(x, 0, 1), 3); }}
function easeOutBack(x) {{
  const c1 = 1.65, c3 = c1 + 1;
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

function drawTimeFrameAndHeader(subTitle, tagText) {{
  // Signature TIME outer red frame border
  ctx.save();
  ctx.lineWidth = 10;
  ctx.strokeStyle = T_RED;
  ctx.strokeRect(18, 18, 1884, 1044);

  roundRect(44, 38, 1832, 64, 10);
  ctx.fillStyle = "rgba(20, 8, 12, 0.94)";
  ctx.fill();
  ctx.lineWidth = 1.8;
  ctx.strokeStyle = "rgba(225, 29, 36, 0.72)";
  ctx.stroke();

  roundRect(58, 49, 134, 42, 6);
  ctx.fillStyle = T_RED;
  ctx.fill();
  ctx.font = "900 28px Georgia, 'Times New Roman', serif";
  ctx.fillStyle = "#FFFFFF";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("TIME", 125, 71);

  ctx.font = "800 22px 'PingFang SC', sans-serif";
  ctx.fillStyle = T_CREAM;
  ctx.textAlign = "left";
  ctx.fillText(subTitle, 212, 70);

  roundRect(1560, 49, 298, 42, 21);
  ctx.fillStyle = "rgba(245, 158, 11, 0.16)";
  ctx.fill();
  ctx.lineWidth = 1.5;
  ctx.strokeStyle = T_GOLD;
  ctx.stroke();
  ctx.font = "800 18px 'PingFang SC', sans-serif";
  ctx.fillStyle = T_GOLD;
  ctx.textAlign = "center";
  ctx.fillText(tagText, 1709, 70);
  ctx.restore();
}}

function punchPipHoleAndDrawChronographBezel(t, labelTop) {{
  const cx = 1680, cy = 420, r = 158.5;
  ctx.save();
  ctx.globalCompositeOperation = "destination-out";
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  ctx.save();
  // Outer TIME Crimson + Gold rotating chronograph ticks
  ctx.beginPath();
  ctx.arc(cx, cy, r + 6, 0, Math.PI * 2);
  ctx.lineWidth = 4.5;
  ctx.strokeStyle = T_RED;
  ctx.stroke();

  ctx.beginPath();
  ctx.arc(cx, cy, r + 15, 0, Math.PI * 2);
  ctx.lineWidth = 1.5;
  ctx.strokeStyle = "rgba(245, 158, 11, 0.55)";
  ctx.stroke();

  for (let i = 0; i < 36; i++) {{
    const ang = (i / 36) * Math.PI * 2 + t * 0.25;
    const r0 = r + 10, r1 = r + (i % 3 === 0 ? 21 : 15);
    ctx.beginPath();
    ctx.moveTo(cx + Math.cos(ang) * r0, cy + Math.sin(ang) * r0);
    ctx.lineTo(cx + Math.cos(ang) * r1, cy + Math.sin(ang) * r1);
    ctx.lineWidth = i % 3 === 0 ? 2.4 : 1.2;
    ctx.strokeStyle = i % 3 === 0 ? T_GOLD : "rgba(255,255,255,0.45)";
    ctx.stroke();
  }}

  roundRect(cx - 114, cy - r - 44, 228, 34, 17);
  ctx.fillStyle = T_RED;
  ctx.fill();
  ctx.font = "900 17px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FFFFFF";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(labelTop, cx, cy - r - 27);

  roundRect(cx - 122, cy + r + 14, 244, 34, 17);
  ctx.fillStyle = "rgba(20, 8, 12, 0.95)";
  ctx.fill();
  ctx.lineWidth = 1.8;
  ctx.strokeStyle = T_GOLD;
  ctx.stroke();
  ctx.fillStyle = T_GOLD;
  ctx.fillText("✦ 奶糖 · 突发安全追踪", cx, cy + r + 31);
  ctx.restore();
}}

function drawOpeningHook(t) {{
  const enter = easeOutBack(t / 0.28);
  const exit = t > 1.62 ? clamp((1.88 - t) / 0.26, 0, 1) : 1.0;
  ctx.save();
  ctx.globalAlpha = exit;
  const cy = 806;
  ctx.translate(960, cy);
  ctx.scale(0.88 + 0.12 * enter, 0.88 + 0.12 * enter);
  ctx.translate(-960, -cy);

  roundRect(230, 712, 1460, 186, 18);
  ctx.fillStyle = "rgba(15, 6, 9, 0.94)";
  ctx.fill();
  ctx.lineWidth = 5;
  ctx.strokeStyle = T_RED;
  ctx.stroke();

  roundRect(242, 724, 1436, 162, 12);
  ctx.lineWidth = 1.8;
  ctx.strokeStyle = T_GOLD;
  ctx.stroke();

  roundRect(272, 738, 224, 38, 8);
  ctx.fillStyle = T_RED;
  ctx.fill();
  ctx.font = "900 20px Georgia, serif";
  ctx.fillStyle = "#FFFFFF";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("TIME RED ALERT", 384, 757);

  ctx.font = "800 21px 'PingFang SC', sans-serif";
  ctx.fillStyle = T_GOLD;
  ctx.textAlign = "left";
  ctx.fillText("每经网 12.31 突发独家 · 攻防大赛冠军 AI 工具遭黑产二次改装", 516, 757);

  ctx.font = "900 66px 'PingFang SC', sans-serif";
  const hPart1 = "9分钟导走 ";
  const hPart2 = "1925万条金融数据?!";
  const w1 = ctx.measureText(hPart1).width;
  const w2 = ctx.measureText(hPart2).width;
  const startX = 960 - (w1 + w2) / 2;
  ctx.textAlign = "left";
  ctx.fillStyle = "#FFFFFF";
  ctx.fillText(hPart1, startX, 834);
  ctx.fillStyle = T_GOLD;
  ctx.fillText(hPart2, startX + w1, 834);
  ctx.restore();
}}

function drawImageCard(img, x, y, w, h, titleBadge) {{
  ctx.save();
  roundRect(x, y, w, h, 14);
  ctx.fillStyle = "#FFFFFF";
  ctx.fill();
  ctx.lineWidth = 3;
  ctx.strokeStyle = T_RED;
  ctx.stroke();
  ctx.clip();
  if (img.complete && img.naturalWidth > 0) {{
    const scale = Math.min(w / img.naturalWidth, (h - 42) / img.naturalHeight);
    const dw = img.naturalWidth * scale;
    const dh = img.naturalHeight * scale;
    ctx.drawImage(img, x + (w - dw) / 2, y + 40 + (h - 42 - dh) / 2, dw, dh);
  }}
  ctx.fillStyle = T_PANEL;
  ctx.fillRect(x, y, w, 40);
  ctx.font = "800 18px 'PingFang SC', sans-serif";
  ctx.fillStyle = T_GOLD;
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText("● " + titleBadge, x + 16, y + 20);
  ctx.restore();
}}

function drawTalk2a(t, segStart) {{
  const dt = t - segStart;
  const p = easeOutCubic(dt / 0.45);
  ctx.save();
  // Dark crimson editorial backdrop
  const grad = ctx.createLinearGradient(0, 0, 1920, 1080);
  grad.addColorStop(0, "#120609");
  grad.addColorStop(0.55, "#1E0A10");
  grad.addColorStop(1, "#0B0507");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 1920, 1080);

  // Subtle forensic grid lines
  ctx.strokeStyle = "rgba(225, 29, 36, 0.09)";
  ctx.lineWidth = 1;
  for (let x = 80; x < 1880; x += 80) {{ ctx.beginPath(); ctx.moveTo(x, 100); ctx.lineTo(x, 960); ctx.stroke(); }}
  for (let y = 140; y < 960; y += 80) {{ ctx.beginPath(); ctx.moveTo(40, y); ctx.lineTo(1880, y); ctx.stroke(); }}

  drawTimeFrameAndHeader("突发调查 · 《每日经济新闻》12月31日独家还原 AI 安全工具风波", "RED ALERT · 98分一级预警");

  // Left: Primary NBD Report Card with live highlight scan bar
  const lx = 56, ly = 132 + (1 - p) * 28, lw = 736, lh = 758;
  drawImageCard(IM_TOP, lx, ly, lw, lh, "一手原件 · 每日经济新闻（nbd.com.cn）2026-12-31 16:55 独家专访");
  const scanY = ly + 90 + ((dt * 140) % 210);
  ctx.fillStyle = "rgba(225, 29, 36, 0.14)";
  ctx.fillRect(lx + 16, scanY, lw - 32, 34);

  // Center: 540-Second (9-Minute) Forensic Chronograph Dial + Source Matrix
  const cx = 1146, cy = 408;
  roundRect(824, 132, 644, 758, 18);
  ctx.fillStyle = "rgba(26, 11, 16, 0.94)";
  ctx.fill();
  ctx.lineWidth = 2.4;
  ctx.strokeStyle = "rgba(245, 158, 11, 0.55)";
  ctx.stroke();

  // Circular 9-Min Chronograph
  const rDial = 138;
  ctx.beginPath();
  ctx.arc(cx, cy - 42, rDial, 0, Math.PI * 2);
  ctx.fillStyle = "rgba(12, 4, 7, 0.95)";
  ctx.fill();
  ctx.lineWidth = 8;
  ctx.strokeStyle = "rgba(255,255,255,0.1)";
  ctx.stroke();

  const sweep = clamp(dt / 2.2, 0.15, 1.0) * Math.PI * 1.72;
  ctx.beginPath();
  ctx.arc(cx, cy - 42, rDial, -Math.PI / 2, -Math.PI / 2 + sweep);
  ctx.lineWidth = 10;
  ctx.strokeStyle = T_RED;
  ctx.stroke();

  ctx.font = "900 48px 'PingFang SC', sans-serif";
  ctx.fillStyle = T_GOLD;
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("09:00", cx, cy - 58);
  ctx.font = "800 20px 'PingFang SC', sans-serif";
  ctx.fillStyle = T_CREAM;
  ctx.fillText("极速异动时间窗", cx, cy - 8);

  const items = [
    ["独家信源", "《每日经济新闻》专访微步在线 CEO 薛锋"],
    ["权威通报", "公安部刑侦局 · 微软安全团队 · 360安全中心"],
    ["核心焦点", "开源防守冠军框架遭外部黑产二次改装滥用"]
  ];
  items.forEach((it, idx) => {{
    const by = 548 + idx * 104;
    roundRect(854, by, 584, 86, 12);
    ctx.fillStyle = "rgba(225, 29, 36, 0.12)";
    ctx.fill();
    ctx.lineWidth = 1.6;
    ctx.strokeStyle = idx === 0 ? T_GOLD : "rgba(225, 29, 36, 0.55)";
    ctx.stroke();
    ctx.font = "900 19px 'PingFang SC', sans-serif";
    ctx.fillStyle = T_GOLD;
    ctx.textAlign = "left";
    ctx.fillText("▸ " + it[0], 876, by + 28);
    ctx.font = "800 22px 'PingFang SC', sans-serif";
    ctx.fillStyle = "#FFFFFF";
    ctx.fillText(it[1], 876, by + 61);
  }});

  ctx.restore();
  punchPipHoleAndDrawChronographBezel(t, "TIME · 突发连线");
}}

function drawCinemaM1Hud(t, segStart) {{
  ctx.save();
  drawTimeFrameAndHeader("全球监测实锤 · 微软安全团队与公安部刑侦局风险数据披露", "LIVE FORENSIC METRICS");

  // Bottom 4-Pillar Forensic Counter Dock (100% instant-locked numbers!)
  const cards = [
    {{ num: "71个", unit: "国家与地区", sub: "全球监测发现波及范围", col: T_GOLD }},
    {{ num: "12,551台", unit: "相关公网主机", sub: "微软 10.1–12.21 追踪记录", col: "#FFFFFF" }},
    {{ num: "9分钟", unit: "导1925万条", sub: "某金融机构数据库任务报告", col: T_RED }},
    {{ num: "超50家", unit: "支付机构端口", sub: "国内银企直连业务曾受冲击", col: T_GOLD }}
  ];
  cards.forEach((c, i) => {{
    const cw = 434, ch = 176;
    const cx = 48 + i * 462, cy = 730;
    roundRect(cx, cy, cw, ch, 16);
    ctx.fillStyle = "rgba(14, 6, 9, 0.90)";
    ctx.fill();
    ctx.lineWidth = 2.6;
    ctx.strokeStyle = i === 2 ? T_RED : T_GOLD;
    ctx.stroke();

    ctx.font = "900 48px 'PingFang SC', sans-serif";
    ctx.fillStyle = c.col === T_RED ? "#FF4D57" : c.col;
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillText(c.num, cx + 24, cy + 54);

    ctx.font = "900 24px 'PingFang SC', sans-serif";
    ctx.fillStyle = T_CREAM;
    ctx.fillText(c.unit, cx + 24, cy + 106);

    ctx.font = "700 18px 'PingFang SC', sans-serif";
    ctx.fillStyle = T_SLATE;
    ctx.fillText(c.sub, cx + 24, cy + 144);
  }});
  ctx.restore();
}}

function drawTalk2b(t, segStart) {{
  const dt = t - segStart;
  const p = easeOutCubic(dt / 0.42);
  ctx.save();
  const grad = ctx.createLinearGradient(0, 0, 1920, 1080);
  grad.addColorStop(0, "#091310");
  grad.addColorStop(0.48, "#14090D");
  grad.addColorStop(1, "#1C080E");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 1920, 1080);

  drawTimeFrameAndHeader("双刃剑真相 · 从 150 余支战队攻防总冠军到被外部恶意二次改装", "WHITE-HAT vs BLACK-HAT");

  // Left: Real NBD + Autumn-27 GitHub Screenshot
  drawImageCard(IM_DET, 56, 132, 710, 758, "原件截图 · 工程师 Autumn-27 开源初衷与 10月8日下线记录");

  // Center: White-Hat Champion -> Black-Hat Hijack Duality Cards
  roundRect(800, 132, 668, 352, 18);
  ctx.fillStyle = "rgba(10, 36, 28, 0.92)";
  ctx.fill();
  ctx.lineWidth = 3;
  ctx.strokeStyle = T_MINT;
  ctx.stroke();

  roundRect(828, 156, 236, 38, 19);
  ctx.fillStyle = T_MINT;
  ctx.fill();
  ctx.font = "900 18px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#041F16";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("★ 研发初衷 · 白帽防守冠军", 946, 175);

  ctx.font = "900 36px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FFFFFF";
  ctx.textAlign = "left";
  ctx.fillText("150余支战队总决赛夺冠", 828, 238);
  ctx.font = "700 22px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#A7F3D0";
  ctx.fillText("• 2026年9月3日“Agent+”攻防挑战赛总冠军", 828, 298);
  ctx.fillText("• 帮企业从攻击者视角提前体检自查安全隐患", 828, 342);
  ctx.fillText("• 微步在线检测产品工程师 Autumn-27 研发", 828, 386);

  // Morphing Warning Arrow Card
  roundRect(800, 520, 668, 370, 18);
  ctx.fillStyle = "rgba(38, 10, 16, 0.94)";
  ctx.fill();
  ctx.lineWidth = 3;
  ctx.strokeStyle = T_RED;
  ctx.stroke();

  roundRect(828, 546, 250, 38, 19);
  ctx.fillStyle = T_RED;
  ctx.fill();
  ctx.font = "900 18px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#FFFFFF";
  ctx.textAlign = "center";
  ctx.fillText("⚠ 开源失控 · 遭外部改装", 953, 565);

  ctx.font = "900 34px 'PingFang SC', sans-serif";
  ctx.fillStyle = T_GOLD;
  ctx.textAlign = "left";
  ctx.fillText("开源代码被黑产盯上二次开发", 828, 628);
  ctx.font = "700 22px 'PingFang SC', sans-serif";
  ctx.fillStyle = T_CREAM;
  ctx.fillText("• 接入多种大模型实现“许愿式”自动规划执行", 828, 690);
  ctx.fillText("• 已下载复制的衍生代码仍在公网被违规传播", 828, 736);
  ctx.fillText("• 开发者 10月8日紧急从 GitHub 下线转闭源", 828, 782);

  ctx.restore();
  punchPipHoleAndDrawChronographBezel(t, "TIME · 深度溯源");
}}

function drawCinemaM2Hud(t, segStart) {{
  ctx.save();
  drawTimeFrameAndHeader("时间线全还原 · 微步在线 CEO 薛锋披露紧急下线与全球封禁行动", "INCIDENT TIMELINE");

  const steps = [
    {{ date: "2026年7月", title: "防守初衷开源", desc: "工程师研发辅助企业自查隐患", col: T_MINT }},
    {{ date: "9月3日", title: "150+队总冠军", desc: "Agent+攻防挑战赛一战成名", col: T_GOLD }},
    {{ date: "10月8日", title: "紧急下线闭源", desc: "发现黑产滥用立即从GitHub撤下", col: T_RED }},
    {{ date: "截至12月30日", title: "公开577个风险IP", desc: "共享675条监测记录供全球封禁", col: "#38BDF8" }}
  ];
  // Connecting horizontal rail
  ctx.lineWidth = 5;
  ctx.strokeStyle = "rgba(245, 158, 11, 0.65)";
  ctx.beginPath();
  ctx.moveTo(180, 728);
  ctx.lineTo(1740, 728);
  ctx.stroke();

  steps.forEach((s, i) => {{
    const cx = 52 + i * 460, cy = 752, cw = 432, ch = 156;
    ctx.beginPath();
    ctx.arc(cx + cw / 2, 728, 13, 0, Math.PI * 2);
    ctx.fillStyle = s.col;
    ctx.fill();
    ctx.lineWidth = 3;
    ctx.strokeStyle = "#FFFFFF";
    ctx.stroke();

    roundRect(cx, cy, cw, ch, 15);
    ctx.fillStyle = "rgba(14, 7, 10, 0.92)";
    ctx.fill();
    ctx.lineWidth = 2.4;
    ctx.strokeStyle = s.col;
    ctx.stroke();

    ctx.font = "900 21px 'PingFang SC', sans-serif";
    ctx.fillStyle = s.col;
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillText(s.date, cx + 22, cy + 34);

    ctx.font = "900 30px 'PingFang SC', sans-serif";
    ctx.fillStyle = "#FFFFFF";
    ctx.fillText(s.title, cx + 22, cy + 78);

    ctx.font = "700 19px 'PingFang SC', sans-serif";
    ctx.fillStyle = T_SLATE;
    ctx.fillText(s.desc, cx + 22, cy + 122);
  }});
  ctx.restore();
}}

function drawProofGallery(t, segStart) {{
  const dt = t - segStart;
  ctx.save();
  const grad = ctx.createLinearGradient(0, 0, 1920, 1080);
  grad.addColorStop(0, "#100709");
  grad.addColorStop(1, "#1D0B11");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 1920, 1080);

  drawTimeFrameAndHeader("必存收藏卡 · 30年网络安全“技术债”集中暴露 · 企业与个人 3 条防线铁律", "SAVE & SHARE");

  // Left: Bookmarkable 3-Rule Defense Checklist
  roundRect(56, 130, 1030, 770, 18);
  ctx.fillStyle = "rgba(25, 10, 15, 0.96)";
  ctx.fill();
  ctx.lineWidth = 3;
  ctx.strokeStyle = T_RED;
  ctx.stroke();

  ctx.font = "900 34px 'PingFang SC', sans-serif";
  ctx.fillStyle = T_GOLD;
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText("★ 智能体攻防时代 · 企业与财务必存 3 道安全防线", 92, 186);

  const rules = [
    ["01 · 防线必须前移自查", "告别“等出事再打补丁”，主动用安全智能体持续模拟体检、", "提前排查并消灭过去 30 年积累的历史网络安全技术债"],
    ["02 · 银企直连与数据库严锁", "生产数据库与银企直连端口强制最小权限 + 白名单隔离，", "开启分钟级大流量导出异常监测与秒级自动熔断拦截"],
    ["03 · 实时接入公开封禁清单", "立即同步封禁安全社区已公开的 577 个高危 IP 地址", "（含 675 条端口监测记录），第一时间阻断自动化扫描链"]
  ];
  rules.forEach((r, idx) => {{
    const ry = 244 + idx * 204;
    roundRect(88, ry, 966, 176, 14);
    ctx.fillStyle = "rgba(255, 255, 255, 0.04)";
    ctx.fill();
    ctx.lineWidth = 2;
    ctx.strokeStyle = idx === 0 ? T_GOLD : "rgba(225, 29, 36, 0.6)";
    ctx.stroke();

    roundRect(112, ry + 24, 308, 40, 20);
    ctx.fillStyle = idx === 0 ? T_GOLD : T_RED;
    ctx.fill();
    ctx.font = "900 21px 'PingFang SC', sans-serif";
    ctx.fillStyle = idx === 0 ? "#180A08" : "#FFFFFF";
    ctx.textAlign = "center";
    ctx.fillText(r[0], 266, ry + 44);

    ctx.font = "700 24px 'PingFang SC', sans-serif";
    ctx.fillStyle = T_CREAM;
    ctx.textAlign = "left";
    ctx.fillText(r[1], 114, ry + 102);
    ctx.fillText(r[2], 114, ry + 140);
  }});

  // Right: Smooth Ken Burns Dual Evidence Stack (NBD Mid + Real CEO Stage Photo)
  const z = 1.0 + 0.025 * Math.sin(dt * 0.6);
  ctx.save();
  ctx.translate(1490, 320);
  ctx.scale(z, z);
  ctx.translate(-1490, -320);
  drawImageCard(IM_BOT, 1122, 130, 736, 372, "微步在线 CEO 薛锋现场实拍图（图片来源：微步在线官网 / 每经网）");
  ctx.restore();

  drawImageCard(IM_MID, 1122, 524, 736, 376, "微软报告与薛锋警示：过去 30 年网络安全技术债集中暴露");
  ctx.restore();
}}

function drawTalk5bVote(t, segStart) {{
  const p = easeOutBack((t - segStart) / 0.36);
  ctx.save();
  ctx.globalAlpha = clamp((t - segStart) / 0.24, 0, 1);
  const cy = 876;
  ctx.translate(960, cy);
  ctx.scale(0.94 + 0.06 * p, 0.94 + 0.06 * p);
  ctx.translate(-960, -cy);

  roundRect(128, 840, 812, 72, 36);
  ctx.fillStyle = "rgba(8, 36, 28, 0.95)";
  ctx.fill();
  ctx.lineWidth = 3;
  ctx.strokeStyle = T_MINT;
  ctx.stroke();
  ctx.font = "900 26px 'PingFang SC', sans-serif";
  ctx.fillStyle = "#6EE7B7";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("✦ 支持开源促进企业防守进化 → 评论区扣 1", 534, 876);

  roundRect(980, 840, 812, 72, 36);
  ctx.fillStyle = "rgba(38, 9, 15, 0.95)";
  ctx.fill();
  ctx.lineWidth = 3;
  ctx.strokeStyle = T_RED;
  ctx.stroke();
  ctx.fillStyle = T_GOLD;
  ctx.fillText("✦ 严格限制防止被外部黑产改装 → 评论区扣 2", 1386, 876);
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
  const padX = 42, boxH = 74, cy = 988;

  roundRect(960 - totalW / 2 - padX, cy - boxH / 2, totalW + padX * 2, boxH, 14);
  ctx.fillStyle = "rgba(15, 6, 9, 0.94)";
  ctx.fill();
  ctx.lineWidth = 2.8;
  ctx.strokeStyle = T_RED;
  ctx.stroke();

  let curX = 960 - totalW / 2;
  for (let i = 0; i < chars.length; i++) {{
    const ch = chars[i].char;
    const cw = widths[i];
    const lit = t >= chars[i].start - 0.02;
    ctx.lineWidth = 5;
    ctx.strokeStyle = "rgba(0, 0, 0, 0.95)";
    ctx.strokeText(ch, curX, cy);
    ctx.fillStyle = lit ? T_GOLD : "#FFFFFF";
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

Promise.all([IM_TOP, IM_MID, IM_BOT, IM_DET].map(im => im.decode().catch(() => {{}}))).then(() => {{
  window.__ready = true;
}});
</script>
</body>
</html>"""


def main():
    tl_meta = json.loads((OVERLAY / "timeline_meta.json").read_text(encoding="utf-8"))
    preview_only = "--preview" in sys.argv
    html_path = OVERLAY / "ep240_motion.html"
    html_path.write_text(build_html(tl_meta), encoding="utf-8")
    total_frames = int(tl_meta["total_frames"])
    out_mov = OVERLAY / "ep240_editorial_rgba.mov"
    segs = tl_meta["segments"]

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        page.goto(html_path.as_uri(), wait_until="load")
        page.wait_for_function("window.__ready === true", timeout=15000)

        if preview_only:
            samples = [
                ("hook", 0.9),
                ("talk2a", 0.5 * (segs["talk2a"][0] + segs["talk2a"][1])),
                ("m1", 0.5 * (segs["cinema_m1"][0] + segs["cinema_m1"][1])),
                ("talk2b", 0.5 * (segs["talk2b"][0] + segs["talk2b"][1])),
                ("m2", 0.5 * (segs["cinema_m2"][0] + segs["cinema_m2"][1])),
                ("proof", 0.5 * (segs["proof_gallery"][0] + segs["proof_gallery"][1])),
                ("talk5b", 0.5 * (segs["talk5b"][0] + segs["talk5b"][1])),
            ]
            for tag, sec in samples:
                f = min(total_frames - 1, int(round(sec * 30)))
                page.evaluate(f"window.renderFrame({f})")
                page.screenshot(path=str(QC / f"_vfx48_preview_{tag}.png"), omit_background=False)
            browser.close()
            print("Saved VFX #48 preview PNGs in", QC)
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
                print(f"  [VFX #48] Rendered frame {f+1}/{total_frames}", flush=True)

        proc.stdin.close()
        rc = proc.wait()
        browser.close()
        assert rc == 0 and out_mov.exists(), "FFmpeg qtrle RGBA encode failed!"
        print(f"DONE: {out_mov} ({out_mov.stat().st_size/1e6:.1f} MB)", flush=True)


if __name__ == "__main__":
    main()
