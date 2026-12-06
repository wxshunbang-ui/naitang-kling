# naitang-kling（奶糖可灵谷歌商业版 v5.8.0 · 智能混搭视频引擎 + 全程节奏感 BGM + 丸子头A永久首帧 + 真BT.709色彩零失真 + 奶盐爆款封面旗舰版）

面向 **Google Antigravity (`agy`) / Gemini CLI / Claude Code (`claude`) / Claude Desktop / OpenAI Codex (`codex`) / Cursor** 的多脑协同商业、人物传记、时尚消费与前沿科技短视频全链路工业母机技能包。

**v5.8.0 智能混搭视频引擎 & 全程节奏感 BGM 老板亲定升级（经 EP11 实战验收通过！）**：全片默认统一采用 Google Flow **`omni_1_2_flash`**（口播 8 跳 + 奶糖小电影 `r2v` 锁脸 + 常规 B-Roll + 0 积分 1080p 放大），当 AI 导演识别到超级特效/纯 VFX/宏大空镜/复杂物理大场面时**自动切换 `Veo 3.1 - Quality`**；同时新增**全程律动节奏感 BGM 铁律**（内置 `assets/naitang_bgm_rhythmic_groove.mp3`，人声让频 EQ 口播 `-14.5 dB` → 小电影 `-7.5 dB` 平滑推升），兼顾极致完播率、视觉冲击与超低积分成本！

---

## v5.8.0 新增核心升级

1. **⚡ 智能混搭视频引擎（默认全片 `omni_1_2_flash` + 超级特效/大场面自动升 `Veo 3.1 Quality`）**：
   - **默认全片主力**：口播一镜到底、奶糖露脸定制小电影（`r2v` + `NaitangUpdo` 锁脸闭唇自然表情 + 五指防穿帮）与常规产品/场景 B-Roll 统用 `omni_1_2_flash`（720p + 0 积分 1080p 放大），出片快、锁脸稳、极省积分；
   - **特效大场面自动升级**：遇到纯 VFX 超级特效、宏大史诗空镜、复杂流体光影大场面（如光刻机光束、液态金属、暴雨航拍、科幻全息爆炸、万人调度）时，AI 导演自动将该镜头切为 `Veo 3.1 - Quality`（+ 0 积分 1080p 放大），好钢用在刀刃上！
2. **🎵 全程节奏感 BGM 铁律（内置 `assets/naitang_bgm_rhythmic_groove.mp3`）**：
   - 全片 0s 至片尾盖章全程铺设带现代节奏感、高级顺耳的版权安全纯器乐 BGM；
   - 标配人声避让 EQ（`350 Hz -3.5 dB / 1800 Hz -2.5 dB`），口播段 `-14.5 dB` 提气不抢声，小电影纯享段平滑推升至 `-7.5 dB`，经第 5 关双耳实听全片验收。

## v5.7.0 既有核心升级

1. **🏆 老板亲定永久默认口播首帧母版（`assets/奶糖丸子头版.jpg` · A 电影级光学精修版）**：
   - 100% 像素级锁死奶糖高颅顶丸子头原脸，经电影级光学精修去灰提润（`R-G = 30.3`, `Lab_a = 136.4`, `Lab_b = 146.3`），白皙粉润气色 + 柔粉丝绸挂脖 + 焦糖香槟暖棕双台灯书房，成为以后所有新视频的唯一默认首帧与绝对色锚。
2. **🎨 真·BT.709 广电矩阵修复 + 母片绝对 CIE Lab 锁色（彻底消灭 EP08–EP10 偏绿发闷！）**：
   - 升级 `scripts/sync_flow_onetake.py` 与 `scripts/color_lock_onetake.py`，新增 **`--ref-image`** 绝对母片锚定模式（从 `t=0.000s` 起连 `P1` 自身一起拉回母片真色彩，不再错误锚定偏绿 `P1`）；
   - 所有 FFmpeg rawvideo 与动效合成管线强制执行真 RGB 合成 + 显式 BT.709 矩阵转换（`overlay=format=rgb,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd,format=yuv420p`）；
   - 老板视角第 3 关硬门槛升级为：**成片终版首帧与 8 段实测 `R-G ≥ 27.5` 且 `Lab_a ≥ 134.8`**，不达标直接打回！

