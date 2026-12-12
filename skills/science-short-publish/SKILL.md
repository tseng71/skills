---
name: "science-short-publish"
description: "把做好的科普短视频存成各平台草稿（中文：抖音、小红书、视频号、B站；英文：TikTok、YouTube、YouTube Shorts、Instagram、Facebook 公共主页；英文竖屏一律发 ≤2:55 短版或独立小集），绝不点发布；适合每日定时任务。"
---

# 科普短视频发布草稿

全程用中文和用户沟通。**绝对不要点「发布」，只存草稿。**

## 平台和版本

| 语言 | 平台 | 用哪个版本 |
|---|---|---|
| 中文 | 抖音（creator.douyin.com） | 竖版 |
| 中文 | 小红书（creator.xiaohongshu.com） | 竖版 |
| 中文 | 视频号助手（channels.weixin.qq.com） | 竖版 |
| 中文 | 哔哩哔哩（B站创作中心 member.bilibili.com） | **横版**（第 6 集起才有横版；宇宙系列和第 1–5 集没有，不发 B站） |
| 英文 | TikTok（TikTok Studio） | 英文竖版**短版** |
| 英文 | YouTube Shorts | 英文竖版**短版** |
| 英文 | YouTube（普通视频） | 英文横版的**无字幕版** `NN_标题_EN_横屏_无字幕.mp4`，另传 `NN_标题_EN.srt` 作英文字幕（在上传流程的 Video elements → Add subtitles → Upload file → With timing，语言 English）。没有无字幕版的旧集才用烧录版 |
| 英文 | Instagram（Reels） | 英文竖版**短版** |
| 英文 | Facebook 公共主页 Stardust Thinking（不是个人主页） | 英文竖版**短版**，发成 Reels |

**英文竖屏四个平台一律发 ≤ 2:55 的短版**（2026-11-29 用户决定）：`NN_标题_EN_short.mp4`；太长的集拆成几条各自独立的小集 `NN_标题_EN_a_小标题.mp4`、`_b_…`（做法见 science-short-video 第 9c 节）。完整版 `NN_标题_EN.mp4` 不再直接发。发之前用 ffprobe 确认时长 ≤ 2:55，没有短版的集先不发英文竖屏，告诉用户要先补做。原因：YouTube Shorts 上限 3 分钟，Instagram 只把 3 分钟以内的 Reels 推给非粉丝，01、02 集发了 3 分多钟的版本后这两个平台零推流。

**发之前先查配乐音量**（2026-12-01 起）：对当天要发的每个文件（短版，以及顺带发的横屏版），在 Mac 上用 device_bash 跑 `python3 "$HOME/mnt/科普短视频/_临时工作区/_制作工具包/科普视频制作工具包/music_check.py" 文件`。PASS 才发；FAIL 说明混音用了旧的小音量，当天不发这一条，在队列备注里写明并告诉用户，按 science-short-video 第 6 节修好后再发。原因：11-29～11-30 发出去的 01 短版、03 A、03 B、04 A 配乐几乎听不见，是用户发布后自己听出来的。

独立小集：每条当成一集单独发，用它自己的英文标题和文案，**不写 Part 1/2、不写「上一集/下一集」**。
**英文短版按集的顺序一天发一条**（2026-11-30 用户决定：一集的几条按 A、B、C 顺序发完再发下一集）。顺序和进度记在「_临时工作区/英文发布队列.csv」，由定时任务「Stardust Thinking 英文短版每日发布」（每天 9:37 北京时间，直接公开发布）处理；每集第一条那天顺带在 YouTube 发该集横屏完整版。

英文账号统一叫 **Stardust Thinking**，账号名 @stardustthinking（YouTube 为 @StardustThinking）。

视频文件在用户 Mac 的「科普短视频」文件夹（中文竖版在根目录和「宇宙不是你想的那样系列/」，中文横版在「横屏视频/」，英文竖版在「英文视频/」，英文横版在「英文视频/英文横屏视频/」）。封面在「_临时工作区/_制作工具包/_tmp/up/」：`cNN_34.jpg`（3:4）、`cNN_43.jpg`（4:3），英文版是 `cNN_EN_34.jpg` / `cNN_EN_43.jpg`。

用户已经在自己的 Chrome 里登录了这些平台，所以用 Claude in Chrome 操作（先加载 chrome-browser skill）。

## 每天的规则（定时：每天 16:30 北京时间）

