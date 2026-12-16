# 文献原图核对

2026-12-15。核对 scifig 的 sources、quantitative、composition、paper-plates、schematics、style-spec 等参考文档。按论文合并多次引用，以下 15 篇中 14 篇有图，共索引 42 张。每张图的原始出处、图号、英文检索词和中文观察见 [目录](../assets/reference-set/methods/index.md)。图件用于查看视觉安排，权利归相应作者及出版方，转载时另查各图授权。

## 主要引用

| 编号 | 文献及来源 | 收录范围和依据 |
|---|---|---|
| S1 | Vaswani 等，[Attention Is All You Need](https://proceedings.neurips.cc/paper/2017/file/3f5ee243547dee91fbd053c1c4a845aa-Paper.pdf#page=3) | NeurIPS 2017，PDF 第 3 页 Fig. 1，保留完整结构图。 |
| S2 | He 等，[Masked Autoencoders Are Scalable Vision Learners](https://openaccess.thecvf.com/content/CVPR2022/papers/He_Masked_Autoencoders_Are_Scalable_Vision_Learners_CVPR_2022_paper.pdf#page=1) | CVPR 2022，PDF 第 1 页右栏 Fig. 1，印刷页 16000。 |
| S3 | Rougier 等，[Ten Simple Rules for Better Figures](https://doi.org/10.1371/journal.pcbi.1003833) | PLOS 正文 Fig. 1–8。sources 指定 Fig. 3。quantitative 引用的 Rule 2 和 7 分别对应 Fig. 2、6，Rule 4 讲图注，未配独立图。 |
| S4 | Crameri 等，[The misuse of colour in science communication](https://doi.org/10.1038/s41467-020-19160-7) | 期刊正文 Fig. 1–6。quantitative 指定 Fig. 1、2，Fig. 5、6 另可查看色阶分类和选择。 |
| S5 | Weissgerber 等，[Beyond Bar and Line Graphs](https://doi.org/10.1371/journal.pbio.1002128) | PLOS 正文 Fig. 1–3。Fig. 1、2 对应分布和配对，Fig. 3 比较汇总和分散程度。 |
| S6 | Greenland 等，[Statistical tests, P values, confidence intervals, and power](https://doi.org/10.1007/s10654-016-0149-3) | 无插图。[开放全文 XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4877414/fullTextXML) 的 fig、graphic、inline-graphic 和 table-wrap 元素数均为 0，[出版方 PDF](https://link.springer.com/content/pdf/10.1007/s10654-016-0149-3.pdf) 共 14 页，无编号图表。保留为统计解释依据。 |

## 其他章节的论文

| 编号 | 文献及来源 | 收录范围 |
|---|---|---|
| W1 | Wong，[The overview figure](https://doi.org/10.1038/nmeth0511-365) | Fig. 1、2。对照横向连续状态和双列并行的总览。 |
| W2 | Wong，[Arrows](https://doi.org/10.1038/nmeth.1676) | Fig. 1、2。观察箭头端点、折线和注释引线。 |
| B1 | Le Novère 等，[The Systems Biology Graphical Notation](https://doi.org/10.1038/nbt.1558) | Fig. 1–3。观察符号歧义、同组关系的不同表达和网络分区。 |
| Q1 | Lundberg 等，[From local explanations to global understanding with explainable AI for trees](https://doi.org/10.1038/s42256-019-0138-9) | quantitative 指定的 Fig. 4，取期刊正式版。 |

## sources 中另列的检索线索

这三篇供扩展查阅。原规范明示其误差棒与推断依据为 S5、S6。

| 编号 | 文献及来源 | 收录范围 |
|---|---|---|
| E1 | Krzywinski、Altman，[Error bars](https://doi.org/10.1038/nmeth.2659) | Fig. 1–3。 |
| E2 | Cumming 等，[Error bars in experimental biology](https://doi.org/10.1083/jcb.200611141) | 选取 Fig. 2、4。从 [PMC 归档 PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC2064100.1/PMC2064100.1.pdf) 第 2、3 页提取原始 JPEG，宽 1,302 像素。图号由 [开放全文 XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC2064100.1/PMC2064100.1.xml) 核对。 |
| E3 | Amrhein 等，[Scientists rise up against statistical significance](https://doi.org/10.1038/d41586-019-00857-9) | 选取[期刊 PDF 第 2 页](https://media.nature.com/original/magazine-assets/d41586-019-00857-9/d41586-019-00857-9.pdf#page=2)左下角的区间图，印刷页 306。原刊未编号，用 E3-P306 定位。 |

## 分布和效应量

### V1 · 雨云图与重复测量

Micah Allen, Davide Poggiali, Kirstie Whitaker, Tom Rhys Marshall, Jordy van Langen, Rogier A. Kievit. [Raincloud plots: a multi-platform tool for robust data visualization](https://doi.org/10.12688/wellcomeopenres.15191.2). *Wellcome Open Research* 4, 63（第 2 版，2021）。© 2021 Allen 等，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。[PMC 全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC6480976/)的图 2、3、4 比较同组数据的几种画法，展示密度、箱线与观测点如何共用数轴。R 教程图 R8、R11 分别示范点位避让和重复测量。R11 虚线连接组均值，误差棒表示一个标准误。原图见 PMC 全文。

### V2 · 效应量、区间与图型比较

Kaitlyn G. Fitzgerald, David Khella, Avery Charles, Elizabeth Tipton. [Meta-analytic rain cloud plots: Improving evidence communication through data visualization design principles](https://doi.org/10.1017/rsm.2025.4). *Research Synthesis Methods* 16, 364–382（2025）。© 2025 原作者，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。[PMC 全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12527513/)的图 1 用森林图展示 20 项研究的效应量、权重与 95% 置信区间。图 5、6、7 分别展示百分比热图、模拟均值的分布和直接标注的交互作用图。图 6 的小点表示模拟值。原图见 PMC 全文。

## 范围与文件

- J1–J9 期刊组图及社交帖另行索引。S1、S2 的会议版与作者版共用一个条目。本表负责论文，Nature 投稿与图像规范、Matplotlib、SHAP 和 scikit-learn 的说明页属于规则或 API 文档。
- 以下记录描述核对图号时所用的文献版本。仓库提供出处、读图要点和本地模拟案例，原图见出版方或存档全文。
- 未发现有插图而整篇无法取得示例的论文。各图号均取自原出版物。只把 S3、S4、S5 的全部正文图列入“正文图全收”，未把补充附件计入该范围。
