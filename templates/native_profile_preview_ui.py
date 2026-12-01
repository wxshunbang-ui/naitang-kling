"""Pixel-authentic native iOS Douyin & Xiaohongshu personal profile HTML renderers.
Zero emojis — 100% crisp monochrome SVG vector icons & real app typography/layout matching live K60 screenshots."""


SVG_WIFI = '<svg width="16" height="12" viewBox="0 0 16 12" fill="currentColor"><path d="M8 9.6a1.4 1.4 0 100 2.8 1.4 1.4 0 000-2.8zm-3.6-2a5.2 5.2 0 017.2 0l1.2-1.3a7 7 0 00-9.6 0l1.2 1.3zm-2.8-2.9a9.2 9.2 0 0112.8 0L15.6 3.4a11 11 0 00-15.2 0l1.2 1.3z"/></svg>'
SVG_BATT = '<svg width="25" height="12" viewBox="0 0 25 12" fill="none"><rect x="0.6" y="0.6" width="21" height="10.8" rx="2.8" stroke="currentColor" stroke-width="1.2" opacity="0.55"/><rect x="2.2" y="2.2" width="17.8" height="7.6" rx="1.4" fill="currentColor"/><path d="M23 4v4a1.8 1.8 0 000-4z" fill="currentColor" opacity="0.5"/></svg>'
SVG_SIG = '<svg width="16" height="11" viewBox="0 0 16 11" fill="currentColor"><rect x="0" y="7" width="2.6" height="4" rx="0.8"/><rect x="4.2" y="5" width="2.6" height="6" rx="0.8"/><rect x="8.4" y="2.6" width="2.6" height="8.4" rx="0.8"/><rect x="12.6" y="0" width="2.6" height="11" rx="0.8"/></svg>'

SVG_BACK = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 18l-6-6 6-6"/></svg>'
SVG_SEARCH_W = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.1" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.8-3.8"/></svg>'
SVG_SEARCH_G = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#666" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.8-3.8"/></svg>'
SVG_MORE_W = '<svg width="18" height="18" viewBox="0 0 24 24" fill="#fff"><circle cx="5" cy="12" r="1.8"/><circle cx="12" cy="12" r="1.8"/><circle cx="19" cy="12" r="1.8"/></svg>'
SVG_SHARE_W = '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 5l5 5-5 5"/><path d="M20 10H11a7 7 0 00-7 7v2"/></svg>'
SVG_MENU_W = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'
SVG_QR = '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><path d="M14 14h3v3h-3zM18 18h3v3h-3zM18 14h3M14 18v3"/></svg>'
SVG_FEMALE = '<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="#ff4d79" stroke-width="2.5" stroke-linecap="round"><circle cx="12" cy="9" r="5.5"/><path d="M12 14.5V21M9 18.5h6"/></svg>'
SVG_VERIFY_BLUE = '<svg width="14" height="14" viewBox="0 0 24 24" fill="#1890ff"><circle cx="12" cy="12" r="10"/><path d="M8 12.3l2.6 2.6L16.4 9" fill="none" stroke="#fff" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/></svg>'

SVG_BAG_DARK = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#161823" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M6 7h12l1 13H5L6 7z"/><path d="M9 7a3 3 0 016 0"/></svg>'
SVG_GROUP_DARK = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#161823" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="8.5" r="3.2"/><path d="M3.5 19a5.5 5.5 0 0111 0"/><circle cx="16.8" cy="9.5" r="2.5"/><path d="M15.5 19a4.5 4.5 0 015.5-4.3"/></svg>'
SVG_BAG_W = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="rgba(255,255,255,0.9)" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M6 7h12l1 13H5L6 7z"/><path d="M9 7a3 3 0 016 0"/></svg>'
SVG_GROUP_W = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="rgba(255,255,255,0.9)" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="8.5" r="3.2"/><path d="M3.5 19a5.5 5.5 0 0111 0"/><circle cx="16.8" cy="9.5" r="2.5"/><path d="M15.5 19a4.5 4.5 0 015.5-4.3"/></svg>'
SVG_LOCK = '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#8b8e99" stroke-width="2"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 018 0v4"/></svg>'
SVG_MSG_W = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 11.5a8.4 8.4 0 01-9 8.4 8.7 8.7 0 01-4-.9L3 20.5l1.6-4.5A8.3 8.3 0 013 11.5a8.5 8.5 0 0118 0z"/></svg>'


