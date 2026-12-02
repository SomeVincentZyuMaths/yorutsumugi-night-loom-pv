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

[![哔哩哔哩｜播放《夜纺》文字 PV](https://img.shields.io/badge/Bilibili-Watch-00A1D6?style=for-the-badge&logo=bilibili&logoColor=white)](https://www.bilibili.com/video/BV1WE16zHEUD)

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

## 三维线刻图鉴

按成片顺序收录 **11 张独立图版、9 种造型**。时间标记是对应镜头的起点；图版选用镜头内较容易认出轮廓的姿态，把原本在画面侧边的图形移到中央，保留对应的线模、墨色和纸纹。下文的「原型」是读图时可以对照的器物、自然现象或数学形状，并非对某件藏品或原专辑封面的复刻。

安装上文的 Python 依赖后，运行 [`python scripts/render_plates.py`](scripts/render_plates.py) 即可重建 [`docs/plates/`](docs/plates) 中的 11 张 1280 × 720 JPG，不需要音频或歌词，也不会重渲视频。可加 `--out <目录>` 输出到别处。点击各图查看大图。

### 01 · 纺锤 / Silk Spindle · `00:00.000`

<a href="docs/plates/01-spindle.jpg"><img src="docs/plates/01-spindle.jpg" width="640" alt="深蓝纸面上的纺锤，朱线沿纱团外侧绕过"></a>

**现实原型：[手纺用的纺锤](https://collections.vam.ac.uk/item/O361877/)，以及绕在锤杆上的纱团。** 两端露出的细杆给出中轴，交叉螺旋像层层卷起的纱，朱红色的一股则沿外壳走过。开场借这个形状交代了整片的「线」从哪里来。

### 02 · 经纬织面 / Woven Silk · `00:17.120`

<a href="docs/plates/02-loom.jpg"><img src="docs/plates/02-loom.jpg" width="640" alt="青色底上的经纬线弯成起伏织面"></a>

**现实原型：[织物的经线与纬线](https://www.vam.ac.uk/articles/indian-textiles/)。** 织布时，纬线横穿绷起的经线；图形只取这两组走向，把它们画在同一张折起的曲面上。它不是织机模型，也没有逐根模拟纱线交替压上、穿下。

### 03 · 环线月球 / Ringed Moon · `00:34.400`

<a href="docs/plates/03-moon.jpg"><img src="docs/plates/03-moon.jpg" width="640" alt="浅色细线织出的月球，外围掠过一道朱红装饰环"></a>

**现实原型：月球；画法借用地球仪的网格。** 密线撑出球体，红环像从前景绕到背后的排印标记。那道环是虚构装饰，不是月球的环系；暗部也不是按[月相](https://science.nasa.gov/moon/moon-phases/)做的天文模拟。

### 04 · 初绽 / Layered Petals · `00:51.450`

<a href="docs/plates/04-flower.jpg"><img src="docs/plates/04-flower.jpg" width="640" alt="暖纸上绕花心分层张开的薄线花瓣"></a>

**现实原型：围绕花心放射排列、彼此掩叠的[花瓣](https://openstax.org/books/biology-2e/pages/32-1-reproductive-development-and-structure)。** 程序不是在描一朵指定花种，而是让多组细线沿每一瓣弯折。浅色纸面让重叠的线也能看清，像从月夜翻到一页浅色的植物图谱。

### 05 · 扭转带 / Twisted Ribbon · `01:09.080`

<a href="docs/plates/05-ribbon.jpg"><img src="docs/plates/05-ribbon.jpg" width="640" alt="深蓝纸面上首尾反接、扭了半圈的莫比乌斯带"></a>

**数学原型：[莫比乌斯带](https://mathworld.wolfram.com/MoebiusStrip.html)。** 剪一条纸带，把一端扭半圈再和另一端接起来，就能做出实体原型。图里的线格也以横向翻转后的次序首尾接合；跟着红色边缘走一圈，会到达起点横截面的另一边。**成片约 01:19 看到的就是这一件。**

### 06 · 涟漪 / Sound Ripples · `01:24.910`

<a href="docs/plates/06-wave.jpg"><img src="docs/plates/06-wave.jpg" width="640" alt="青色曲面像有偏心波源，朱线从一处波峰掠过"></a>

**现实原型：水面受扰后传开的[涟漪](https://openstax.org/books/physics/pages/13-3-wave-interaction-superposition-and-interference)。** 模型把从偏心位置向外排列的起伏叠到一张本就弯曲的面上，再用线勾出波峰和凹谷。英文名里虽有 Sound，这不是从歌曲音轨画出的波形，也不是流体仿真。

### 07 · 三叶结 / Trefoil Knot · `01:41.240`

<a href="docs/plates/07-knot.jpg"><img src="docs/plates/07-knot.jpg" width="640" alt="暗红纸面上一条闭合的绳索打成三叶结"></a>

**实物类比：给一根绳子打一个单结，再把两头接起来。** 数学上是 [`(2,3)` 环面结](https://mathworld.wolfram.com/TrefoilKnot.html)。图里的粗绳由 41 股细线沿同一条闭合中心线绕出，三瓣和交叉都是同一根绳的不同部分，并不是三个扣在一起的圆环。

### 08 · 针眼 / Needle’s Eye · `02:05.720`

<a href="docs/plates/08-eye.jpg"><img src="docs/plates/08-eye.jpg" width="640" alt="纤细线束绕出开孔，可见收束处和孔内的留白"></a>

**现实原型：缝衣针上让线穿过的[小孔](https://www.londonmuseum.org.uk/collections/v/object-116805/needle/)。** 这里没有针杆和针尖，保留的是细线绕着开口收束、让中央仍可穿过的轮廓。它与三叶结形成反差：上一张看一根绳怎么打结，这一张看线还可以从哪里通过。

### 09 · 经面回返 / Woven Silk · `02:15.460`

<a href="docs/plates/09-loom.jpg"><img src="docs/plates/09-loom.jpg" width="640" alt="暮紫色的经纬织面从斜侧展开，朱线横过中段"></a>

**现实原型仍是织物的经纬。** 这一镜复用第 02 张的线模，换成更斜的姿态和暮紫配色，让曲面的前后翻折更明显。前一张在交代线如何织成面；这一张更像完成的薄绸被风掀起。

### 10 · 盛放 / Open Blossom · `02:31.860`

<a href="docs/plates/10-aster.jpg"><img src="docs/plates/10-aster.jpg" width="640" alt="暖纸上一朵盛放的多层大花，外瓣舒展，花心密集"></a>

**现实原型：盛开时多层向外舒展的花瓣。** 它沿用第 04 张的花形规则，增加外面两层的花瓣数量，也增加每瓣的细线，让轮廓比第一次开花更饱满。`aster` 是内部模型名，不是对真实紫菀属植物的描绘。

### 11 · 收线 / Silk Spindle · `02:52.470`

<a href="docs/plates/11-spindle.jpg"><img src="docs/plates/11-spindle.jpg" width="640" alt="片尾回到倾向另一侧的蓝底纺锤，红线重绕到纱团上"></a>

**回到开场同一支纺锤。** 线模没有换，转到更直立的姿态后，朱线也从另一面绕过。织面、结和花都看完了，片尾用一根重新绕回锤杆的线收束。

## 署名与权利联系

- 原曲：《よるつむぎ》。词曲：**MIMI**；演唱：**初音ミク**。原作视频另署名插画 **ao**、混音 / 母带 **佐藤主税**。本作未使用原画。请支持 [MIMI 的原作视频](https://www.youtube.com/watch?v=PJrjwIlWVXA)。
- 字幕来源：[网易云单曲 1883383605](https://music.163.com/song?id=1883383605)。平台字段标注歌词贡献 `Emilia_official`、翻译贡献 `Orin_kkk`；中文 LRC 另有 `[by:雪村织]` 标签。按来源分别列出，不将录入、翻译和标签视作同一署名。
- 这是**非官方、非商业、纯兴趣的二次创作**。发布者不从本作获利，不代表原作者，也不主张已获得官方授权。原曲、歌词、录音、译文及相关形象的权益归各自权利人。仓库另提供上述两轨 SRT，不收录独立音源和原始歌词素材；原 V2.1 Release 附件仍只有带原声、烧录字幕的成片和三张封面。
- 如有权利、使用范围或署名问题，请通过[仓库 Issues](https://github.com/SomeVincentZyuMaths/yorutsumugi-night-loom-pv/issues)联系本二创发布者。我们会核实，并配合补署名、更正或下架。此说明不代替相应权利人的授权。
