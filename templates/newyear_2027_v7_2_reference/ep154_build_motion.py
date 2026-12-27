#!/usr/bin/env python3
"""
EP154 Editorial RGBA Motion Overlay Builder — Style 2 VOGUE Royal Amethyst-Purple (#1E0A3C) & Champagne-Gold (#FDE68A) / Emerald-Helix (#34D399) Luxury Edition!
Topic: 最高质量二倍体人类基因组序列构建完成（首次端到端无缝拼齐父母双方两套染色体、新增超9亿个DNA碱基对、完整度提升15%、测序成本从当年50亿美元降至约5000美元），入选《科技日报》2026年国际十大科技新闻！
100% Instant-Locked Numbers (ZERO 0-roll!), r=158.5 Physical Cutout PIP (opaque #000000 destination-out!), 100% Verbatim Locked Subtitles (Iron Rule 53 zero '总裁们！')!
"""
import base64
import json
import re
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

EP = Path("/Users/jiangshun/Desktop/claude/agy/zongcai-nio-ip/ep154_first_diploid_human_genome_hg002")
(EP / "overlay").mkdir(parents=True, exist_ok=True)
SEG_META = json.loads((EP / "audio/segments_meta.json").read_text(encoding="utf-8"))
LOCKED = json.loads((EP / "audio/vo_words_locked.json").read_text(encoding="utf-8"))
DUR = float(SEG_META["duration"])
FPS = 30
TOTAL_FRAMES = int(round(DUR * FPS))

SHOT_CAS = EP / "assets/crop_cas_top10_genome.png"
SHOT_NIST = EP / "assets/crop_nist_giab.png"
SHOT_T2T = EP / "assets/crop_nhgri_t2t.png"

SEGMENTS = {s["name"]: [s["t0"], s["t1"]] for s in SEG_META["segments"]}

CLAUSE_PAIRS = [
    ("把两套完整序列端到端无缝拼齐，", "把两套完整序列端到端无缝拼齐"),
    ("人类生命图谱迎来重大跨越！", "人类生命图谱迎来重大跨越"),
    ("过去只能拼出混合单套草图，", "过去只能拼出混合单套草图"),
    ("如今首次实现双套无缝还原！", "如今首次实现双套无缝还原"),
    ("这项重塑精准医疗的底层进展，", "这项重塑精准医疗的底层进展"),
    ("刚登上今年国际十大科技榜单！", "刚登上今年国际十大科技榜单"),
    ("根据《科技日报》揭晓的2026年国际十大科技新闻", "根据科技日报揭晓的二零二六年国际十大科技新闻"),
    ("及权威期刊《细胞》发布，", "及权威期刊细胞发布"),
    ("端粒到端粒联盟成功构建最高质量二倍体人类基因组！", "端粒到端粒联盟成功构建最高质量二倍体人类基因组"),
    ("团队基于真实人体细胞样本，首次将父母双方", "团队基于真实人体细胞样本首次将父母双方"),
    ("两套染色体端到端完整拼通，", "两套染色体端到端完整拼通"),
    ("一举新增超过 9亿个 此前遗漏的脱氧核糖核酸碱基对！", "一举新增超过九亿个此前遗漏的脱氧核糖核酸碱基对"),
    ("完整度提升 15% 并精准覆盖性染色体与复杂疾病关联区，", "完整度提升百分之十五并精准覆盖性染色体与复杂疾病关联区"),
    ("同时全基因组测序成本已从当年 50亿美元", "同时全基因组测序成本已从当年五十亿美元"),
    ("大幅降至约 5000美元！", "大幅降至约五千美元"),
    ("从耗时十几年拼接半幅草图到双套精准读取，", "从耗时十几年拼接半幅草图到双套精准读取"),
    ("人类生命图谱终于看清全貌！", "人类生命图谱终于看清全貌"),
    ("这项生命科学跨越你更关注精准健康检测选1，", "这项生命科学跨越你更关注精准健康检测选一"),
    ("还是前沿生物科研选2！", "还是前沿生物科研选二"),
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
const IMG_NIST = new Image(); IMG_NIST.src = "{b64_img(SHOT_NIST)}";
const IMG_T2T = new Image(); IMG_T2T.src = "{b64_img(SHOT_T2T)}";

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

function drawVogueAmethystBg() {{
  const g = ctx.createLinearGradient(0, 0, 1920, 1080);
  g.addColorStop(0, "#15072C");
  g.addColorStop(0.50, "#230D47");
  g.addColorStop(1, "#120624");
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 1920, 1080);

  ctx.save();
  const rg = ctx.createRadialGradient(540, 360, 40, 540, 360, 680);
  rg.addColorStop(0, "rgba(52, 211, 153, 0.14)");
  rg.addColorStop(1, "rgba(52, 211, 153, 0.0)");
  ctx.fillStyle = rg;
  ctx.fillRect(0, 0, 1920, 1080);

  ctx.strokeStyle = "rgba(253, 230, 138, 0.45)";
  ctx.lineWidth = 2.2;
  ctx.strokeRect(22, 22, 1876, 1036);
  ctx.strokeStyle = "rgba(52, 211, 153, 0.20)";
  ctx.lineWidth = 1.0;
  ctx.strokeRect(32, 32, 1856, 1016);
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
  ctx.strokeStyle = "#FDE68A";
  ctx.lineWidth = 5.0;
  ctx.stroke();

  ctx.beginPath();
  ctx.arc(cx, cy, r + 11, 0, Math.PI * 2);
  ctx.strokeStyle = "#34D399";
  ctx.lineWidth = 2.0;
  ctx.stroke();

  rr(cx - 166, cy + r + 20, 332, 38, 19);
  ctx.fillStyle = "#230D47";
  ctx.fill();
  ctx.strokeStyle = "#FDE68A";
  ctx.lineWidth = 1.8;
  ctx.stroke();
  ctx.fillStyle = "#FDE68A";
  ctx.font = "900 17px 'Didot', 'Georgia', -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("VOGUE · 晨光热气球山谷露台", cx, cy + r + 39);
  ctx.restore();
}}

