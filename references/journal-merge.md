# 期刊图件与版式观察

J1–J7 于 2026-12-12 复核。J1 看 Fig. 1、4，J2 看 Fig. 1、3，J3 看 Fig. 1、2，J4 看 Fig. 1–3，J5–J7 各看 Fig. 1 与下列指定图。网页图和首发 PDF 用于核对可以直接见到的面板关系。投稿规格见 §3，可迁移的检查见[组图构图规范](composition.md)。

| 标记 | 证据 |
|---|---|
| P | 原审阅由 PDF 提取。J6 是全文混合的文本与线条统计，分类并非逐轴标注。本次另按图版区域复测 J6、J7 字号 |
| I | 从网页图估计。假定图宽 183 mm 的换算只作比较，精确印刷字号、线宽和原始色值需要原始矢量文件或实测版面 |
| V | 目视观察面板的相对位置、线条、颜色或类型 |

下表未标 P 的物理尺寸与取色均按 I/V 理解。写有像素范围、色值与近似 pt 的同一单元格仍属于估计。

## J9 · 从流程到多指标评价

Qu 等，[CRISPR-GPT for agentic automation of gene-editing experiments](https://www.nature.com/articles/s41551-025-01463-z)，*Nature Biomedical Engineering*，2025 年在线发表。出版方在[更正说明](https://www.nature.com/articles/s41551-025-01589-0)中修正 Fig. 4 的图例颜色。本文只讨论版面。下表的图号对应原文六张主图，J9-F3 与 J9-F3b 分别记录整体布局与其中的统计面板。

| 文献图号 | 观察重点 | 在新图中如何检验 |
|---|---|---|
| [F1](https://www.nature.com/articles/s41551-025-01463-z) | 共享输入只出现一次。三路分别看到趋势、变化和记录缺口 | 沿每条线向右读，核对图形与末端问题能否逐行对应 |
| [F2](https://www.nature.com/articles/s41551-025-01463-z) | 上部讲匹配关系，下部用一条横向步骤带讲先后顺序 | 从任一配对连线找回左右两项。单侧缺失保留在中列 |
| [F3](https://www.nature.com/articles/s41551-025-01463-z) | 指标定义在上，通栏流程在中，读数在下 | 先标明各指标的方向，再比较同一指标下的两种结果 |
| [F3b](https://www.nature.com/articles/s41551-025-01463-z) | 相同颜色跨三块图复用，一处图例覆盖全部系列 | 核对左右轴的单位与范围。跨轴只能比模式，不能直接比高度 |
| [F4](https://www.nature.com/articles/s41551-025-01589-0) | 三个面板宽度随组数改变，图例逐行就近放置 | 逐项核对 b、d、f 中每个色块与系列名。对比更正页左右两栏可见，柱高相同仍可能因图例错误产生相反解读 |
| [F5](https://www.nature.com/articles/s41551-025-01463-z) | 顶部概览，左下定量分项，右下定性观察 | 对同一维度先读概览，再查分项数值和散点，最后核对右侧文字。避免用雷达图面积排名 |
| [F6](https://www.nature.com/articles/s41551-025-01463-z) | 左侧给出记录去向，右侧和底行展示同步变化及分布 | 各阶段分母与留存图应一致。底部各列共用纵向参考线的位置与横轴范围 |

**来源及版本**　F3b 见[论文 PDF](https://www.nature.com/articles/s41551-025-01463-z.pdf)第 5 页。F4 见[更正 PDF](https://www.nature.com/articles/s41551-025-01589-0.pdf)第 1 页标有 Corrected 的三张统计图。图件 © Qu 等，2025，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。另有署名的第三方素材遵循各图说明。

[图号索引](../assets/reference-set/journal/index.md)提供版式观察及对应的自绘例子。查图可用 `python scripts/reference_set.py select panel nbe2025 rating` 或 `python scripts/reference_set.py show J9-F2 J9-F4 J9-F5`。

## J8 · 从通栏到逐项比较

Raghavan 等，[Rational engineering of minimally immunogenic nucleases for gene therapy](https://doi.org/10.1038/s41467-024-55522-1)，Nature Communications (2025)。四幅主图分别见原文 PDF 第 3、5、6、8 页。[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，第三方图件以原文标注为准。

| 原图 | 适用情形 | 迁移时核对 |
|---|---|---|
| [J8-F1](https://www.nature.com/articles/s41467-024-55522-1/figures/1) | 总览接局部，长坐标接明细 | 局部起止端要与原区间一致，缩放后保留参照位置 |
| [J8-F2](https://www.nature.com/articles/s41467-024-55522-1/figures/2) | 原始观察与统计图逐列对照 | 使用同一组序，各量程独立标度 |
| [J8-F3](https://www.nature.com/articles/s41467-024-55522-1/figures/3) | 基准与分组比较并列，尾排嵌明细 | 比较宽度按组数分配，窄列和图例各自对齐 |
| [J8-F4](https://www.nature.com/articles/s41467-024-55522-1/figures/4) | 一页同时容纳总览、配对、分组和次级读数 | 给总览留通栏。主比较可跨行。下排多个读数共享基线。按研究问题选图，不照搬断轴、检验或分组定义 |

## 1. 材料与可达性

| # | 论文 | 标识 | 原审阅材料与本版补查 |
|---|---|---|---|
| J1 | Precise DNA base editing using AlphaFold3-based contact modelling | Nature 2026, [10.1038/s41586-026-10794-z](https://www.nature.com/articles/s41586-026-10794-z) | 正文与 5 张主图（1200 px）✔；PDF 需订阅 ✘ |
| J2 | Mitochondrial base editor induces substantial nuclear off-target mutations | Nature 2022, [10.1038/s41586-022-04836-5](https://www.nature.com/articles/s41586-022-04836-5) | 正文与 5 张主图 ✔；PDF 需订阅 ✘ |
| J3 | De novo design of cysteine proteases | Nature 2026, [10.1038/s41586-026-11143-w](https://www.nature.com/articles/s41586-026-11143-w) | 正文与 5 张主图 ✔；PDF 需订阅 ✘ |
| J4 | Atomic functional site scaffolding in biopolymers with RFdiffusion3 | Science 2026, [10.1126/science.aeh2982](https://www.science.org/doi/10.1126/science.aeh2982) | 原次查询受限。本版补读华盛顿大学 IPD 公开的 Science First Release PDF，观察 Fig. 1–3（V） |
| J5 | The past, present and future of de novo protein design | Nature 2026, [10.1038/s41586-026-10328-7](https://www.nature.com/articles/s41586-026-10328-7) | 原次读取正文与 4 张主图。本次确认[作者机构 PDF](https://www.bakerlab.org/wp-content/uploads/2026/05/s41586-026-10328-7.pdf)，原图参数仍沿用 I/V 记录 |
| J6 | Atom-level enzyme active site scaffolding using RFdiffusion2 | Nat Methods 2026（2025 在线）, [10.1038/s41592-025-02975-x](https://www.nature.com/articles/s41592-025-02975-x) | **PDF 可解析**（14 页，210×279 mm）✔ |
| J7 | Atomically accurate de novo design of antibodies with RFdiffusion | Nature 2025, [10.1038/s41586-025-09721-5](https://www.nature.com/articles/s41586-025-09721-5) | **PDF 可解析**（29 页）✔ |

J5 另查 Fig. 2，J6 查 Fig. 3，J7 另查 Fig. 2、4、5。J6、J7 提供既有 PDF 提取记录。J1/J2/J3/J5 的尺寸是按同一假定宽度换算的估计。J4 补充视觉观察，不用于推定字号、描边或色值。

---

## 2. 逐篇风格要素对照表

### J1 · Nature 2026，AlphaFold3 contact modelling

| 维度 | 观察 | 出处 |
|---|---|---|
| 排版 | 七个面板采用不对称栅格。a 的五个细框按上三下二折返，b 的流程位于其下。c 是右侧高窄的定位与细节图，其下是紧凑的 f/g。d/e 是左下数据区。面板靠留白分隔 | Fig. 1 |
| 排版 | 10 个 panel（a–j），a 用三段小标题 Input / Contact modelling / Output + 细横线划区；c 为"结构域轨道 + 棒棒糖图"组合；i 为 2×2 小多图。每个散点图内部 x/y 范围匹配，不同小图的量程各自标明 | Fig. 4 |
| 配色 | Fig. 1e 的两幅热图分别用淡紫与蓝的顺序色，Fig. 4b 的三角矩阵用蓝白红发散色 | Fig. 1a/e、Fig. 4b |
| 配色 | 近似取样：石板蓝 `#7890b8`、浅蓝 `#a8c0d8`、砖红 `#d87878`、紫 `#7878a8`（I） | Fig. 1 全图 |
| 粗细 | 结构示意描边细（约 0.5–0.75 pt），关系连线 0.75–1 pt，箭头小；热图无单元格描边 | Fig. 1a、Fig. 4a |
| 字体 | 无衬线 grotesque，panel 字母约 8 pt 粗体小写；坐标与图注约 6–7 pt；Fig. 1f/g 的 ρ 和 P 在左上，n 在右下。Fig. 4h 的 n 在各列上端 | Fig. 1f/g、Fig. 4h |
| 异形图 | 三角相关矩阵（只画上三角 + 边标签）、棒棒糖图、雷达图（4 轴特异性）、环状基因组图 | Fig. 4b/c/e/j、Fig. 1d |

### J2 · Nature 2022，mitochondrial base editor off-target

| 维度 | 观察 | 出处 |
|---|---|---|
| 排版 | a 是竖向流程，b 是五环位置总览，c 以四个位点列对齐 15 行信号轨迹，各自注明读数范围。d 展开局部读段。靠留白与虚线框区分层次 | Fig. 1 |
| 排版 | a 热图以虚线框圈住感兴趣区域。f 分成 12 个位点组，每组以短列比较，图中分别标示 0–10 和 0–1% 的局部色阶 | Fig. 3 |
| 配色 | 环状图为五条浅色环带，蓝绿色点配黑色轮廓；热图以蓝色为主 `#3078a8` | Fig. 1b、Fig. 3a/f |
| 粗细 | 轨迹基线 0.5 pt；刻度线 0.25 pt；虚线框 0.5 pt、短划约 4 pt；比例尺带双箭头 + "2 kb" 文字 | Fig. 1c/d、Fig. 3b |
| 字体 | panel 字母 8 pt 粗体；行标签斜体（ND6-L1397-N-pd-rep1）；刻度数字 4.5–5 pt | Fig. 1c |
| 异形图 | UpSet 图（交集柱 + 点矩阵）、多轨迹叠加图、读段堆叠（dashed inset） | Fig. 3c、Fig. 1c/d |

### J3 · Nature 2026，de novo cysteine proteases

| 维度 | 观察 | 出处 |
|---|---|---|
| 排版 | a 是横向的状态序列，b 中三组全景各自用虚线来源框、角点引线和实线放大框，同向并排。c 占下方较大的左区，d/e 在右侧上下排列 | Fig. 1 |
| 配色 | 结构按链着色：青 `#2ea3a3`、珊瑚 `#e05a5a`、琥珀 `#e8c15a`、蓝 `#4a90c2`、紫 `#9b8ac4`；构建模块用实色块（青/深灰/珊瑚/紫）+ 白字 | Fig. 1b、Fig. 1c |
| 粗细 | 结构带（ribbon）本身约 0.5–0.8 pt 描边；放大框 1.5 pt；引线 0.5 pt 虚线 | Fig. 1b |
| 字体 | 组标题居中、正文体 7 pt；panel 字母 8 pt；构建模块内文字反白 7 pt | Fig. 1a–c |
| 异形图 | 放大镜式黑框 + 虚线引线；构建示意（色块串）；电泳条带按组排列 | Fig. 1b/c/d |
| 排版 | b–d 每行一个对象，各列为全景与局部、时间曲线、拟合。各列只标一次字母，每行注明实际量程。下方 e–h 转为四幅独立图 | [Fig. 2](https://www.nature.com/articles/s41586-026-11143-w/figures/2) |

### J4 · Science 2026，RFdiffusion3

| 图 | 视觉观察（V） | 可复用的排版选择 |
|---|---|---|
| Fig. 1A–B | A 将状态示例置于共用列栅格，配一根横向推进箭头及一组阶段标签。B 的五个输入汇入一个共享模块，再展开为五个输出 | 需要对应的输入、状态和输出对齐，省掉重复的阶段标签和长交叉线 |
| Fig. 1C–D | 下排由宽流程图和较窄的数据图组成，面板靠留白区分。数据图的分系列用紧凑图例。面板为粗体大写 A–D | 按内容分配宽度。面板字母遵循目标刊要求 |
| Fig. 2–3 | Fig. 2 的 A/B 与 C/D 各自上下组织，E/F 与 G/H 横向相邻并分配不同宽度。Fig. 2G 的局部放大用来源框和引线。Fig. 2A 给离散颜色键，B 使用独立连续色条 | 把回答同一问题的证据就近排列。保持可比面板的栅格和方向，分开解释不同颜色含义 |

[Science First Release PDF，图版始于 PDF 第 12 页](https://www.ipd.uw.edu/publication-pdfs/539/50aeeea9b95a13250f30d637eaeed004/science.aeh2982.pdf#page=12)

### J5 · Nature 2026，de novo protein design（Review）

| 维度 | 观察 | 出处 |
|---|---|---|
| 排版 | 11 个面板用目录式拼版。a/b 在首行并排，其他各带按内容分配不同栏宽。面板标题多紧随字母，例如「c Soluble proteins」。j/k 的橙色虚线标出特定结构 | Fig. 1 |
| 排版 | a–c 三个面板。a 用一根横向箭头串起六帧。b/c 用细横线跨过同类对象，名称贴在下方 | Fig. 2 |
| 配色 | 结构渲染统一蓝—紫双色（`#6090c0` / `#7878a8`），灰为半透明表面；橙虚线仅用于晶胞；无其它高饱和色 | Fig. 1f–k |
| 粗细 | 虚线圆（对称性）0.75 pt、短划 4 pt；晶胞虚线 0.75 pt 橙色；箭头 0.75 pt | Fig. 1f–k |
| 字体 | panel 字母 8 pt，标题 7 pt 半粗；结构下方注释 6.5 pt；无坐标轴 | Fig. 1c–k |
| 异形图 | 结构并置（同色指向相同组分，比较尺寸还需比例尺）、虚线对称性圈、阶段时间线 | Fig. 1、Fig. 2a |

### J6 · Nature Methods 2026（2025 在线），RFdiffusion2（PDF 实测）

| 维度 | 观察 | 出处 |
|---|---|---|
| 图版实测 P | 只取第 6 页图版。字母 a–e 为 9.3 pt，组标题 6.5 pt，刻度 5.5 pt，柱顶数字 4.5 pt。Fig. 1b 仅在首列示范局部连线，后续各列按上下位置对应 | [Fig. 3](https://www.nature.com/articles/s41592-025-02975-x/figures/3)、[Fig. 1](https://www.nature.com/articles/s41592-025-02975-x/figures/1) |
| 字体 | PDF 文本 span 分布：5.5 pt（347）、6.5 pt（115）、7.0 pt（278）、4.5 pt（80）、8.0–8.3 pt（566+397+212）。面板字母目视为较粗的正体，计数包括整份 PDF 的文字 | PDF 全文 span 统计 |
| 字体名 | `GraphikNaturel-Regular` / `-Semibold` / `-RegularItalic`（图内），`HardingText-Regular`（正文），`ArialMT`（少量） | PDF 字体表 |
| 粗细 | PDF 描边宽度分布：0.25 pt（224）、0.11 pt（72）、0.23/0.28 pt（50/106）、0.46–0.60 pt（97/46/249）、1.81 pt（5）。图中可见轴线、网格和强调框，计数没有逐条匹配到这些角色 | PDF drawing 统计 |
| 配色 | `#006699`（蓝，233）、`#ED1C23`（红，221）、`#47B4AB`（青，172）、`#F5BD5C`（琥珀，63）、`#4499E7`（浅蓝，92）、`#E2F4F0`（极浅青，48）、`#D1D1D1`（浅灰，128）、`#57625B`（灰绿，991） | PDF fill 与 stroke 统计 |
| 排版 | a 采用中性灰饼图。b 的分组汇总在上，c 通栏按个案给出细节，共用七组的次序和系列色。c 按各组样本数占宽，组界与 b 的等宽柱组无须对齐。d 是密度曲线与结构缩略，e 是矩阵 | Fig. 3 |
| 图形语汇 | 柱顶标数值；点阵用虚线分区；密度曲线用浅青填充 + 灰网格；热图 3×3 带右侧色条（0–18） | Fig. 3b/c/d/e |

### J7 · Nature 2025，RFdiffusion antibodies（PDF 实测）

| 维度 | 观察 | 出处 |
|---|---|---|
| 字体 | 图版实测 P，主体 6 pt，字母 8 pt。原统计的 14 pt 来自页眉，7 pt 来自图注 | Fig. 4，第 8 页 |
| 粗细 | 0.25 pt（91）、0.5/0.51 pt（17/16）、1.39 pt（16） | 同上 |
| 配色 | Fig. 1b 单域呈粉色，b/c 的小矩阵用粉、蓝、灰分区，d 的两种定位用橙和品红。重链藏蓝与轻链粉的定义见 Fig. 5 图注 | Fig. 1b–d、[Fig. 5](https://www.nature.com/articles/s41586-025-09721-5/figures/5) |
| 排版 | a 是横向状态链，b/c 并列比较路线。d 由居中的共同对象分出两个以颜色区分的分支。e 是三阶段流程，f 的三个角色用上下堆叠的矩形框表示 | Fig. 1 |
| 字体 | 图版实测 P，流程阶段标题与输入清单约 5.6 pt，字母 8 pt 粗体 | Fig. 1e/f |
| 异形图 | 竖向色块流程图（f）、三阶段"命令 → 输入"卡片（e）、噪声分布小图嵌入结构图（a） | Fig. 1e/f |

---

## 3. 如何应用这些观察

Nature 主图按官方作者指南使用 89 或 183 mm 宽、最大 170 mm 高。一般文字 5–7 pt，面板字母 8 pt、正体粗体小写。按最终稿类型和阶段核对文件格式及图像分辨率。[尺寸与面板](https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/)、[文字与导出](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/)

| 观察 | 应用 |
|---|---|
| J6/J7 的细轴线与粗面板字母 | 用线条、层级和留白把轴、数据与注释区分清楚。4.5 pt 和 0.11 pt 保留作 PDF 观测值。Nature 预设依照官方规格 |
| J1/J6 展示较密的数据图，J3/J5 容纳大量结构或示意图 | 按主结论与证据分配画幅。并排面板服务比较，跨栏面板服务总览或复杂信息 |
| J2 多轨迹和 UpSet，J3/J4 局部与全景，J7 阶段式方法图 | 基因组位置共用坐标。集合交集配矩阵 key。局部用来源框和引线。过于复杂的流程可先概览，再放大关键部分 |
| 多篇示例里有紧凑图例、直接标注和局部 key | 选择适合编码数量与版面的方式。单位与编码完整性优先 |
| J1–J9 各自有颜色语义和排版体系 | 项目可沿用建立好的色义。数值色阶根据变量分布、中心与跨面板比较选择 |

选图见[定量图与组图](quantitative.md)，画流程与机制图见[示意图与科研插画](schematics.md)。

## 4. 原测量记录

补测时按 PDF 页码和文字基线的纵坐标筛选。采用 PyMuPDF 的左上原点，单位 pt。J6 第 6 页取 45–460，J7 第 3 页取 45–590，第 8 页取 45–550。对照字形和原图确定其角色。复查其他 PDF 时重新定位图版。

```python
def figure_text(page, lower, upper):
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            for span in line["spans"]:
                if lower <= span["origin"][1] <= upper:
                    yield span["text"], round(span["size"], 1), span["font"]
```


**PDF 测量方法**（可复现）：

```python
import pymupdf, collections
d = pymupdf.open("paper.pdf")
fonts, sizes, widths, colors = (collections.Counter() for _ in range(4))
for p in d:
    for b in p.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l.get("spans", []):
                if s["text"].strip():
                    fonts[s["font"]] += 1; sizes[round(s["size"], 1)] += 1
    for g in p.get_drawings():
        if g.get("width"): widths[round(g["width"], 2)] += 1
        for k in ("fill", "color"):
            c = g.get(k)
            if c: colors["#%02x%02x%02x" % tuple(int(255*x) for x in c)] += 1
print(fonts.most_common(6), sorted(sizes.items()), widths.most_common(10), colors.most_common(12))
```

**J6 原始输出（节选）**：

```text
fonts  [('HardingText-Regular', 967), ('GraphikNaturel-Regular', 400), ('GraphikNaturel-Regular83', 162),
        ('ArialMT', 93), ('GraphikNaturel-Semibold', 88)]
sizes  [(2.5,7),(3.3,25),(3.5,47),(4.1,18),(4.2,39),(4.3,16),(4.5,80),(4.8,19),(4.9,62),(5.0,57),
        (5.5,347),(6.5,115),(7.0,278),(7.5,15),(8.0,566),(8.2,397),(8.3,212),(9.2,19),(10.0,26)]
strokes [(0.6,249),(0.25,224),(0.28,106),(0.46,97),(0.11,72),(0.23,50),(0.58,46),(0.35,33),(0.5,25)]
colors [('#000000',4179),('#57625b',991),('#006699',233),('#ffffff',222),('#ed1c23',221),
        ('#47b4ab',172),('#d1d1d1',128),('#0000ff',120),('#4499e7',92),('#f5bd5c',63),('#e2f4f0',48)]
```

**J7 原始输出（节选，第 8 页含页眉和图注）**：

```text
sizes  [(4.0,3),(6.0,166),(7.0,60),(8.0,16),(14.0,1)]
widths [(0.25,91),(0.5,17),(0.51,16),(1.39,16)]
```

**历史图像换算假设**：`lw1200` 图宽 1200 px 对应 183 mm → 6.56 px/mm → 1 px = 0.152 mm = 0.43 pt。文字高度按"上升部+下降部 ≈ 1 em"估计，网页转码、裁切与实际版面缩放都会影响推算，不能从单张图确定统一误差界限。