## v5.6.0 既有核心升级

1. **🔥 奶盐级高赞故事拼贴爆款封面引擎（`templates/viral_blockbuster_cover_generator.py`）**：
   - 彻底消灭单调灰底空墙与证件照构图！要求封面底图人物头顶贴上沿 `2–5%`、配托腮/指点手势与强烈场景轮廓光，双肩背后塞满高密度故事元素（地标/产品/硬件/K线箭头/发光表盘）；
   - 升级真特粗黑体（`NotoSansSC-Black 900`）`-9°` 前倾立体挤出字 + 飞溅红墨干笔刷 + 亮黄手绘 `///` / `??` 涂鸦 + 竖版/横版独立底图直出四端 4 张零裁切爆款封面。
2. **🎬 电影级动态信息图 Motion Graphics 代码视频升级（彻底告别静态 PPT 卡片！）**：
   - 每 `1.5–2.0s` 与口播节拍同步触发视觉动画：弹性弹簧入场、实时滚动里程表数字、自绘 SVG 曲线与箭头、新闻荧光笔划重点、3D 景深光影暗房，并在左舞台窗口直接内嵌实景动态视频 B-Roll + 中段 10~12s 定制奶糖小电影。
3. **🧐 老板视角升级为「六关硬核自审」**：新增第 0 关「爆款封面与高赞参考同屏比对关」，封面不够吸睛或代码动效偏静态直接原地重做！

## v5.5.0 既有核心升级

1. **🖼️ 去枯燥·实拍图文 / 网络 B-Roll / 专属小电影高留存视觉铁律**：
   - 严禁全片干巴巴只有纯文字与数据卡片！每期左侧主舞台必须穿插 **4~6 张以上真实搜集的现场实拍图 / 公开新闻与产品高清大图（配 Ken Burns 电影慢推摇镜与去水印处理）或真实 B-Roll 视频素材**，大幅拉升完播率与粉丝转化；
   - 支持中段或开篇内嵌 **8~15 秒定制奶糖闭嘴默片「小电影」**（`Veo 3.1 - Quality` / `Omni 1.2` 1080p + 宽银幕/AR-HUD + 动态 BGM 推升 `-19 dB → -9 dB` + 原生环境音）；
   - 打破暗金模板固化，实行 **「一题一视觉美学」**（自由切换 Apple VisionOS 光学毛玻璃 AR-HUD 风、杂志胶片风、暗金财经风、极客赛博风）。
2. **🧐 老板视角五关硬核自审铁律（交付/四端自动发布前必过，一票否决原地返工！）**：
   - ① 开场 2 秒 `first2s_12f` 与全片口型误差（`< 8ms`）；② 一镜到底全部段间交界前后 4 帧零跳帧；③ 全片 8 段色温带 + 定量 RGB 零绿偏校验；④ `16frames_master` + 小电影关键帧 + 四端 4 张封面高级感与零极限词核查；⑤ `first15s/mid15s/outro15s` 双耳全程实听（`F0 ≥ 205 Hz` 零吞字）。
3. **🔧 `sync_flow_onetake.py` 中文数字归一化 + `duration = ceil(ai_dur + 1.2)` 逐段验错**：
   - 新增 `norm_cn_nums` 自动将阿拉伯数字转为中文数字参与锚点匹配，EP08 实测 230 锚点中位误差压至 **`3.8ms`**；逐段 Whisper 验错防口误/吞尾字，单跳遇人脸误杀顺移 3 帧秒过。

## v5.4.0 既有核心升级（彻底根治五大实战巨坑！）

1. **🎬 真·50 秒一镜到底像素接龙（`scripts/sync_flow_onetake.py`，彻底消灭段间断帧跳剪！）**：
   - 废除多段独立 `r2v` 硬拼（必出头倾角/肩线重影断帧）；改用 **`NaitangUpdo` 零风控角色起步 (`7d0254ca-7860-42be-a30e-38e08a21a7fe`) + `gflow_extend_video` 原生无缝续写 + 逐段精确末帧 `i2v` 像素接龙**，剔除接点 1 帧重复帧合为整条连续母片后再跑**单遍全局 48fps 光流插帧**，全片 0 切镜、0 溶叠重影、0 断帧！
