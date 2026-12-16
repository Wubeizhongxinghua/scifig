# 科研作图参考预设

把当前工作目录切换到包含本技能 `SKILL.md` 的目录，或使用脚本绝对路径。本地索引给出自绘示例与外部原图出处。Python 3.10+ 与 Pillow ≥9.1 可运行检索和版面检查。先查看原图或关联自绘示例，再用项目自己的数据、内容和术语绘图。引用或再分发原图需核对来源和授权。

## 按任务找参考图

```sh
python scripts/reference_set.py select plot paired difference --sheet /tmp/paired.png
python scripts/reference_set.py select panel heatmap tracks --sheet /tmp/layout.png
python scripts/reference_set.py select schematic parallel --lang zh --sheet /tmp/flow.png
python scripts/reference_set.py show XHS-01 XHS-11 J6-F3
```

`--sheet` 生成快速对照图，输出目录可自行指定。命令逐条打印本地路径和模仿建议。查看自绘示例的细部，涉及文献结果时打开原始出处，优先读图内标号、坐标和对应关系。遇到无关建议，换关键词或按 ID 用 `show` 选图。输入词与索引的英文标签精确匹配。用 `--count` 调整候选数。每次保留一句具体记录，例如「J6-F3 的组序与 XHS-11 的窄列汇总。明细改按本次样本数占宽」。在交付说明或复现笔记里记录，不把来源说明塞到数据轴里。