function drawTopBanner(t) {{
  const p = easeOut(t / 0.35);
  ctx.save();
  ctx.globalAlpha = 0.98 * p;
  rr(48, 38, 1100, 52, 8);
  ctx.fillStyle = "rgba(21, 7, 44, 0.94)";
  ctx.fill();
  ctx.strokeStyle = "#FDE68A";
  ctx.lineWidth = 2.0;
  ctx.stroke();

  rr(58, 45, 146, 38, 5);
  ctx.fillStyle = "#FDE68A";
  ctx.fill();
  ctx.fillStyle = "#15072C";
  ctx.font = "900 25px 'Didot', 'Bodoni MT', 'Georgia', serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("VOGUE", 131, 65);

  ctx.fillStyle = "#F3E8FF";
  ctx.font = "800 18px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText("LIFE GENOMICS · EP154 · 最高质量二倍体人类基因组构建完成入选2026国际十大科技新闻", 220, 64);
  ctx.restore();
}}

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

  rr(-665, -86, 1330, 172, 14);
  ctx.fillStyle = "rgba(21, 7, 44, 0.95)";
  ctx.shadowColor = "rgba(0,0,0,0.48)";
  ctx.shadowBlur = 36;
  ctx.fill();
  ctx.shadowBlur = 0;
  ctx.strokeStyle = "#34D399";
  ctx.lineWidth = 4.2;
  ctx.stroke();

  rr(-465, -108, 930, 38, 19);
  ctx.fillStyle = "#FDE68A";
  ctx.fill();
  ctx.fillStyle = "#15072C";
  ctx.font = "900 19px 'Georgia', -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("VOGUE SCIENCE · 入选《科技日报》2026年国际十大科技新闻 × Cell顶刊", 0, -89);

  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 52px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("首次拼齐父母双套染色体 · 新增超 9亿 碱基对！", 0, -10);

  ctx.fillStyle = "#34D399";
  ctx.font = "900 26px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("最高质量二倍体人类基因组问世 × 全测序成本从 50亿美元 降至约 5000美元", 0, 48);
  ctx.restore();
}}