def build_douyin_profile_html(avatar_uri: str, banner_uri: str, covers: list[dict]) -> str:
    cards_html = ""
    for c in covers:
        pin = f'<div class="pin-tag">{c["pin"]}</div>' if c.get("pin") else ""
        cards_html += f"""
        <div class="grid-item">
          <img src="{c['uri']}" />
          {pin}
          <div class="like-bar">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2"><path d="M12 20.8l-1.4-1.3C5.5 15 2.2 12 2.2 8.4 2.2 5.4 4.5 3.1 7.5 3.1c1.7 0 3.3.8 4.5 2.1 1.2-1.3 2.8-2.1 4.5-2.1 3 0 5.3 2.3 5.3 5.3 0 3.6-3.3 6.6-8.4 11.1L12 20.8z"/></svg>
            <span>{c['likes']}</span>
          </div>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<style>
  * {{ box-sizing:border-box; margin:0; padding:0; -webkit-font-smoothing:antialiased; }}
  html, body {{
    width:430px; background:#ffffff; color:#161823;
    font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","SF Pro Text","Helvetica Neue",sans-serif;
  }}
  .phone {{ width:430px; background:#fff; position:relative; overflow:hidden; }}
  .banner {{
    height:224px; position:relative;
    background: url('{banner_uri}') center center / cover no-repeat;
  }}
  .banner::after {{
    content:""; position:absolute; inset:0;
    background: linear-gradient(180deg, rgba(0,0,0,0.34) 0%, rgba(0,0,0,0.10) 40%, rgba(0,0,0,0.68) 100%);
  }}
  .status {{
    position:relative; z-index:3; height:44px; padding:12px 26px 0;
    display:flex; justify-content:space-between; align-items:center;
    color:#fff; font-size:15px; font-weight:600; letter-spacing:-0.2px;
  }}
  .status-r {{ display:flex; align-items:center; gap:6px; }}
  .top-icons {{
    position:relative; z-index:3; padding:4px 16px;
    display:flex; justify-content:space-between; align-items:center;
  }}
  .icon-cir {{
    width:34px; height:34px; border-radius:50%; background:rgba(0,0,0,0.38);
    color:#fff; display:inline-flex; align-items:center; justify-content:center;
    backdrop-filter:blur(8px);
  }}
  .hero-row {{
    position:absolute; left:16px; right:16px; bottom:24px; z-index:5;
    display:flex; align-items:center; gap:14px;
  }}
  .avatar {{
    width:90px; height:90px; border-radius:50%; border:2.5px solid #fff;
    object-fit:cover; box-shadow:0 4px 14px rgba(0,0,0,0.28); background:#222; flex-shrink:0;
  }}
  .name-box {{ color:#fff; text-shadow:0 1px 6px rgba(0,0,0,0.55); }}
  .name-box h1 {{ font-size:21px; font-weight:600; letter-spacing:0.2px; line-height:1.25; }}
  .dy-id {{
    font-size:12px; color:rgba(255,255,255,0.82); margin-top:6px;
    display:flex; align-items:center; gap:5px; text-shadow:none;
  }}

  .body-card {{
    position:relative; z-index:6; background:#fff; border-radius:14px 14px 0 0;
    margin-top:-14px; padding:18px 16px 0;
  }}
  .stats {{ display:flex; gap:24px; align-items:baseline; margin-bottom:12px; }}
  .stats div b {{ font-size:18px; font-weight:700; color:#161823; font-variant-numeric:tabular-nums; }}
  .stats div span {{ font-size:13px; color:#777986; margin-left:3px; }}

  .verify-line {{
    display:flex; align-items:center; gap:5px; font-size:13px; color:#161823;
    font-weight:500; margin-bottom:9px;
  }}

  .bio {{ font-size:14px; line-height:1.58; color:#161823; font-weight:400; }}

  .tags {{ display:flex; flex-wrap:wrap; gap:6px; margin-top:10px; }}
  .tag {{
    font-size:12px; font-weight:400; padding:3px 8px; border-radius:4px;
    background:#f3f3f5; color:#575a65; display:inline-flex; align-items:center; gap:3px;
  }}

  .commerce-row {{
    display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-top:14px;
  }}
  .c-box {{
    background:#f7f7f9; border-radius:8px;
    padding:9px 11px; display:flex; align-items:center; gap:9px;
  }}
  .c-ico {{
    width:32px; height:32px; border-radius:6px; background:#fff;
    display:flex; align-items:center; justify-content:center; flex-shrink:0;
  }}
  .c-txt b {{ display:block; font-size:13px; font-weight:600; color:#161823; }}
  .c-txt span {{ display:block; font-size:11px; color:#8b8e99; margin-top:1px; }}

  .btn-row {{ display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-top:14px; }}
  .btn-follow {{
    height:36px; border-radius:6px; background:#fe2c55; color:#fff;
    font-size:14.5px; font-weight:600; display:flex; align-items:center; justify-content:center;
  }}
  .btn-msg {{
    height:36px; border-radius:6px; background:#f2f2f4; color:#161823;
    font-size:14.5px; font-weight:500; display:flex; align-items:center; justify-content:center;
  }}

  .tabs {{
    display:flex; justify-content:space-around; border-bottom:0.5px solid #e8e8ec;
    margin-top:14px;
  }}
  .tab {{
    padding:11px 4px; font-size:15px; font-weight:500; color:#777986; position:relative;
    display:inline-flex; align-items:center; gap:3px;
  }}
  .tab.active {{ color:#161823; font-weight:600; }}
  .tab.active::after {{
    content:""; position:absolute; left:-4px; right:-4px; bottom:0; height:2px;
    background:#161823; border-radius:1px;
  }}

  .grid {{
    display:grid; grid-template-columns:repeat(3, 1fr); gap:1.5px; background:#fff;
  }}
  .grid-item {{
    position:relative; aspect-ratio:3/4; overflow:hidden; background:#111;
  }}
  .grid-item img {{ width:100%; height:100%; object-fit:cover; display:block; }}
  .pin-tag {{
    position:absolute; left:6px; top:6px; background:#face15; color:#161823;
    font-size:10.5px; font-weight:600; padding:1.5px 5px; border-radius:3px;
  }}
  .like-bar {{
    position:absolute; left:6px; bottom:5px; display:flex; align-items:center; gap:3px;
    color:#fff; font-size:12px; font-weight:600; font-variant-numeric:tabular-nums;
    text-shadow:0 1px 3px rgba(0,0,0,0.8);
  }}

  .bottom-nav {{
    height:50px; border-top:0.5px solid #e8e8ec; background:#fff;
    display:flex; justify-content:space-around; align-items:center;
    font-size:15px; font-weight:500; color:#777986;
  }}
  .bottom-nav .me {{ color:#161823; font-weight:600; }}
  .plus-btn {{
    width:38px; height:28px; border-radius:8px; border:2px solid #161823; color:#161823;
    display:flex; align-items:center; justify-content:center; font-size:20px; font-weight:500; line-height:1;
  }}
  .home-ind {{
    height:20px; background:#fff; display:flex; align-items:center; justify-content:center;
  }}
  .home-ind span {{ width:134px; height:4.5px; border-radius:99px; background:#161823; }}
</style></head>
<body>
  <div class="phone">
    <div class="banner">
      <div class="status">
        <span>19:42</span>
        <div class="status-r">{SVG_SIG}{SVG_WIFI}{SVG_BATT}</div>
      </div>
      <div class="top-icons">
        <span class="icon-cir">{SVG_BACK}</span>
        <div style="display:flex;gap:8px;"><span class="icon-cir">{SVG_SEARCH_W}</span><span class="icon-cir">{SVG_MORE_W}</span></div>
      </div>
      <div class="hero-row">
        <img class="avatar" src="{avatar_uri}" />
        <div class="name-box">
          <h1>奶糖拆生意</h1>
          <div class="dy-id">抖音号：naitang_biz {SVG_QR}</div>
        </div>
      </div>
    </div>

    <div class="body-card">
      <div class="stats">
        <div><b>18.6万</b><span>获赞</span></div>
        <div><b>12</b><span>关注</span></div>
        <div><b>3.2万</b><span>粉丝</span></div>
      </div>

      <div class="verify-line">{SVG_VERIFY_BLUE}<span>抖音财经优质创作者</span></div>

      <div class="bio">
        商业世界很热闹，奶糖陪你安安静静算真账<br/>
        每期1分钟，扒开一门热门生意的成本与分钱逻辑<br/>
        不吹风口不贩卖焦虑，只信常识与公开实锤数据<br/>
        这门生意，奶糖陪你看懂了｜有拿不准的项目，评论区点菜
      </div>

      <div class="tags">
        <span class="tag">{SVG_FEMALE}</span>
        <span class="tag">IP属地：江苏</span>
        <span class="tag">合作上星图</span>
      </div>

      <div class="commerce-row">
        <div class="c-box">
          <div class="c-ico">{SVG_BAG_DARK}</div>
          <div class="c-txt"><b>商品橱窗</b><span>26件好物</span></div>
        </div>
        <div class="c-box">
          <div class="c-ico">{SVG_GROUP_DARK}</div>
          <div class="c-txt"><b>粉丝群</b><span>奶糖算账交流群</span></div>
        </div>
      </div>

      <div class="btn-row">
        <div class="btn-follow">+ 关注</div>
        <div class="btn-msg">私信</div>
      </div>

      <div class="tabs">
        <div class="tab active">作品 6 <span style="font-size:10px;">▾</span></div>
        <div class="tab">推荐</div>
        <div class="tab">合集 2</div>
        <div class="tab">喜欢 {SVG_LOCK}</div>
      </div>
    </div>

    <div class="grid">
      {cards_html}
    </div>

    <div class="bottom-nav">
      <span>首页</span><span>朋友</span><div class="plus-btn">+</div><span>消息</span><span class="me">我</span>
    </div>
    <div class="home-ind"><span></span></div>
  </div>
</body></html>"""


