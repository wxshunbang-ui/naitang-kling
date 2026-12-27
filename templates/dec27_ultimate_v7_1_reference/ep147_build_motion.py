#!/usr/bin/env python3
"""
EP147 Editorial RGBA Motion Overlay Builder — Style 1 FINANCIAL TIMES Iconic Salmon-Pink (#FCD0B1) & Deep Claret-Burgundy (#990F3D) / Crisp Broadsheet-Ink (#111111) Luxury Edition!
Topic: 中国科学技术大学潘建伟院士团队成功构建“可扩展量子中继基本模块”（量子纠缠寿命达550毫秒超越建立时间450毫秒，器件无关量子密钥分发突破100公里，连发Nature与Science），入选《科技日报》2026年国内十大科技新闻第2项！
100% Instant-Locked Numbers (ZERO 0-roll!), r=158.5 Physical Cutout PIP (opaque #000000 destination-out!), 100% Verbatim Locked Subtitles (Iron Rule 53 zero '总裁们！')!
"""
import base64
import json
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

EP = Path("/Users/jiangshun/Desktop/claude/agy/zongcai-nio-ip/ep147_ustc_quantum_repeater_550ms")
(EP / "overlay").mkdir(parents=True, exist_ok=True)
SEG_META = json.loads((EP / "audio/segments_meta.json").read_text(encoding="utf-8"))
LOCKED = json.loads((EP / "audio/vo_words_locked.json").read_text(encoding="utf-8"))
DUR = float(SEG_META["duration"])
FPS = 30
TOTAL_FRAMES = int(round(DUR * FPS))

SHOT_CAS = EP / "assets/crop_cas_quantum_repeater1.png"
SHOT_XINHUA = EP / "assets/crop_xinhua_quantum_repeater.png"
SHOT_STDAILY = EP / "assets/crop_stdaily_top10_quantum.png"

SEGMENTS = {s["name"]: [s["t0"], s["t1"]] for s in SEG_META["segments"]}

SPOKEN_CLAUSES = [
    ("困扰量子通信界近30年的难题，", 14),
    ("终于被正式跨过去了！", 9),
    ("以前讯号还没连上就已经消散，", 13),
    ("现在纠缠寿命一举超越建立时间！", 14),
    ("这可不是理论设想，", 8),
    ("这项前沿成果刚登上今年十大科技榜单！", 17),
    ("根据《科技日报》揭晓的2026年国内十大科技新闻", 22),
    ("与新华网报道，", 6),
    ("中国科学技术大学潘建伟院士团队", 15),
    ("成功构建出可扩展量子中继基本模块！", 16),
    ("团队通过长寿命囚禁离子量子存储器，", 16),
    ("首次将量子纠缠寿命提升至 550毫秒，", 18),
    ("显著超越纠缠建立所需的 450毫秒，", 17),
    ("并连发《自然》与《科学》两大顶刊！", 12),
    ("在此基础上，团队首次将器件无关量子密钥分发", 20),
    ("的传输距离突破 100公里，", 11),
    ("较国际此前水平大幅提升两个数量级以上，", 18),
    ("让远距离量子网络走向现实！", 12),
    ("当远距离光传输迈入全新阶段，", 13),
    ("前沿科研的步伐越来越稳了！", 12),
    ("这项成果你更期待用在跨城高速互联选1，", 18),
    ("还是精密科研测量选2！", 10),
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
const IMG_CAS = new Image(); IMG_CAS.src = "{b64_img(SHOT_CAS)}";
const IMG_XINHUA = new Image(); IMG_XINHUA.src = "{b64_img(SHOT_XINHUA)}";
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

function drawFtSalmonBg() {{
  const g = ctx.createLinearGradient(0, 0, 1920, 1080);
  g.addColorStop(0, "#FFF1E5");
  g.addColorStop(0.55, "#FCD0B1");
  g.addColorStop(1, "#F7C5A0");
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 1920, 1080);

  ctx.save();
  ctx.strokeStyle = "rgba(17, 17, 17, 0.08)";
  ctx.lineWidth = 1;
  for (let x = 240; x <= 1680; x += 240) {{
    ctx.beginPath(); ctx.moveTo(x, 96); ctx.lineTo(x, 895); ctx.stroke();
  }}
  for (let y = 195; y <= 840; y += 165) {{
    ctx.beginPath(); ctx.moveTo(48, y); ctx.lineTo(1872, y); ctx.stroke();
  }}
  ctx.strokeStyle = "#111111";
  ctx.lineWidth = 3.2;
  ctx.strokeRect(24, 24, 1872, 1032);
  ctx.strokeStyle = "#990F3D";
  ctx.lineWidth = 1.4;
  ctx.strokeRect(34, 34, 1852, 1012);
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
  ctx.strokeStyle = "#990F3D";
  ctx.lineWidth = 5.5;
  ctx.stroke();

  ctx.beginPath();
  ctx.arc(cx, cy, r + 11, 0, Math.PI * 2);
  ctx.strokeStyle = "#111111";
  ctx.lineWidth = 2.0;
  ctx.stroke();

  rr(cx - 156, cy + r + 20, 312, 38, 19);
  ctx.fillStyle = "#111111";
  ctx.fill();
  ctx.fillStyle = "#FFF1E5";
  ctx.font = "900 17px 'Georgia', -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("FT · 悉尼歌剧院海港露台观察", cx, cy + r + 39);
  ctx.restore();
}}