1. 先看发布记录。今天已经准备过就直接结束；没有的话，宇宙系列和非宇宙系列各取下一条「未准备」的视频。中文版和英文版分开记录。
2. 每个平台每条视频要做的：
   - 标题 = 集名；正文 = 这一集的 6 句发布文案（英文平台用英文文案）。
   - 加 5 个话题：输入 # 加话题词，然后选下拉里的第一个匹配项。
   - 封面用视频开头的标题画面：平台需要 3:4 就用 `_34`，需要横版就用 `_43`。
   - **抖音：不给用户下载。** 默认是允许下载的，要把「保存权限」/「允许他人下载」改成「不允许」，存草稿前再看一眼确认已关闭。
   - **抖音、小红书、视频号：都要声明内容由 AI 生成/制作**（各平台叫法不同，一般在「作品声明」「内容类型声明」或高级设置里，选「内容由 AI 生成」一类的选项）。
   - **视频号：还要声明原创**（勾选「声明原创」）。
   - 平台自动关联的活动要取消，其余设置保持默认。
   - 某个声明选项在页面上找不到，不要跳过不提：存好草稿后告诉用户哪个平台、哪个声明没找到。
3. 抖音只能存一个草稿。如果抖音已经有草稿，第二条填好后就留在打开的页面上，不要点「暂存离开」（会覆盖原来的草稿），也不要点发布。
4. 视频号要扫码登录的话，就跳过视频号并告诉用户。任何平台要求重新登录、验证码或二次验证，都跳过该平台并告诉用户。
5. 单个视频上传超过 5 分钟还没传完，就停下来告诉用户原因，不要硬做，也不要把视频切成小块。

## B站补充规则

- 上传「横屏视频/」里的 `NN_标题_横屏.mp4`。
- 标题、简介、标签和其他中文平台一样（集名 + 6 句发布文案 + 5 个标签）。
- 类型选「自制」。
- 也要声明内容由 AI 生成（在「创作声明」里选对应选项）。
- 封面用横版开头的标题画面，16:9（`cNN_169.jpg`；没有就用 `cNN_43.jpg` 并告诉用户）。
- 分区、是否参加活动等其他设置：第一次做时问用户，然后写回本 skill；平台自动关联的活动要取消。
- 存草稿，不要点「立即投稿」。

## 英文平台补充规则

- **YouTube / YouTube Shorts**：可见性设为「Private（私享）」或停在最后一步不保存为公开。「Made for kids」等必答项按用户定好的设置填写。
- **TikTok**：用 TikTok Studio 的保存草稿功能。
- **Instagram**：如果网页端没有草稿功能，就停在点「Share」之前，保留页面并告诉用户。
- **Instagram 封面必须用 9:16**（`cNN_EN_916.jpg`，1080×1920），而且标题要落在中间 3:4 区域（y≈240–1680）里：主页网格会把 Reels 封面裁成中间的 3:4，标题在最上面就会被裁掉（第 1 集就是这样）。做法：把 3:4 封面居中放进 1080×1920 的画布，上下用和背景同色的底补齐。发布后网页端改不了封面，所以发之前就要用对。
- 任何平台如果找不到存草稿的办法，都停在发布前最后一步，不要发布。
- 英文平台必答设置（用户 2026-11-27 定好，直接填，不再问）：YouTube「Made for kids」选 No；不限 18 岁；视频语言 English；分类 Science & Technology。所有英文平台都如实打开 AI 生成声明（YouTube「AI use: Yes」、TikTok「AI-generated content」、Instagram「Add AI label」、Facebook「添加 AI 标签」）。
- YouTube Shorts 只收 3 分钟以内的竖版：一律用短版（≤ 2:55）。万一某条超过 3 分钟，不要发（会变成普通长视频、拿不到 Shorts 推荐），告诉用户。
- Instagram 发 Reels 时，「Share to」里默认会同步到用户的**个人** Facebook（Zeng Zhiqiang），必须关掉（选「Don't share this reel」）；Facebook 另外在 Stardust Thinking 公共主页单独发。
- **封面/缩略图总原则**（2026-12-05 用户要求）：所有平台的封面或缩略图都必须带醒目的标题。英文竖屏四个平台（YouTube Shorts、TikTok、Instagram、Facebook）一律用这一条的 9:16 封面 `cNN_EN_x_916.jpg`（带标题）；YouTube 横屏长视频用下面脚本生成的 `cNN_EN_yt.jpg`。
- **Facebook 缩略图**：Reels 发布页「缩略图」里点「上传图片」传 9:16 封面（input 同样不在 DOM 里，用上传视频的办法塞文件）；实在传不上才在「选择推荐图片」里选带白色标题的那一帧。**Facebook Reels 发布后网页端改不了缩略图**（Business Suite 编辑已发布帖子不能动影音文件，Reels 页面菜单也没有改封面），所以发之前就要用对。12-05 检查时，Eggs、Family Tree、Why Does Math Describe the Universe?、You've Never Seen the Present 这 4 条 FB Reels 的缩略图没有标题，只能留着。
- **YouTube 缩略图**（2026-12-05 用户要求；频道手机号早已验证，自定义缩略图可用）：
  - 横屏长视频：缩略图要有醒目的大标题，`cNN_EN_169.jpg` 上原来那行小字标题在缩略图尺寸下看不清，不能直接用。在「_临时工作区/_制作工具包/」目录下运行 `python3 科普视频制作工具包/make_yt_thumb.py _tmp/up/cNN_EN_169.jpg "标题（关键词用 *星号* 包住显示成金色）" _tmp/up/cNN_EN_yt.jpg`（左侧白色粗体大写大标题、主体右移；可调 `--shift` `--zoom`）。生成后看一眼：字清楚、主体没被字挡住或裁掉。没有 `_169` 封面的集，用 ffmpeg 从横屏视频截一帧好看的画面当源图，加 `--crop-top 0`。上传详情页 Thumbnail → Upload file 传 `cNN_EN_yt.jpg`。01–05 集的长视频已在 12-05 换好。
  - Shorts：Thumbnail → Upload file 传这一条的 9:16 封面（`cNN_EN_x_916.jpg`，带标题）。
  - 自定义缩略图每天有数量上限（12-05 换到第 11 张时触发）：超了会弹「One-time verification needed」，点 Cancel，先用自动缩略图，第二天补。上传后确认缩略图框真的变成新图再点 Save。
