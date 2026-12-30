# COS 场景重构系统

[English](README.en.md)　/　[读 Skill](skills/cosfusion/SKILL.md)　/　[试跑样例](skills/cosfusion/references/examples.md)　/　[图层规范](skills/cosfusion/references/plates.md)

从一张实拍人片和几张素材出发，在 Photoshop 里搭场景，让人站得住、光照得上、前后能分开。只用平面素材就能开始。已有 Blender 场景时，也可以分层渲染后转进 PS 完成融合。

[纯平贴怎么起稿](skills/cosfusion/references/flat-order.md)　/　[人物融图怎么改](skills/cosfusion/references/match-person.md)　/　[PS 一次建好七个辅助层](skills/cosfusion/references/portrait-stack.md)

## 纯平贴素材合成

| 融图前 · 素材平贴 | 融图后 · 光影融合 |
| :---: | :---: |
| ![人物站在岩地上，背后是巨型机甲，面部已打码](assets/thunder/before.webp) | ![机甲核心亮起，紫色雷光照亮人物发顶和双手，面部已打码](assets/thunder/after.webp) |

两张图里，人物和机甲的位置几乎没变。右图让胸前的紫光落到人物发顶，让电弧照亮摊开的手掌，再压暗脚底和岩石接触的地方。这样就能看出，人物站在光源前方，双脚踩在岩地上。

<details>
<summary>展开看这张图里的明暗差别，以及如何在 PS 里复查</summary>

| 看哪里 | 融图前 | 融图后 | 动手时先查什么 | 取样框（像素） |
| --- | ---: | ---: | --- | --- |
| 画面右掌 | 144 | 206 | 电弧朝向掌心的地方，指缝留暗 | 1382, 775, 18, 8 |
| 画面左前臂 | 153 | 139 | 掌心发光时，整条手臂仍有转折 | 1012, 806, 25, 12 |
| 胸前深色衣料 | 29 | 31 | 光可以落在扣件和衣料转角，别顺带冲灰整片黑布 | 1123, 807, 14, 17 |
| 画面左鞋下方 | 156 | 16 | 接触附近应与周围石面拉开差别 | 1067, 1286, 28, 9 |
| 两脚间的石面 | 191 | 74 | 两脚之间仍有石纹和反光，不连成一条死黑的线 | 1140, 1286, 32, 9 |

以上是两张 2415 × 1354 展示图在相同取样区域的近似灰度中位数，按 0–255 取整。取样框以左上角为原点，四个数依次是左边距、上边距、宽和高。选框可能含周围像素，多处处理共同影响读数。数字只用来解释这一对图，换图请重选区域。两图来自既有作品。下面的建层脚本用于新工程，不能单独复现这张成片。

**拿到分层稿可以这样试。** 先关发光，保留鞋底阴影，观察人物是否仍站稳。再只开右手附近的电弧和受光，查掌心、前臂和胸口是否有不同反应。最后恢复后方光源，看头发上缘、两肩和手套的转面，保留本来就有的暗缝。只有平面图时可按[照片间的接缝与旧影](skills/cosfusion/references/patches.md)规划重建。

</details>

**拿自己的图试一试**　附上人片或合成初稿，复制下面这段话。

> 请用 $cosfusion 检查这张纯平贴素材合成图。保留原构图、人物和服装，只用已有平面素材。找出最像贴上去的三处，分别说明光从哪里来、应该照到哪里、在 PS 里该改哪一层。先给方案，不改原图。

## 已经有 PS 工程，怎么开始？

1. 选中已经抠好的独立人物层。上方可以有原来的剪贴调整，下面保留场景。
2. 在桌面版 Photoshop 点“文件 → 脚本 → 浏览”，选 [prepare_portrait.jsx](skills/cosfusion/scripts/prepare_portrait.jsx)。脚本会创建未保存的副本，初始画面应当不变。
3. 在“接触影”层试一小段鞋底。点“人物提亮”的黑蒙版，用白色笔刷只放出一段受光。对比两处，再决定是否继续。[查看七层用法与限制](skills/cosfusion/references/portrait-stack.md)

