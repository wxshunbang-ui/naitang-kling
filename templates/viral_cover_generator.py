#!/usr/bin/env python3
"""
Generate the polished 《奶糖拆生意》 Episode 1 Viral Cover Pack & Dual-Platform (Douyin + Xiaohongshu)
Homepage Simulations modeled on 《奶盐和朋友》 + Boss's canonical 「奶糖波浪版 / 丸子头版」 warm study aesthetic.
"""
import shutil
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

PROJ = (Path.cwd())
KIT = PROJ / "publish_kit"
ART = (Path.cwd())
ASSETS = (Path.cwd())

CHROME_EXE = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

BANNER_SRC = ART / "naitang_business_banner_16x9_refined_1795852456428.jpg"
if BANNER_SRC.exists():
    shutil.copy2(BANNER_SRC, KIT / "02_主页背景头图_暖金算账书房_16x9.jpg")

WAVY_MASTER = ASSETS / "奶糖波浪版.jpg"
UPDO_MASTER = ASSETS / "奶糖丸子头版.jpg"
shutil.copy2(WAVY_MASTER, KIT / "cutouts/master_wavy.jpg")
shutil.copy2(UPDO_MASTER, KIT / "cutouts/master_updo.jpg")

av_studio = KIT / "01A_头像_奶糖波浪书房版_1080x1080.jpg"
wavy_im = Image.open(WAVY_MASTER).convert("RGB")
wavy_im.crop((960 - 440, 475 - 440, 960 + 440, 475 + 440)).resize((1080, 1080), Image.Resampling.LANCZOS).save(av_studio, quality=96)


BRUSH_SVG = """
<svg viewBox="0 0 900 160" preserveAspectRatio="none" style="position:absolute;inset:-10px -18px;width:calc(100% + 36px);height:calc(100% + 20px);z-index:-1;filter:drop-shadow(0 12px 22px rgba(0,0,0,0.85));">
  <path d="M18,20 C190,8 430,13 878,12 C892,28 886,54 894,82 C882,114 890,138 872,147 C620,155 260,149 14,145 C4,118 12,92 6,62 C14,40 8,28 18,20 Z" fill="rgba(10,11,16,0.95)" stroke="rgba(255,214,110,0.28)" stroke-width="2.2"/>
</svg>
"""