- **YouTube Shorts 挂相关视频**（2026-12-05 用户要求）：Shorts 详情页「Related video」选同一集的 YouTube 横屏长视频；当天同时发长视频时先发长视频。这个功能要频道开通「高级功能」（设置 → 频道 → 功能使用资格 → 高级功能，需用户本人做视频验证或证件验证）；没开通时会弹「One-time verification needed」，点 Cancel 跳过并提醒用户。
- **宇宙系列的系列设置**（2026-12-05 用户要求）：宇宙系列英文版（The Universe Isn't What You Think，文件名 `宇宙NN_…_EN…`，封面 `cUNN_EN_…`）的 YouTube 横屏和 Shorts 都加入播放列表「The Universe Isn't What You Think」（没有就新建）；TikTok 主页有「管理播放列表」、Instagram/Facebook 有 Reels「Series」功能时，放进同名系列，没有就跳过、不用问。文案统一带 `#TheUniverseIsntWhatYouThink`，短版文案带一句 "From the series The Universe Isn't What You Think."；短版标题不写 Part、不写集数（横屏长视频标题可以写 "| The Universe Isn't What You Think, Ep. N"）。文案在旁白稿合集该集的 English 小节。
- 用户明确说「直接发布」时才点发布/Share，否则照上面的规则停在发布前。

## 上传大视频的办法（Chrome 插件传不了大文件）

