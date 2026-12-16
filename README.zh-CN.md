<a href="README.md"><img align="right" src="assets/language/en.svg" width="108" height="32" alt="English"></a>

# scifig

面向论文与组会的科研绘图和审图技能。输入数据和希望读者看懂的问题，按比较关系安排图幅、点线、色阶与统计标记。定量图优先输出保留文字的 PDF，示意图输出可编辑 SVG。

[安装与使用](#使用) · [模拟案例](#模拟案例) · [十面板稿件示例](#十面板稿件示例) · [流程图与示意图](#流程图与示意图示例--svg) · [绘图预设](#绘图预设) · [参考图册](#从参考图开始作图) · [技能入口](SKILL.md)

## 模拟案例

[科研组图](#科研组图) · [配套流程图](#配套流程图) · [复现四组案例](#复现四组案例)

四组案例均用固定随机种子生成模拟数据。每组的科研组图和流程图共用一份数据，点击图片可查看大图。

### 科研组图

<table>
<tr>
<td width="50%" valign="top">
<strong>01　脉冲对齐</strong> · 热图与平均波形<br>
<a href="figures/pulse-panel.png"><img src="figures/pulse-panel.png" alt="同一批脉冲在时钟与触发坐标下的热图、平均曲线和六条配对波形" width="460"></a><br>
<a href="figures/pulse-panel.pdf">矢量 PDF</a> · <a href="assets/plans/pulse.json">版面计划</a> · <a href="examples/pulse_panel.py">模拟与绘图</a> · <a href="#脉冲对齐">流程图</a>
</td>
<td width="50%" valign="top">
<strong>02　配对降噪</strong> · 雨云图与空间分布<br>
<a href="figures/paired-panel.png"><img src="figures/paired-panel.png" alt="沿路麦克风配对读数、降幅分布及达到示例目标的比例" width="460"></a><br>
<a href="figures/paired-panel.pdf">矢量 PDF</a> · <a href="assets/plans/paired.json">版面计划</a> · <a href="examples/paired_panel.py">模拟与绘图</a> · <a href="#配对降噪">流程图</a>
</td>
</tr>
<tr>
<td width="50%" valign="top">
<strong>03　多中心比较</strong> · 森林图与权重分解<br>
<a href="figures/forest-panel.png"><img src="figures/forest-panel.png" alt="十个模拟中心的错误率差、置信区间、权重与贡献分解" width="460"></a><br>
<a href="figures/forest-panel.pdf">矢量 PDF</a> · <a href="assets/plans/forest.json">版面计划</a> · <a href="examples/forest_panel.py">模拟与绘图</a> · <a href="#多中心比较">流程图</a>
</td>
<td width="50%" valign="top">
<strong>04　预报校准</strong> · 可靠性曲线与阈值变化<br>
<a href="figures/calibration-panel.png"><img src="figures/calibration-panel.png" alt="模拟降雨预报校准、Brier 分数和预警去向" width="460"></a><br>
<a href="figures/calibration-panel.pdf">矢量 PDF</a> · <a href="assets/plans/calibration.json">版面计划</a> · <a href="examples/calibration_panel.py">模拟与绘图</a> · <a href="#预报校准">流程图</a>
</td>
</tr>
</table>

### 配套流程图

#### 脉冲对齐

[![脉冲对齐的模拟数据与汇总步骤](figures/pulse-workflow.zh-CN.png)](figures/pulse-workflow.zh-CN.png)

**按触发点对齐后，平均波形的峰值更高。** 64 条模拟记录沿用同一行序、时间窗和色阶。按独立触发点对齐后，平均曲线的峰值从 **0.18 mV 升到 0.87 mV**。每条记录只做时间平移，电压没有放大。流程图选取 4 条记录演示平移。[组图右侧的 6 条记录](figures/pulse-panel.png)可按编号回查热图，下方曲线的阴影表示均值的逐时刻 95% 正态近似区间。

[中文 SVG](figures/pulse-workflow.zh-CN.svg) · [English SVG](figures/pulse-workflow.en.svg) · [English PNG](figures/pulse-workflow.en.png) · [流程图脚本](examples/draw_pulse.py) · [对应组图](figures/pulse-panel.pdf)

#### 配对降噪

[![配对降噪的模拟数据与汇总步骤](figures/paired-workflow.zh-CN.png)](figures/paired-workflow.zh-CN.png)

**四段道路达到同一降幅目标的测点比例不同。** 每段模拟道路长 160 m，在相同的 32 个位置分别取安装前后的读数。连续屏障有 **29/32** 个测点降幅至少为 6 dB，三处开口的屏障有 **17/32** 个。图中开口和端点附近的降幅较小，这是模拟中设定的空间效应。

[中文 SVG](figures/paired-workflow.zh-CN.svg) · [English SVG](figures/paired-workflow.en.svg) · [English PNG](figures/paired-workflow.en.png) · [流程图脚本](examples/draw_paired.py) · [对应组图](figures/paired-panel.pdf)

#### 多中心比较

[![多中心比较的模拟数据与汇总步骤](figures/forest-workflow.zh-CN.png)](figures/forest-workflow.zh-CN.png)

**按图像数加权时，两个大中心对总体降幅的影响更大。** 在相同的 10 个模拟中心，两个模型版本各评估 17,840 张图像，两组图像相互独立。按图像数加权，新版错误率降低 **2.92 个百分点**。各中心等权时，降幅为 **0.67 个百分点**。前两个中心的权重由 50.4% 降至 20%。区间仅反映固定中心及样本量下的图像抽样误差。

[中文 SVG](figures/forest-workflow.zh-CN.svg) · [English SVG](figures/forest-workflow.en.svg) · [English PNG](figures/forest-workflow.en.png) · [流程图脚本](examples/draw_forest.py) · [对应组图](figures/forest-panel.pdf)

#### 预报校准

[![预报校准的模拟数据与汇总步骤](figures/calibration-workflow.zh-CN.png)](figures/calibration-workflow.zh-CN.png)

**整体评分改善后，固定预警线仍需单独评价。** 在 6,000 个模拟日上拟合校准参数，锁定参数后对另 12,000 个测试日评分。Brier 分数从 **0.1962 降到 0.1811**。沿用 70% 的预警线会撤去 1,231 次原预警，其中 798 天实际有雨。训练阶段为示意，模拟从固定模型的输出开始。

[中文 SVG](figures/calibration-workflow.zh-CN.svg) · [English SVG](figures/calibration-workflow.en.svg) · [English PNG](figures/calibration-workflow.en.png) · [流程图脚本](examples/draw_calibration.py) · [对应组图](figures/calibration-panel.pdf)

### 复现四组案例

安装 NumPy 和 Matplotlib 后，在仓库根目录执行以下命令。每个程序默认写入 `out/`，绘制 PNG 流程图还需要 Pillow 和 Chrome 或 Chromium。只需要可编辑流程图时，在第二条 Python 命令末尾加 `--svg-only`。

```sh
for case_id in pulse paired forest calibration; do
  python3 "examples/${case_id}_panel.py"
  python3 "examples/draw_${case_id}.py"
done
```

修改模拟条件时，编辑相应组图脚本里的 `simulate()`，再一起重绘该组的结果图和流程图。科研组图按 183 mm 宽度设计，每组包含四幅常规图和一幅按问题定制的图。

## 十面板稿件示例

九张组图均使用可复现的模拟数据。每张图含 **8 幅常规图和 2 幅定制图**。可从下表跳到对应图版，点击图下的矢量 PDF 放大查看。版面计划记录参考图号、各面板位置和定制图的读法。

| 配对与随访 | 模型与误差 | 时空变化 |
| --- | --- | --- |
| [片段长度](#短片段占比的变化集中在哪个长度区间) | [模糊分类](#图像变模糊时哪些数字最先混淆) | [夜间热岛](#夜里哪些街区仍比郊区热) |
| [随访缺失](#漏访怎样改变两个中心的比较) | [误差来源](#哪些样本贡献了最多的误差) | [潮流轨迹](#高潮过后水还会向陆地移动多远) |
| [仪器漂移](#多台仪器重复测量怎样分清日内波动和跨日漂移) | [相机能耗](#在给定能耗下能达到多高的定位精度) | [瞬态光谱](#两个波段在什么时候交叉) |

### 短片段占比的变化集中在哪个长度区间

![48 对模拟文库的片段长度分布、逐对差值、测量深度和分段贡献](figures/fragments-panel.png)

48 对模拟文库按 2 bp 分箱，先在各自文库内换算成百分比，再对每一对等权汇总。复测时有 43 对的短片段（<150 bp）占比升高。平均占比从 26.07% 增至 34.70%，**增加的 8.63 个百分点中，6.47 个百分点来自 120–149 bp**。

D–F 按短片段占比的变化量逐行对齐。E 的两段色条表示两个长度区间的贡献，黑色短线标出净变化。J 将四个互不重叠的区间依次累加，最后一段为 180–229 bp，总和回到零。A 的色带和 G 的误差线为均值上下一个样本标准差，B 的横线为中位数，H 的色带为四分位距。差值均为复测减初测，pp 表示百分点。

[矢量 PDF](figures/fragments-panel.pdf) · [版面计划](assets/plans/fragments.json) · [模拟与绘图脚本](examples/fragments_panel.py)

### 漏访怎样改变两个中心的比较

![两个模拟中心的访视矩阵、个人变化、可用记录与完整轨迹的对照及差值分解](figures/visits-panel.png)

模拟东、西两个中心各 48 人，每两周记录一次评分。先生成完整轨迹，再让两地的末次到访时间以相反方式关联个人变化趋势。第 16 周东、西两个中心分别有 35 人和 31 人到访。**按西部减东部计算平均变化量之差，完整模拟为 −1.21 分，只看当周到访者为 +6.84 分**。

A 每列一人，黄色表示漏访后又返回，灰色表示此后均无记录。C 沿用同一列顺序，空心点显示第 16 周缺席者在完整模拟中的变化量。E–G 均按个人相对基线的变化计算。J 先把西部均值换成到访者均值，再换东部，两步分别使差值增加 4.67 和 3.38 分。

[矢量 PDF](figures/visits-panel.pdf) · [版面计划](assets/plans/visits.json) · [模拟与绘图脚本](examples/visits_panel.py)

### 多台仪器重复测量，怎样分清日内波动和跨日漂移

![四台模拟天平的逐日读数、线性漂移、误差分解和校正结果](figures/drift-panel.png)

四台模拟天平连续 24 天称量同一枚 100 g 砝码，每天各测 6 次。A 每行以灰线为零误差，彩线连接当天读数，黑线连接每日均值。C–F 每点代表一天，横线和色块分别表示中位数和四分位距。B 的线性斜率与 G 的日内平均偏差均标出 ±2 个标准误。

I 将均方误差拆成平均偏差的平方、线性漂移、其余日间变化和日内波动。括号合并中间两项，**跨日变化占 S1 均方误差的 99.0%，占 S2 的 19.4%**。J 用第 2–24 天每天后五次读数检验校正效果。减去当天首次测得的误差后，S1 的均方根误差从 1.27 降至 0.21 mg，S2 从 0.95 升至 1.30 mg。

[矢量 PDF](figures/drift-panel.pdf) · [版面计划](assets/plans/drift.json) · [模拟与绘图脚本](examples/drift_panel.py)

### 图像变模糊时，哪些数字最先混淆

![模拟七段显示器的数字图像、首次误判、预测去向和模板对照](figures/blur-panel.png)

六种数字各模拟 120 张图，对同一张图施加 13 档高斯模糊（σ 从 0 到 3 像素，步长 0.25），按余弦相似度匹配清晰模板。D 每行只跟踪清晰时判对的图。阶梯线表示一直判对的比例，向下的柱表示在该档首次判错的比例，菱形标出累计至少一半判错的第一档。**0 最先达到这一点，σ = 2 像素时有 117/120 张被判成 8。**

F 追踪同一批 120 张 5。带宽表示相邻两档间转移的图像数，颜色取左端的预测数字。σ = 3 时，118 张被判为 8。回看 C 的混淆矩阵，σ = 2 时有 24 张被判为 6，25 张被判为 9。H 显示中央横段的亮度中位数和四分位距。I、J 用已知的 σ 同步模糊模板，σ = 2 时总体判对数从 515/720 升至 712/720。

[矢量 PDF](figures/blur-panel.pdf) · [版面计划](assets/plans/blur.json) · [模拟与绘图脚本](examples/blur_panel.py)

### 哪些样本贡献了最多的误差

![两个模拟队列的校准、残差、误差来源和个体贡献](figures/sensor-panel.png)

内部和外部模拟队列分别有 420 和 300 个独立样本，均方根误差为 2.38 和 4.43 mg/L。外部队列在低浓度段高估，在高浓度段低估。I 将每个浓度段的样本占比连接到平方误差占比。外部队列中参考浓度 ≥60 mg/L 的 **83 个样本占 27.7%，贡献 58.3% 的平方误差**。J 逐一列出绝对误差最大的十个外部样本。

误差为估计值减参考值。局部均值的逐点区间和两队列差值区间由队列内重抽 5,000 次得到，覆盖水平为 95%。比例采用 Wilson 95% 区间。5 mg/L 是演示用误差界值。

[矢量 PDF](figures/sensor-panel.pdf) · [版面计划](assets/plans/sensor.json) · [模拟输入](examples/data/sensor.csv) · [绘图脚本](examples/sensor_panel.py)

### 在给定能耗下能达到多高的定位精度

![丢帧矩阵、逐台精度和能耗变化、可同时达到的误差与能耗上限](figures/reference-panel.png)

16 台模拟相机各测四种模式，每次记录有 80–120 帧。总体丢帧率按丢帧总数除以总帧数计算。C–E 的线连接同一相机，深灰点和端帽表示均值和样本标准差。F 按编号向左读误差降幅，向右读每次记录的额外能耗。与 Raw 相比，Adaptive 的平均误差减少 1.56 μm，平均能耗增加 2.55 mJ。

H 另按保留帧折算能耗，箱体为四分位距，中线为中位数，须线延伸到极值。J 允许每台相机任选一种模式，同时满足两个上限才计入，每台只计一次。**2.5 μm 和 5 mJ 下有 8 台达标**。黑线以上的格子至少有 8 台达标。1.5 μm 这一列在所示预算内最多有 4 台达标。

[矢量 PDF](figures/reference-panel.pdf) · [版面计划](assets/panel-plan.json) · [模拟输入](examples/data/camera.csv) · [绘图脚本](examples/reference_panel.py)

### 夜里哪些街区仍比郊区热

![模拟城市午夜温差、东西剖面及不同方位的热区收缩](figures/urban-panel.png)

在 81 × 49 个边长 200 m 的网格上模拟 12 个夜晚。每晚从 19 时到次日 5 时，逐小时计算各格气温与同一时刻郊区气温之差。先对 12 夜取平均，再统计温差 ≥2 °C 的面积。热区从 20 时的 **30.20 km²** 缩至午夜的 **14.64 km²**，到次日 4 时只剩 **3.96 km²**。

A 的黑色实线标出午夜热区边界。D 沿虚线剖面从西向东读，短横标出各格最后一次温差 ≥2 °C 的整点，空圈表示观测结束时仍在热区内。东区站点最后一次达到阈值是在凌晨 2 时，市中心到 5 时仍比郊区高 2.03 °C。E 将全城分成 16 个等角扇区，从圆心读到各色外缘，扇形面积表示该方向在对应时刻的热区面积。

C 中每条线连接同一晚各站的实际降温幅度。F 与 J 共用时刻图例，实线、虚线和点线分别表示 20 时、午夜和次日 4 时。G 按树冠覆盖率每 10 个百分点分组，黑点表示各组午夜温差的中位数。H 的细线表示各夜的热区面积，粗线按平均温差图计算。I 对每晚的热区面积做时间积分。

[矢量 PDF](figures/urban-panel.pdf) · [版面计划](assets/plans/urban.json) · [模拟与绘图脚本](examples/urban_panel.py)

### 高潮过后，水还会向陆地移动多远

![三个模拟海岸站位的潮流矢量、转流延迟和水体运动轨迹](figures/tide-panel.png)

模拟 18 个潮周期，每个周期 12 小时，每 5 分钟记录一次水位和二维流速。低潮后第 6 小时为高潮。对各站同一时刻的流速取平均，再用相邻读数线性插值。河口、浅滩和湾内三站的平均向陆流速分别在高潮后 **28、56 和 89 分钟** 由正转负。

A 每半小时画一个平均流速矢量，向右表示向陆，向上表示横穿水道。浅金色区间从高潮延伸到转流。E 假设各站附近流场均匀，对平均流速积分得到水体轨迹。沿金色弧线从高潮时的方块读到转流时的菱形，两点的水平距离分别为 **172、513 和 913 m**。

F 每站每行代表一个潮周期，按潮差从小到大排列。G 的细线表示各周期相对高潮时位置的向陆位移，粗线表示平均值。H 中每条线连接同一周期的三个站位。

[矢量 PDF](figures/tide-panel.pdf) · [版面计划](assets/plans/tide.json) · [模拟与绘图脚本](examples/tide_panel.py)

### 两个波段在什么时候交叉

![模拟瞬态吸收光谱、半幅时间、波段交叉与双波段轨迹](figures/spectrum-panel.png)

热图按 131 个延迟时间和 66 个波长的实际间距铺色。右侧三个光谱与热图共用波长轴。D 从绝对峰值追到首次回落至半幅或以下的采样点。每个波段取中心 ±8 nm 内五个波长的均值。F 显示 632 nm 波段在 **1.900–1.975 ps** 间超过 572 nm 波段。G 将同一时刻的两条读数配成点，用箭头表示时间方向。

[矢量 PDF](figures/spectrum-panel.pdf) · [版面计划](assets/plans/spectrum.json) · [模拟输入](examples/data/spectrum.csv) · [绘图脚本](examples/spectrum_panel.py)

### 离线检索与复现

从仓库根目录运行。使用 Python 3.10+、Pillow 9.1+、NumPy、Matplotlib 和 PyMuPDF。片段、随访、天平、分类、热岛与潮流示例均使用固定随机种子。运行脚本会在 out/ 生成模拟 CSV、可编辑 PDF 和 350 dpi PNG。片段与随访图共用[版面工具](examples/manuscript_plate.py)。光谱、传感器与相机图默认读取仓库自带的 CSV，也可用[模拟脚本](examples/simulate_instruments.py)重建输入。[增补参考图](references/visual-presets.md#增补参考图)后即可按标签检索。

```sh
python3 scripts/reference_set.py show J9-F3b J9-F4 J9-F5
python3 scripts/reference_set.py select plot raincloud
python3 scripts/reference_set.py select panel dense asymmetric --sheet out/refs.png
python3 scripts/reference_set.py select schematic parallel --lang zh
python3 scripts/reference_set.py check
python3 scripts/panel_plan.py --check assets/panel-plan.json
for case in fragments visits drift blur urban tide; do
    python3 "examples/${case}_panel.py" --out out
    python3 scripts/panel_plan.py --check "assets/plans/${case}.json"
    python3 scripts/check_figure_pdf.py "out/${case}-panel.pdf" --width-mm 183
done
python3 examples/sensor_panel.py
python3 examples/reference_panel.py
python3 examples/spectrum_panel.py
python3 scripts/check_figure_pdf.py out/spectrum-panel.pdf --width-mm 183 --proof out/proof
python3 -m unittest discover -s tests
```

[稿件组图方法](references/paper-plates.md) · [PDF 检查](scripts/check_figure_pdf.py) · [早期简版相机图](figures/camera-panel.pdf) · [简版脚本](examples/camera_panel.py)

## 流程图与示意图示例 · SVG

以下流程图与机制示意图均输出保留 `<text>` 节点的可编辑矢量 SVG，支持通过 `scripts/scifig_kit.py qa` 自动检查文本碰撞、字号、出界与敏感词。

### 两路气象记录如何合并

![同步气温和降水量的时间戳，分别质控，按站点和小时合并，再输出两种粒度的记录](figures/weather-workflow.zh-CN.png)

示意图、流程图和架构图每次都先看[双语流程图册](assets/reference-set/workflow/index.md)里的同类图。这幅模拟流程把两路输入的检查步骤逐列对齐，箭头指向汇总表。气温和降水量各自检查，再合并到同一张表。表中 NA 表示缺测。

[中文 SVG](figures/weather-workflow.zh-CN.svg) · [English SVG](figures/weather-workflow.en.svg) · [English PNG](figures/weather-workflow.en.png) · [复现脚本](examples/draw_weather.py)。用 `python3 examples/draw_weather.py --svg-only` 生成中文 SVG。加 `--lang en` 生成英文版。同时输出 PNG 时去掉 `--svg-only`，需安装 Pillow 和 Chrome 或 Chromium 浏览器。中文版还需要中文字体。

### 数据流与样本匹配流程 · 按样本 ID 对齐仪器读数

![两台仪器的无序读数按样本 ID 对齐，配对样本计算 B 减 A，单边读数保留来源](figures/demo-screen.png)

同一个样本沿用相同的文字 ID、形状标记与流向连线。中间槽位分别接收仪器 A 与 B 的模拟读数，两台均有记录时输出差值 `B − A`，单边记录则保留来源与读数。[复现脚本](examples/schematic_demo.py) · [示意图规范](references/schematics.md) · [SVG 图元规范](references/style-spec.md)

### 物理光路示意 · 迈克耳孙干涉仪（三区联动）

![三区迈克耳孙干涉仪矢量示意图：光学平台光路、波前叠加放大窗与干涉条纹读出](figures/physics-schematic.png)

`a` 光学平台以多层半透明矢量呈现 50:50 分束立方体、补偿板、压电扫描镜（$M_x$）和双层光晕光束，并用实心/空心箭头区分去程与回程；`b` 局部放大相长（$\Delta\varphi=0$）与相消（$\Delta\varphi=\pi$）波前叠加；`c` 并列 由 48 条相邻色带组成的干涉图样与余弦平方探测曲线。[SVG](figures/physics-schematic.svg) · [复现脚本](examples/physics_schematic.py) · [光路原理](https://openstax.org/books/university-physics-volume-3/pages/3-5-the-michelson-interferometer)

### 化学实验与机制示意 · 混合溶剂微流控与溶剂致变色 UV–Vis 测量（三区联动）

![三区化学矢量示意图：三元溶剂玻璃瓶与微流控蛇形混合芯片、溶剂化壳层放大机制与双光束石英比色皿 UV–Vis 读出](figures/chemistry-schematic.png)

`a` 三种溶剂瓶经弯月面液位汇入微流控蛇形混合芯片（25 组三元配方，$f_{\mathrm{W}}+f_{\mathrm{E}}+f_{\mathrm{G}}=1$）；`b` 局部放大发色团 D–π–A 电荷转移与极性溶剂化壳层；`c` 展示匹配空白与含染料双光束石英比色皿、40 阶可见光谱条与经空白校正的吸收曲线。[SVG](figures/chemistry-schematic.svg) · [复现脚本](examples/chemistry_examples.py)

### 生物追踪与质控流程 · 同视野活细胞身份追踪与状态切换（三区联动）

![三区生物矢量示意图：双时间点配准视野中的活细胞身份轨迹、胞内转录因子转位放大机制与轨迹质控漏斗](figures/biology-schematic.png)

`a` 保持同视野网格与基准角标，用有机贝塞尔细胞轮廓与曲线轨迹区分状态切换（Quiet → Active）、稳态、歧义分裂和丢失轨迹；`b` 局部放大受体信号触发的胞内 TF 入核与骨架重塑；`c` 给出从分割对象到 483 个高置信匹配轨迹的质控漏斗。[SVG](figures/biology-schematic.svg) · [复现脚本](examples/biology_examples.py) · [时序细胞追踪实例](https://pmc.ncbi.nlm.nih.gov/articles/PMC5142829/)

## 跨学科十面板组图

<details>
<summary>查看热扩散、混合溶剂光谱和细胞状态三张图，每张 183 × 168 mm</summary>

### 热脉冲的影响扩散到哪里

![模拟温差图、半峰轮廓、面积、分区曲线与逐板终点](figures/demo-spatial.png)

b 把 20、60、120 分钟的半峰等值线与中心剖面相交。h 将每块板的时间序列和末次读数逐行对齐。每组 10 块模拟板，120 分钟时中心温差为 +0.73 °C，按板重抽的 95% 区间为 0.67–0.80 °C。

[矢量 PDF](figures/physics-panel.pdf) · [版面计划](assets/plans/physics.json) · [模拟输入](examples/data/thermal-pulse.npz) · [绘图脚本](examples/spatial_demo.py)

### 溶剂组成怎样改变吸收峰

![三元溶剂配比、逐行光谱、半高宽、拟合与残差](figures/chemistry-panel.png)

25 种模拟配方各有 6 条光谱。a 在三元坐标中标出固定甘油比例的比较路径。c 将体积分数、光谱和峰位按配方逐行对齐。甘油体积分数为 0.20 时，乙醇体积分数每增加 0.10，拟合峰位移动约 +6.37 nm。

[矢量 PDF](figures/chemistry-panel.pdf) · [版面计划](assets/plans/chemistry.json) · [模拟输入](examples/data/uv-visible-simulated.npz) · [绘图脚本](examples/chemistry_examples.py)

### 净变化背后有多少双向转换

![按细胞数量显示双向流动、逐孔净值与重抽样分布](figures/biology-panel.png)

a 按 483 个匹配细胞的去向连接起末状态。c 每个点代表一个转换细胞，每行对应一个培养孔，左右两侧分别显示两个方向。统计单位是 8 个模拟培养孔，活跃比例平均增加 10.2 个百分点，按孔重抽的 95% 区间为 4.1–16.4 个百分点。

[矢量 PDF](figures/biology-panel.pdf) · [版面计划](assets/plans/biology.json) · [模拟输入](examples/data/cell-transitions-simulated.csv) · [绘图脚本](examples/biology_examples.py)

</details>

## 使用

把仓库克隆到希望保存的位置。首次安装时，在 Codex 的个人 skills 目录创建指向仓库的符号链接。更新已有安装前，核对目录与其中的本地改动。

```sh
git clone https://github.com/Wubeizhongxinghua/scifig.git
mkdir -p "$HOME/.codex/skills"
if [ ! -e "$HOME/.codex/skills/scifig" ] && [ ! -L "$HOME/.codex/skills/scifig" ]; then
  ln -s "$(pwd)/scifig" "$HOME/.codex/skills/scifig"
fi
```
在新对话中输入 `$scifig`，附上数据、目标读者和需要回答的问题。

### 可以直接这样请求

- 用 scifig 为这份配对数据画 Nature 单栏图。保留每个样本的配对线，另画变化量和区间。
- 把这份随访数据做成一张组图。主图沿实测时间显示个体轨迹和组均值，下方对齐组间差，并注明各时间点的样本数。
- 画连续预测值的诊断图。把观测值与预测值的散点和残差沿观测值轴对齐，标出训练集与测试集。
- 用 SHAP 排名和 beeswarm 交代全局归因，再放两张重点特征的依赖图。写清模型输出尺度、颜色变量和观测支持。
- 把三组测序信号画成共享基因组坐标的轨迹。标出参考基因组版本和局部放大区间。
- 根据这段实验结果画三个状态的机制示意图。保持对象朝向，标出实测、文献支持和待验证的关系。
- 画这四条命令的计算流程示意图，标出输入、合并和分流，并保留原始命令和字段名。
- 审查这份论文组图 PDF。在目标栏宽下检查字号、图例、误差棒定义、字体嵌入和标注的可编辑性。

## 绘图预设

| 场景 | 文件 | 选择 |
|---|---|---|
| 稿件组图和组会结果图 | [scifig-paper.mplstyle](assets/scifig-paper.mplstyle) | 184 mm 双栏起步，7 pt 轴题、0.5 pt 细轴，高度按图设置 |
| 屏幕数据图 | `assets/scifig.mplstyle` | 按投影、教程或网页阅读尺寸调整画布和字号 |
| Nature 主图 | `assets/scifig-print.mplstyle` | 89 或 183 mm 宽，正文 5–7 pt，面板字母 8 pt 粗体，按目标宽高导出 |
| 屏幕示意图 | `scripts/scifig_kit.py`、`assets/palette.json` | 可选的屏幕栅格、角色色与可组合的 SVG 图元 |

默认科研图交付文字可编辑的 PDF，流程图与示意图交付保留文本节点的 SVG。先查目标期刊和图种要求。原始像素证据可以与可编辑标注一起排版。[可编辑导出规范](references/appearance-and-export.md) · [Nature 图件规格](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/)

## 复现跨领域示例

在仓库根目录运行。数据图需要 Matplotlib 和 NumPy，三张纯矢量 SVG 示意图用 PyMuPDF 导出 PNG 预览。为 `schematic_demo.py` 加上 `--png` 可生成预览。其余四个示例脚本支持 `--figures`，可同步更新 `figures/` 目录。化学和生物脚本的 `--data` 选项可指定同一结构的输入。

```sh
python3 examples/schematic_demo.py --output-dir out
python3 examples/physics_schematic.py --output-dir out
python3 examples/spatial_demo.py --output-dir out
python3 examples/chemistry_examples.py --output-dir out
python3 examples/biology_examples.py --output-dir out
python3 scripts/scifig_kit.py qa figures/physics-schematic.svg
```

另有[纵向实验组图](figures/demo-panel.png)、[预测诊断图](figures/demo-diagnostics.png)和 [89 mm 单栏图](figures/demo-print.png)。

## 从参考图开始作图

[查图、选图和添加参考](references/visual-presets.md) · [期刊组图](assets/reference-set/journal/index.md) · [方法文献](assets/reference-set/methods/index.md) · [小红书 11 图](assets/reference-set/xhs/index.md) · [双语流程图](assets/reference-set/workflow/index.md)

[离线参考库](assets/reference-set/gallery.html)包含 97 条记录。42 条期刊图版、42 条方法文献和 11 条小红书记录给出原始出处、读图要点和相关的本地自绘示例。另有两张可编辑的中英文流程图。下载后可以离线检索，查看文献或帖子的原图需打开各自的来源链接。引用研究结果时以原文及其更正为准。

更新本地安装时，在仓库目录运行 `git pull --ff-only`。新增示例请使用可分享的模拟数据，附脚本、版面计划及验证结果，并同步更新中英文 README。更新参考库前核对图片的公开分发权限。

## 参考资料

- **示意图与架构图。** Transformer Fig. 1 提供重复边界、残差旁路和真实运算节点的示例。MAE Fig. 1 提供跨栅格、序列和重建视图追踪对象的示例。屏幕示意图预设还参考了 24 张早期 SVG 的画布、角色色和图元。[Transformer](https://proceedings.neurips.cc/paper_files/paper/2017/file/3f5ee243547dee91fbd053c1c4a845aa-Paper.pdf#page=3) · [MAE](https://openaccess.thecvf.com/content/CVPR2022/papers/He_Masked_Autoencoders_Are_Scalable_Vision_Learners_CVPR_2022_paper.pdf#page=1) · [制作沿革](references/sources.md)
- **科研制图与统计。** Rougier 等讨论如何让图服务读者任务。Crameri 等说明不同数据类型的颜色映射与色觉可达性。Weissgerber 等展示原始点和配对信息。Greenland 等支撑效应估计、区间与统计量的明确报告。[Rougier 等](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1003833) · [Crameri 等](https://www.nature.com/articles/s41467-020-19160-7) · [Weissgerber 等](https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.1002128) · [Greenland 等](https://link.springer.com/article/10.1007/s10654-016-0149-3)
- **期刊组版与输出。** 从 Nature、Nature Methods、Nature Communications、Nature Biomedical Engineering 和 Science 的九篇论文图件观察跨栏总览、局部放大、细轴线、面板字母和紧凑图例。Nature 预设的栏宽、字号和输出格式来自官方指南。[论文原图与逐图观察](references/journal-merge.md) · [Nature 组版指南](https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/) · [Nature 文件规范](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/)
- **机制示意与图像。** Bang Wong 的总览和箭头文章提供构图原则。正式生物过程图可按 SBGN 选择符号。图像拼接、标注和比例尺参考 Nature 图像完整性指南。[示意图指南与出处](references/schematics.md)
- **模型解释与版式。** Lundberg 等的 TreeSHAP 论文，以及 SHAP 和 scikit-learn 文档，提供归因和 PDP／ICE 的定义。Accept 的小红书笔记提供预测诊断、交互总览和对齐轨道等 11 个视觉例子。[定量图与方法出处](references/quantitative.md) · [逐图观察](references/model-explanation-layouts.md) · [小红书原帖](https://www.xiaohongshu.com/explore/6b02cc1b000000002b0002ff)

技能的入口和成品检查见 [SKILL.md](SKILL.md)。组图可按实际阅读任务选用[构图规范](references/composition.md)，屏幕 SVG 图元见[示意图预设](references/style-spec.md)和[示意图示例](references/recipes.md)。

项目代码采用 [MIT License](LICENSE)。文献和第三方图件遵循各自的署名及使用许可。
