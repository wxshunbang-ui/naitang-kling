# naitang-kling（奶糖可灵商业版 v4.2.0）

面向 **Google Antigravity (`agy`) / Claude Code (`claude`) / Claude Desktop / OpenAI Codex (`codex`)** 的多脑协同商业与前沿科技短视频全链路工业母机技能包。

覆盖：**权威真账核查与物理算术拆解 → 固定双母版首帧（波浪版 / 丸子头版）→ Google Flow `Veo 3.1 - Quality` 1080p 默片喜剧 + 新闻实拍 + HTML5 矢量动效混合引擎 → Gemini `Leda` 微台湾腔配音 → `faster-whisper` 词级 ASR 毫秒对轴与合成前字幕硬拦截门禁 → 可灵 VIP 1080p 双重防大嘴数字人 → `chrome_devtools` MCP / `peekaboo` v4 / `jeniuscodexcomputeruse` 三级桌面与网页操控 → 4 核并行去 AI 味母带合成与黄金前 10 秒逐句音字终检 → 双造型强反差爆款封面与《广告法》零极限词硬门禁 → 微信视频号原生 `4:3` 防裁切分享卡 → 抖音 / 小红书 / 微信视频号三端极速合规防搬运发布**。

---

## v4.2.0 核心升级亮点

1. **三级 Computer Use 与浏览器极速操控体系**：
   - 用户点名 `computeruse` / `computer_use` 时，第一优先调用 `jeniuscodexcomputeruse`（`/jeniuscomputeruse`）驱动独立终端会话内的 OpenAI 原生 `native_computer`；
   - 日常网页读写、1080p `<video>` 直链秒下、创作者后台填表与抓包核验默认优先 **`chrome_devtools` MCP**（毫秒级响应）；
   - macOS 原生文件选择框配合 **`peekaboo` v4**（`peekaboo press cmd+shift+g --foreground` 标准流，1.5 秒精准上传）。
2. **Google Flow `Veo 3.1 - Quality` 小电影混合大片规范**：
   - 含精准中文文字（如车牌、场站招牌）的首帧采用 `nano-pro`（`≤ 2` 张去水印参考图防超时），视频采用 `Veo 3.1 - Quality` + `--scale 1080p` 零积分升清；
   - **闭嘴默片喜剧铁律**：Veo 镜头内人物全程闭嘴演肢体反差喜剧，后期叠 `Leda` 微台湾腔画外音吐槽 + 可灵书房数字人分段接力，彻底杜绝口型穿帮。
3. **双造型强反差爆款封面生成器（`templates/dual_contrast_cover_generator.py`）+ 《广告法》零极限词硬门禁**：
   - 一键渲染抖音/视频号 `3:4` 上下闪电反差封面、小红书安全 `3:4` 封面、微信视频号原生 `4:3`（`1440×1080`）左右斜切防裁切分享卡；
   - 内置《广告法》高危极限词（`全球首款`、`全网第一`、`唯一`、`顶级` 等）静态阻断门禁，防止封面 OCR 与标题机审静默限流。
4. **三端网页创作者后台跨时区与防坑补丁**：
   - **抖音**：横竖双封面（`4:3` + `3:4`）全传、严控 5 个真蓝标 `#话题` 上限、同步今日头条 + 红果短剧、`download: 0` 禁保存、抓包核验 `timing` 秒级时间戳；
   - **小红书**：预警非东八区电脑定时陷阱——`notePostTiming.postTime` 后端强制按 **UTC+8 北京时间字面值**解析，必须直接选目标北京时间；
   - **微信视频号**：穿透 `wujie-app` Shadow DOM 分别上传 `3:4` 主页卡与原生 `4:3` 分享卡（点「直接编辑」拒绝复用 3:4）、位置选 `不显示位置`、标注 `含AI生成内容`、弹窗点 `直接发表`。

---

## 快速安装

### 方式一：直接克隆并一键挂载到全平台 Agent（推荐）

```bash
git clone https://github.com/wxshunbang-ui/naitang-kling.git \
  ~/.gemini/config/skills/naitang-kling
bash ~/.gemini/config/skills/naitang-kling/scripts/install.sh
```

自动挂载至：
- Antigravity Desktop & CLI：`~/.gemini/config/skills/naitang-kling`
- Claude Code & Claude Desktop：`~/.claude/skills/naitang-kling`
- OpenAI Codex CLI：`~/.codex/skills/naitang-kling`
- Universal Agent Skills：`~/.agents/skills/naitang-kling`

### 方式二：从 GitHub Releases 下载便携 `.zip` 包

- **全平台安装包**：解压 `naitang-kling-commercial-v4.2-universal.zip` 后执行 `bash ./naitang-kling/scripts/install.sh`（Windows 执行 `.\naitang-kling\scripts\install.ps1`）。
- **Claude Desktop GUI 直传包**：在 `Claude Desktop -> Settings -> Capabilities -> Skills -> Upload skill` 中直接上传 `naitang-kling-commercial-v4.2-claude-desktop.zip`。

---

## 目录结构

```text
naitang-kling/
├── SKILL.md                                           # v4.2.0 工业化全链路标准手册
├── README.md                                          # 安装与版本说明
├── assets/                                            # 永久锁死视觉母片（波浪版/丸子头版/外滩蓝调头像/书房头图/抠图）
├── scripts/
│   ├── align_and_verify_subs.py                       # faster-whisper 词级 ASR 对轴 + 合成前防错轴熔断门禁 + 黄金10s终检
│   ├── stream_monitor.py                              # Claude 总导演流式监控器
│   ├── install.sh                                     # macOS / Linux 全 Agent 一键安装脚本
│   └── install.ps1                                    # Windows PowerShell 一键安装脚本
└── templates/
    ├── dual_contrast_cover_generator.py               # v4.2 双造型强反差三端封面生成器（含极限词拦截 + 微信原生4:3卡）
    ├── viral_cover_generator.py                       # 置顶深色拼贴 + 日常暖金书房双层封面生成器
    ├── composite_kling_fable52.py                     # 4 核并行 1080p 去 AI 味母带合成器（内置字幕对轴硬门禁）
    ├── motion_overlay_fable52_v3_hybrid_photo.html    # 1080p 实拍/切片 + 动态图表混合纪实动效引擎
    ├── motion_overlay_fable52_v2_2s_fastcut.html      # 50 秒黄金快切纯矢量动效底座
    ├── motion_overlay_fable52_base.html               # 基础矢量动效模板
    ├── native_profile_preview_ui.py                   # 全矢量原生 SVG 抖音/小红书主页模拟器
    └── de_ai_isp.py                                   # 原相机 CMOS 光学颗粒去 AI 处理器
```