def build_xhs_profile_html(avatar_uri: str, banner_uri: str, covers: list[dict]) -> str:
    notes_html = ""
    for c in covers[:4]:
        pin = '<span class="x-pin">置顶</span>' if c.get("pin") else ""
        notes_html += f"""
        <div class="note-card">
          <div class="note-cover">
            <img src="{c['uri']}" />
            {pin}
            <div class="play-ico">
              <svg width="9" height="9" viewBox="0 0 12 12" fill="#fff"><path d="M3 2l7 4-7 4V2z"/></svg>
            </div>
          </div>
          <div class="note-body">
            <div class="note-title">{c['xhs_title']}</div>
            <div class="note-foot">
              <div class="author"><img src="{avatar_uri}" /><span>奶糖拆生意</span></div>
              <div class="likes">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#666" stroke-width="1.9"><path d="M12 20.5l-1.4-1.3C5.6 14.8 2.4 11.9 2.4 8.4 2.4 5.5 4.6 3.3 7.5 3.3c1.6 0 3.2.8 4.5 2 1.3-1.2 2.9-2 4.5-2 2.9 0 5.1 2.2 5.1 5.1 0 3.5-3.2 6.4-8.2 10.8L12 20.5z"/></svg>
                <span>{c['xhs_likes']}</span>
              </div>
            </div>
          </div>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<style>
  * {{ box-sizing:border-box; margin:0; padding:0; -webkit-font-smoothing:antialiased; }}
  html, body {{
    width:430px; background:#f5f5f7; color:#222;
    font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","SF Pro Text","Helvetica Neue",sans-serif;
  }}
  .phone {{ width:430px; background:#f5f5f7; overflow:hidden; }}
  .header {{
    position:relative; padding:12px 18px 24px; color:#fff;
    background: url('{banner_uri}') center center / cover no-repeat;
  }}
  .header::before {{
    content:""; position:absolute; inset:0;
    background: linear-gradient(180deg, rgba(18,16,18,0.52) 0%, rgba(22,18,18,0.72) 52%, rgba(24,20,20,0.92) 100%);
  }}
  .header > * {{ position:relative; z-index:2; }}
  .status {{
    height:32px; padding:0 8px; display:flex; justify-content:space-between; align-items:center;
    font-size:15px; font-weight:600; letter-spacing:-0.2px;
  }}
  .status-r {{ display:flex; align-items:center; gap:6px; }}
  .nav-top {{
    height:38px; display:flex; justify-content:space-between; align-items:center;
    margin-bottom:10px;
  }}
  .nav-r {{ display:flex; align-items:center; gap:16px; }}
  .user-row {{ display:flex; align-items:center; gap:15px; }}
  .avatar {{
    width:84px; height:84px; border-radius:50%; border:2px solid rgba(255,255,255,0.92);
    object-fit:cover; box-shadow:0 4px 14px rgba(0,0,0,0.32); flex-shrink:0;
  }}
  .u-info h1 {{ font-size:20px; font-weight:600; letter-spacing:0.2px; }}
  .xhs-id {{
    font-size:11.5px; color:rgba(255,255,255,0.68); margin-top:5px;
    display:flex; align-items:center; gap:5px;
  }}
  .ip-pill {{
    display:inline-block; margin-top:5px; font-size:10.5px; color:rgba(255,255,255,0.75);
    background:rgba(255,255,255,0.13); padding:1.5px 7px; border-radius:99px;
  }}

  .bio {{
    margin-top:14px; font-size:13.5px; line-height:1.58; color:rgba(255,255,255,0.94); font-weight:400;
  }}
  .chips {{ display:flex; gap:6px; margin-top:10px; flex-wrap:wrap; align-items:center; }}
  .chip {{
    font-size:11px; background:rgba(255,255,255,0.13); color:rgba(255,255,255,0.88);
    padding:3px 9px; border-radius:999px; display:inline-flex; align-items:center; gap:3px;
  }}

  .stat-act {{
    margin-top:16px; display:flex; justify-content:space-between; align-items:center;
  }}
  .nums {{ display:flex; gap:20px; }}
  .nums div b {{ display:block; font-size:15.5px; font-weight:600; text-align:center; font-variant-numeric:tabular-nums; }}
  .nums div span {{ font-size:11px; color:rgba(255,255,255,0.72); }}
  .acts {{ display:flex; gap:8px; align-items:center; }}
  .btn-red {{
    background:#ff2442; color:#fff; font-size:13.5px; font-weight:600;
    padding:6.5px 24px; border-radius:999px;
  }}
  .btn-glass {{
    background:rgba(255,255,255,0.14); border:1px solid rgba(255,255,255,0.38);
    color:#fff; width:38px; height:32px; border-radius:999px;
    display:flex; align-items:center; justify-content:center;
  }}

  .shop-bar {{
    margin-top:15px; display:grid; grid-template-columns:1fr 1fr; gap:8px;
  }}
  .s-card {{
    background:rgba(255,255,255,0.10); border-radius:10px; padding:9px 12px;
  }}
  .s-card-top {{ display:flex; align-items:center; gap:6px; font-size:12.5px; font-weight:600; color:#fff; }}
  .s-card span {{ display:block; font-size:11px; color:rgba(255,255,255,0.65); margin-top:3px; }}

  .content-sheet {{
    background:#f5f5f7; border-radius:14px 14px 0 0; margin-top:-12px; position:relative; z-index:3;
  }}
  .tabs {{
    background:#fff; border-radius:14px 14px 0 0; display:flex; justify-content:space-between; align-items:center;
    padding:11px 18px; border-bottom:0.5px solid #ebebeb;
  }}
  .tabs-c {{ display:flex; gap:30px; font-size:14.5px; color:#888; font-weight:500; margin-left:96px; }}
  .tabs-c .active {{
    color:#222; font-weight:600; position:relative;
  }}
  .tabs-c .active::after {{
    content:""; position:absolute; left:3px; right:3px; bottom:-11px; height:2.5px;
    background:#ff2442; border-radius:2px;
  }}

  .waterfall {{
    padding:6px; display:grid; grid-template-columns:1fr 1fr; gap:6px;
  }}
  .note-card {{
    background:#fff; border-radius:8px; overflow:hidden;
  }}
  .note-cover {{ position:relative; aspect-ratio:3/4; background:#111; }}
  .note-cover img {{ width:100%; height:100%; object-fit:cover; display:block; }}
  .x-pin {{
    position:absolute; left:7px; top:7px; background:#ff2442; color:#fff;
    font-size:10px; font-weight:600; padding:1.5px 6px; border-radius:99px;
  }}
  .play-ico {{
    position:absolute; right:8px; top:8px; width:20px; height:20px; border-radius:50%;
    background:rgba(0,0,0,0.42); display:flex; align-items:center; justify-content:center;
  }}
  .note-body {{ padding:8px 9px 10px; }}
  .note-title {{
    font-size:13px; font-weight:500; color:#222; line-height:1.4;
    display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden;
  }}
  .note-foot {{
    margin-top:8px; display:flex; justify-content:space-between; align-items:center;
    font-size:11.5px; color:#666;
  }}
  .author {{ display:flex; align-items:center; gap:5px; }}
  .author img {{ width:17px; height:17px; border-radius:50%; object-fit:cover; }}
  .likes {{ display:flex; align-items:center; gap:3px; font-variant-numeric:tabular-nums; }}

  .bottom-nav {{
    height:48px; background:#fff; border-top:0.5px solid #ebebeb;
    display:flex; justify-content:space-around; align-items:center;
    font-size:15px; font-weight:500; color:#888;
  }}
  .bottom-nav .me {{ color:#222; font-weight:600; }}
  .x-plus {{
    width:40px; height:29px; border-radius:8px; background:#ff2442; color:#fff;
    display:flex; align-items:center; justify-content:center; font-size:21px; font-weight:500; line-height:1;
  }}
  .home-ind {{
    height:18px; background:#fff; display:flex; align-items:center; justify-content:center;
  }}
  .home-ind span {{ width:134px; height:4.5px; border-radius:99px; background:#222; }}
</style></head>
<body>
  <div class="phone">
    <div class="header">
      <div class="status">
        <span>19:42</span>
        <div class="status-r">{SVG_SIG}{SVG_WIFI}{SVG_BATT}</div>
      </div>
      <div class="nav-top">
        {SVG_BACK}
        <div class="nav-r">{SVG_SHARE_W}{SVG_MORE_W}</div>
      </div>
      <div class="user-row">
        <img class="avatar" src="{avatar_uri}" />
        <div class="u-info">
          <h1>奶糖拆生意</h1>
          <div class="xhs-id">小红书号：naitang_biz {SVG_QR}</div>
          <div class="ip-pill">IP属地：江苏</div>
        </div>
      </div>
      <div class="bio">
        商业世界很热闹，奶糖陪你安安静静算真账<br/>
        每期1分钟，扒开一门热门生意的成本与分钱逻辑<br/>
        不吹风口不贩卖焦虑，只信常识与公开实锤数据<br/>
        这门生意，奶糖陪你看懂了｜有拿不准的项目，评论区点菜
      </div>
      <div class="chips">
        <span class="chip">{SVG_FEMALE}</span>
        <span class="chip">商业财经博主</span>
        <span class="chip">江苏无锡</span>
      </div>
      <div class="stat-act">
        <div class="nums">
          <div><b>16</b><span>关注</span></div>
          <div><b>2.8万</b><span>粉丝</span></div>
          <div><b>14.2万</b><span>获赞与收藏</span></div>
        </div>
        <div class="acts">
          <div class="btn-red">关注</div>
          <div class="btn-glass">{SVG_MSG_W}</div>
        </div>
      </div>
      <div class="shop-bar">
        <div class="s-card">
          <div class="s-card-top">{SVG_BAG_W}<span>橱窗</span></div>
          <span>精选质感好物 · 26件商品</span>
        </div>
        <div class="s-card">
          <div class="s-card-top">{SVG_GROUP_W}<span>群聊</span></div>
          <span>奶糖算账内参群（2）</span>
        </div>
      </div>
    </div>

    <div class="content-sheet">
      <div class="tabs">
        <div class="tabs-c"><span class="active">笔记</span><span>收藏</span><span>赞过</span></div>
        {SVG_SEARCH_G}
      </div>
      <div class="waterfall">
        {notes_html}
      </div>
    </div>

    <div class="bottom-nav">
      <span>首页</span><span>市集</span><div class="x-plus">+</div><span>消息</span><span class="me">我</span>
    </div>
    <div class="home-ind"><span></span></div>
  </div>
</body></html>"""