这个操作不需要 Blender。光从哪里来、手和衣服谁在前面，仍按自己的照片判断。脚本不能自动抠出人物，也不会自动识别和保护脸。

## 知更鸟 · 星夜独唱｜从展会原片到舞台成片

<table>
<tr><th width="27%">01 · 展会原片</th><th width="73%">06 · 最终成片</th></tr>
<tr><td width="27%"><img src="assets/robin/01-photo.jpg" alt="展会上单脚站立、举着麦克风的知更鸟"></td><td width="73%"><img src="assets/robin/06-final.jpg" alt="知更鸟站在星空舞台上，银蓝长发与羽翼向两侧展开"></td></tr>
</table>

原片里只有一只脚着地。沿着这只鞋的鞋尖和鞋跟确定圆台高度，再向两侧扩展画面，给麦克风、翅膀和裙摆留出空间。最后补上鞋底的接触影和台面倒影，让人物站稳。

<details>
<summary>展开中间四步 · Blender 搭景与 Photoshop 分层合成</summary>

| 02 · Blender 搭景 | 03 · 分层组装空舞台 |
| :---: | :---: |
| ![圆台、围栏和两只错位画框](assets/robin/02-stage.jpg) | ![加入远处的城市、夜空、五线谱和舞台灯光](assets/robin/03-set.jpg) |
| **04 · 人物和麦克风对位** | **05 · 补入羽翼、发丝和裙摆** |
| ![按鞋底位置放回人物与麦克风](assets/robin/04-portrait.jpg) | ![让后发穿过翼前，前发绕过腰饰](assets/robin/05-costume.jpg) |

看第 04 步和第 05 步的腰线。先把后发放在手臂后面，再让一束前发从腰饰前绕过，最后用局部阴影交代前后距离。

</details>

这是作者已有的制作案例。最后一步包含人工调光调色。开源版尚未在这份工程上复测。

> 请用 $cosfusion 分析我的展会人片。保留人物和动作，先找承重脚和主光方向，再给出横版舞台的机位、Blender 分层方案和 PS 叠放顺序。只给方案，不改原图。

## 《守岸人》｜同一张图，两次融图

| 未使用 Skill · 初次融图 | 使用 Skill 后 · 再次融图 |
| :---: | :---: |
| ![初次融图，人物坐在水面上方，面部已打码](assets/moonlight/before.jpg) | ![再次融图，月光勾亮发缘，脚尖下有淡蓝色水纹，面部已打码](assets/moonlight/after.jpg) |

先看头发左侧的月光，再看手心的花瓣和脚下的水面。右图里，光从发丝边缘透出来，掌心接住了花瓣的暖色，脚尖也落在一圈发亮的水纹上。

<details>
<summary>展开局部对比 · 发丝逆光、脚尖水纹、掌心反光</summary>

| 未使用 Skill | 使用 Skill 后 |
| :---: | :---: |
| ![初次融图的发丝、水面和手部局部，面部已打码](assets/moonlight/details-before.jpg) | ![再次融图的发丝、水面和手部局部，面部已打码](assets/moonlight/details-after.jpg) |

</details>

两张图来自作者同一份 PSD 的两次实作，右图使用了当时的自用版 Skill。开源预览版尚未在这份工程上复测。所有展示图均已做面部打码。

## 这个 Skill 能做什么

**用人物的动作和光线决定场景怎么搭。** 从一张实拍出发，给人物安排能站稳的地面、真正碰得到的道具和说得通的光源。把远景、承托物、主体和前景分开留在 Photoshop，方便继续改图。

COS 场景重构系统（CosFusion）是一个中文 Agent Skill，附带七个可单独运行的工具。可以只问构图，也可以在有相应软件和操作权限的环境中实际制作。工具本身不调用在线模型，不要求填写 API 密钥。使用智能助手时，账号、联网和费用取决于你选择的宿主。

### 从你现在卡住的地方开始

