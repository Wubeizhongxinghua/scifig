# 示意图示例

从技能目录运行命令。先打开[双语流程图](../assets/reference-set/workflow/index.md)，对照英文 WF-09 与中文 WF-10，检查换行后两种语言的路径是否一致。版面尺寸见[屏幕示意图预设](style-spec.md)。

## 共享输入与分流

[校准流程](../figures/calibration-workflow.en.svg)把校准集和测试集拆开。共用的输入只画一次，把估计参数的路径画到拟合步骤，另一路跟踪独立读出的样本。临近两个出口时标明各自的样本数和用途。沿箭头复查参数与样本的流向。

```sh
python examples/draw_calibration.py --svg-only
```

## 两路观测按列对齐

[气象观测](../figures/weather-workflow.zh-CN.svg)将气温和降水量分两行处理。两路的检查、转换和输出沿同一组列线排布。终点用小表格展示合并后的字段、单位和缺测标记。只在需要改变方向或跨列汇合的地方增加箭头。示例记录使用模拟值，长表保留能解释数据结构的几行。

```sh
python examples/draw_weather.py --svg-only
```

## 从图像到分类读数

用一个小物体表示输入，沿同一方向展示特征、分类器与类别概率。类别顺序和颜色在所有位置保持一致，直接标出最终选择。如果展示的是校准后的数值，在图注注明校准步骤和使用的数据。

```sh
mkdir -p out
python scripts/scifig_kit.py demo out/classification.svg
python scripts/scifig_kit.py qa out/classification.svg
```

## 定稿检查

在目标尺寸看一遍，再放大核对箭头端点和文字。用手指沿每条线从起点读到终点，确认线段与附近标签没有意外接触。改变标题长度或替换中文字体后重新检查。脚本可以发现一部分文字碰撞，实际语义、线条遮挡和阅读顺序仍需看渲染图。
