# COS 场景重构系统

[English](README.en.md)　/　[读 Skill](skills/cosfusion/SKILL.md)　/　[试跑样例](skills/cosfusion/references/examples.md)　/　[图层规范](skills/cosfusion/references/plates.md)

从一张 COS 实拍出发，在 Blender 里搭景、分层渲染，再到 Photoshop 里融图。已有平面素材也能直接用。下面是三组实作对比和一个可以自己跑的分层演示。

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

## 纯平贴素材合成

| 融图前 · 素材平贴 | 融图后 · 光影融合 |
| :---: | :---: |
| ![人物站在岩地上，背后是巨型机甲，面部已打码](assets/thunder/before.webp) | ![机甲核心亮起，紫色雷光照亮人物发顶和双手，面部已打码](assets/thunder/after.webp) |

两张图里，人物和机甲的位置几乎没变。右图让胸前的紫光落到人物发顶，让电弧照亮摊开的手掌，再压暗脚底和岩石接触的地方。这样就能看出，人物站在光源前方，双脚踩在岩地上。

**拿自己的图试一试**　附上人片或合成初稿，复制下面这段话。

> 请用 $cosfusion 检查这张纯平贴素材合成图。保留原构图、人物和服装，只用已有平面素材。找出最像贴上去的三处，分别说明光从哪里来、应该照到哪里、在 PS 里该改哪一层。先给方案，不改原图。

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

**用人物的动作和光线决定场景怎么搭。** 从一张实拍出发，给人物安排能站稳的地面、真正碰得到的道具和说得通的光源。把远景、承托物、主体和前景分开交到 Photoshop，方便继续改图。

COS 场景重构系统（CosFusion）是一个中文 Agent Skill，附带三个可单独运行的工具。可以只问构图，也可以在有相应软件和操作权限的环境中实际制作。工具本身不调用在线模型，不要求填写 API 密钥。使用智能助手时，账号、联网和费用取决于你选择的宿主。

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
| 自动建组 | 支持 JSX 的 Photoshop 桌面版 | 一个新建的、尚未保存的分层文档 |

演示使用程序生成的几何体。测试环境为 Windows、Blender 5.3.0 和 Photoshop 27.2.0，其他版本请先运行[小试验](skills/cosfusion/references/examples.md)。本仓库不包含这些软件或它们的许可证。

## 正式制作的边界

- 实拍人物仍需抠图、对位和局部融合。助手需要相应权限才能操作软件。渲染脚本只处理符合[集合规范](skills/cosfusion/references/plates.md)的工程或内置演示，无法凭一张参考图自动重建任意环境。
- 分开渲染会改变物体之间的反射、投影和间接光。玻璃、镜面和湿地等画面请保留整景基准，按需要单独补做贡献层。
- 使用可信的工程副本，保留原图。分享成果前检查素材授权、人物授权、隐藏图层和文件元数据。不要把工作素材放进公开仓库。

## 许可

仓库中的自编文档和脚本按 [GPL-3.0-or-later](LICENSE) 提供。使用、修改或再分发时请遵守相应条款。你自己的照片和另行取得的素材按各自的授权使用。

`assets/robin/`、`assets/thunder/` 和 `assets/moonlight/` 下的案例图片仅供展示，未按上述许可证授权。图片权利归各自权利人所有，另作他用请先取得相应授权。
