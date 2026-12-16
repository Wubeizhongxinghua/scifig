# scifig 的来源与证据

原版经历四个阶段。以下记录图形设计的来源与能从中得到的结论。外部图件按图号链接到相应来源。

| 阶段 | 材料 | 如何使用 |
|---|---|---|
| 早期方法图 | 打开两篇论文的 Fig. 1，先重绘四步方法的中英文图，再扩展文件结构示例和总览 | 核对视觉组织，包括重复模块、对齐、旁路和阶段标注 |
| scifig 初稿 | 核对两张论文原图，并测量 24 张早期示意图 SVG，包括 16 张步骤与文件示例图，以及 8 张总览图。补充四篇科研制图与统计展示文献 | 早期样本支撑可选的屏幕示意图预设。制图文献支撑可迁移的编码与统计原则 |
| 期刊图件扩展 | 用户给出七篇 Nature、Nature Methods 和 Science 论文。原版获取六篇成图，Science 一篇当时访问受限 | 观察面板组织、线条与字体。区分网页原图估计和 PDF 提取。现已补看 Science 作者机构版图件，见[期刊图件观察](journal-merge.md) |
| 工具与成品审查 | GitHub 发布版加入绘图助手、示例与输出检查，最后形成 V1–V13 | 复查实际导出文件，并检查所有有意义的颜色、标记与线型是否可读。项目类型和输出格式决定适用项 |

## 早期示意图引用的两篇方法图

| 来源 | 可复用的做法 | 使用边界 |
|---|---|---|
| S1 · Vaswani 等，*Attention Is All You Need*，NeurIPS 2017，Fig. 1 | 单层框加 `N×` 表达重复堆叠。细的有向旁路编码残差。`⊕` 把嵌入和位置编码的加法变成显式操作。块内标注与淡色协助分型 | 通用组合应写合并操作。配色、箭头形状和几何单位随图而定。[会议 PDF](https://proceedings.neurips.cc/paper/2017/file/3f5ee243547dee91fbd053c1c4a845aa-Paper.pdf#page=3) · [当时渲染的作者版](https://arxiv.org/pdf/1706.03762v7#page=3) |
| S2 · He 等，*Masked Autoencoders Are Scalable Vision Learners*，CVPR 2022，Fig. 1 | 用稳定的空间顺序联系 patch、token 和重建位置。中性 token 区别遮蔽状态，阶段名就近放置，结构体量区分编码器和解码器 | 颜色、位置和形状足以解释时可直接标注。图例是否需要取决于图的编码。示意体量无需暗示精确比例。[会议 PDF](https://openaccess.thecvf.com/content/CVPR2022/papers/He_Masked_Autoencoders_Are_Scalable_Vision_Learners_CVPR_2022_paper.pdf#page=1) · [作者 PDF](https://arxiv.org/pdf/2111.06377#page=1) |

## 初稿补充的四篇文献

| 来源 | 支撑的做法 |
|---|---|
| S3 · Rougier、Droettboom、Bourne，*Ten Simple Rules for Better Figures*，2014 | 按媒介调整图，明确要传达的信息，编写能独立解读的图注。颜色、轴和比例尺需服务信息，工具与输出匹配。其 Fig. 3 展示透明度可以保留重叠轨迹。[论文](https://doi.org/10.1371/journal.pcbi.1003833) |
| S4 · Crameri、Shephard、Heron，*The misuse of colour in science communication*，2020 | 根据变量选择顺序、发散、分类或循环色图。连续量强调感知顺序和可读变化，检查色觉可达性。屏幕预设的角色色来自早期成品。[论文](https://doi.org/10.1038/s41467-020-19160-7) |
| S5 · Weissgerber 等，*Beyond Bar and Line Graphs*，2015 | 连续测量的均值柱与误差棒可以掩盖截然不同的分布。显示原始点，并保留配对结构。报告 n 和误差棒含义。[论文](https://doi.org/10.1371/journal.pbio.1002128) |
| S6 · Greenland 等，*Statistical tests, P values, confidence intervals, and power*，2016 | 给出效应估计及其不确定性，说明检验口径。显著性符号的信息有限，图注和正文需要足以解释比较。[论文](https://doi.org/10.1007/s10654-016-0149-3) |

原次检索还查看了 [*Error bars*](https://doi.org/10.1038/nmeth.2659)、[*Error bars in experimental biology*](https://pmc.ncbi.nlm.nih.gov/articles/PMC2064100/) 和 [*Scientists rise up against statistical significance*](https://doi.org/10.1038/d41586-019-00857-9) 的获取入口。这些是检索线索。实际用于原规范中误差条与统计推断的依据是 S5 和 S6。

## 稿件预设的依据

- [稿件组图](paper-plates.md)的 184 mm 画幅、10 pt 大写标号、7 pt 标签与 0.5 pt 轴线来自对一套稿件主图和附图样式的比对。配色按用途分开，通用分类色见 [样式](../assets/scifig-paper.mplstyle)，成对比较和连续量见 [绘图工具](../scripts/paper_figure.py)。这些是起始参数，具体期刊仍按作者指南执行。
- 版面参照[九篇期刊图件与版式](journal-merge.md)，分布与效应量查看[雨云图、森林图和区间](method-sources.md#分布和效应量)，预测误差和矩阵的辅助轨道参照[原帖图 1、3、7、11](model-explanation-layouts.md)。原图校对只用于识别布局、字体层级、色阶及标记关系。示例使用独立模拟的数据。

## 本版补充核对

- Nature 的作者指南给出主图尺寸、最终字号、编辑格式与图像要求。已发表图件的像素估计或 PDF 测量可提供构图参照，投稿时按指南及稿件阶段执行。[文字与导出](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/)、[尺寸与面板](https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/)
- 机制图、箭头、多层级总览和原始图像审查所用的来源列在[示意图与科研插画](schematics.md)。模型解释的版式先例及 SHAP、PDP 和 ICE 的定义见[定量图与组图](quantitative.md)。
- 用户提供的 Python 绘图约定补充了显式的类别色映射、白底定量图的轴线与标记、面向领域读者的短标签，以及 PDF 字体和字形检查。按读者任务和项目配置选取这些规则，输出配置可按官方文档核对。[图面、术语与导出](appearance-and-export.md) · [Matplotlib 字体文档](https://matplotlib.org/stable/users/explain/text/fonts.html)

## 用户指定的视觉参考

- Accept，《面板数据+xgboost-shap-PDP》，小红书笔记 `6b02cc1b000000002b0002ff`。2026-12-10 核阅公开移动分享页的全部 11 张图，12-11 重新取得并比对图件后复看。该练习帖提供版式实例，统计定义以[逐图观察及方法文档](model-explanation-layouts.md)为依据。[原帖分享链接](https://www.xiaohongshu.com/explore/6b02cc1b000000002b0002ff)

组图中有关跨栏、来源框、对齐轨道和色键的规则可按图号回查。[组图构图规范](composition.md)

2026-12-11 复核两篇会议论文的原始 Fig. 1、七篇期刊原图以及全部 24 张早期 SVG。原始 SVG 的宽度一致，高度随内容变化。流程图的重复几何、直接标签和对应形状可以迁移，画布尺寸和细线参数保留为屏幕预设。两个公开示例均用模拟数据与新版规范试画，并按最终显示尺寸复查。[期刊图号与复核记录](journal-merge.md)

精确数值的来源应与用途一起引用。屏幕示意图预设的 1000 单位画布、页边距和图元几何来自早期成品。Nature 的 5–7 pt 来自作者指南。期刊稿中的 4.5 pt 刻度和 0.11 pt 细线是特定 PDF 中的观测值。
