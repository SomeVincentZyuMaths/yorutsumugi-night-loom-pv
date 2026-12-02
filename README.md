# 夜纺 / NIGHT LOOM

MIMI feat. 初音ミク《よるつむぎ》的非官方文字 PV。一根朱线穿过纺锤、三叶结，在副歌里展开成花。镜头在三维线刻之间横移、推近、转页；日文与罗马音随人声点亮，简体中文留在画面下方。所有线刻和封面由本仓库的程序绘制，没有使用原 MV 或专辑封面画面。

**[下载 V2.1 成片与三张封面](https://github.com/SomeVincentZyuMaths/yorutsumugi-night-loom-pv/releases/tag/v2.1-bili-video)** · [MIMI 的原作](https://www.youtube.com/watch?v=PJrjwIlWVXA) · [B 站候选标题与投稿简介](docs/bilibili-v2.1.md)

[![三张封面，从左至右：暖纸花瓣与「夜纺」、蓝底纺锤与日文标题、绯色三叶结穿过两个汉字之间。](docs/covers-v2.1.jpg)](https://github.com/SomeVincentZyuMaths/yorutsumugi-night-loom-pv/releases/tag/v2.1-bili-video)

| 成品 | 下载 |
| --- | --- |
| **1080p60** · 03:12.500 · 11 个章节 · H.264 / AAC 立体声 | [MP4 母版](https://github.com/SomeVincentZyuMaths/yorutsumugi-night-loom-pv/releases/download/v2.1-bili-video/night-loom-v2.1-1080p60.mp4) |
| 横版 JPG 封面 · 1920 × 1080 | [01 纸上盛放](https://github.com/SomeVincentZyuMaths/yorutsumugi-night-loom-pv/releases/download/v2.1-bili-video/cover-01-bloom.jpg) · [02 蓝夜纺锤](https://github.com/SomeVincentZyuMaths/yorutsumugi-night-loom-pv/releases/download/v2.1-bili-video/cover-02-spindle.jpg) · [03 绯色线结](https://github.com/SomeVincentZyuMaths/yorutsumugi-night-loom-pv/releases/download/v2.1-bili-video/cover-03-trefoil.jpg) |

V2.1 是 V2 的排印小修：保留原有 11 个镜头与两朵花，换了英文图注字体，并修正转场时三叶结压住歌词的问题。本地另有 720p 分享版、12 秒样片、同帧对照和核验报告；它们不在 Release 里。

## 可下载的 SRT 字幕

| 字幕轨 | 每条字幕显示什么 |
| --- | --- |
| [纯中文字幕](subtitles/night-loom.zh-Hans.srt) | 只显示简体中文译文 |
| [日文＋罗马音](subtitles/night-loom.ja-romaji.srt) | 第一行日文原词，第二行罗马音，不含中文 |

点开文件后选择 **Download raw file** 即可保存。两轨各 30 条，共用本片的单曲时间轴，不需要调整偏移。装好下文的 Python 依赖后，运行 `python scripts/export_srt.py --fetch` 即可只获取歌词、核对读音并重建字幕，不下载音频。已有本地三行字幕时可省略 `--fetch` 离线导出，或用 `--check` 核对仓库文件。

## B 站播放实拍

播放到 **00:51**，左侧的日文与罗马音同步点亮，右侧是一轮由细线织成的月亮，中文译词留在下方。点击截图可查看原图。

[![B 站播放器 00:51 的画面：左侧分两行排日文与罗马音，右侧是带朱红环线的三维月球，下方是中文译词。](docs/bilibili-playback-v2.1.png)](docs/bilibili-playback-v2.1.png)

## 从代码重建

入口是 [`scripts/build.py`](scripts/build.py)。以下命令在 Windows 的仓库根目录执行；需要 `uv`、Python 3.12、`ffmpeg` / `ffprobe` 和 OpenGL 3.3。

```powershell
uv venv --python 3.12 .venv
$py = '.\.venv\Scripts\python.exe'
uv pip install --python $py -r scripts/requirements.txt

& $py scripts/build.py fetch          # 单曲音源、日中歌词、逐字时标和罗马音
& $py scripts/build.py mv             # 渲染 V2.1 的 1080p60 母版
& $py scripts/build.py covers --proof # 三张独立封面；另在 temp/ 存缩略图及裁切校样
```

- **素材**：[`fetch.py`](scripts/fetch.py) 读取平台公开接口；[`romaji.py`](scripts/romaji.py) 用专辑版核对读音，用单曲版逐字时间对齐。素材落在 `music/`、`lyric/`，均不入库。不读取账号或 Cookie；如平台不提供音源，请自行提供有权使用且与单曲时轴匹配的本地版本。
- **MV**：[`v21_release.py`](scripts/v21_release.py) 调用[镜头与调色](scripts/direction.py)、[三维线模](scripts/plates.py)和[字幕避让](scripts/v21.py)。`build.py mv --preview` 只出 12 秒带声样片；`build.py mv --full` 另出 720p、做逐帧避让和音轨核验。已有视频不会静默覆盖；确认替换才加 `--replace`。
- **封面**：[`v21_covers.py`](scripts/v21_covers.py) 独立运行，不需要下载歌曲或歌词。三张 JPG 与母版都在 `output/02.1-英文标注与避让/`；校样和运行缓存留在项目自己的 `temp/`。
- **字体**：随库附 Noto Serif JP / SC 的重命名子集（[日文 OFL](assets/fonts/OFL.txt)、[中文 OFL](assets/fonts/OFL-SC.txt)）。西文 Palatino Linotype / Corbel 取自本机，不分发系统字体；可用 `YORU_TITLE_FONT`、`YORU_LABEL_FONT` 指定相应文件。

分镜时间、罗马音对齐、离线重建和各版本校样见[制作手记](docs/production.md)。

## 署名与权利联系

- 原曲：《よるつむぎ》。词曲：**MIMI**；演唱：**初音ミク**。原作视频另署名插画 **ao**、混音 / 母带 **佐藤主税**。本作未使用原画。请支持 [MIMI 的原作视频](https://www.youtube.com/watch?v=PJrjwIlWVXA)。
- 字幕来源：[网易云单曲 1883383605](https://music.163.com/song?id=1883383605)。平台字段标注歌词贡献 `Emilia_official`、翻译贡献 `Orin_kkk`；中文 LRC 另有 `[by:雪村织]` 标签。按来源分别列出，不将录入、翻译和标签视作同一署名。
- 这是**非官方、非商业、纯兴趣的二次创作**。发布者不从本作获利，不代表原作者，也不主张已获得官方授权。原曲、歌词、录音、译文及相关形象的权益归各自权利人。仓库另提供上述两轨 SRT，不收录独立音源和原始歌词素材；原 V2.1 Release 附件仍只有带原声、烧录字幕的成片和三张封面。
- 如有权利、使用范围或署名问题，请通过[仓库 Issues](https://github.com/SomeVincentZyuMaths/yorutsumugi-night-loom-pv/issues)联系本二创发布者。我们会核实，并配合补署名、更正或下架。此说明不代替相应权利人的授权。
