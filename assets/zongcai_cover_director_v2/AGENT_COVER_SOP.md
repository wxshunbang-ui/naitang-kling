# 《总裁陛下》活体自进化爆款封面总导演引擎 · Agent 强制执行手册（SOP v2.0）

> **老板最高指令（永久生效）**：彻底废除固定 6 款死模板与旧版 HTML/CSS 玻璃方框贴字！《总裁陛下》所有视频封面统一由 **25 基因活体封面总导演引擎（`cover_art_director.py`）** 驱动：**60% 以老板钦定最爱的 S 级「当期主角品牌本命色潮酷电影海报 + 3D 霓虹渐变核心词 + 黑刷与纯白反白毛刷/荧光亮刷正反高反差叠浪」领衔，40% 跨界混血 25 款全量爆款基因（`G01`～`G25`，600+ 种组合不重样）**，配合主页 9 宫格防撞色排盘、每期 A/B 双款手机缩略图赛马 PK、四端零裁切导出，以及**支持一句话秒级回退的视频前 1.85s 同款飞白毛刷动态破屏联动**！

---

## 一、核心引擎与永久资产路径（全局技能内置 + 项目双备份）

- **总导演 CLI 引擎**：`/Users/jiangshun/.gemini/config/skills/naitang-kling/assets/zongcai_cover_director_v2/cover_art_director.py`
  （项目同款目录：`/Users/jiangshun/Desktop/claude/agy/zongcai-nio-ip/cover_system_naiyan_1to1_replica/`）
- **老板钦定最爱双王牌 100% 奶糖真脸母版（S 级笔触与反白毛刷第一标杆）**：
  1. **★ 王牌 S1（`G01` 紫粉霓虹落日 × 3D粉蓝渐变主词 × 纯白反白干刷嵌玫红字）**：
     `/Users/jiangshun/.gemini/config/skills/naitang-kling/assets/zongcai_cover_director_v2/replica_07_gta6_neon_whitebrush.jpg`
  2. **★ 王牌 S2（`G02` 品牌本命荧光绿引导干刷 × 超大纯白飞白主标 × 绿金四层递进）**：
     `/Users/jiangshun/.gemini/config/skills/naitang-kling/assets/zongcai_cover_director_v2/replica_01_broadcom_green.jpg`
  3. 其余已验证 100% 奶糖真脸笔触样张：`replica_02_btc_blackgold.jpg`、`replica_03_hstech_yellowbar.jpg`、`replica_04_aiglasses_cyan.jpg`、`replica_05_pangdonglai_crown.jpg`、`replica_06_buffett_dual.jpg`。
- **全量 25 款无脸爆款骨架基因库（`G01`～`G25`）**：
  - 基因总图谱：`/Users/jiangshun/Desktop/claude/agy/zongcai-nio-ip/cover_system_naiyan_1to1_replica/gene_bank_25_archetypes/master_25_archetypes_atlas.jpg`
  - 结构化索引与无脸骨架图：`/Users/jiangshun/.gemini/config/skills/naitang-kling/assets/zongcai_cover_director_v2/gene_bank_25_archetypes/gene_catalog_25.json`（含 `G07` 顶部大字压顶人物居下、`G08/G09` 左右红蓝双雄分屏 PK、`G10` 鲜红 `突发！` 警报贴纸、`G12` 背后大佬黑金剪影墙、`G13` 4.8万赞底部小黄刷第二钩子、`G15/G16/G17` 底部产业链流程图/三插画卡/因果小漫画、`G18/G19` 宝蓝宏观/酒红暴跌警戒等全部 25 种骨架！）。

---

## 二、每期封面自动化标准四步工序

### Step 1：先看主页排盘 + 后台真数据加权（严禁盲目撞色！）
```bash
uv run --with pillow --with numpy python3 /Users/jiangshun/.gemini/config/skills/naitang-kling/assets/zongcai_cover_director_v2/cover_art_director.py plan --topic "<当期视频主题>"
```
- 自动读取最近已发封面的毛刷主色桶（禁与前 2～3 期顺色）；若浏览器已连 `@总裁陛下` 后台，顺手读取前 10 条视频真实播放/点赞表现，优先放大高转化基因权重。