function drawVogueProofCard(img, x, y, w, h, tag, caption, p, tLocal) {{
  ctx.save();
  ctx.globalAlpha = p;
  ctx.translate(0, (1 - p) * 24);

  rr(x, y, w, h, 10);
  ctx.fillStyle = "#FFFFFF";
  ctx.shadowColor = "rgba(0, 0, 0, 0.36)";
  ctx.shadowBlur = 24;
  ctx.fill();
  ctx.shadowBlur = 0;
  ctx.strokeStyle = "#FDE68A";
  ctx.lineWidth = 2.8;
  ctx.stroke();

  rr(x, y, w, 50, 10);
  ctx.fillStyle = "#230D47";
  ctx.fill();
  ctx.fillRect(x, y + 25, w, 25);

  rr(x + 14, y + 10, 196, 30, 15);
  ctx.fillStyle = "#34D399";
  ctx.fill();
  ctx.fillStyle = "#15072C";
  ctx.font = "900 15px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(tag, x + 112, y + 25);

  ctx.fillStyle = "#F8FAFC";
  ctx.font = "800 17px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText(caption, x + 224, y + 25);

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
  drawVogueAmethystBg();
  const lt = t - t0;
  const p1 = easeOut(lt / 0.28);

  ctx.save();
  ctx.globalAlpha = p1;
  ctx.fillStyle = "#FDE68A";
  ctx.font = "900 21px 'Didot', 'Helvetica Neue', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText("COMPLETE DIPLOID HUMAN GENOME (T2T-HG002) · 攻克父母双套染色体无缝重建", 64, 136);
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 43px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("告别单套混合草图 · 首次端到端无缝还原父母双套基因！", 64, 190);
  ctx.restore();

  drawVogueProofCard(IMG_NIST, 64, 218, 860, 464, "NIST GIAB 官方基准", "NIST Genome in a Bottle 官方通报：T2T-HG002完整二倍体基因组端到端参考基准正式发布", p1, lt);

  const p2 = easeOut((lt - 0.12) / 0.28);
  ctx.save();
  ctx.globalAlpha = p2;
  rr(952, 218, 514, 464, 12);
  ctx.fillStyle = "#2E1259";
  ctx.fill();
  ctx.strokeStyle = "#34D399";
  ctx.lineWidth = 3.0;
  ctx.stroke();

  ctx.fillStyle = "#E9D5FF";
  ctx.font = "800 21px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText("补全此前版本遗漏的复杂DNA序列", 984, 270);

  ctx.fillStyle = "#FDE68A";
  ctx.font = "900 60px 'Helvetica Neue', 'PingFang SC', sans-serif";
  ctx.fillText("+9 亿碱基对", 982, 352);
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 24px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("基因组完整度较此前提升约 15%", 984, 404);

  rr(984, 434, 450, 50, 8);
  ctx.fillStyle = "#34D399";
  ctx.fill();
  ctx.fillStyle = "#15072C";
  ctx.font = "900 21px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("约 6.0 Gb 双套基因组 · 准确率达 99.4%", 1209, 459);

  ctx.fillStyle = "#E2E8F0";
  ctx.font = "700 20px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText("● 传统局限：2022版仅完成单倍体特殊细胞系拼装", 984, 536);
  ctx.fillText("● 本次跨越：真实人体双套染色体各自端到端打通", 984, 580);
  ctx.fillText("● 关键覆盖：补齐X/Y性染色体及癌症神经疾病复杂区", 984, 624);
  ctx.restore();

  cutoutPipHole();
}}

function drawTalk2bBoard(t, t0) {{
  drawVogueAmethystBg();
  const lt = t - t0;
  const p1 = easeOut(lt / 0.28);

  ctx.save();
  ctx.globalAlpha = p1;
  ctx.fillStyle = "#34D399";
  ctx.font = "900 21px 'Helvetica Neue', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText("CELL FLAGSHIP PAPERS & 2026 TOP 10 TECH · 《细胞》系列论文 × 2026国际十大科技新闻", 64, 136);
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 43px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("重磅入选 2026国际十大科技新闻 · 精准医疗迈入双套时代！", 64, 190);
  ctx.restore();

  drawVogueProofCard(IMG_CAS, 64, 218, 860, 464, "中科院转载十大新闻", "《科技日报》2026年国际十大科技新闻：最高质量二倍体人类基因组序列构建完成", p1, lt);

  const p2 = easeOut((lt - 0.12) / 0.28);
  ctx.save();
  ctx.globalAlpha = p2;
  rr(952, 218, 514, 220, 12);
  ctx.fillStyle = "#059669";
  ctx.fill();

  ctx.fillStyle = "#ECFDF5";
  ctx.font = "900 21px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("个人全基因组长读长测序成本骤降", 982, 262);
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 54px 'Helvetica Neue', 'PingFang SC', sans-serif";
  ctx.fillText("约 5000 美元", 982, 344);
  ctx.fillStyle = "#FEF08A";
  ctx.font = "900 20px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("对比当年人类基因组计划约 50亿美元 直降百万倍", 982, 400);

  rr(952, 456, 514, 226, 12);
  ctx.fillStyle = "#2E1259";
  ctx.fill();
  ctx.strokeStyle = "#FDE68A";
  ctx.lineWidth = 2.5;
  ctx.stroke();

  ctx.fillStyle = "#E9D5FF";
  ctx.font = "900 21px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("T2T 端粒到端粒联盟 Q100 精度标准", 982, 500);
  ctx.fillStyle = "#FDE68A";
  ctx.font = "900 46px 'Helvetica Neue', 'PingFang SC', sans-serif";
  ctx.fillText("双套无缝还原", 982, 582);
  ctx.fillStyle = "#F8FAFC";
  ctx.font = "800 19px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("显著缩小罕见遗传病临床确诊缺口", 982, 640);
  ctx.restore();

  cutoutPipHole();
}}