| 手头的问题 | 可以照着做的步骤 |
| --- | --- |
| 只有人片和几张平面素材 | [选制作路线](skills/cosfusion/references/plan.md) · [平贴换景](skills/cosfusion/references/flat.md) · [处理交叉](skills/cosfusion/references/joins.md) |
| 进了 Blender，材质、灯光和倒影不听话 | [材质](skills/cosfusion/references/materials.md) · [灯光和透明物](skills/cosfusion/references/lighting.md) · [可移动分层](skills/cosfusion/references/passes.md) |
| PS 里怎么调都像贴纸 | [毛发和透纱](skills/cosfusion/references/edges.md) · [排查蒙版](skills/cosfusion/references/masks.md) · [给人物画光](skills/cosfusion/references/paint.md) |
| 水面或特效很假，成片颜色不对 | [水与倒影](skills/cosfusion/references/water.md) · [雾雪和粒子](skills/cosfusion/references/air.md) · [色彩与输出](skills/cosfusion/references/grade.md) |
| 担心调整衣服时改到脸 | [局部对照方法](skills/cosfusion/references/proof.md) · [只在明确要求时做的精修](skills/cosfusion/references/beauty.md) |

### 试一次客户返工

客户说“把灯关了”。灯罩还在，照到旁边的暖光消失了，地面依然能映出不亮的灯。客户再说“把整盏灯拿走”，才需要补回后面的墙和地砖。

![同一组场景依次为灯亮、熄灯和整盏灯移走，灰球受光与地面反射一起改变](assets/demo/states.jpg)

上图来自随包的 [Blender 灯具试验](skills/cosfusion/references/switches.md)。试着只看灰球靠灯的一侧和地面，再对照三种状态。实际项目里，这能帮你判断一盏灯需要分几层，哪些地方需要重渲。

- [纯平贴和三维两种做法的完整返工推演](skills/cosfusion/references/commission.md)讲解怎样让一面旗随时能挪，仍保住前后遮挡。
- [透明人片检查](skills/cosfusion/references/matte.md)能帮你分清发丝沾色和发丝变薄。也可看[手绘光的试笔与回退](skills/cosfusion/references/strokes.md)。
- 接到“有点假”的反馈，按[局部排错](skills/cosfusion/references/diagnose.md)先做一次能区分原因的对照。

### 人片能不能只换背景，脸和衣服都不动？

可以。把保留范围写在请求里。下面这个例子适合在横向扩图之前用，能先发现物体断在原画框边缘的问题。

> 用 $cosfusion 看我的竖拍人片。我要横向扩图，保留全部人物、妆面和动作。先指出原画框四边哪里有截断，帮我选往哪一侧扩。再用一个小样尺寸告诉我如何确定地面和握点。只给方案，不修改文件。

也可直接看[横幅扩图的坐标例子](skills/cosfusion/references/reframe.md)、[不同姿势的支撑](skills/cosfusion/references/contact.md)和[保护妆面的局部对照](skills/cosfusion/references/retouch-trials.md)。

## 先看它怎么用

假设你拍了一张靠栏杆的全身照，手掌搭在横杆上，围巾垂到栏杆前面。可以这样提问。

> 请用 $cosfusion 看这张人片。我想换成末班车站台，保留脸和衣服。先告诉我栏杆应该放在哪、围巾怎么压住栏杆、哪个地方最容易穿帮。先给方案，不改图。

这时应先核对手掌与鞋底两个位置。只要栏杆碰不到手，就先改机位或栏杆高度。手指、围巾和栏杆交叉的部分用局部遮罩处理。灯光与环境细节放到这之后再决定。[看完整推演](skills/cosfusion/references/examples.md)

## 安装到项目