### Step 1.5：🎯 真实具象主角锚定参考图采集（老板钦定「讲谁放谁」铁律 · 严禁 AI 瞎画假车/假显卡！）
- **核心铁律**：只要当期视频话题讲到具体的**真实车型、硬件产品、科技公司或标志性人物**，竖版与横版封面上**必须出现该具体主角的 100% 真实视觉锚点**，绝不允许只写文字提示让生图模型瞎捏一辆“不像真车的假概念车”或“无标假硬件”！
  - 讲 **蔚来萤火虫** ➔ 封面必须放 **真实的这辆蔚来萤火虫实车**；
  - 讲 **英伟达（NVIDIA）** ➔ 封面必须放 **英伟达官方 Logo / 带 NVIDIA Logo 的真实显卡或芯片 / 穿黑皮衣的黄仁勋**；
  - 讲 **SpaceX** ➔ 封面必须放 **真实的 SpaceX 星舰（Starship）或猎鹰火箭**！
- **强制执行动作**：在进入 Step 2 调用 `image-generator` 之前，**必须先联网搜索并保存 1–2 张当期核心主角的高清真实实拍图 / 官方产品图 / 官方 Logo 原图**，作为**第 4 张必传视觉参考图**喂给 `image-generator` 锁定真实外观与品牌标识！

### Step 2：A / B 双脑洞赛马并行生图（双母版锁死 100% 奶糖真脸 + 真主角参考图锁死 100% 真产品！）
调用 `invoke_subagent(TypeName="image-generator")` 并行生成 **A / B 两张不同构图与撞色的候选封面**（每次必传 `奶糖丸子头版.jpg` + `奶糖多平台官方头像_外滩蓝调版.jpg` + 选定的 `replica_0X` 或 `GXX_skeleton.jpg` + **Step 1.5 采集的当期真实主角实拍图/Logo 参考图**）：
- **候选 A（S 级品牌本命色潮酷反白刷款）**：根据当期主角匹配专属电影海报级主题色（如蔚来=天际冰电青、芯片=矩阵荧光绿、特斯拉/火箭=烈焰火星橙、新潮应用/游戏=落日霓虹紫粉、华尔街=熔金暗夜），采用 **`-7.5°` 手书飞白粗黑体 + 3D 霓虹金属渐变核心英文/数字 + 黑刷与【纯白反白干刷嵌玫红/警戒红字】或【荧光亮色干刷】正反叠浪**！
- **候选 B（差异化破局混血款）**：从 `G03..G25` 中抽取贴合剧本结构的破局技法（如大字压顶人物居下、左右红蓝分屏对决、底部三卡片/小漫画图解、4.8万赞底部小黄刷双钩子）与 S 级飞白笔触混血原创！
- **铁律门禁**：100% 奶糖真脸 + 高调奶油冷白皮美颜面光 + 闭唇自信浅笑（严禁露齿大笑）+ 无袖轻奢高定礼服（每期换色换款）+ 单手轻托下巴或食指指物姿态；**文字最底行必须停在画幅 `90%` 以上**；用 `read_file` 缩放到手机 3 列小缩略图 PK 0.3 秒抓人度并逐字核验 **0 错别字、0 广告法极限词（禁 `最/第一/唯一/首个/顶级`）、0 `蔚来KOC`**！

### Step 3：横版封面（重点：微信视频号聊天/群转发 `4:3` 卡片 + 抖音横封 + B 站 `4:3`/`16:9`）原生同风格零挡字设计 & 实景遮挡验收
- **🚨 为什么微信视频号转发卡片最容易挡字？**
  当用户把视频号转发到微信好友或微信群时，微信展示的是 **`4:3` 横向卡片（`1440×1080`）**，并且微信会在卡片上叠加两处原生 UI：
  1. **正中央半透明圆形播放按钮 `▶`（`x ∈ [45%, 55%], y ∈ [42%, 58%]`）**；
  2. **底部 `17%` 渐变黑条 + 橙色图标 `视频号 · 总裁陛下`（`y ∈ [83%, 100%]`）**（抖音横封与 B 站则会在右下角叠 `00:58` 时长标）。