function drawCinemaOverlay(t, t0, badge, headline) {{
  const p = easeOut((t - t0) / 0.32);
  ctx.save();
  ctx.globalAlpha = p;

  rr(52, 100, 1460, 114, 10);
  ctx.fillStyle = "rgba(21, 7, 44, 0.94)";
  ctx.fill();
  ctx.strokeStyle = "#FDE68A";
  ctx.lineWidth = 2.8;
  ctx.stroke();

  ctx.fillStyle = "#34D399";
  ctx.fillRect(52, 100, 16, 114);

  ctx.fillStyle = "#FDE68A";
  ctx.font = "900 19px 'Didot', 'Georgia', 'PingFang SC', serif";
  ctx.textAlign = "left";
  ctx.fillText(badge, 88, 136);

  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 31px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText(headline, 88, 184);
  ctx.restore();
}}

function drawSaveChecklistBoard(t, t0) {{
  drawVogueAmethystBg();
  const lt = t - t0;
  const p = easeOut(lt / 0.28);

  ctx.save();
  ctx.globalAlpha = p;
  rr(64, 116, 1792, 738, 12);
  ctx.fillStyle = "#230D47";
  ctx.shadowColor = "rgba(0,0,0,0.36)";
  ctx.shadowBlur = 28;
  ctx.fill();
  ctx.shadowBlur = 0;
  ctx.strokeStyle = "#FDE68A";
  ctx.lineWidth = 3.0;
  ctx.stroke();

  rr(64, 116, 1792, 94, 12);
  ctx.fillStyle = "#15072C";
  ctx.fill();

  rr(98, 138, 326, 48, 24);
  ctx.fillStyle = "#FDE68A";
  ctx.fill();
  ctx.fillStyle = "#15072C";
  ctx.font = "900 21px 'Georgia', 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("★ VOGUE 基因科技清单", 261, 162);

  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 35px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "left";
  ctx.fillText("一张图看懂“最高质量二倍体人类基因组” · 3 大里程碑跨越", 448, 163);

  const items = [
    ["01 · 双套完整拼通", "首次端到端无缝重建真实人体细胞父母双套染色体", "攻克两套高度相似染色体的拆分与完整组装难题，告别单倍体嵌合草图"],
    ["02 · 新增超 9亿 碱基", "补全约 15% 复杂遗漏序列 · 完整覆盖X/Y性染色体", "打通着丝粒、核糖体阵列及与癌症、神经疾病密切相关的复杂结构变异区"],
    ["03 · 成本降至 $5000", "从当年约 50亿美元 骤降至约 5000美元 · 加速临床普及", "发表于顶刊《细胞》，大幅缩小罕见遗传病诊断缺口并赋能个体精准健康"]
  ];

  items.forEach((it, idx) => {{
    const ip = easeOut((lt - idx * 0.10) / 0.28);
    const cy = 234 + idx * 156;
    ctx.save();
    ctx.globalAlpha = p * ip;
    rr(98, cy, 1004, 136, 10);
    ctx.fillStyle = idx === 0 ? "#331466" : "#2A1053";
    ctx.fill();
    ctx.strokeStyle = idx === 0 ? "#34D399" : "rgba(253, 230, 138, 0.35)";
    ctx.lineWidth = 2.4;
    ctx.stroke();

    rr(120, cy + 20, 214, 38, 6);
    ctx.fillStyle = idx === 0 ? "#34D399" : "#FDE68A";
    ctx.fill();
    ctx.fillStyle = "#15072C";
    ctx.font = "900 18px -apple-system, 'PingFang SC', sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(it[0], 227, cy + 39);

    ctx.fillStyle = "#FFFFFF";
    ctx.font = "900 26px -apple-system, 'PingFang SC', sans-serif";
    ctx.textAlign = "left";
    ctx.fillText(it[1], 348, cy + 39);

    ctx.fillStyle = "#E9D5FF";
    ctx.font = "700 20px -apple-system, 'PingFang SC', sans-serif";
    ctx.fillText(it[2], 122, cy + 96);
    ctx.restore();
  }});

  drawVogueProofCard(IMG_T2T, 1128, 234, 694, 448, "T2T-HG002 官方仓库", "Telomere-to-Telomere Consortium：HG002完整二倍体人类基因组开源基准", easeOut((lt - 0.16) / 0.28), lt);

  rr(98, 718, 1724, 96, 10);
  ctx.fillStyle = "#059669";
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 29px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("生命科学结论：从单套草图跨越至父母双套无缝基因组，人类精准医疗与罕见病筛查正式迈入全图谱时代！", 960, 766);
  ctx.restore();
}}

