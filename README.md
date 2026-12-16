<a href="README.zh-CN.md"><img align="right" src="assets/language/zh-CN.svg" width="108" height="32" alt="简体中文"></a>

# scifig

**Design and review scientific figures in Codex.** Start with your data and the question you want readers to answer. scifig helps you choose comparisons, arrange panels and export plots as PDFs with selectable text or diagrams as editable SVGs.

[Install](#installation) · [Gallery](#gallery) · [Ten-panel figures](#ten-panel-manuscript-figures) · [Diagrams](#workflows-and-schematics) · [Style presets](#style-presets) · [Reference library](#reference-library) · [Skill instructions](SKILL.md)

## Gallery

[Figures](#research-figures) · [Workflows](#companion-workflows) · [Reproduce all four examples](#reproduce-the-four-examples)

Each figure and its workflow use the same simulated data and a fixed random seed. Select a preview to see the full image.

### Research figures

<table>
<tr>
<td width="50%" valign="top">
<strong>01　Pulse alignment</strong> · Heatmaps and traces<br>
<a href="figures/pulse-panel.png"><img src="figures/pulse-panel.png" alt="Heatmaps, mean traces and six paired waveforms before and after alignment to an independent trigger" width="460"></a><br>
<a href="figures/pulse-panel.pdf">Vector PDF</a> · <a href="assets/plans/pulse.json">Layout plan</a> · <a href="examples/pulse_panel.py">Code</a> · <a href="#pulse-alignment">Workflow</a>
</td>
<td width="50%" valign="top">
<strong>02　Noise reduction</strong> · Paired raincloud plots<br>
<a href="figures/paired-panel.png"><img src="figures/paired-panel.png" alt="Paired microphone readings by location, the distribution of noise reductions and the fraction meeting the target" width="460"></a><br>
<a href="figures/paired-panel.pdf">Vector PDF</a> · <a href="assets/plans/paired.json">Layout plan</a> · <a href="examples/paired_panel.py">Code</a> · <a href="#noise-reduction">Workflow</a>
</td>
</tr>
<tr>
<td width="50%" valign="top">
<strong>03　Site comparisons</strong> · Forest plot and weights<br>
<a href="figures/forest-panel.png"><img src="figures/forest-panel.png" alt="Differences in error rates, confidence intervals, weights and contributions across ten simulated sites" width="460"></a><br>
<a href="figures/forest-panel.pdf">Vector PDF</a> · <a href="assets/plans/forest.json">Layout plan</a> · <a href="examples/forest_panel.py">Code</a> · <a href="#site-comparisons">Workflow</a>
</td>
<td width="50%" valign="top">
<strong>04　Forecast calibration</strong> · Alert thresholds<br>
<a href="figures/calibration-panel.png"><img src="figures/calibration-panel.png" alt="Rainfall forecast reliability, Brier scores and changes in alerts after calibration" width="460"></a><br>
<a href="figures/calibration-panel.pdf">Vector PDF</a> · <a href="assets/plans/calibration.json">Layout plan</a> · <a href="examples/calibration_panel.py">Code</a> · <a href="#forecast-calibration">Workflow</a>
</td>
</tr>
</table>

### Companion workflows

#### Pulse alignment

[![Pulse alignment workflow showing the simulation and analysis steps](figures/pulse-workflow.en.png)](figures/pulse-workflow.en.png)

**Aligning the pulses raises the peak of the mean waveform from 0.18 to 0.87 mV.** The 64 simulated traces keep the same row order, time window and color scale. Each trace shifts in time to match its trigger. Its voltage stays the same. The workflow illustrates the shifts for four traces. The [six traces on the right](figures/pulse-panel.png) are labeled by heatmap row. Shading around the mean shows pointwise 95% confidence intervals from a normal approximation.

[Editable SVG](figures/pulse-workflow.en.svg) · [Chinese SVG](figures/pulse-workflow.zh-CN.svg) · [Chinese PNG](figures/pulse-workflow.zh-CN.png) · [Workflow script](examples/draw_pulse.py) · [Figure PDF](figures/pulse-panel.pdf)

#### Noise reduction

[![Noise reduction workflow showing the simulation and analysis steps](figures/paired-workflow.en.png)](figures/paired-workflow.en.png)

**A continuous barrier met the 6 dB target at 29 of 32 locations, compared with 17 of 32 for a barrier with three gaps.** Each of the four simulated road segments is 160 m long. Microphones recorded noise at the same 32 positions before and after installation. The simulation assigns smaller reductions near gaps and at the ends of the barrier.

[Editable SVG](figures/paired-workflow.en.svg) · [Chinese SVG](figures/paired-workflow.zh-CN.svg) · [Chinese PNG](figures/paired-workflow.zh-CN.png) · [Workflow script](examples/draw_paired.py) · [Figure PDF](figures/paired-panel.pdf)

#### Site comparisons

[![Site comparisons workflow showing the simulation and analysis steps](figures/forest-workflow.en.png)](figures/forest-workflow.en.png)

**The drop in error rate depends on how sites are weighted.** Each model version was evaluated on a separate set of 17,840 independent images from the same ten simulated sites. The error rate fell by **2.92 percentage points** when each image had equal weight and by **0.67 percentage points** when each site had equal weight. The combined weight of the two largest sites fell from 50.4% to 20%. The intervals reflect image sampling alone, with sites and sample sizes held fixed.

[Editable SVG](figures/forest-workflow.en.svg) · [Chinese SVG](figures/forest-workflow.zh-CN.svg) · [Chinese PNG](figures/forest-workflow.zh-CN.png) · [Workflow script](examples/draw_forest.py) · [Figure PDF](figures/forest-panel.pdf)

#### Forecast calibration

[![Forecast calibration workflow showing the simulation and analysis steps](figures/calibration-workflow.en.png)](figures/calibration-workflow.en.png)

**Calibration improved the Brier score, but the alert threshold still needed a separate check.** Parameters fitted on 6,000 simulated days were fixed before scoring 12,000 other days. The Brier score fell from **0.1962 to 0.1811**. At the same 70% threshold, calibration removed 1,231 alerts, including 798 on rainy days. The simulation starts with predictions from a fixed model. The training step is shown for context.

[Editable SVG](figures/calibration-workflow.en.svg) · [Chinese SVG](figures/calibration-workflow.zh-CN.svg) · [Chinese PNG](figures/calibration-workflow.zh-CN.png) · [Workflow script](examples/draw_calibration.py) · [Figure PDF](figures/calibration-panel.pdf)

### Reproduce the four examples

Run these commands from the repository root with NumPy and Matplotlib installed. Each script writes to `out/`. Workflow PNGs also require Pillow and Chrome or Chromium. For editable SVGs alone, add `--svg-only` to the second Python command.

```sh
for case_id in pulse paired forest calibration; do
  python3 "examples/${case_id}_panel.py"
  python3 "examples/draw_${case_id}.py"
done
```

To change a simulation, edit `simulate()` in the corresponding panel script and regenerate both graphics. Each 183 mm wide figure combines four standard plots with one panel designed for the specific comparison.

## Ten-panel manuscript figures

Each of these nine figures uses reproducible simulated data and combines **8 standard plots with 2 custom plots**. Use the table to jump to a figure and open the vector PDF below it to zoom in. Each layout plan gives the reference figure numbers and panel positions and explains how to read the custom plots.

| Paired measurements and follow-up | Models and errors | Space and time |
| --- | --- | --- |
| [Fragment length](#which-length-range-accounts-for-most-of-the-increase-in-short-fragments) | [Digit recognition](#which-digits-get-confused-first-as-blur-increases) | [Urban heat](#which-neighborhoods-stay-warmer-than-the-countryside-at-night) |
| [Missed visits](#how-do-missed-visits-change-the-comparison-between-sites) | [Sources of error](#which-samples-contribute-most-to-the-error) | [Tidal currents](#how-far-does-water-travel-landward-after-high-tide) |
| [Instrument drift](#how-can-we-separate-drift-across-days-from-variation-within-a-day) | [Camera energy use](#what-localization-accuracy-can-cameras-achieve-on-a-given-energy-budget) | [Transient spectra](#when-do-the-two-spectral-bands-cross) |

### Which length range accounts for most of the increase in short fragments?

![Fragment length distributions, paired differences, sequencing depth and contributions by length range for 48 simulated library pairs](figures/fragments-panel.png)

The simulation groups fragment lengths into 2 bp bins for 48 pairs of libraries. It converts counts to percentages within each library, then gives each pair equal weight. The fraction of short fragments (<150 bp) rose on repeat measurement in 43 pairs. The mean rose from 26.07% to 34.70%. **Of the 8.63 percentage points gained, 6.47 came from fragments 120–149 bp long.**

Panels D–F align pairs by the change in the short fraction. In E, the two colored bars show how much each length range contributed, and a black tick marks the net change. J adds the changes across four nonoverlapping ranges. The final range, 180–229 bp, brings the sum back to zero. The bands in A and error bars in G show the mean ± one sample standard deviation. Horizontal lines in B mark medians, and the band in H spans the interquartile range. All differences are the repeat measurement minus the initial measurement. The unit pp denotes percentage points.

[Vector PDF](figures/fragments-panel.pdf) · [Layout plan](assets/plans/fragments.json) · [Simulation and plotting script](examples/fragments_panel.py)

### How do missed visits change the comparison between sites?

![Visit histories, individual changes, observed and complete trajectories, and a breakdown of the difference between two simulated sites](figures/visits-panel.png)

The simulation records scores every two weeks for 48 participants at each of two sites, East and West. It first generates complete trajectories, then links the timing of each participant’s last visit to their score trend in opposite ways at the two sites. At week 16, East saw 35 participants and West saw 31. **The difference in mean change (West minus East) was −1.21 points for all participants and +6.84 points for those who attended that week.**

Each column in A represents one participant. Yellow marks a missed visit followed by a return, and gray marks missing visits after the participant’s last visit. Panel C keeps the same order. Open circles show the changes in the full simulation for participants absent at week 16. Panels E–G use each participant’s change from baseline. Panel J substitutes the attendees’ mean for the full group mean, first at West and then at East. The two steps increase the difference by 4.67 and 3.38 points, respectively.

[Vector PDF](figures/visits-panel.pdf) · [Layout plan](assets/plans/visits.json) · [Simulation and plotting script](examples/visits_panel.py)

### How can we separate drift across days from variation within a day?

![Daily readings, linear drift, error components and correction results for four simulated balances](figures/drift-panel.png)

Four simulated balances each weigh the same 100 g mass six times a day for 24 consecutive days. In each row of A, a gray line marks zero error, colored lines connect readings within each day and a black line connects daily means. In C–F, each point represents one day. Horizontal lines mark medians and shaded boxes span the interquartile range. Error bars show ±2 standard errors for the linear slopes in B and the average deviation from each day’s mean at each reading number in G.

Panel I breaks mean squared error into squared bias, linear drift, residual variation between days and variation within days. The bracket groups the middle two terms. **Variation between days accounts for 99.0% of mean squared error for S1 and 19.4% for S2.** Panel J tests the correction using each day’s last five readings on days 2–24. Subtracting the error in each day’s first reading reduced root mean squared error from 1.27 to 0.21 mg for S1 and raised it from 0.95 to 1.30 mg for S2.

[Vector PDF](figures/drift-panel.pdf) · [Layout plan](assets/plans/drift.json) · [Simulation and plotting script](examples/drift_panel.py)

### Which digits get confused first as blur increases?

![Simulated digits on a seven-segment display, first misclassifications, changes in predicted digits and a comparison of templates](figures/blur-panel.png)

The simulation generates 120 images of each of six digits and applies 13 levels of Gaussian blur to each image (σ from 0 to 3 pixels in steps of 0.25). The classifier matches images to sharp templates by cosine similarity. Each row of D tracks only images classified correctly at zero blur. The step curve shows the fraction classified correctly at every level so far. Downward bars show the fraction misclassified for the first time at each level. A diamond marks the first level by which the classifier has misclassified at least half the images. **The digit 0 reached this threshold first. At σ = 2 pixels, the classifier read 117/120 zeros as 8.**

Panel F follows the same 120 images of the digit 5 across blur levels. Each ribbon’s width gives the number of images moving between predictions at adjacent levels. Its color identifies the predicted digit on the left. At σ = 3, the classifier read 118 fives as 8. The confusion matrix in C shows that at σ = 2, it read 24 fives as 6 and 25 as 9. Panel H summarizes the brightness of the middle horizontal segment with its median and interquartile range. In panels I and J, blurring the templates with the known σ raised the number of correct predictions at σ = 2 from 515/720 to 712/720.

[Vector PDF](figures/blur-panel.pdf) · [Layout plan](assets/plans/blur.json) · [Simulation and plotting script](examples/blur_panel.py)

### Which samples contribute most to the error?

![Calibration, residuals, sources of error and individual sample contributions in two simulated cohorts](figures/sensor-panel.png)

The internal and external cohorts contain 420 and 300 independent samples, respectively, with root mean squared errors of 2.38 and 4.43 mg/L. In the external cohort, the sensor overestimated low concentrations and underestimated high ones. Panel I links each concentration range’s share of samples to its share of total squared error. **The 83 external samples with reference concentrations ≥60 mg/L made up 27.7% of the cohort and accounted for 58.3% of its squared error.** Panel J lists the ten external samples with the largest absolute errors.

Error is the estimate minus the reference value. The script uses 5,000 bootstrap resamples within each cohort to estimate 95% confidence intervals for local mean error (pointwise) and for differences between cohorts. Proportions use 95% Wilson intervals. The 5 mg/L error threshold is illustrative.

[Vector PDF](figures/sensor-panel.pdf) · [Layout plan](assets/plans/sensor.json) · [Simulated input](examples/data/sensor.csv) · [Plotting script](examples/sensor_panel.py)

### What localization accuracy can cameras achieve on a given energy budget?

![Dropped frames, changes in accuracy and energy use by camera, and combinations of error and energy limits that cameras can meet](figures/reference-panel.png)

The simulation tests 16 cameras in four modes each, with 80–120 frames per recording. The overall frame loss rate is the total number of dropped frames divided by the total number of frames. In C–E, lines connect measurements from the same camera. Dark gray dots mark means and caps show ± one sample standard deviation. In F, read left from each camera ID for the reduction in root mean squared error (RMSE) and right for the extra energy per recording. Switching from Raw to Adaptive reduced mean RMSE by 1.56 μm and increased mean energy use by 2.55 mJ.

Panel H shows energy per retained frame. Boxes span the interquartile range, center lines mark medians and whiskers extend to the minimum and maximum. Panel J counts a camera once if any one of its modes meets both limits. **At 2.5 μm and 5 mJ, 8 cameras qualified.** Each cell above the black line represents at least 8 qualifying cameras. In the 1.5 μm column, at most 4 cameras qualified at any energy budget shown.

[Vector PDF](figures/reference-panel.pdf) · [Layout plan](assets/panel-plan.json) · [Simulated input](examples/data/camera.csv) · [Plotting script](examples/reference_panel.py)

### Which neighborhoods stay warmer than the countryside at night?

![Midnight temperature differences, a west-to-east transect and the shrinking hot area by direction in a simulated city](figures/urban-panel.png)

The simulation covers 12 nights on an 81 × 49 grid of square cells, each 200 m on a side. Every hour from 7 pm to 5 am, it subtracts the rural air temperature from each cell’s temperature at the same hour. It averages the differences over all 12 nights before calculating the area at least 2 °C warmer than the rural site. This area shrank from **30.20 km²** at 8 pm to **14.64 km²** at midnight and **3.96 km²** at 4 am.

The solid black line in A outlines the hot area at midnight. Panel D follows the dashed transect from west to east. A short tick marks the last hour each cell was at least 2 °C warmer than the rural site. Open circles mark cells still at or above the threshold when observations ended. East last met the threshold at 2 am. At 5 am, Core was still 2.03 °C warmer than the rural site. Panel E divides the city into 16 sectors of equal angular width. The area from the center to each colored edge shows how much land in that direction met the threshold at that hour.

Each line in C connects the actual temperature drops at the stations on one night. F and J share a legend. Solid, dashed and dotted lines represent 8 pm, midnight and 4 am, respectively. G groups cells by canopy cover in bins of 10 percentage points. Black dots mark the median midnight temperature difference in each bin. In H, thin lines show the hot area each night. The thick line uses the map of mean temperature differences. Panel I integrates each night’s hot area over time.

[Vector PDF](figures/urban-panel.pdf) · [Layout plan](assets/plans/urban.json) · [Simulation and plotting script](examples/urban_panel.py)

### How far does water travel landward after high tide?

![Current vectors, time to flow reversal and water parcel paths at three simulated coastal stations](figures/tide-panel.png)

The simulation records water level and both components of current velocity every 5 minutes for 18 tidal cycles of 12 hours each. High tide occurs 6 hours after low tide. For each station, the script averages velocities across cycles at each time point, then interpolates linearly between adjacent readings. The mean landward velocity changed from positive to negative **28, 56 and 89 minutes** after high tide at Mouth, Shoal and Inlet, respectively.

Panel A shows a mean velocity vector every half hour. Right indicates landward flow and up indicates flow across the channel. Pale gold shading spans the interval from high tide to flow reversal. Panel E traces a water parcel’s path by integrating mean velocity, assuming uniform flow near each station. Follow each gold arc from the square at high tide to the diamond at flow reversal. The horizontal distances are **172, 513 and 913 m** at Mouth, Shoal and Inlet, respectively.

In F, each row at a station represents one tidal cycle. Rows run from the smallest to the largest tidal range. In G, thin lines show landward displacement from the position at high tide for each cycle, and the thick line shows the mean. Each line in H connects the three stations in the same cycle.

[Vector PDF](figures/tide-panel.pdf) · [Layout plan](assets/plans/tide.json) · [Simulation and plotting script](examples/tide_panel.py)

### When do the two spectral bands cross?

![Simulated transient absorption spectra, time to half amplitude, the band crossing and the trajectory of the two band signals](figures/spectrum-panel.png)

The heatmap preserves the actual spacing of 131 time delays and 66 wavelengths. The three spectra on the right share its wavelength axis. Panel D tracks each signal from its peak absolute amplitude to the first sample at or below half that amplitude. Each band signal is the mean of the readings at five wavelengths within ±8 nm of the band center. In F, the 632 nm signal overtakes the 572 nm signal in the interval **1.900–1.975 ps**. In G, each point pairs the two readings at the same time. Arrows show the direction of time.

[Vector PDF](figures/spectrum-panel.pdf) · [Layout plan](assets/plans/spectrum.json) · [Simulated input](examples/data/spectrum.csv) · [Plotting script](examples/spectrum_panel.py)

### Search references offline and reproduce the figures

Run these commands from the repository root with Python 3.10+, Pillow 9.1+, NumPy, Matplotlib and PyMuPDF. The fragment, visit, balance, digit, urban heat and tide examples use fixed random seeds. Their scripts write simulated CSV files, editable PDFs and 350 dpi PNGs to `out/`. The fragment and visit examples share a [layout helper](examples/manuscript_plate.py). The spectrum, sensor and camera examples read the bundled CSV files by default. You can regenerate them with the [simulation script](examples/simulate_instruments.py). Once you [add reference figures](references/visual-presets.md#增补参考图), you can search for them by tag.

```sh
python3 scripts/reference_set.py show J9-F3b J9-F4 J9-F5
python3 scripts/reference_set.py select plot raincloud
python3 scripts/reference_set.py select panel dense asymmetric --sheet out/refs.png
python3 scripts/reference_set.py select schematic parallel --lang en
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

[Manuscript figure guide](references/paper-plates.md) · [PDF checker](scripts/check_figure_pdf.py) · [Earlier, simpler camera figure](figures/camera-panel.pdf) · [Script for the earlier figure](examples/camera_panel.py)

## Workflows and schematics

These editable SVGs keep labels as `<text>` elements. Run `scripts/scifig_kit.py qa` to check for overlapping labels, small type, elements outside the canvas and sensitive strings.

### How do you combine two weather records?

![Temperature and rainfall records pass separate time and quality checks before merging by station and hour](figures/weather-workflow.en.png)

Start with the [bilingual workflow examples](assets/reference-set/workflow/index.md). Here, time checks and quality checks line up across the two inputs. Arrows converge on a table keyed by station and hour. NA marks a missing observation.

[Editable SVG](figures/weather-workflow.en.svg) · [Chinese SVG](figures/weather-workflow.zh-CN.svg) · [Chinese PNG](figures/weather-workflow.zh-CN.png) · [Script](examples/draw_weather.py). Run `python3 examples/draw_weather.py --lang en --svg-only` to generate the English SVG. Omit `--svg-only` to render a PNG with Pillow and either Chrome or Chromium. Chinese output also requires a Chinese font.

### Matching instrument readings by sample ID

![Unsorted readings from two instruments matched by sample ID with unmatched observations retained](figures/demo-screen.png)

Each sample keeps its ID, symbol and connecting line. A matched pair yields the difference `B − A`. An unmatched reading keeps its original value and instrument label. [Script](examples/schematic_demo.py) · [Diagram guide](references/schematics.md) · [SVG elements](references/style-spec.md)

### Optics · Michelson interferometer

![Light paths through a Michelson interferometer, wavefront superposition and the resulting interference fringes](figures/physics-schematic.png)

**a** shows the 50:50 beam splitter, compensator plate and piezo-driven mirror ($M_x$). Filled and open arrowheads distinguish outgoing and returning beams. **b** shows constructive ($\Delta\varphi=0$) and destructive ($\Delta\varphi=\pi$) interference. **c** pairs the fringe pattern, drawn as 48 adjacent strips, with the cosine-squared detector response. [SVG](figures/physics-schematic.svg) · [Script](examples/physics_schematic.py) · [Optical principles](https://openstax.org/books/university-physics-volume-3/pages/3-5-the-michelson-interferometer)

### Chemistry · Solvent mixing and UV–Vis absorption

![Three solvents enter a serpentine mixer, followed by a close-up of the solvation shell and a dual-beam UV–Vis measurement](figures/chemistry-schematic.png)

**a** shows three solvents feeding a serpentine microfluidic mixer. The 25 formulations satisfy $f_{\mathrm{W}}+f_{\mathrm{E}}+f_{\mathrm{G}}=1$. **b** magnifies the polar solvation shell and charge transfer in the donor–π–acceptor chromophore. **c** pairs the blank and dye samples in quartz cuvettes with a 40-step visible spectrum and the blank-corrected absorption curve. [SVG](figures/chemistry-schematic.svg) · [Script](examples/chemistry_examples.py)

### Biology · Tracking cells and changes in cell state

![Matched cells in the same field at two time points, a close-up of nuclear translocation and a summary of tracking quality](figures/biology-schematic.png)

**a** uses the same grid and corner markers at both time points. Curved tracks distinguish cells that switch from quiet to active, cells that stay in the same state, ambiguous divisions and lost tracks. **b** illustrates transcription factor entry into the nucleus and cytoskeletal remodeling after receptor signaling. **c** follows the quality checks from segmented objects to 483 high-confidence matches. [SVG](figures/biology-schematic.svg) · [Script](examples/biology_examples.py) · [Time-lapse cell tracking](https://pmc.ncbi.nlm.nih.gov/articles/PMC5142829/)

## Ten-panel figures across disciplines

<details>
<summary>Explore heat diffusion, absorption spectra and cell state transitions. Each figure measures 183 × 168 mm.</summary>

### How far does a heat pulse spread?

![Simulated temperature differences, half-maximum contours, affected area, regional profiles and final values for individual plates](figures/demo-spatial.png)

Panel **b** shows where the half-maximum contours at 20, 60 and 120 minutes intersect the central profile. Panel **h** aligns each plate’s time series with its final reading. With ten simulated plates per group, the temperature difference at the center after 120 minutes was **+0.73 °C**. Resampling plates gave a 95% interval of 0.67–0.80 °C.

[Vector PDF](figures/physics-panel.pdf) · [Layout plan](assets/plans/physics.json) · [Simulated data](examples/data/thermal-pulse.npz) · [Plotting script](examples/spatial_demo.py)

### How does solvent composition shift the absorption peak?

![Ternary solvent compositions aligned with spectra, peak widths, fitted values and residuals](figures/chemistry-panel.png)

Each of the 25 simulated formulations has six spectra. Panel **a** traces a path of constant glycerol fraction on a ternary diagram. Panel **c** aligns volume fractions, spectra and peak positions by formulation. At a glycerol volume fraction of 0.20, each 0.10 increase in ethanol volume fraction shifted the fitted peak by about **+6.37 nm**.

[Vector PDF](figures/chemistry-panel.pdf) · [Layout plan](assets/plans/chemistry.json) · [Simulated data](examples/data/uv-visible-simulated.npz) · [Plotting script](examples/chemistry_examples.py)

### How many cells switch states in each direction?

![Cell counts moving between states in both directions, net changes by well and a resampling distribution](figures/biology-panel.png)

Panel **a** connects the initial and final states of 483 matched cells. In **c**, each dot represents one cell that changed state. Rows identify wells and the two sides show opposite transitions. Across eight simulated wells, the active fraction increased by **10.2 percentage points** on average. Resampling wells gave a 95% interval of 4.1–16.4 percentage points.

[Vector PDF](figures/biology-panel.pdf) · [Layout plan](assets/plans/biology.json) · [Simulated data](examples/data/cell-transitions-simulated.csv) · [Plotting script](examples/biology_examples.py)

</details>

## Installation

Clone the repository and link it to your personal Codex skills directory. The following commands leave an existing installation in place. Check for local changes before updating it.

```sh
git clone https://github.com/Wubeizhongxinghua/scifig.git
mkdir -p "$HOME/.codex/skills"
if [ ! -e "$HOME/.codex/skills/scifig" ] && [ ! -L "$HOME/.codex/skills/scifig" ]; then
  ln -s "$(pwd)/scifig" "$HOME/.codex/skills/scifig"
fi
```
Start a new conversation and type `$scifig`. Include your data, the intended audience and the question the figure should answer.

### Example requests

- Use scifig to make a single-column Nature figure from these paired data. Connect observations from the same sample and show the changes with intervals in a separate panel.
- Plot individual trajectories and group means at the actual visit times. Align the group differences below and report the sample size at each visit.
- Align an observed-versus-predicted scatterplot and a residual plot along the observed-value axis. Distinguish training and test data.
- Show global SHAP rankings and a beeswarm plot, followed by dependence plots for two key features. Label the model output scale, the color variable and where observations are available.
- Plot three sequencing tracks on shared genomic coordinates. Label the genome assembly and the region shown in the inset.
- Draw a three-state mechanism from these results. Keep the orientation consistent and distinguish measured relationships, published evidence and hypotheses.
- Diagram these four commands. Label the inputs, joins and branches, and preserve the original commands and field names.
- Review this figure PDF at the target column width. Check type size, legends, error bar definitions, font embedding and whether the labels remain editable.

## Style presets

| Use case | File | Starting point |
|---|---|---|
| Manuscripts and lab meetings | [scifig-paper.mplstyle](assets/scifig-paper.mplstyle) | 184 mm for two columns, 7 pt axis titles and 0.5 pt axes. Adjust the height to suit the figure. |
| On-screen plots | `assets/scifig.mplstyle` | Match the canvas and type size to the projection, tutorial or web page. |
| Nature main figures | `assets/scifig-print.mplstyle` | 89 or 183 mm wide, 5–7 pt text and 8 pt bold panel letters. Export at final size. |
| On-screen diagrams | `scripts/scifig_kit.py` and `assets/palette.json` | Optional layout grid, colors by role and reusable SVG elements. |

Check the target journal’s requirements for each figure type. The default exports are PDFs with editable text for plots and SVGs with text nodes for diagrams. Raster images can retain their original pixels under editable annotations. [Export guide](references/appearance-and-export.md) · [Nature specifications](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/)

## Reproduce the cross-disciplinary examples

Run the following from the repository root. Plots require Matplotlib and NumPy. The three vector schematics use PyMuPDF for PNG previews. Add `--png` to `schematic_demo.py` for a PNG preview. The other four example scripts accept `--figures` to update `figures/`. The chemistry and biology scripts accept `--data` for inputs with the same structure.

```sh
python3 examples/schematic_demo.py --output-dir out
python3 examples/physics_schematic.py --output-dir out
python3 examples/spatial_demo.py --output-dir out
python3 examples/chemistry_examples.py --output-dir out
python3 examples/biology_examples.py --output-dir out
python3 scripts/scifig_kit.py qa figures/physics-schematic.svg
```

More examples include a [longitudinal study](figures/demo-panel.png), [prediction diagnostics](figures/demo-diagnostics.png) and an [89 mm single-column plot](figures/demo-print.png).

## Reference library

[Find and add references](references/visual-presets.md) · [Journal figures](assets/reference-set/journal/index.md) · [Methods papers](assets/reference-set/methods/index.md) · [Xiaohongshu](assets/reference-set/xhs/index.md) · [Bilingual workflows](assets/reference-set/workflow/index.md)

The [offline gallery](assets/reference-set/gallery.html) contains 97 entries. The 42 journal figures, 42 methods examples and 11 images from Xiaohongshu each have a source link, reading notes and a related illustration made with simulated data. Two editable workflows show the same process in English and Chinese. Open the downloaded HTML file locally to search offline. Follow the source links to inspect the originals and check published corrections before citing a result.

To update your installation, run `git pull --ff-only` in the repository. For new examples, include shareable simulated data, scripts, a layout plan and validation results. Update both README files together. Check redistribution rights before adding images.

## Sources

- **Diagrams and model architectures.** Figure 1 of the Transformer paper shows repeated blocks and residual connections. Figure 1 of the MAE paper tracks patches across grid, sequence and reconstruction views. Measurements from 24 earlier SVGs informed the screen presets. [Transformer](https://proceedings.neurips.cc/paper_files/paper/2017/file/3f5ee243547dee91fbd053c1c4a845aa-Paper.pdf#page=3) · [MAE](https://openaccess.thecvf.com/content/CVPR2022/papers/He_Masked_Autoencoders_Are_Scalable_Vision_Learners_CVPR_2022_paper.pdf#page=1) · [Design history](references/sources.md)
- **Data visualization and statistics.** Rougier and colleagues discuss designing around a reader’s task. Crameri and colleagues cover color scales and accessibility. Weissgerber and colleagues illustrate individual observations and pairing. Greenland and colleagues discuss effect estimates, intervals and statistical interpretation. [Rougier et al.](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1003833) · [Crameri et al.](https://www.nature.com/articles/s41467-020-19160-7) · [Weissgerber et al.](https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.1002128) · [Greenland et al.](https://link.springer.com/article/10.1007/s10654-016-0149-3)
- **Journal layouts.** Nine papers in Nature, Nature Methods, Nature Communications, Nature Biomedical Engineering and Science illustrate full-width overviews, insets, fine axes, panel lettering and compact legends. The Nature preset follows the publisher’s guidance on column widths, type sizes and file formats. [Figure notes](references/journal-merge.md) · [Nature layout guide](https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/) · [Nature file specifications](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/)
- **Mechanisms and images.** Bang Wong’s articles on overviews and arrows inform the composition guidelines. SBGN provides symbols for biological processes. Nature’s image integrity guidance covers splicing, annotations and scale bars. [Diagram guide and sources](references/schematics.md)
- **Model interpretation.** The TreeSHAP paper by Lundberg and colleagues and the SHAP and scikit-learn documentation inform the guidance on feature attribution, partial dependence and individual conditional expectation. A Xiaohongshu post by Accept illustrates 11 layouts for diagnostics, interactions and aligned tracks. [Quantitative methods](references/quantitative.md) · [Layout notes](references/model-explanation-layouts.md) · [Original post](https://www.xiaohongshu.com/explore/6b02cc1b000000002b0002ff)

See [SKILL.md](SKILL.md) for the figure review checklist. The [composition guide](references/composition.md), [SVG style guide](references/style-spec.md) and [diagram examples](references/recipes.md) cover layout and drawing conventions. These detailed guides are in Chinese.

The code is available under the [MIT License](LICENSE). Third-party materials retain their own attribution and licensing terms.