Claude in Chrome 会拦截原生选文件窗口，file_upload 又只能传 3.8MB，所以几百 MB 的视频这样传：
1. 用 Desktop Commander 在 Mac 上把要传的视频和封面做软链接放进 /tmp 下的临时目录，起一个只监听本机的小 Python 文件服务（端口如 8765），响应头带 `Access-Control-Allow-Origin: *` 和 `Access-Control-Allow-Private-Network: true`。不要在用户主目录建文件夹。
2. YouTube：在上传页用 javascript_tool `fetch('http://127.0.0.1:8765/…')` 取成 Blob，包成 File，用 DataTransfer 塞进 `input[type=file]` 并触发 change。
3. TikTok：内容安全策略只放行 `http://localhost:*`，改用 `http://localhost:8765/…`，其余同上。
4. Instagram、Facebook：连 localhost 也被挡。它们的 COOP 是 same-origin-allow-popups，所以在页面里注入一个 message 监听和一个临时按钮，用 computer 点按钮 `window.open('http://localhost:8765/push.html?f=…')`，弹窗里 fetch 文件后 `window.opener.postMessage({blob,…})`，页面收到后塞进对应的 file input（视频、封面各自认准 accept）。用完把临时按钮删掉。
- Facebook（Business Suite 的 Reels 发布页 business.facebook.com/latest/reels_composer?asset_id=1525940453929264）：file input 不在 DOM 里。先把 HTMLInputElement.prototype.click 改成对 type=file 只记录 this（window._lastInput）不弹窗，点「添加视频」，用上面的弹窗把文件传回、塞进 _lastInput，再把它 append 到 body 后触发 change。缩略图在「选择推荐图片」里点带白色标题的那一帧。Business Suite 的 Reels 发布页目前没有 AI 标签选项（2026-11-30）。
5. 全部发完关掉文件服务、删掉 /tmp 下的临时文件。
- **锁屏不影响 Chrome 里的发布**（2026-11-30 实测：Mac 锁屏期间，页面仍是 visible、计时器和渲染正常、截图正常，四个平台都发成功）。只有剪映等桌面应用操作需要不锁屏。
- Facebook 塞文件后要先触发 input 事件再触发 change，只触发 change 不会开始上传。
- Facebook 点「分享」后会弹「正在处理 Reels」：不要关标签页、不要跳转，等它自己跳到「日程本」（约 1 分钟），再到 facebook.com/stardustthinking/reels/ 确认第一格是这条。Business Suite 内容列表的默认日期范围可能不含当天，不能用它确认。（2026-12-05 早上没等处理完，结果没发出去。）
- 绝不要用 osascript 模拟键盘去填系统选文件窗口：窗口不弹出时，按键会落到别的应用（曾经把路径发进了 Claude 对话框）。

## 含自家 App 画面的视频（如《分形图鉴》）

科普价值在前，推广是顺带的，但也是真实目的。

| 平台 | 画面上方来源小字 | 片尾 App 卡片 | 文案和设置 |
|---|---|---|---|
| 抖音、视频号 | 保留 | **不做** | 文案里不写下载引导和「App Store 搜索」 |
| 小红书 | 先试一集，流量明显变差就去掉 | **不做** | 同上，小红书对导流最严 |
| B站 | 保留 | **不做** | 简介里不写下载引导 |
| YouTube / Shorts | 保留 | 可以做 | 简介里放 App Store 链接；不勾「付费推广」（那是给第三方合作用的） |
| TikTok | 保留 | 可以做 | **必须打开 Disclose commercial content → Your brand**；不声明可能被移出 For You |
| Instagram | 保留 | 可做可不做 | 链接放主页简介 |

- 中文平台做两套成片太麻烦，所以中文版成片本身就不带片尾卡片；英文版成片带片尾卡片。
- 有人在评论区问「这是什么软件」，提醒用户自己回复；不要替用户发评论。
- App 还没上架、或者在某个地区的 App Store 搜不到（例如中国大陆等备案豁免）时，先提醒用户，由用户决定是否先发。

## 做完后告诉用户

- 每个平台准备好了哪些视频，去哪里点发布（各平台的草稿箱或内容管理页）。
- 发布记录要怎么更新：对应平台改成「已准备待发送」，再填上准备日期。
- 跳过了什么、为什么跳过。

## 发布记录格式

| 系列 | 语言 | 集 | 标题 | 文件 | 平台1… | 准备日期 |
|---|---|---|---|---|---|---|

中文平台列：抖音 / 视频号 / 小红书 / B站（没有横版的集填「—」）；英文平台列：TikTok / YouTube Shorts / YouTube / Instagram / Facebook；拆出的每条小集单独一行。状态取值：未准备 / 已准备待发送 / 已发布。

发布记录在「科普短视频/科普短视频旁白稿合集.docx」的「发布记录」一节（表格列：系列 / 集数 / 标题 / 文件 / 抖音 / 视频号 / 小红书 / B站 / 准备日期）。哪集在哪个平台发到哪里，只以这张表为准；进度只更新文档，不要写进本 skill。英文版开始发布后，在同一节里另建一张英文平台表。

**更新这份文档时，永远以 Mac 上的最新版为准，不能用自己手里的旧副本覆盖**（2026-11-28 出过事故：用旧副本写回，把别人新加的英文稿和英文平台发布记录整段冲掉了）：
1. 每次改之前都重新用 device_stage_files 从 Mac 取一次，记下 mtimeMs，在这份最新版上改。
2. 写回时带 expectedMtimeMs，不要用 force；被拒就重新取最新版，把自己的改动重做后再写回。
3. 写回前对比底稿：别人新加的内容（稿子、发布记录、状态）一律保留。
4. 发现以前的内容不见了（比如英文平台发布记录表），先补回再告诉用户。

每次更新记录后，用 SendUserFile 把文档发到对话里。