function drawTopBanner(t) {{
  const p = easeOut(t / 0.35);
  ctx.save();
  ctx.globalAlpha = 0.98 * p;
  rr(48, 38, 1090, 52, 6);
  ctx.fillStyle = "rgba(17, 17, 17, 0.95)";
  ctx.fill();
  ctx.strokeStyle = "#990F3D";
  ctx.lineWidth = 2.2;
  ctx.stroke();

  rr(58, 45, 224, 38, 4);
  ctx.fillStyle = "#FCD0B1";
  ctx.fill();
  ctx.fillStyle = "#111111";
  ctx.font = "900 19px 'Georgia', 'Times New Roman', serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("FINANCIAL TIMES", 170, 65);

  ctx.fillStyle = "#FFF1E5";
  ctx.font = "800 18px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText("QUANTUM BRIEF · EP147 · 中国科大构建可扩展量子中继基本模块入选2026十大科技新闻", 298, 64);
  ctx.restore();
}}

// Iron Rule 16: High-impact 0.08s-1.86s FT Salmon-Pink & Burgundy Broadsheet Opening Hook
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

  rr(-665, -86, 1330, 172, 8);
  ctx.fillStyle = "rgba(255, 241, 229, 0.98)";
  ctx.shadowColor = "rgba(0,0,0,0.44)";
  ctx.shadowBlur = 34;
  ctx.fill();
  ctx.shadowBlur = 0;
  ctx.strokeStyle = "#111111";
  ctx.lineWidth = 4.5;
  ctx.stroke();

  rr(-475, -108, 950, 38, 4);
  ctx.fillStyle = "#990F3D";
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 19px 'Georgia', 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("FT SCIENCE HEADLINE · 入选《科技日报》2026年国内十大科技新闻第2项", 0, -89);

  ctx.fillStyle = "#111111";
  ctx.font = "900 52px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("跨越近 30年 难题 · 量子纠缠寿命 550毫秒 破百公里！", 0, -10);

  ctx.fillStyle = "#990F3D";
  ctx.font = "900 26px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("中国科大潘建伟团队构建可扩展量子中继模块 · 连登《自然》与《科学》", 0, 48);
  ctx.restore();
}}