2. **🎨 双保险 CIE Lab 全片锁色防绿偏（`scripts/color_lock_onetake.py`，彻底消灭 10 秒后越来越绿/发灰！）**：
   - 根治 Google Flow 导出 MP4 分裂标签（`smpte170m BT.601` + `bt709`）在多代 `i2v` 往返中造成的单跳 `G +3.6 / R-G -3.5` 滚雪球绿偏：
     - **源头阻断（`image` 模式）**：每次抽出的 `end_pk.png` 上传 Flow 前自动锚定回 `P1` 暖金色温分布；
     - **母带终锁（`video` 模式）**：50 秒同步成片进 4 核合成前自动跑 OpenCV SIMD CIE Lab 逐帧平滑色彩锁定并显式打上 `BT.709` 标签，实测 `1s–47s` 暖红度 `R-G` 与饱和度全程统一。
3. **👄 100% 同音节同唇形红线 + RMS 真实声能起音 + 全局对称锚点（实测中位误差仅 `3.9ms`！）**：
   - 严禁用非同音意译词（如用「店里/行情/前合伙」替代「福布斯/比特币/前女友」），强制 100% 同音节同唇形同音字（如 `付布丝`/`彼特必`/`前旅友`），每段拍完即跑 Whisper 校验零漏字；
   - 启用 `rms > 0.025` 真实声能门限（过滤微弱吸气声）+ `0.24s` 电影开场微笑呼吸（字幕与标题牌同步延后 `0.24s`），彻底告别第 1 秒抢拍与嘴型慢半拍；
   - 短句严控 `6–9s / 22–32 字`、`count=1`、AI Studio 保持 `1.0×` 原速，配前向+后向对称锚点 C¹ 投影防抽筋。
4. **🔊 广播级微音效 + 电影光学微反差 + 敏感财经四端防限流门禁**：
   - 4 张卡片切换点缀 `-21 dB` 玻璃钟声 + 片尾盖章 `-17 dB` 温润印章低音（`-14 LUFS`），人像层加轻微胶片微反差与锐度；
   - 封面零 `币`/交易所/山寨币/杠杆词/《广告法》极限词，内置法定货币风险提示与四端白名单商业标签。

## v4.5.0 既有核心基线

1. **🔥 默认爆款封面引擎升级 ——「奶盐风」零杂物三行斜切笔刷海报生成器（`templates/naiyan_viral_cover_generator.py`）**：
   - 彻底去除四角杂乱框与小贴纸；采用双母版 100% 锁脸奶糖居中 + 主题轮廓光 + 右侧发光表盘（`3h+` / `-11%`）+ 底部三行 `-5.5°` 黑墨/正红干笔刷金黄大字，一键直出四端全规格（`3:4` 抖音/视频号、`3:4` 小红书、`4:3` 视频号/B站/抖音横封、`16:9` B站）并内置《广告法》极限词硬拦截。
2. **🚨 可灵 1080p 零水印代码级硬熔断 + `8 灵感值/秒` 精准控长 + 免远程调试直链提取**：
   - 合成器强制校验 `kling/WATERMARK_FREE_VERIFIED.flag`，未双帧目视确认左上无 `AI生成`、右下无 `可灵AI` 前直接熔断报错；
   - 支持在未连 `chrome_devtools` 时经 DevTools 控制台秒提 `v1-kling.kechuangai.com/...-output.mp4` 清洁直链；余额差几点时用 `atempo=1.115~1.125` 精准压入 `< 49s`（`≤392` 点）免充值卡单；同时归档本地 M4 2D 唇形方案淘汰实测结论。
3. **🎙️ Gemini 3.8 Flash TTS `Leda` 台湾腔 `F0 ≥ 205 Hz` 音高定量门禁**：
   - 锁定高甜微台湾腔 Style 提示词（弹窗严禁按 `Escape`）；WAV 下载后先跑自相关基频测算，若随机抽样掉入 `~185 Hz` 低沉播音腔立即重摇，确保每期音色 100% 保持清甜灵动台湾腔。