| 本地图册 | 选用依据 |
|---|---|
| [期刊图版](../assets/reference-set/journal/index.md) | [J1–J9 对照表](journal-merge.md)。J9-F5 看总览与分项，J9-F4 核对图例更正。J1-F4 参考主次分区和互补矩阵，J3-F2 参考按对象分行，J4-F2 参考不同宽度与局部色键，J6-F3 参考汇总与明细。多面板试用 `select panel dense asymmetric`，优先看 J8-F4 的通栏和局部对齐，再看 J8-F3 的窄宽分界 |
| [方法文献图](../assets/reference-set/methods/index.md) | V1 看雨云图与重复测量，V2 看森林图和区间。S1、S2 看模块和位置，S3 看简化与透明度，S4 看色阶，S5 看配对和分布。W、B、E、Q 补充箭头、图元、区间与模型解释。[文献与无插图条目](method-sources.md) |
| [小红书 11 条记录](../assets/reference-set/xhs/index.md) | [Accept 原帖](https://www.xiaohongshu.com/explore/6b02cc1b000000002b0002ff)按轮播顺序。XHS-01 等比例散点、边缘分布和残差，03 分界，06 双三角，08 网络，11 双向汇总。[各图读法](model-explanation-layouts.md) |
| [双语自绘流程图](../assets/reference-set/workflow/index.md) | WF-09、WF-10 展示英文和中文的独立校准与测试。每次画示意图先选同类参考。PNG 用于对照，SVG 用于核对线型、位置和字号。两种语言沿用相同的画布与连线 |

## 从参考迁移到新图

- **定量图**选择比较对象和自变量最接近的例子。看主图占宽、相邻轨道、分组次序、量纲、标记与连线的对比。写下要沿用的两项设计，重新确定单位、分母、零点、范围和缺测。文献中的反例要读清图注，例如 S5-F2 模仿原始配对关系，S4 用于识别不均匀色阶。
- **示意图**先看 WF-09 英文版或 WF-10 中文版，观察校准和独立测试如何分开。再按本次问题安排输入、并行路径和汇总位置。仿照浅灰细分隔线、深色短标题、可辨认的小物体、细箭头和直接标注。在 1000 单位宽的图中可从 22 单位页边、32 的标题基线、45 的分隔线起步。蓝色区分输入层次，青绿强调结果，暖色仅标关键变化。命令和字段才用等宽字体。物理装置或机制图仍保留对象的真实轮廓、方位、尺度和证据等级。
- **混合图**同时查 `panel` 和 `schematic`。示意部分借用信息组织和线条层次，数据部分遵循统计口径与项目色卡。完稿后按参考图的显示宽度核对留白、横纵对齐和最密集的区域，再看灰度与实际导出的 PDF/SVG。

## 组图验收

1. 每个独立比较算一幅。计数按面板数，不按像素面积、轴对象或图元数。常规图包括箱线图、散点图、条形图、曲线图、普通热图等。定制图把两个以上相关读数绑定在同一对象或位置，或为特定几何、时间、样本关系设计新的编码。只换颜色、加底板、旋转坐标、拼入图例均不算。罕见图型也要给出清晰的读法。
2. 定制数取最接近 N/5 的整数，组图至少一幅。2–7 幅取一幅，8–12 幅取两幅，以此类推。两幅时为 1+1，四幅时为 3+1。独立单图不凑组数。先确定一个值得定制的问题，例如「同一对象获得的精度是否抵得上增加的成本」。画出共用对象位置的双向刻度，在各自的物理单位下展示增益和代价。保留各自零点和方向，避免合并成无定义的总分。
3. 从共享边确定版式。五幅可用左侧一个跨两行的大方图，右侧上下两幅长图，底部两幅宽度不同的横图。也可以先排通栏定制图，下一行用宽窄不同的常规图。等比例的局部重复视图可等宽，整版应有明显的面积和长宽比差异。若多幅图仅换了纵轴，先检查读者能否分别看到整体、个体、变化量和不确定性。必要时合并冗余视图，把空间留给可追溯到原始对象的定制图。
4. 先用 `python scripts/panel_plan.py --count 10` 确定配比。多面板绘制时以[十面板示例](../assets/panel-plan.json)为格式写计划，用 `python scripts/panel_plan.py --check plan.json` 验证。坐标用毫米，左上原点，`box_mm` 依次为左、上、宽、高，包含标签与轴题。每幅有 `id`、`role`、`chart`。定制图补 `question` 与 `encoding`。含示意图的面板另标 `schematic: true`，在 `references` 列出对应 WF 图号。
5. 工具将最大与最小面积之比、最大与最小宽高比之比均达到 1.25 作为默认的几何检查值。每幅至少一条同侧边与另一幅在 0.5 mm 内对齐。它只检查声明的框和计数。应按框生成最终图或从成图反算位置，目视确认定制图确实解决了所述问题、主体突出、数据与文字无裁切。

### 按问题设计异形图

先说出读者需要沿着什么对象、位置或事件读下去。如果普通图已经讲清这一项，把定制名额用于另一项更难比较的关系。每次先想两种候选画法，再选读数路径更短、尺度更清晰的一种。下面的结构可按新数据改造。

| 读者的问题 | 定制方式 | 复核方法 |
|---|---|---|
| 同一对象的收益和代价是否相称 | 编号居中，两侧独立零点和单位。一个对象对应一行，两端标出不同读数 | 用同一编号回查两组原始测量。变化可正可负时保留符号和零点 |
| 一次短暂事件何时影响了不同通道 | 以触发时刻对齐通道，在同一时间尺下连接首次越阈、峰值和恢复点。未恢复者保留开放端点 | 对照原始时间戳，标清阈值与观察截止时间 |
| 总体变化由哪些局部区间带来 | 沿原始坐标保留区间宽度，将局部贡献、覆盖量和放大视图绑定到同一个选区，直接连回原位 | 核对边界、分母、缺口和放大倍数。只对可加的量求和 |
| 组内对象在多次筛选后流向哪里 | 按对象保留贯穿各阶段的位置，同一阶段内按去向重排。流失、缺测和新增各留独立出口 | 按 ID 逐阶段核对人数或权重守恒，抽查分流与合并 |

## 离线画廊与更新

在本机浏览器打开 [gallery.html](../assets/reference-set/gallery.html)，保留相邻的 `catalog.js` 和各图册目录。点击图片可查看来源、可借鉴的关系和本地自绘示例。带 SVG 的图可打开矢量文件。来源网页需要联网，浏览与检索本身只读本地文件。

目录数据由各集合的 `catalog.json` 生成。`add` 自动刷新对应图册和离线画廊。手动调整后运行 `python scripts/reference_set.py index`，接着运行 `python scripts/reference_set.py check` 核对内容。提交前确认新增文件允许公开分发。

## 增补参考图

后续增补同作者笔记时，对照 [Accept 主页](https://www.xiaohongshu.com/user/profile/6155467e0000000002021c23)确认账号。保留首帖 XHS-01 至 XHS-11，下一篇起按帖子和页码分配独立 ID，例如 XHS-P02-01。用下方命令另加 `--collection xhs`，来源使用每篇原帖的稳定链接。

在安装的技能仓库中添加已核对来源、可公开分发的 PNG 或 JPG，保留图号与来源。示例中的路径和文字换成真实内容。

```sh
python scripts/reference_set.py add /path/to/figure.png --id LAB-01 \
  --title "Paper title · Fig. 2" --source "DOI or stable URL" \
  --kinds plot panel --tags paired distribution \
  --borrow "同一对象的原始点与差值按行对齐"
python scripts/reference_set.py check
python scripts/reference_set.py show LAB-01
```

默认写入 `assets/reference-set/custom/`，重名拒绝写入。明确替换时用同 ID、同集合和格式，加 `--replace`。向双语流程图册增补图片时使用 `--collection workflow --kinds schematic --tags english branching`，中文用 `chinese`。已有 SVG 与 PNG 配对的条目需一起更新原件、预览和两份 SHA256。手改清单后运行 `python scripts/reference_set.py index` 刷新图册。每个子目录的 `catalog.json` 按运行时自动发现，加入后无需改路由代码。检查图册、原图、来源、图片尺寸和 SHA256 后再提交。
