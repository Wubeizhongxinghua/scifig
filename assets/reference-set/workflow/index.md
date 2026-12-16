# workflow

## WF-09 · Forecast calibration and independent evaluation

[![WF-09](calibration-workflow.en.png)](calibration-workflow.en.png)

固定模型的分数分两路。上路用校准集拟合温度，只有锁定后的参数传到测试集。下路用同一例预报说明阈值变化，在最右侧另列测试集总体评分。训练阶段为概念示意，其余为模拟值。

scifig · examples/draw_calibration.py · en · [SVG](calibration-workflow.en.svg)

calibration · validation · split · parallel · held-out · reliability · forecast · english · workflow · branching

## WF-10 · 预报校准与独立评价

[![WF-10](calibration-workflow.zh-CN.png)](calibration-workflow.zh-CN.png)

固定模型的分数分两路。上路用校准集拟合温度，只有锁定后的参数传到测试集。下路用同一例预报说明阈值变化，在最右侧另列测试集总体评分。训练阶段为概念示意，其余为模拟值。

scifig · examples/draw_calibration.py · zh-CN · [SVG](calibration-workflow.zh-CN.svg)

calibration · validation · split · parallel · held-out · reliability · forecast · chinese · workflow · branching