4. **🛡️ 四端发布最新实测防坑补丁**：
   - 抖音横封改传原生 **`4:3`** 防右侧截字；小红书 Web 端核验封面+AI 声明后直发（不因无单条下载开关卡稿）；微信视频号短标题用**空格**替代中文逗号防拦截，并验证 `peekaboo` v4 无缝接管全流程；B 站科技区更新为 `科技数码`。

## v4.4.0 既有核心升级

1. **中段 15 秒好莱坞传记大片纯享 + 醒目中英双语字幕范式**：
   - 串联 4 组 `Veo 3.1 - Quality` `1080p` 35mm 时代镜头 + 温厚英文老者独白 + 原生环境音效（车铃/翻书/冰块/万人掌声）+ 管弦 BGM 动态推升；画面正下方同步渲染「上行精致英文 + 正下方 `50px+` 超大号高对比中文字幕」，中文观众零门槛看懂。
2. **Gemini AI Studio TTS 句末波浪号防吞字铁律 + 丸子头圆洞防削顶裁切**：
   - 严禁 TTS 输入稿以 `～` 收尾（须改为 `！`/`。` 防止最后两字被提前截断，屏幕字幕仍保留 `～`）；
   - 高颅顶丸子头首帧缩入右侧圆洞时采用 `[530, 0, 1390, 860]` 顶边留白裁切，绝不削掉发髻。
3. **跨区/海外慢上行 `19MB` 真 1080p 防令牌超时极速直传**：
   - 针对小红书与微信视频号海外上行易触发 `10 分钟` OSS 签名过期的问题，自动压制 `19MB` 真 `1920×1080 @ 30fps` 高清直传版（小红书实测仍识别「高清视频」，上传提速 3 倍稳过令牌窗口）；抖音与 B 站继续直传 `60MB` 高码率原片。
4. **`jeniuscodexcomputeruse` 自动关终端 + 微信视频号 `peekaboo` v4 智能路由**：
   - `jeniuscodexcomputeruse` 升级至 `v1.1` 内置 `auto_close_watcher.py`，任务 `task_complete` 后 3 秒静默关闭终端窗零残留；遇 `channels.weixin.qq.com` 官方受限域名时零等待自动切换 `peekaboo` v4 接管完成双卡发布。

## v4.3.0 既有核心基线

1. **四端官方网页后台同步发布 SOP（新增 B 站永久第 4 通道 + 抖音默认同步双端）**：
   - **抖音创作者中心**：**默认必须同时勾选「今日头条 + 红果短剧（红果视频）」**、横封面 `4:3` + 竖封面 `3:4` 双传、严控 5 个真蓝标 `#话题` 上限、勾选 `内容由AI生成` 与 `保存权限：不允许`（已发作品亦支持在线替换双封面）；
   - **小红书创作服务平台**：`3:4` 爆款封面（支持强体感高点击大字如「开一家 火一家！」）、5 个真蓝标 `#话题`、核验明文回显 `笔记含AI合成内容`、防非东八区定时陷阱；
   - **微信视频号助手**：主页 `3:4` + 分享卡原生 `4:3`（`1440×1080` 防裁切）、短标题、位置 `不显示位置`、标注 `含AI生成内容`、弹窗点 `直接发表`；
   - **哔哩哔哩（B 站）创作中心**：关闭「双比例同步改动」，分别上传 **`首页推荐封面 (4:3)`（`1440×1080`）+ `个人空间封面 (16:9)`（`1920×1080`）双比例零裁切封面**、勾选 `* 创作声明 → 含AI生成内容`、精准匹配分区（电车选 `汽车`，穿搭商业选 `时尚美妆`）、清除系统自动填充的无关默认标签并录入 6 个精准标签。
2. **双母版 100% 奶糖真脸锁死与「睁眼直视镜头 + 闭口自信微笑」防漂移铁律**：
   - 制作户外街拍/品牌探店封面主图时，强制同时传入 `奶糖波浪版.jpg` + `奶糖多平台官方头像_外滩蓝调版.jpg` 双母版作为身份锚点，锁定 **睁眼自信直视镜头 + 经典温柔闭口微笑**（严禁张嘴露齿大笑导致脸型与五官漂移），出图后与母版同屏目视比对 99%+ 一致方可入封。