function drawFtProofCard(img, x, y, w, h, tag, caption, p, tLocal) {{
  ctx.save();
  ctx.globalAlpha = p;
  ctx.translate(0, (1 - p) * 24);

  rr(x, y, w, h, 8);
  ctx.fillStyle = "#FFF9F5";
  ctx.shadowColor = "rgba(17, 17, 17, 0.16)";
  ctx.shadowBlur = 22;
  ctx.fill();
  ctx.shadowBlur = 0;
  ctx.strokeStyle = "#111111";
  ctx.lineWidth = 2.8;
  ctx.stroke();

  rr(x, y, w, 50, 8);
  ctx.fillStyle = "#111111";
  ctx.fill();
  ctx.fillRect(x, y + 25, w, 25);

  rr(x + 14, y + 10, 178, 30, 4);
  ctx.fillStyle = "#990F3D";
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 15px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(tag, x + 103, y + 25);

  ctx.fillStyle = "#FFF1E5";
  ctx.font = "800 17px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText(caption, x + 204, y + 25);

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
  drawFtSalmonBg();
  const lt = t - t0;
  const p1 = easeOut(lt / 0.28);

  ctx.save();
  ctx.globalAlpha = p1;
  ctx.fillStyle = "#990F3D";
  ctx.font = "900 21px 'Georgia', serif";
  ctx.textAlign = "left";
  ctx.fillText("QUANTUM MEMORY BREAKTHROUGH · 纠缠寿命 550ms 首次超越纠缠建立所需 450ms", 64, 136);
  ctx.fillStyle = "#111111";
  ctx.font = "900 43px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("以前讯号还没连上就消散 · 如今纠缠寿命一举跑赢建立时间！", 64, 190);
  ctx.restore();

  drawFtProofCard(IMG_CAS, 64, 218, 860, 464, "中国科学院官方网站", "中科院官网报道：中国科大首次构建可扩展量子中继基本模块，纠缠寿命达550毫秒", p1, lt);

  const p2 = easeOut((lt - 0.12) / 0.28);
  ctx.save();
  ctx.globalAlpha = p2;
  rr(952, 218, 514, 464, 8);
  ctx.fillStyle = "#FFF9F5";
  ctx.fill();
  ctx.strokeStyle = "#111111";
  ctx.lineWidth = 3.2;
  ctx.stroke();

  ctx.fillStyle = "#57534E";
  ctx.font = "800 21px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText("长寿命囚禁离子量子存储器实测纠缠寿命", 984, 270);

  ctx.fillStyle = "#990F3D";
  ctx.font = "900 66px 'Georgia', 'PingFang SC', serif";
  ctx.fillText("550 毫秒", 982, 354);
  ctx.fillStyle = "#111111";
  ctx.font = "900 25px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("显著超越纠缠建立所需的 450 毫秒生死线", 984, 406);

  rr(984, 436, 450, 50, 6);
  ctx.fillStyle = "#111111";
  ctx.fill();
  ctx.fillStyle = "#FCD0B1";
  ctx.font = "900 21px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("跨越困扰量子领域近 30 年的核心技术鸿沟", 1209, 461);

  ctx.fillStyle = "#1C1917";
  ctx.font = "700 20px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText("● 传统痛点：光纤损耗致远距离纠缠在建立前退相干", 984, 536);
  ctx.fillText("● 核心跨越：寿命 550ms > 建立 450ms，可分级拼接扩展", 984, 580);
  ctx.fillText("● 权威背书：2月连登《自然》Nature 与《科学》Science", 984, 624);
  ctx.restore();

  cutoutPipHole();
}}

function drawTalk2bBoard(t, t0) {{
  drawFtSalmonBg();
  const lt = t - t0;
  const p1 = easeOut(lt / 0.28);

  ctx.save();
  ctx.globalAlpha = p1;
  ctx.fillStyle = "#111111";
  ctx.font = "900 21px 'Georgia', serif";
  ctx.textAlign = "left";
  ctx.fillText("2026 TOP 10 DOMESTIC SCIENCE & TECH NEWS #2 · 科技日报权威揭晓", 64, 136);
  ctx.fillStyle = "#990F3D";
  ctx.font = "900 43px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("入选 2026国内十大科技新闻 · 器件无关量子密钥破 100公里！", 64, 190);
  ctx.restore();

  drawFtProofCard(IMG_STDAILY, 64, 218, 860, 464, "《科技日报》十大新闻", "科技日报12月25日官方解读：可扩展量子中继基本模块成功构建位列十大科技新闻第2项", p1, lt);

  const p2 = easeOut((lt - 0.12) / 0.28);
  ctx.save();
  ctx.globalAlpha = p2;
  rr(952, 218, 514, 220, 8);
  ctx.fillStyle = "#990F3D";
  ctx.fill();

  ctx.fillStyle = "#FCD0B1";
  ctx.font = "900 21px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("器件无关量子密钥分发（DI-QKD）", 982, 262);
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 54px 'Georgia', 'PingFang SC', serif";
  ctx.fillText("突破 100 公里", 982, 342);
  ctx.fillStyle = "#FEF08A";
  ctx.font = "900 20px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("较国际此前最好水平大幅提升 2 个数量级以上", 982, 400);

  rr(952, 456, 514, 226, 8);
  ctx.fillStyle = "#111111";
  ctx.fill();

  ctx.fillStyle = "#FCD0B1";
  ctx.font = "900 21px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("国际顶级学术期刊双连发（2026年2月）", 982, 500);
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 46px 'Georgia', 'PingFang SC', serif";
  ctx.fillText("Nature + Science", 982, 582);
  ctx.fillStyle = "#FCA5A5";
  ctx.font = "800 19px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("远距离城际量子通信与分布式量子计算迈出关键一步", 982, 640);
  ctx.restore();

  cutoutPipHole();
}}

