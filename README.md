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

按成片顺序收录 **11 张独立图版、9 种造型**。时间标记是对应镜头的起点；图版选用镜头内较容易认出轮廓的姿态，把原本在画面侧边的图形移到中央，保留对应的线模、墨色和纸纹。

这支 PV 把标题里的「つむぎ」理解成「紡ぎ」：把松散的纤维纺成线。于是画面从一支纺锤开始，让观众认着同一抹朱红往下看。线既能排成织面，也能画出月亮、花瓣和涟漪；扭转带、三叶结和针眼则分别让人看线怎么**回转、缠紧和穿过**，最后又绕回纺锤。下面的「原型」是看图时可以对照的实物或数学结构，「为什么选它」是本 PV 的画面设计，不代表 MIMI 对歌词或原作的解释。

安装上文的 Python 依赖后，运行 [`python scripts/render_plates.py`](scripts/render_plates.py) 即可重建 [`docs/plates/`](docs/plates) 中的 11 张 1280 × 720 JPG，不需要音频或歌词，也不会重渲视频。可加 `--out <目录>` 输出到别处。点击各图查看大图。

### 01 · 纺锤 / Silk Spindle · `00:00.000`

<a href="docs/plates/01-spindle.jpg"><img src="docs/plates/01-spindle.jpg" width="640" alt="深蓝纸面上的纺锤，朱线沿纱团外侧绕过"></a>

