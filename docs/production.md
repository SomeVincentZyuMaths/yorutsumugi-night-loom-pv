# 制作手记：镜头、字幕与本地校样

本文记录 V2 和 V2.1 的制作、重建和核验细节。下列 `output/`、`temp/` 路径均相对于仓库根目录，仅指本地文件。公开成片与三张封面见 [V2.1 Release](https://github.com/SomeVincentZyuMaths/yorutsumugi-night-loom-pv/releases/tag/v2.1-bili-video)。

MIMI feat. 初音ミク《よるつむぎ》的非官方文字 PV。把一根朱红色丝线当作视觉主角：摄影机从纺锤移向经纬、月球和线结，到副歌时让线束展开成花。日文使用逐字时间轴，在横排与直排之间换场；中文译文固定在画面下方，不跟着镜头晃动。画面由程序生成，未截取原 MV 或使用其封面作背景。

## 先看 V2.1：英文标注与歌词避让

- 目录：`output/02.1-英文标注与避让/`。`先看这12秒 - V2.1.mp4` 是全片的 **01:34.500–01:46.500**；预览内第 **7.6 秒**对应 `01m42s100 - V2与V2.1同帧对照.jpg`。
- 同目录有 1080p60 母版、720p60 分享版、`02m00s - 英文标识 720p.png` 和 `verification.json`。只有 1080p60 母版和三张正式封面作为 Release 附件发布。
- 还是 V2 的 11 个镜头、原来的纺锤、三叶结和两朵花。`NIGHT LOOM` 改为 Palatino Linotype，图号、`VOICE / 20` 等小字改为 Corbel；左下的 `PLATE` 栏追加英文意象名。日文、中文、罗马音、逐字时标及运镜不变。
- 第 14 句比第 7 镜早 10 毫秒起唱。现在按一整句覆盖时长最多的镜头分栏，整句固定在右侧；若转场中的线刻还是擦到歌词，仅在实际字形周围给模型线条留白，不垫字幕底板。

### 复现 V2.1

沿用下文的 Python 环境和本地素材，不用重新获取音频或歌词。额外两种西文字体读取系统安装版本，不打包字体文件；如有需要，用 `YORU_TITLE_FONT` 和 `YORU_LABEL_FONT` 分别指定两款字体的路径。`--replace` 只替换 V2.1 的发片文件。

```powershell
$py = '.\temp\02-宋体与罗马音\.runtime\venv\Scripts\python.exe'
$env:PYTHONUTF8 = '1'
& $py -B scripts/v21_release.py preview   # 先生成 12 秒试片与同帧对照
# 全套重建：样片、母版、分享版、从正式成片截取的样片与实帧、逐帧避让、解码/音轨核验
& $py -B scripts/v21_release.py all --replace
```

也可分开运行 `master`、`share`、`proof`、`audit`、`verify`。临时样张及逐句实测数据在 `temp/02.1-英文标注与避让/试排` 和 `核验`。原 V2 母版在场时才创建前后对照，V3 试验不参与制作。

### V2.1 的波形试镜（不是发布版）

运行 `python scripts/wave_trials.py`，会在 `output/02.1-波形试镜/` 生成三支独立的 1080p60 带声样片。三支都取原片 **00:47.000–00:57.000**，从深蓝月球翻到暖纸初绽；除了背景朱线，画面和音乐相同。要单独重做一版，例如 `python scripts/wave_trials.py --style B --replace`，不会碰母版或另外两支样片。

- **A · 一根丝线**：把原曲从低到高分成 12 个频段，沿原来的弧线分布；按各频段强弱抬起控制点，平滑连接。采样柱不显形。
- **B · 丝线与短柱**：和 A 共用同一根曲线；每个频段多留一根淡墨短柱，从原弧线到对应采样点，方便看哪一段声音在动。
- **C · 双面波纹**：同一组柱高上下各分一半，让两根深浅不同的细线围绕原弧线张合。不另加柱子，也不把振幅翻倍。

三版都离线分析原曲，按成片的绝对时间逐帧取值：响度控制总振幅，频段起音抬起局部波峰，短起长落的包络保留节奏但不抖。朱线与亮点共用 V2.1 的字形遮罩，碰到日文、罗马音或译词笔画时局部减淡。B 站视频和 `v2.1-bili-video` Release 不随试镜改变。

### C 方案完整版（B 站换源母版）

运行 `python scripts/build.py mv --wave-c` 单独生成 `output/02.1-C双面波纹换源版/夜纺 V2.1 - C双面波纹 - 1080p60.mp4`。从头到尾使用试镜 C 的双面波纹；时间轴、音频、11 个章节和日中歌词＋罗马音仍与原 V2.1 对齐。根据播放器截图，只将右上角两行署名一起向左移 320 个设计像素（1920 × 1080 基准）：`VOCAL / 01` 的右对齐点从 x=1824 改为 x=1504，为靠右的播放器水印留出空间。水印本身不烧进成片。

新版不覆盖原母版或三支试镜；重做此 MP4 时才加 `--replace`。普通 `build.py mv` 仍复现原 Release，换源文件也不会自动上传 B 站。

## V2：宋体与罗马音

- 目录：`output/02-宋体与罗马音/`。12 秒预览截取全片 **01:34.500–01:46.500**；唱到「息」时，日文和下方的 *iki* 同时变红。
- `01m39s 排版对照.jpg` 与 `01m39s 新版实帧.jpg` 均取 **01:39.800**；对照图下半部分保留读音和中文的原像素局部。
- V2 的 1080p60、720p60 均为 **03:12.500**、H.264 / AAC 立体声、11 个可跳转章节。分镜和 `verification.json` 也在同一目录，不作为 V2.1 附件发布。

日文用 Noto Serif JP 明朝体，中文使用同系列的 **Noto Serif SC 简体宋体**（字重 580），保留简体字形而不硬套日文字库。斜体罗马音靠近日文主句，朱红色只提示当前唱词；中文固定在画面下方，不参与逐词闪动。V1 成片与报告在 `output/01/`；V2、V2.1 和 V3 试片各用独立目录。

## 音源与字幕

| 文件 | 用途 |
| --- | --- |
| `music/MIMI - よるつむぎ (feat. 初音ミク).mp3` | 平台公开音源；原始 MP3，44.1 kHz、立体声、128 kb/s |
| `lyric/よるつむぎ.romaji.lrc`、`lyric/よるつむぎ.romaji.words.json` | 逐句罗马音；每个演唱词组的起止时间 |
| `lyric/よるつむぎ.ja-romaji-zh.srt` | 剪辑用三行字幕：日文、罗马音、中文 |
| `lyric/よるつむぎ.ja-zh.lrc`、`lyric/よるつむぎ.ja-zh.srt` | 播放器用单事件双语 LRC；剪辑用双行 SRT |
| `lyric/*.ja.lrc`、`*.zh-Hans.lrc`、`*.ja.yrc`、`*.zh-Hans.wordtime.lrc` | 日文、简中、平台逐字原文，以及与逐字版行首对齐的译文 |

第一句人声约在 **00:34.64**，前面是器乐。单曲版（网易云 ID `1883383605`）没有罗马音；同曲专辑版（`2108574257`）的 28 行读音仅用于核对，**不沿用专辑版时间戳**。成片根据单曲逐字 YRC 对齐为 **30 句、155 个带时标的词组**，包括单曲第 21 句的哼唱 *ru*。译文取与单曲 YRC 对应的 `ytlrc`。

## 从干净检出复现（Windows / PowerShell）

需要 Python 3.12、`uv`、PATH 中的 `ffmpeg` / `ffprobe`、OpenGL 3.3。NVENC 可用时自动使用，否则视频编码回退到 `libx264`；渲染仍需 OpenGL。中、日文字体子集已附带；西文在 Windows 默认用 Georgia / Consolas。仅制作新旧对照图的说明标签用到微软雅黑。

```powershell
# 在仓库根目录运行；可查看的过程文件和运行环境都留在项目自己的 temp 下。
$study = Join-Path $PWD 'temp\02-宋体与罗马音'
$work = Join-Path $study '.runtime'
New-Item -ItemType Directory -Force -Path $work | Out-Null
$env:YORU_WORK = $work
$env:PYTHONUTF8 = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
uv venv --python 3.12 "$work\venv"
$py = "$work\venv\Scripts\python.exe"
uv pip install --python $py -r scripts/requirements.txt

& $py scripts/fetch.py                  # 初次获取单曲音源、日文、译文及逐字时间
& $py scripts/romaji.py                 # 获取专辑读音，按单曲生成罗马音时间轴与三行 SRT
& $py scripts/render.py                 # 新版 1080p60 母版，带章节
& $py scripts/editions.py --share       # 720p60，沿用母版音轨
& $py scripts/verify.py --with-share    # 全片解码、音轨比对、排版检查、封面与分镜
& $py scripts/reading_proof.py --media  # 12 秒预览、新版实帧；有旧母版时也生成同帧对照
```

已有音源、YRC、译文和对应的 `romaji.words.json` 时，从 `render.py` 开始即可。已有原始读音时可用 `romaji.py --local` 离线重建。下载器、母版和分享版默认不覆盖不同内容或已有视频；确认要替换时，`fetch.py` 用 `--refresh`，母版和分享版用 `--replace`。分享版若被播放器锁定，会保留在播文件并另存为 `… v2.mp4` 等；新版目录内的 `editions.json` 记录实际文件名。网络受限时可只给当前下载会话设置 `HTTP_PROXY` / `HTTPS_PROXY`；脚本不读取播放器账号或 cookie。

### 试镜与改片

```powershell
# 用低分辨率只试第一处明暗切换，不影响现有母版
& $py scripts/render.py --size 960x540 --fps 30 --start 49 --end 54 --out "$work\cut-test.mp4"
# 导出指定时刻的原画 PNG 到试排目录
& $py scripts/render.py --stills 53.5,94,99.8,104.9 --still-dir "$study\02-试排"
# 仅用现有歌词重建规范化的日文 LRC、双语 LRC 和 SRT，不联网
& $py scripts/fetch.py --local-formats --refresh
# 仅检查三层字幕的时序、字形与边界，不编码视频
& $py scripts/reading_proof.py --layout
```

| 改什么 | 位置 |
| --- | --- |
| 镜头起点、横移、推拉、滚转、前后景视差、主色 | `scripts/direction.py` 的 `SHOTS`、`Camera` |
| 字幕布局、逐字点亮、片头尾、图注与动线 | `scripts/film.py`；字形和基线在 `scripts/typecase.py` |
| 罗马音分词、专辑版核对、逐词时间与三行 SRT | `scripts/romaji.py`；字幕安全区和同帧对照在 `scripts/reading_proof.py` |
| 纺锤、月面、三叶结、织面和花瓣的三维线条 | `scripts/plates.py`；着色和纸页擦除在 `scripts/glass.py` |
| 日文断行、逐字时间、音频分析 | `scripts/score.py`；直接读取每个演唱单元的起止时间，不把整句时长平均分给各字 |
| 择取原曲、歌词格式、工作目录 | `scripts/fetch.py`、`scripts/project.py` |

`verify.py` 针对两个正式 60 fps 版本：逐帧解码，取 7 处 AAC 波形与原 MP3 比对。`--fast` 可跳过全片解码。本版另抽查了 240 个演唱时刻的文字边界，译词使用的 171 个不同字符均有字形。`temp/02-宋体与罗马音/` 中的 **01-来源** 放专辑原始读音，**02-试排** 放四种镜头样张，**03-核验** 放逐句对照与排版报告；`.runtime` 是环境和缓存，不是成片。

## 来源与入库范围

- 单曲版网易云歌曲 ID `1883383605`，不是同名专辑里的另一条记录。`lyric/source.json` 保存公开来源、原始音频哈希及平台贡献者字段；中文 LRC 另保留原 `by` 标签。
- `assets/fonts/NightLoomMincho.ttf`（Noto Serif JP）与 `assets/fonts/NightLoomSongSC.ttf`（Noto Serif SC，580）是重命名的字体子集；各自授权见 `assets/fonts/OFL.txt`、`assets/fonts/OFL-SC.txt`。可选重建脚本是 `scripts/subset_font.py`、`scripts/subset_sc.py`（另需 `fonttools`）；正常渲染不需要重建或下载字体。
- `music/`、`lyric/`、`output/` 中的素材和成片仍不入库。独立发布的两轨 SRT 位于 `subtitles/`，共用单曲逐字版的句起止，不采用专辑版时标；使用方法见[仓库首页](../README.md)。