function drawCinemaOverlay(t, t0, badge, headline) {{
  const p = easeOut((t - t0) / 0.32);
  ctx.save();
  ctx.globalAlpha = p;

  rr(52, 100, 1450, 114, 8);
  ctx.fillStyle = "rgba(17, 17, 17, 0.94)";
  ctx.fill();
  ctx.strokeStyle = "#FCD0B1";
  ctx.lineWidth = 2.8;
  ctx.stroke();

  ctx.fillStyle = "#990F3D";
  ctx.fillRect(52, 100, 16, 114);

  ctx.fillStyle = "#FCD0B1";
  ctx.font = "900 19px 'Georgia', 'PingFang SC', serif";
  ctx.textAlign = "left";
  ctx.fillText(badge, 88, 136);

  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 31px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText(headline, 88, 184);
  ctx.restore();
}}

function drawSaveChecklistBoard(t, t0) {{
  drawFtSalmonBg();
  const lt = t - t0;
  const p = easeOut(lt / 0.28);

  ctx.save();
  ctx.globalAlpha = p;
  rr(64, 116, 1792, 738, 10);
  ctx.fillStyle = "#FFF9F5";
  ctx.shadowColor = "rgba(17,17,17,0.18)";
  ctx.shadowBlur = 28;
  ctx.fill();
  ctx.shadowBlur = 0;
  ctx.strokeStyle = "#111111";
  ctx.lineWidth = 3.2;
  ctx.stroke();

  rr(64, 116, 1792, 94, 10);
  ctx.fillStyle = "#111111";
  ctx.fill();
  ctx.fillRect(64, 180, 1792, 30);

  rr(98, 138, 326, 48, 6);
  ctx.fillStyle = "#990F3D";
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 21px 'Georgia', 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("★ FT 量子通信硬核清单", 261, 162);

  ctx.fillStyle = "#FCD0B1";
  ctx.font = "900 35px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText("一张图看懂中国科大“可扩展量子中继模块” · 3 大世界级跨越", 448, 163);

  const items = [
    ["01 · 寿命超建立", "量子纠缠寿命达 550毫秒 > 建立时间 450毫秒", "首次让纠缠“存得比建得久”，攻克困扰全球量子学界近30年的瓶颈"],
    ["02 · 突破 100公里", "器件无关量子密钥分发传输距离跃升 2个数量级", "即使设备存在不完美，依然可由量子物理定律保障百公里级密钥安全"],
    ["03 · 顶刊双连发", "连登《自然》与《科学》 · 入选2026国内十大科技新闻", "潘建伟院士团队拼齐可扩展基本模块，为城际与广域量子互联网奠基"]
  ];

  items.forEach((it, idx) => {{
    const ip = easeOut((lt - idx * 0.10) / 0.28);
    const cy = 234 + idx * 156;
    ctx.save();
    ctx.globalAlpha = p * ip;
    rr(98, cy, 1004, 136, 8);
    ctx.fillStyle = idx === 0 ? "#FFF1E5" : "#FFFFFF";
    ctx.fill();
    ctx.strokeStyle = idx === 0 ? "#990F3D" : "#D6D3D1";
    ctx.lineWidth = 2.4;
    ctx.stroke();

    rr(120, cy + 20, 214, 38, 4);
    ctx.fillStyle = idx === 0 ? "#990F3D" : "#111111";
    ctx.fill();
    ctx.fillStyle = "#FFFFFF";
    ctx.font = "900 18px -apple-system, 'PingFang SC', sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(it[0], 227, cy + 39);

    ctx.fillStyle = "#111111";
    ctx.font = "900 26px -apple-system, 'PingFang SC', sans-serif";
    ctx.textAlign = "left";
    ctx.fillText(it[1], 348, cy + 39);

    ctx.fillStyle = "#44403C";
    ctx.font = "700 20px -apple-system, 'PingFang SC', sans-serif";
    ctx.fillText(it[2], 122, cy + 96);
    ctx.restore();
  }});

  drawFtProofCard(IMG_XINHUA, 1128, 234, 694, 448, "新华网权威报道", "新华网官方通报：我国首次实现可扩展量子中继与百公里器件无关量子密钥分发", easeOut((lt - 0.16) / 0.28), lt);

  rr(98, 718, 1724, 96, 8);
  ctx.fillStyle = "#990F3D";
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 29px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("前沿科技结论：从 550毫秒 纠缠存储到 100公里 密钥分发，远距离可扩展量子网络正加速照进现实！", 960, 766);
  ctx.restore();
}}