def build_cover_3x4_html(cfg: dict) -> str:
    """Build a 1080x1440 (3:4) Naiyan-style viral cover HTML with zero badge/watermark overlap."""
    mode = cfg["mode"]  # "collage" or "study"
    bg_uri = cfg["bg_uri"]
    person_uri = cfg.get("person_uri", "")
    pol1 = cfg.get("pol1", "")
    pol2 = cfg.get("pol2", "")
    pill = cfg["pill"]
    line1 = cfg["line1_html"]
    line2 = cfg["line2_html"]
    subline = cfg.get("subline", "")
    show_qmark = cfg.get("qmark", False)
    show_stamp = cfg.get("stamp", "")
    float_stat = cfg.get("float_stat", "")

    pol_html = ""
    if pol1:
        pol_html += f"""
        <div class="pol pol-l">
          <div class="pin"></div>
          <img src="{pol1}" />
          <div class="cap">{cfg.get('pol1_cap', '📍无锡万象城实拍')}</div>
        </div>
        """
    if pol2:
        pol_html += f"""
        <div class="pol pol-r">
          <div class="pin"></div>
          <img src="{pol2}" />
          <div class="cap">{cfg.get('pol2_cap', '📍首日狂卖5.8万个')}</div>
        </div>
        """

    # Place ?? cleanly away from top-right watermark and away from top-left 置顶 zone
    q_cls = "qmark q-left" if pol2 else "qmark q-right"
    qmark_html = f'<div class="{q_cls}">??</div>' if show_qmark else ""
    stamp_html = f'<div class="stamp">{show_stamp}</div>' if show_stamp else ""
    stat_html = f'<div class="float-stat">{float_stat}</div>' if float_stat else ""

    if mode == "study":
        # Frame the 16:9 warm dual-lamp study room so BOTH warm lamps & Naitang's shoulders show richly!
        hero_css = f"""
        .bg-blur {{
          position:absolute; inset:0;
          background: url('{bg_uri}') center center / cover no-repeat;
          filter: blur(26px) brightness(0.45) saturate(1.15);
          transform: scale(1.08);
        }}
        .bg {{
          position:absolute; left:-270px; top:0; width:1620px; height:911px;
          background: url('{bg_uri}') center top / 100% 100% no-repeat;
          z-index:2;
        }}
        .person-wrap {{ display:none; }}
        .grad {{
          position:absolute; inset:0; z-index:5;
          background: linear-gradient(180deg,
            rgba(14,10,8,0.16) 0%,
            rgba(14,10,8,0.0) 36%,
            rgba(14,11,10,0.58) 54%,
            rgba(10,9,12,0.95) 66%,
            #08080c 100%);
        }}
        """
    else:
        bg_style = cfg.get("bg_css") or f"url('{bg_uri}') center 24% / cover no-repeat"
        hero_css = f"""
        .bg-blur {{ display:none; }}
        .bg {{
          position:absolute; inset:0;
          background: {bg_style};
          filter: brightness(0.48) contrast(1.14) saturate(1.20);
          transform: scale(1.04);
        }}
        .glow {{
          position:absolute; width:860px; height:860px; left:50%; top:12%;
          transform:translateX(-50%); z-index:2;
          background: radial-gradient(circle, rgba(255,192,98,0.38) 0%, rgba(235,64,76,0.16) 44%, transparent 70%);
          pointer-events:none;
        }}
        .person-wrap {{
          position:absolute; left:50%; top:72px; width:1280px; height:960px;
          transform:translateX(-50%);
          display:flex; justify-content:center; align-items:flex-start;
          z-index:4;
        }}
        .person-wrap img {{
          width:1370px; height:auto; object-fit:contain;
          filter: drop-shadow(0 18px 36px rgba(0,0,0,0.78));
        }}
        .grad {{
          position:absolute; inset:0; z-index:5;
          background: linear-gradient(180deg,
            rgba(8,9,14,0.28) 0%,
            rgba(8,9,14,0.02) 38%,
            rgba(9,10,16,0.72) 59%,
            rgba(8,9,14,0.96) 76%,
            #07080d 100%);
        }}
        """

    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<style>
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  html, body {{
    width:1080px; height:1440px; overflow:hidden;
    font-family:"PingFang SC","Hiragino Sans GB","Heiti SC",sans-serif;
    background:#08080c;
  }}
  .canvas {{ position:relative; width:1080px; height:1440px; overflow:hidden; }}
  {hero_css}
  .pol {{
    position:absolute; z-index:3; background:#fffdf8; padding:11px 11px 38px;
    border-radius:7px; box-shadow:0 18px 38px rgba(0,0,0,0.72);
  }}
  .pol img {{ width:100%; height:100%; object-fit:cover; display:block; border-radius:3px; }}
  .pol .cap {{
    position:absolute; bottom:8px; left:10px; right:10px;
    font-size:19.5px; font-weight:800; color:#1f2329; text-align:center;
  }}
  .pol .pin {{
    position:absolute; top:-13px; left:50%; transform:translateX(-50%);
    width:27px; height:27px; border-radius:50%;
    background:radial-gradient(circle at 35% 35%, #ff7b7b, #c81e1e 72%);
    box-shadow:0 4px 8px rgba(0,0,0,0.5);
  }}
  /* Leave top-left 0..135px free for Douyin/XHS native 置顶 badge! */
  .pol-l {{ width:292px; height:228px; left:34px; top:148px; transform:rotate(-7.5deg); }}
  .pol-r {{ width:282px; height:220px; right:34px; top:154px; transform:rotate(7.5deg); }}

  .qmark {{
    position:absolute; z-index:6;
    font-size:104px; font-weight:900; font-style:italic;
    color:#ffe23b; -webkit-text-stroke:6px #111;
    text-shadow:0 10px 24px rgba(0,0,0,0.8);
  }}
  .q-right {{ right:58px; top:165px; transform:rotate(11deg); }}
  .q-left {{ left:54px; top:415px; transform:rotate(-10deg); }}

  .stamp {{
    position:absolute; right:46px; top:432px; z-index:7;
    padding:9px 22px; border:5.5px solid #ff3b47; border-radius:14px;
    color:#ff3b47; font-size:42px; font-weight:900; letter-spacing:2px;
    background:rgba(20,6,10,0.82);
    box-shadow:0 0 26px rgba(255,59,71,0.42);
    transform:rotate(-10deg);
  }}
  .float-stat {{
    position:absolute; left:44px; top:168px; z-index:7;
    background:rgba(15,16,22,0.84); border:2px solid rgba(255,216,110,0.55);
    color:#ffd86e; font-size:32px; font-weight:900; padding:10px 22px;
    border-radius:14px; box-shadow:0 12px 26px rgba(0,0,0,0.65);
    transform:rotate(-5deg);
  }}
  .brand-wm {{
    position:absolute; right:40px; top:42px; z-index:8; text-align:right;
  }}
  .brand-wm .t1 {{ font-size:31px; font-weight:900; color:#fff; text-shadow:0 3px 12px rgba(0,0,0,0.9); }}
  .brand-wm .t2 {{ font-size:19px; font-weight:700; color:#ffd66b; text-shadow:0 2px 8px rgba(0,0,0,0.9); margin-top:2px; }}

  /* Safe above bottom 135px so Douyin grid heart count never touches text */
  .title-zone {{
    position:absolute; left:38px; right:38px; bottom:138px; z-index:9;
    display:flex; flex-direction:column; align-items:center; text-align:center;
  }}
  .pill {{
    display:inline-block;
    background:linear-gradient(90deg, #ffe23b, #ffc400);
    color:#121318; font-size:39px; font-weight:900;
    padding:10px 32px; border-radius:14px;
    transform:skewX(-7deg);
    box-shadow:0 10px 24px rgba(0,0,0,0.7);
    margin-bottom:18px; letter-spacing:1px;
  }}
  .brush-box {{
    position:relative; padding:22px 32px 26px; width:100%;
    transform:skewX(-5deg);
  }}
  .line1 {{
    font-size:82px; font-weight:900; line-height:1.15; color:#ffffff;
    text-shadow:0 6px 0 #000, 0 10px 24px rgba(0,0,0,0.92);
    letter-spacing:1px; white-space:nowrap;
  }}
  .line2 {{
    font-size:92px; font-weight:900; line-height:1.16; color:#ffe23b;
    text-shadow:0 7px 0 #000, 0 12px 26px rgba(0,0,0,0.95);
    margin-top:8px; letter-spacing:1.5px; white-space:nowrap;
  }}
  .yl {{ color:#ffe23b; }}
  .rd {{ color:#ff3648; }}
  .em {{ color:#38f2af; }}
  .subline {{
    margin-top:20px;
    background:rgba(255,255,255,0.11);
    border:1.5px solid rgba(255,216,115,0.48);
    backdrop-filter:blur(8px);
    color:#f7f2e6; font-size:32px; font-weight:800;
    padding:9px 28px; border-radius:999px; letter-spacing:0.8px;
  }}
</style></head>
<body>
  <div class="canvas">
    <div class="bg-blur"></div>
    <div class="bg"></div>
    <div class="glow"></div>
    {pol_html}
    <div class="person-wrap"><img src="{person_uri}" /></div>
    <div class="grad"></div>
    {stat_html}
    {qmark_html}
    {stamp_html}
    <div class="brand-wm">
      <div class="t1">奶糖拆生意</div>
      <div class="t2">只用真数据 · 只算真账</div>
    </div>
    <div class="title-zone">
      <div class="pill">{pill}</div>
      <div class="brush-box">
        {BRUSH_SVG}
        <div class="line1">{line1}</div>
        <div class="line2">{line2}</div>
      </div>
      {f'<div class="subline">{subline}</div>' if subline else ''}
    </div>
  </div>
</body></html>"""


def build_cover_16x9_html(wuxi1: str, wuxi2: str, person_uri: str, study_bg: str) -> str:
    """Build 1920x1080 horizontal viral cover with balanced right-side hero portrait."""
    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<style>
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  html, body {{
    width:1920px; height:1080px; overflow:hidden;
    font-family:"PingFang SC","Hiragino Sans GB","Heiti SC",sans-serif;
    background:#0b0c12;
  }}
  .wrap {{ position:relative; width:1920px; height:1080px; overflow:hidden; }}
  .bg-right-study {{
    position:absolute; right:0; top:0; width:1120px; height:1080px;
    background: url('{study_bg}') center center / cover no-repeat;
    filter: blur(32px) brightness(0.58) saturate(1.18);
    transform: scale(1.08);
  }}
  .bg-left {{
    position:absolute; left:0; top:0; width:1260px; height:1080px;
    background: url('{wuxi1}') center center / cover no-repeat;
    filter: brightness(0.32) contrast(1.18) saturate(1.2);
    -webkit-mask-image: linear-gradient(90deg, #000 0%, #000 68%, transparent 100%);
  }}
  .bg-overlay {{
    position:absolute; inset:0;
    background: linear-gradient(90deg,
      rgba(9,10,16,0.90) 0%,
      rgba(11,12,18,0.78) 52%,
      rgba(22,16,12,0.16) 78%,
      rgba(18,13,10,0.28) 100%);
  }}
  .right-glow {{
    position:absolute; right:20px; top:30px; width:920px; height:920px;
    background: radial-gradient(circle, rgba(255,198,116,0.34) 0%, transparent 68%);
  }}
  .person {{
    position:absolute; right:-250px; bottom:-12px; width:1760px; z-index:4;
  }}
  .person img {{
    width:100%; height:auto; display:block;
    filter: drop-shadow(-18px 14px 36px rgba(0,0,0,0.82));
  }}
  .pol-row {{
    position:absolute; left:78px; top:62px; display:flex; gap:26px; z-index:5;
  }}
  .pol {{
    width:296px; height:218px; background:#fffdf9; padding:10px 10px 35px;
    border-radius:7px; box-shadow:0 16px 34px rgba(0,0,0,0.72); position:relative;
  }}
  .pol img {{ width:100%; height:100%; object-fit:cover; border-radius:3px; }}
  .pol span {{
    position:absolute; bottom:7px; left:0; right:0; text-align:center;
    font-size:18.5px; font-weight:800; color:#1c1f24;
  }}
  .left-copy {{
    position:absolute; left:74px; top:322px; width:1060px; z-index:6;
  }}
  .pill {{
    display:inline-block; background:linear-gradient(90deg,#ffe23b,#ffc400);
    color:#111; font-size:42px; font-weight:900; padding:10px 34px;
    border-radius:14px; transform:skewX(-7deg); margin-bottom:24px;
    box-shadow:0 10px 24px rgba(0,0,0,0.65);
  }}
  .headline-box {{
    position:relative; padding:26px 36px 30px; transform:skewX(-5deg);
  }}
  .h1 {{
    font-size:96px; font-weight:900; color:#fff; line-height:1.15;
    text-shadow:0 7px 0 #000, 0 12px 28px rgba(0,0,0,0.95);
  }}
  .h2 {{
    font-size:112px; font-weight:900; color:#ffe23b; line-height:1.15; margin-top:10px;
    text-shadow:0 8px 0 #000, 0 14px 30px rgba(0,0,0,0.95);
  }}
  .yl {{ color:#ffe23b; }}
  .rd {{ color:#ff3648; }}
  .tags {{
    margin-top:28px; display:flex; gap:18px; align-items:center;
  }}
  .tag {{
    background:rgba(12,13,18,0.78); border:1.8px solid rgba(255,214,102,0.52);
    color:#fff4dc; font-size:31px; font-weight:800; padding:10px 26px; border-radius:999px;
  }}
  .wm {{
    position:absolute; right:48px; top:38px; z-index:7; text-align:right;
  }}
  .wm b {{ display:block; font-size:35px; color:#fff; text-shadow:0 3px 12px #000; }}
  .wm span {{ font-size:21px; color:#ffd66b; font-weight:700; text-shadow:0 2px 8px #000; }}
</style></head>
<body>
  <div class="wrap">
    <div class="bg-right-study"></div>
    <div class="bg-left"></div>
    <div class="bg-overlay"></div>
    <div class="right-glow"></div>
    <div class="pol-row">
      <div class="pol" style="transform:rotate(-5deg)">
        <img src="{wuxi1}" /><span>📍无锡万象城 · 首日5.8万个堡</span>
      </div>
      <div class="pol" style="transform:rotate(4deg)">
        <img src="{wuxi2}" /><span>📍现场实拍 · 摊前排队长龙</span>
      </div>
    </div>
    <div class="left-copy">
      <div class="pill">🔥 一条拆透 · 汉堡节暴利神话</div>
      <div class="headline-box">
        {BRUSH_SVG}
        <div class="h1">单摊一天卖 <span class="yl">50万</span>？</div>
        <div class="h2"><span class="rd">假的！</span>真账更吓人</div>
      </div>
      <div class="tags">
        <div class="tag">📊 17天狂卖 5,800万</div>
        <div class="tag">💰 主办方抽成 15% 躺赚近 900万</div>
      </div>
    </div>
    <div class="person"><img src="{person_uri}" /></div>
    <div class="wm"><b>奶糖拆生意</b><span>这笔账，奶糖算过。</span></div>
  </div>
</body></html>"""


def main():
    wavy_sticker = (KIT / "cutouts/naitang_wavy_sticker.png").resolve().as_uri()
    wavy_master = (KIT / "cutouts/master_wavy.jpg").resolve().as_uri()
    updo_master = (KIT / "cutouts/master_updo.jpg").resolve().as_uri()
    wuxi_03 = (PROJ / "photos/wuxi_hoch_03.jpg").resolve().as_uri()
    wuxi_07 = (PROJ / "photos/wuxi_hoch_07.jpg").resolve().as_uri()
    wuxi_08 = (PROJ / "photos/wuxi_hoch_08.jpg").resolve().as_uri()

    banner_uri = (KIT / "02_主页背景头图_暖金算账书房_16x9.jpg").resolve().as_uri()
    av_life = KIT / "01B_头像_奶糖松弛感阳光拿铁版_1080x1080.jpg"
    av_uri = (KIT / "01_正式头像_NO01_外滩江风蓝调夜景版_1080x1080.jpg").resolve().as_uri()

    # Reuse Douyin & XHS builders from existing module structure
    from build_biz_publish_kit_ui import build_douyin_profile_html, build_xhs_profile_html

    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=CHROME_EXE, headless=True, args=["--no-sandbox", "--disable-gpu"])
        page = br.new_page(viewport={"width": 1080, "height": 1440}, device_scale_factor=1)
        tmp_html = KIT / "_tmp_render.html"

        # 1. Cover A: Naiyan Wuxi Real-Photo Collage 3:4
        tmp_html.write_text(build_cover_3x4_html({
            "mode": "collage",
            "bg_uri": wuxi_03,
            "person_uri": wavy_sticker,
            "pol1": wuxi_07, "pol1_cap": "📍无锡万象城 · 摊前人挤人",
            "pol2": wuxi_08, "pol2_cap": "📍首日狂卖 5.8 万个堡",
            "qmark": True,
            "stamp": "真账拆解",
            "pill": "🔥 一条拆透 · 汉堡节暴利神话",
            "line1_html": '单摊一天卖<span class="yl">50万</span>？',
            "line2_html": '<span class="rd">假的！</span>真账更吓人',
            "subline": "17天狂揽5800万 · 谁在背后躺赚900万？",
        }), encoding="utf-8")
        page.goto(tmp_html.resolve().as_uri(), wait_until="networkidle")
        cov_a_path = KIT / "03_爆款封面A_奶盐实拍拼贴风_3比4竖版_1080x1440.jpg"
        page.screenshot(path=str(cov_a_path), type="jpeg", quality=95)

        # 2. Cover B: Warm Dual-Lamp Study Original Scene 3:4 (shows BOTH warm lamps!)
        tmp_html.write_text(build_cover_3x4_html({
            "mode": "study",
            "bg_uri": wavy_master,
            "pol1": wuxi_03, "pol1_cap": "📍无锡汉堡节实拍",
            "qmark": True,
            "stamp": "打假算账",
            "pill": "一条算清 · 网红汉堡节真账",
            "line1_html": '一个摊日入<span class="yl">50万</span>？',
            "line2_html": '<span class="rd">假的！</span>拆开底牌看',
            "subline": "首日5.8万个堡 · 主办方抽水15%躺赚！",
        }), encoding="utf-8")
        page.goto(tmp_html.resolve().as_uri(), wait_until="networkidle")
        cov_b_path = KIT / "04_爆款封面B_波浪书房原景风_3比4竖版_1080x1440.jpg"
        page.screenshot(path=str(cov_b_path), type="jpeg", quality=95)

        # 3. Supporting 5 Grid Covers using warm dual-lamp study room (波浪版优先 + 丸子版轮换!)
        sim_defs = [
            {
                "slug": "ep02_milktea",
                "mode": "study", "bg_uri": wavy_master,
                "float_stat": "📉 加盟账单实测",
                "qmark": True,
                "pill": "一条算清 · 县城奶茶店",
                "line1_html": '花<span class="yl">45万</span>加盟奶茶店',
                "line2_html": '多久回本？<span class="rd">扒真账!</span>',
                "subline": "拆完房租人工物料 · 还剩几个子？",
                "pin": "", "likes": "1.1万",
                "xhs_title": "砸45万开一家品牌奶茶店，真实回本周期算给你看！", "xhs_likes": "6,820",
            },
            {
                "slug": "ep03_bidding",
                "mode": "study", "bg_uri": updo_master,
                "float_stat": "📋 评分表潜规则",
                "stamp": "行业内幕",
                "pill": "商业内幕 · 招投标算账",
                "line1_html": '报价<span class="yl">最低</span>就能中标？',
                "line2_html": '不懂规则<span class="rd">白陪跑!</span>',
                "subline": "降价20万只多3分 · 漏两项扣12分",
                "pin": "", "likes": "8,920",
                "xhs_title": "为什么你的报价全场最低却没中标？拆透综合评分法真账", "xhs_likes": "5,410",
            },
            {
                "slug": "ep04_sams",
                "mode": "study", "bg_uri": wavy_master,
                "float_stat": "🛒 拆解3层返点",
                "qmark": True,
                "pill": "一条看懂 · 山姆代购生意",
                "line1_html": '月入<span class="yl">10万</span>的山姆代购',
                "line2_html": '靠什么<span class="em">赚差价</span>？',
                "subline": "原价代购还不收跑腿费？秘密在这",
                "pin": "", "likes": "1.6万",
                "xhs_title": "原价代购还不收跑腿费？一条视频拆穿山姆代购3层利润池", "xhs_likes": "9,150",
            },
            {
                "slug": "ep05_gpu",
                "mode": "study", "bg_uri": updo_master,
                "float_stat": "⚡ 算力折旧真账",
                "stamp": "风口打假",
                "pill": "真账拆解 · AI算力租赁",
                "line1_html": '砸百万买卡<span class="yl">租算力</span>',
                "line2_html": '是<span class="em">暴利</span>还是<span class="rd">接盘</span>？',
                "subline": "算完机房电费与显卡折旧再掏钱！",
                "pin": "", "likes": "7,430",
                "xhs_title": "都在吹躺赚的AI算力租赁，电费折旧算完还剩多少净利？", "xhs_likes": "4,390",
            },
            {
                "slug": "ep06_billiards",
                "mode": "study", "bg_uri": wavy_master,
                "float_stat": "🎱 24h翻台率测算",
                "stamp": "算过才投",
                "pill": "一条拆透 · 无人自助台球",
                "line1_html": '满街开的<span class="yl">无人台球厅</span>',
                "line2_html": '躺赚还是<span class="rd">智商税</span>？',
                "subline": "6张球桌一天开几小时才能保房租？",
                "pin": "", "likes": "9,580",
                "xhs_title": "24小时无人自助台球厅真的能躺赚吗？房租翻台率全算清", "xhs_likes": "7,260",
            },
        ]

        grid_covers = [{
            "uri": cov_a_path.resolve().as_uri(),
            "pin": "置顶",
            "likes": "2.4万",
            "xhs_title": "一个汉堡摊一天卖50万？假的！扒开无锡上海汉堡节真账本",
            "xhs_likes": "1.3万",
        }]
        sim_dir = KIT / "grid_previews"
        sim_dir.mkdir(exist_ok=True)
        for sd in sim_defs:
            tmp_html.write_text(build_cover_3x4_html(sd), encoding="utf-8")
            page.goto(tmp_html.resolve().as_uri(), wait_until="networkidle")
            p_out = sim_dir / f"{sd['slug']}.jpg"
            page.screenshot(path=str(p_out), type="jpeg", quality=92)
            grid_covers.append({
                "uri": p_out.resolve().as_uri(),
                "pin": sd["pin"],
                "likes": sd["likes"],
                "xhs_title": sd["xhs_title"],
                "xhs_likes": sd["xhs_likes"],
            })
        page.close()

        # 4. Cover C: 16:9 Horizontal Viral Cover
        page16 = br.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        tmp_html.write_text(build_cover_16x9_html(wuxi_03, wuxi_07, wavy_sticker, wavy_master), encoding="utf-8")
        page16.goto(tmp_html.resolve().as_uri(), wait_until="networkidle")
        cov_c_path = KIT / "05_爆款封面C_抖音中视频横版_16比9_1920x1080.jpg"
        page16.screenshot(path=str(cov_c_path), type="jpeg", quality=95)
        page16.close()

        # 5. Douyin Full Homepage Simulation
        page_dy = br.new_page(viewport={"width": 430, "height": 1050}, device_scale_factor=3)
        dy_html_path = KIT / "douyin_profile_mockup.html"
        dy_html_path.write_text(build_douyin_profile_html(av_uri, banner_uri, grid_covers), encoding="utf-8")
        page_dy.goto(dy_html_path.resolve().as_uri(), wait_until="networkidle")
        dy_png = KIT / "06_模拟预览_抖音个人主页_奶糖拆生意.png"
        page_dy.screenshot(path=str(dy_png), full_page=True)
        page_dy.close()

        # 6. Xiaohongshu Full Homepage Simulation
        page_xhs = br.new_page(viewport={"width": 430, "height": 1150}, device_scale_factor=3)
        xhs_html_path = KIT / "xhs_profile_mockup.html"
        xhs_html_path.write_text(build_xhs_profile_html(av_uri, banner_uri, grid_covers), encoding="utf-8")
        page_xhs.goto(xhs_html_path.resolve().as_uri(), wait_until="networkidle")
        xhs_png = KIT / "07_模拟预览_小红书个人主页_奶糖拆生意.png"
        page_xhs.screenshot(path=str(xhs_png), full_page=True)
        page_xhs.close()

        tmp_html.unlink(missing_ok=True)
        br.close()
    print("POLISHED PUBLISH KIT GENERATED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