- **✅ 唯一标准横版设计公式（原生同风格「左字右人」满幅横版海报，参考 `replica_landscape_16x9_master.jpg`）**：
  - 用 `image-generator` 单独生成一张与当期竖封**同主题色、同服装、同款 `-7.5°` 手书飞白粗黑体 + 正反异色毛刷**的 `16:9`（`1920×1080`）原生横版封面：
    - **左侧放飞白毛刷大标题区**：严格收在 **`x ∈ [15%, 48%]`，`y ∈ [14%, 79%]`**（底边高于 `79%`，彻底避开微信底部 `17%` 的 `视频号 · 总裁陛下` 黑条！右缘止于 `48%`，彻底避开正中央 `50%` 处的 `▶` 播放圆钮！左缘起于 `15%`，确保从 `16:9` 居中裁出 `4:3` 时左边一个字都不被切！）；
    - **右侧放奶糖托下巴半身人像区**：严格收在 **`x ∈ [54%, 85%]`，`y ∈ [6%, 98%]`**（既不被左侧文字挡脸，也不被中央 `▶` 播放键挡脸，`4:3` 裁切框内完整保留整个人像！）；
    - **背景电影海报场景**：100% 铺满整个 `16:9` 宽幅，彻底告别难看的左右黑边！
- **执行导出与微信转发卡片遮挡模拟必检门禁**：
```bash
uv run --with pillow --with numpy python3 /Users/jiangshun/.gemini/config/skills/naitang-kling/assets/zongcai_cover_director_v2/cover_art_director.py export <竖版胜出图.jpg> --landscape <原生横版16x9图.jpg> --out-dir <publish_kit目录> --prefix <epXX> --gene-id <GXX>
```
- 导出后**必须用 `read_file` 打开自动生成的 `<epXX>_wechat_forward_4x3_audit.jpg`**，亲眼确认：**微信转发卡片上的中央 `▶` 播放键、底部 `视频号 · 总裁陛下` 黑条、以及 `4:3` 裁切框，对飞白大字 100% 零遮挡、零裁切**，方可上传视频号「分享卡片 4:3」、抖音横封与 B 站！

### Step 4：视频开场 `0.10s–1.85s` 同款动态飞白毛刷破屏联动 & 一键秒退回机制
- **默认开启（`ENABLE_COVER_HOOK_BANNER = True`）**：在 Step 6 `composite_ep*.py` 中作为**独立可拆卸合成图层**实现（**绝对严禁烧死在 Flow 口播原片里！**）。在 `0.10s ~ 1.85s`（奶糖甜美兴奋喊出「总裁们！」同步瞬间），于画面锁骨以下安全区（`y ≥ 64%`，严禁遮挡下巴与嘴型）以毛笔干刷横扫动画 + 轻脆刷墨音效弹出与当期封面同款配色的飞白大字钩子，并在 `1.85s` 干净退场。
- **🚨 一键秒退回开关（Rollback Switch）**：
  - **单期秒退回**：若老板反馈「把前1.8秒动态飞白破屏关掉 / 退回原版纯净开场 / `COVER_HOOK_BANNER=OFF`」，Agent 只需将 `composite_ep*.py` 中的 `ENABLE_COVER_HOOK_BANNER` 改为 `False`，直接复用现成口播底片在 15 秒内重压出纯净无贴片成片（**严禁重录 TTS 或重拍 Flow！**）；
  - **全局永久退回**：若老板反馈「以后永久关闭前1.8秒动态飞白破屏」，则将 `GEMINI.md`、`SKILL.md` 与本手册中的 `ENABLE_COVER_HOOK_BANNER` 默认值统一改为 `False`，同时 100% 保留全套 25 基因爆款封面体系不变！