function drawBinaryVoteCTA(t, t0) {{
  const p = easeOut((t - t0) / 0.35);
  ctx.save();
  ctx.globalAlpha = p;

  rr(56, 300, 464, 294, 10);
  ctx.fillStyle = "rgba(17, 17, 17, 0.95)";
  ctx.fill();
  ctx.strokeStyle = "#FCD0B1";
  ctx.lineWidth = 4.2;
  ctx.stroke();

  rr(88, 330, 240, 42, 6);
  ctx.fillStyle = "#990F3D";
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 22px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("跨城量子互联派", 208, 351);

  ctx.textAlign = "left";
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 33px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("期待跨城高速互联", 88, 424);
  ctx.fillStyle = "#FCD0B1";
  ctx.font = "900 58px 'Georgia', 'PingFang SC', serif";
  ctx.fillText("评论区选 1", 88, 508);

  rr(1400, 300, 464, 294, 10);
  ctx.fillStyle = "rgba(255, 241, 229, 0.97)";
  ctx.fill();
  ctx.strokeStyle = "#111111";
  ctx.lineWidth = 4.2;
  ctx.stroke();

  rr(1432, 330, 240, 42, 6);
  ctx.fillStyle = "#111111";
  ctx.fill();
  ctx.fillStyle = "#FCD0B1";
  ctx.font = "900 22px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("精密科研测量派", 1552, 351);

  ctx.textAlign = "left";
  ctx.fillStyle = "#111111";
  ctx.font = "900 33px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("期待精密科研测量", 1432, 424);
  ctx.fillStyle = "#990F3D";
  ctx.font = "900 58px 'Georgia', 'PingFang SC', serif";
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
  ctx.fillStyle = "rgba(17, 17, 17, 0.95)";
  ctx.fill();
  ctx.strokeStyle = "#FCD0B1";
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
    drawCinemaOverlay(t, S.cinema_m1[0], "SCALABLE QUANTUM REPEATER MODULE · 中国科大潘建伟院士团队重大突破", "长寿命囚禁离子量子存储器将纠缠寿命推至 550毫秒 · 显著超越 450毫秒 建立门槛！");
  }} else if (t >= S.cinema_m2[0] && t < S.cinema_m2[1]) {{
    drawCinemaOverlay(t, S.cinema_m2[0], "100KM DEVICE-INDEPENDENT QKD · 连登《自然》Nature 与《科学》Science", "首次将器件无关量子密钥分发传输距离突破 100公里 · 较此前国际水平跃升两个数量级！");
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
  new Promise(r => {{ if (IMG_CAS.complete) r(); else {{ IMG_CAS.onload = r; IMG_CAS.onerror = r; }} }}),
  new Promise(r => {{ if (IMG_XINHUA.complete) r(); else {{ IMG_XINHUA.onload = r; IMG_XINHUA.onerror = r; }} }}),
  new Promise(r => {{ if (IMG_STDAILY.complete) r(); else {{ IMG_STDAILY.onload = r; IMG_STDAILY.onerror = r; }} }}),
]).then(() => {{ window.__ready = true; }});
</script>
</body>
</html>
"""

html_path = EP / "overlay/ep147_editorial.html"
html_path.write_text(HTML, encoding="utf-8")
out_mov = EP / "overlay/ep147_editorial_rgba.mov"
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