1. 在 GitHub 仓库首页点 **Code → Download ZIP**。解压后，复制仓库里的整个 `skills/cosfusion` 文件夹到项目的 `.agents/skills/` 下。如果拿到的是独立包，直接复制其中的 `cosfusion` 文件夹即可。
2. 检查最终位置为 `.agents/skills/cosfusion/SKILL.md`。保留同级的 agents、references、scripts 和 LICENSE。若已有同名目录，先备份。
3. 用支持项目 Skill 的 Codex 在这个项目里开始新会话，输入 `$cosfusion` 并附上需求。仅做方案时，无需本地运行 Blender 或 Photoshop。

## 不用智能助手也能试

| 打开主体组 | 隐藏主体组 |
| :---: | :---: |
| ![晶体和小金环悬在展示台上](assets/demo/visible.jpg) | ![隐藏晶体和小金环后，展示台和背景大环仍然完整](assets/demo/hidden.jpg) |

这两张图来自本仓库脚本生成并在 Photoshop 中组装的演示工程。关掉「03 主体与投影」后，晶体和小金环一起消失。展示台、前景弧线和背景大环都应该留在原位。

下载后在一个可写的工作目录里解压。打开包含 SKILL.md 的 cosfusion 文件夹，在此打开终端。已能用命令启动 Blender 时，执行下面这一行。

~~~sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/render_stack.py -- --demo --out ../cf-demo01
~~~

运行后，在 cosfusion 同级的 cf-demo01 中查看四张 PNG、场景文件和清单。目录已存在时要换一个新名字。打开 Photoshop，选择「文件 → 脚本 → 浏览」，运行 [assemble.jsx](skills/cosfusion/scripts/assemble.jsx)，选中 cf-demo01，再另存 PSD。隐藏主体组即可查看完整背景。

| 你想做的事 | 需要准备什么 | 结果 |
| --- | --- | --- |
| 设计构图、排查合成问题 | 能读图的助手和有权使用的照片 | 机位、遮挡、用光与返工建议 |
| 生成演示或渲染自己的场景 | Blender 和 Cycles | 可叠放的 16 位透明 PNG 与清单 |
| 检查图层 | 可选，Python 3.10+ 和 Pillow | 画布、透明度、缺图与位深提示 |
| 对比改前改后 | 两张对齐的 8 位小样、Python 3.10+ 和 Pillow | [测量选定区域的变化](skills/cosfusion/references/proof.md)，不修改输入 |
| 核对透明边缘 | 两份 8 位 RGBA 预览与 Pillow | 分开统计颜色、透明度和保护区，按需输出对照图 |
| 试灯具三种状态 | 支持 Cycles 的 Blender 后台 | 亮灯、熄灯、移除各一张整景预览 |
| 给已有 PS 人物层准备光影与修色层 | 已分层 RGB 8/16 位文档与桌面版 Photoshop | 未保存的工程副本和七个可编辑辅助层 |
| 自动建组 | 支持 JSX 的 Photoshop 桌面版 | 一个新建的、尚未保存的分层文档 |

晶体分层演示使用程序生成的几何体。该演示的测试环境为 Windows、Blender 5.3.0 和 Photoshop 27.2.0，其他版本请先运行[小试验](skills/cosfusion/references/examples.md)。本仓库不包含这些软件或它们的许可证。

## 正式制作的边界

- 实拍人物仍需抠图、对位和局部融合。助手需要相应权限才能操作软件。渲染脚本只处理符合[集合规范](skills/cosfusion/references/plates.md)的工程或内置演示，无法凭一张参考图自动重建任意环境。
- 分开渲染会改变物体之间的反射、投影和间接光。玻璃、镜面和湿地等画面请保留整景基准，按需要单独补做贡献层。
- 使用可信的工程副本，保留原图。分享成果前检查素材授权、人物授权、隐藏图层和文件元数据。不要把工作素材放进公开仓库。

## 许可

仓库中的自编文档和脚本按 [GPL-3.0-or-later](LICENSE) 提供。使用、修改或再分发时请遵守相应条款。你自己的照片和另行取得的素材按各自的授权使用。

`assets/robin/`、`assets/thunder/` 和 `assets/moonlight/` 下的案例图片仅供展示，未按上述许可证授权。图片权利归各自权利人所有，另作他用请先取得相应授权。