function drawBinaryVoteCTA(t, t0) {{
  const p = easeOut((t - t0) / 0.35);
  ctx.save();
  ctx.globalAlpha = p;

  rr(56, 300, 464, 294, 12);
  ctx.fillStyle = "rgba(21, 7, 44, 0.95)";
  ctx.fill();
  ctx.strokeStyle = "#34D399";
  ctx.lineWidth = 4.2;
  ctx.stroke();

  rr(88, 330, 240, 42, 8);
  ctx.fillStyle = "#34D399";
  ctx.fill();
  ctx.fillStyle = "#15072C";
  ctx.font = "900 22px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("遗传病早筛派", 208, 351);

  ctx.textAlign = "left";
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 33px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("更关注遗传病早筛", 88, 424);
  ctx.fillStyle = "#34D399";
  ctx.font = "900 58px 'Georgia', 'PingFang SC', serif";
  ctx.fillText("评论区选 1", 88, 508);

  rr(1400, 300, 464, 294, 12);
  ctx.fillStyle = "rgba(35, 13, 71, 0.96)";
  ctx.fill();
  ctx.strokeStyle = "#FDE68A";
  ctx.lineWidth = 4.2;
  ctx.stroke();

  rr(1432, 330, 240, 42, 8);
  ctx.fillStyle = "#FDE68A";
  ctx.fill();
  ctx.fillStyle = "#15072C";
  ctx.font = "900 22px -apple-system, 'PingFang SC', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("专属健康管理派", 1552, 351);

  ctx.textAlign = "left";
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "900 33px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText("更关注专属健康管理", 1432, 424);
  ctx.fillStyle = "#FDE68A";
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

  rr(bx, by, bw, 76, 10);
  ctx.fillStyle = "rgba(21, 7, 44, 0.95)";
  ctx.fill();
  ctx.strokeStyle = "#FDE68A";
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
    drawCinemaOverlay(t, S.cinema_m1[0], "COMPLETE DIPLOID HUMAN GENOME · 2026国际十大科技新闻 × Cell顶刊", "端粒到端粒（T2T）联盟首次完整构建真实人体双套染色体参考基因组！");
  }} else if (t >= S.cinema_m2[0] && t < S.cinema_m2[1]) {{
    drawCinemaOverlay(t, S.cinema_m2[0], "+900 MILLION BASE PAIRS · 补全 15% 复杂遗漏区域", "一举新增超 9亿个 DNA碱基对 · 精准打通性染色体与重大疾病复杂关联区！");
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
  new Promise(r => {{ if (IMG_NIST.complete) r(); else {{ IMG_NIST.onload = r; IMG_NIST.onerror = r; }} }}),
  new Promise(r => {{ if (IMG_T2T.complete) r(); else {{ IMG_T2T.onload = r; IMG_T2T.onerror = r; }} }}),
]).then(() => {{ window.__ready = true; }});
</script>
</body>
</html>
"""

html_path = EP / "overlay/ep154_editorial.html"
html_path.write_text(HTML, encoding="utf-8")
out_mov = EP / "overlay/ep154_editorial_rgba.mov"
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