3. **新增老钱街拍 / 品牌探店四端封面模板（`templates/editorial_quad_cover_generator.py`）+ 反差模板四端升级**：
   - 两套主力封面生成器均原生输出四端 4 张全规格封面（`cover_dy_sph_3x4.jpg`、`cover_xhs_3x4.jpg`、`cover_sph_4x3.jpg`、`cover_bili_16x9.jpg`），融合真实门店排队火爆拍立得贴纸与《广告法》极限词静态阻断门禁。
4. **音乐卡点纯享小电影混音范式 + FFmpeg 防吞音红线**：
   - 支持在中段插入 `10~15s` 无口播解说的街拍走秀纯享电影段（BGM 动态包络推升 + 保留 Veo 高跟鞋踩街面环境原声）；
   - 固化分段音频 `atrim=0:DUR,asetpts=PTS-STARTPTS` 必须在 `adelay` 之前的防吞音红线。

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

### 方式二：从本地发布目录或 GitHub Releases 安装便携 `.zip` 包

- **全平台安装包**：解压 `naitang-kling-commercial-v5.6-universal.zip` 后执行 `bash ./naitang-kling/scripts/install.sh`（Windows 执行 `.\naitang-kling\scripts\install.ps1`）。
- **Claude Desktop GUI 直传包**：在 `Claude Desktop -> Settings -> Capabilities -> Skills -> Upload skill` 中直接上传 `naitang-kling-commercial-v5.6-claude-desktop.zip`。

---

## 目录结构

```text
naitang-kling/
├── SKILL.md                                           # v5.6.0 奶糖可灵谷歌商业版全链路手册（奶盐爆款封面+电影级动效+六关自审）
├── README.md                                          # 安装与版本说明
├── assets/                                            # 永久锁死视觉母片（波浪版/丸子头版/外滩蓝调头像/书房头图/抠图）
├── scripts/
│   ├── sync_flow_onetake.py                           # v5.6 主引擎：50s 真一镜到底单遍全局 48fps 对口型（含中文数字归一化 + CIE Lab 锁色）
│   ├── color_lock_onetake.py                          # v5.4 防绿偏双模式 CIE Lab 色彩锚定工具（源头末帧 image + 成片 video）
│   ├── sync_flow_to_aistudio.py                       # v5.2 单段/多段词级弹性对口型兼容引擎
│   ├── align_and_verify_subs.py                       # faster-whisper 词级 ASR 对轴 + 合成前防错轴熔断门禁 + 黄金10s终检
│   ├── stream_monitor.py                              # Claude 总导演流式监控器
│   ├── install.sh                                     # macOS / Linux 全 6 端 AI 一键安装脚本
│   └── install.ps1                                    # Windows PowerShell 全端一键安装脚本
└── templates/
    ├── viral_blockbuster_cover_generator.py           # v5.6 默认第一首选：奶盐级高赞故事拼贴+3D立体特粗字+手绘涂鸦爆款封面引擎
    ├── naiyan_viral_cover_generator.py                # v4.5 经典奶盐风三行笔刷四端封面生成器（含极限词拦截）
    ├── editorial_quad_cover_generator.py              # v4.3 老钱街拍/探店排队四端全槽位封面生成器（含极限词拦截）
    ├── dual_contrast_cover_generator.py               # v4.3 双造型强反差四端全槽位封面生成器（含微信4:3 + B站16:9）
    ├── viral_cover_generator.py                       # 置顶深色拼贴 + 日常暖金书房双层封面生成器
    ├── composite_kling_fable52.py                     # 4 核并行 1080p 去 AI 味母带合成器（内置字幕对轴硬门禁）
    ├── motion_overlay_fable52_v3_hybrid_photo.html    # 1080p 实拍/切片 + 动态图表混合纪实动效引擎
    ├── motion_overlay_fable52_v2_2s_fastcut.html      # 50 秒黄金快切纯矢量动效底座
    ├── motion_overlay_fable52_base.html               # 基础矢量动效模板
    ├── native_profile_preview_ui.py                   # 全矢量原生 SVG 抖音/小红书主页模拟器
    └── de_ai_isp.py                                   # 原相机 CMOS 光学颗粒去 AI 处理器
```