**它是什么、用来做什么：** 纺锤是手工纺线用的小转轴，不是拿来敲东西的锤子。有的会在细杆上套一个叫**纺轮**的配重圆盘，让它转得更稳、更久。以悬垂式为例：先把少量羊毛之类的纤维一点点抽细，让悬在下方的纺锤像陀螺一样旋转，把捻劲传到纤维上。松散的纤维扭抱在一起，就成了一段纱；把成纱绕到杆上，再抽出下一段。它不只是收纳现成线的线轴，而是把纤维变成线的工具，不用纺车就能操作。V&A 藏有一件[杆上还缠着线的西西里木纺锤](https://collections.vam.ac.uk/item/O361877/)，可以对照细杆和缠线的位置。

**为什么放在片头：** 「夜纺」先要有线，开场就从会产出线的器物讲起。图里两端露出来的才是杆，中间鼓起来的主要是夸张放大的缠纱；交叉细线表现纱一层压一层，最外面一抹朱红像刚找出来的线头。这样观众先能认住这根线，到下一镜看到它铺成一整片时，不会像突然换了一个无关的几何体。

### 02 · 经纬织面 / Woven Silk · `00:17.120`

<a href="docs/plates/02-loom.jpg"><img src="docs/plates/02-loom.jpg" width="640" alt="青色底上的经纬线弯成起伏织面"></a>

**它是什么、用来做什么：** 纺线得到的是一根根纱，织布才把它们排成面。织机先沿布的长度方向拉紧一排**经线**，再把**纬线**横着送过去。最容易观察的是平纹：一排纬线从经线上、下交替穿过，下一排把上下对调。这样两组原本分开的线互相约束，才不容易散开。参见 V&A 的[经纬织法介绍](https://www.vam.ac.uk/articles/indian-textiles/)。

**为什么紧接纺锤：** 这是全片第一次让「线」变成「面」。图形省去织机和纱线逐根挑压的细节，把两个方向画成一张贴着弯面的线网；较密的一组像布的细纹，另一组把弧面分开，边缘的朱线让观众跟得上面的走势。后面第 09 张会回到同一张织面，但从另一侧来看它。

### 03 · 环线月球 / Ringed Moon · `00:34.400`

<a href="docs/plates/03-moon.jpg"><img src="docs/plates/03-moon.jpg" width="640" alt="浅色细线织出的月球，外围掠过一道朱红装饰环"></a>

**它是什么：** 月球是地球的天然卫星。我们看见的月光来自它反射的阳光；从地球看过去，能看到的受光部分随相对位置变化，于是有了[月相](https://science.nasa.gov/moon/moon-phases/)。图里的密线是类似地球仪的经纬网，不是月表沟槽；朱红色的环也不是月球的环系，更不会造成月相。

**为什么选月亮：** 纺锤和织面已经交代了「纺」，月亮把标题里的「夜」变成一眼能认出的东西。它也把近处手上那一团线拉到天上的尺度：不用月面照片，还是让弧线一层层围出球体，用红环的前后遮挡给旋转增加深度。这样换了题材，画面仍然像出自同一套线刻图谱。

### 04 · 初绽 / Layered Petals · `00:51.450`

<a href="docs/plates/04-flower.jpg"><img src="docs/plates/04-flower.jpg" width="640" alt="暖纸上绕花心分层张开的薄线花瓣"></a>

**它是什么、在自然中有什么用：** 原型是围着花心层叠的[花瓣](https://openstax.org/books/biology-2e/pages/32-1-reproductive-development-and-structure)。在许多靠动物传粉的植物里，颜色、形状等特征会帮传粉者找到花；但这里没有对应某个指定物种。线刻取的是花心集中、瓣尖朝外、花瓣之间有遮挡的关系。

**为什么在第一次副歌开花：** 前面几镜的线大多在绕圈或绷成网。到这里，同样的细线从一个密集的中心往几个方向分开，轮廓一下子舒展开；背景也从冷暗的月夜切到暖纸，让细瓣的重叠仍然看得清。花不是突然出现的装饰，它把这段音乐的打开感做成了能看到的形状。第 10 张会把这个动作再做大一次。

### 05 · 扭转带 / Twisted Ribbon · `01:09.080`

<a href="docs/plates/05-ribbon.jpg"><img src="docs/plates/05-ribbon.jpg" width="640" alt="深蓝纸面上首尾反接、扭了半圈的莫比乌斯带"></a>

**它是什么、能用来说明什么：** [莫比乌斯带](https://mathworld.wolfram.com/MoebiusStrip.html)不是纺织器具，而是演示曲面怎么连接的数学模型。剪一条纸带，把一端扭半圈再与另一端粘住，然后沿纸带中间画线，不翻纸也会画到原本以为是「背面」的地方。沿着边缘走过一圈带身，会来到起点横截面的另一边；再走一圈才回到原点，所以看似两条边，其实是一条连续的边。

**为什么选这个形状：** 第 02 张的布面还有清楚的头尾，这里把像绸带的一片线格反扭后接成环。镜头一动，刚才朝着观众的一面会顺势转去背面，视线可以沿红边继续跟过去，而不必找一个新的起点。它让「回转」发生在形体本身，而不只是相机绕着一个普通圆环转。**成片约 01:19 看到的就是这一件。**

### 06 · 涟漪 / Sound Ripples · `01:24.910`

<a href="docs/plates/06-wave.jpg"><img src="docs/plates/06-wave.jpg" width="640" alt="青色曲面像有偏心波源，朱线从一处波峰掠过"></a>

**它是什么：** 往平静的水面滴下一滴水，受扰动的位置会向外传出一圈圈[涟漪](https://openstax.org/books/physics/pages/13-3-wave-interaction-superposition-and-interference)。看起来是整圈水在跑，实际向外传开的是表面的起伏，不是那一圈水整体平移。图里保留了偏离中心的波源和交替的波峰、波谷，但没有模拟水本身的运动。

**为什么在扭转带之后用它：** 前一件把视线往闭合的边上引，这一件则让视线从一处起伏往四周散开。程序把偏心的起伏叠到一张本来就在弯折的曲面上，朱线像恰好经过其中一道波峰。`Sound Ripples` 是用水纹来比喻声音留下的余波，不是把歌曲的频谱或波形直接画在这里。

### 07 · 三叶结 / Trefoil Knot · `01:41.240`

<a href="docs/plates/07-knot.jpg"><img src="docs/plates/07-knot.jpg" width="640" alt="暗红纸面上一条闭合的绳索打成三叶结"></a>

**它是什么、原来有什么用：** 生活里可以在绳头打一个**单结**当止挡，例如让绳尾不至于从比结略窄的孔里滑出去。给绳子打好这个结，再把绳子的两个自由端接成一圈，就得到[三叶结](https://mathworld.wolfram.com/TrefoilKnot.html)的实物类比。三瓣不是三个独立环，而是同一条闭合绳绕出来的；整条绳不剪断、不穿过自己，就无法把它拉成普通圆圈。

**为什么选三叶结：** 前面的线可以铺开、回转或向外散，这一镜让它第一次像真的被拉住：从图版这个角度看，一根粗绳在三处交叉，像是越绕越紧。模型用 41 股细线围着同一条闭合中心线绕，让观众既能看清整根绳的走向，也能在近处看到拧绳的纹理。暗红的底色把这段从青蓝水纹里分出来；下一镜则用针眼重新腾出一个让线通过的位置。

### 08 · 针眼 / Needle’s Eye · `02:05.720`

<a href="docs/plates/08-eye.jpg"><img src="docs/plates/08-eye.jpg" width="640" alt="纤细线束绕出开孔，可见收束处和孔内的留白"></a>

**它是什么、用来做什么：** 针尖负责穿过布料，针尾的小孔负责带线。把线头穿过孔后，针从布的一侧穿到另一侧时，线就能跟过去，反复操作才留下一连串针脚。伦敦博物馆的[一枚骨针](https://www.londonmuseum.org.uk/collections/v/object-116805/needle/)还能看到这样的开孔：原来的眼损坏后，有人又在针身稍低处开了一个孔。

**为什么只留下针眼：** 如果直接画一整根针，最先抢眼的会是细长针尖；这一镜真正想让人看的是**空出来、可以穿过去的位置**。所以拿掉针杆和针尖，只用线束挤出一个开口。它和上一镜都是弯弯绕绕的线，但三叶结的重点是交叉处收紧，这里反过来，是在密线之间给线头让路。

### 09 · 经面回返 / Woven Silk · `02:15.460`

<a href="docs/plates/09-loom.jpg"><img src="docs/plates/09-loom.jpg" width="640" alt="暮紫色的经纬织面从斜侧展开，朱线横过中段"></a>

**它是什么：** 仍是由经纬交错织成的布。这次更像一片已经离开织机、没有被绷紧的薄绸：它可以被掀起、折叠，原来规则的线网仍跟着整块布一起弯，而不是散回一根根纱。

**为什么同一张布再来一次：** 第 02 张让人认出经纬的秩序，第 09 张让人看成布之后能怎样动。这里不做第二个模型：复用原织面，把观察角度放斜并换成暮紫，让翻折的前后关系比织法本身更显眼。三叶结把线勒住、针眼放它穿过，这一镜再把画面打开成一片，比突然插入一个新物件更容易跟得上。

### 10 · 盛放 / Open Blossom · `02:31.860`

<a href="docs/plates/10-aster.jpg"><img src="docs/plates/10-aster.jpg" width="640" alt="暖纸上一朵盛放的多层大花，外瓣舒展，花心密集"></a>

**它是什么：** 和第 04 张一样，借的是花瓣围绕花心向外摊开的结构。这一次外部的两层安排了更多花瓣，每瓣也多用了几根细线，外瓣伸展、花心集中，远看就比初绽更饱满。`aster` 只是内部模型名，不代表在描绘真实的紫菀属植物，也不是给某朵实花做的生长模拟。

**为什么不是换一朵完全不同的花：** 如果初绽是「线原来也能开花」，第二次就应该能认出是同一个动作，但开得更足。保留暖纸、放射轮廓和红线，让两段副歌彼此对应；增加外瓣与瓣内线条，则让末段的画面达成第一次还没铺满的形状。它也是回到深蓝片尾前，最后一次把线放到最开。

### 11 · 收线 / Silk Spindle · `02:52.470`

<a href="docs/plates/11-spindle.jpg"><img src="docs/plates/11-spindle.jpg" width="640" alt="片尾回到倾向另一侧的蓝底纺锤，红线重绕到纱团上"></a>

**它是什么：** 还是开场那支纺锤，不过这次借的是纺完一小段后把成纱**绕回杆上**的动作。实际手纺会在牵纤维、加捻和绕纱之间反复交替；绕回去不是把布拆回纤维，也不是再给线加一个结。

**为什么让它收尾：** 开场是从绕着的纱里认出一根线，片尾再用同一份线模和深蓝纸面让这根线「收回来」。图版把锤杆转得更直一些，朱线从另一面绕过，观众看见的是同一件东西换了视角，而不是画面原样重播。中间那一连串织、绕、打结、开花，也就有了一个原路呼应的终点。

## 署名与权利联系

- 原曲：《よるつむぎ》。词曲：**MIMI**；演唱：**初音ミク**。原作视频另署名插画 **ao**、混音 / 母带 **佐藤主税**。本作未使用原画。请支持 [MIMI 的原作视频](https://www.youtube.com/watch?v=PJrjwIlWVXA)。
- 字幕来源：[网易云单曲 1883383605](https://music.163.com/song?id=1883383605)。平台字段标注歌词贡献 `Emilia_official`、翻译贡献 `Orin_kkk`；中文 LRC 另有 `[by:雪村织]` 标签。按来源分别列出，不将录入、翻译和标签视作同一署名。
- 这是**非官方、非商业、纯兴趣的二次创作**。发布者不从本作获利，不代表原作者，也不主张已获得官方授权。原曲、歌词、录音、译文及相关形象的权益归各自权利人。仓库另提供上述两轨 SRT，不收录独立音源和原始歌词素材；原 V2.1 Release 附件仍只有带原声、烧录字幕的成片和三张封面。
- 如有权利、使用范围或署名问题，请通过[仓库 Issues](https://github.com/SomeVincentZyuMaths/yorutsumugi-night-loom-pv/issues)联系本二创发布者。我们会核实，并配合补署名、更正或下架。此说明不代替相应权利人的授权。
