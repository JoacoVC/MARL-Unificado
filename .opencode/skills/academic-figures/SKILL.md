---
name: academic-figures
description: Design, audit, reproduce, and export scientifically rigorous publication-quality figures for engineering, robotics, control, simulation, and machine learning research.
license: MIT
compatibility: OpenCode with Python projects. Recommended Python 3.10+; Matplotlib required, Seaborn/SciPy optional.
metadata:
  author: custom
  version: "1.0.0"
---

# Academic Figures — Scientific Visualization for Engineering Research

Use this skill whenever the user asks to create, improve, reproduce, review, or export plots, charts, diagrams, or visual results for a thesis, paper, technical report, conference, or scientific presentation.

The goal is not merely to make plots attractive. Every figure must be **truthful, interpretable, statistically defensible, reproducible, accessible, and publication-ready**.

## 1. Operating principles

1. **Inspect before plotting.** Identify the data source, schema, units, experimental design, sample size, grouping, missing values, and whether observations are paired, repeated, nested, or independent.
2. **Never invent data or results.** Do not fabricate observations, uncertainty, p-values, confidence intervals, sample sizes, or labels. If data are missing, ask for them or create a clearly marked schematic/example using synthetic data only when explicitly useful.
3. **Preserve the analysis.** Do not silently change definitions, exclude outliers, aggregate runs, transform variables, or switch statistical tests. Explain and justify any proposed change.
4. **Show the data structure honestly.** Prefer raw observations, paired differences, distributions, and uncertainty over decorative summaries alone.
5. **Use the simplest chart that answers the research question.** Avoid 3D charts, unnecessary gradients, chartjunk, excessive gridlines, and dual axes unless essential.
6. **Make figures reproducible.** Keep plotting code, source data references, parameters, and export settings in the project.
7. **Separate exploration from publication.** Exploratory plots may be interactive or dense; final figures should be static, legible, self-contained, and consistent.
8. **Do not imply causality from association** or statistical significance from visual overlap/non-overlap.

## 2. First inspect the project and data

Before writing plotting code:

- Inspect the repository structure, README, existing analysis scripts, data dictionaries, and current figures.
- Locate the actual data files. Do not assume filenames or column names.
- Inspect a sample and report: rows, columns, data types, missingness, unique groups, units, and possible duplicate keys.
- Determine the experimental unit. A timestep, vehicle, episode, seed, route, subject, or physical specimen are not interchangeable.
- Determine whether each observation is independent, paired, repeated-measures, or nested.
- Check whether values are totals, rates, per-step values, per-episode values, or averages over time.
- Check for censored/unfinished episodes, failed simulations, and missing runs. Report how they are handled.
- Preserve a clean path from raw data to processed data to figure.

If the user only requests a design mockup and no data are supplied, make a schematic and label it as such. Never present synthetic data as experimental results.

## 3. Choose the visualization to match the question

Use the chart type that best exposes the evidence:

| Research question / data | Preferred visualization |
|---|---|
| Compare distributions across methods | Box plot plus jittered raw points; violin only when density is meaningful |
| Compare paired methods on the same cases | Paired slope/dot plot, connected points, or plot of paired differences |
| Show uncertainty around a mean or estimate | Point-range plot with clearly defined CI/SE/SD |
| Show training progress | Learning curve with individual seeds faintly visible and a clearly defined summary band |
| Show time evolution | Line plot; show variability across independent runs, not across timesteps as if independent |
| Show parameter sensitivity | Heatmap/contour with labeled axes, units, and disclosed grid |
| Show confusion/error structure | Confusion matrix or residual plot with denominators and normalization stated |
| Show relationships | Scatter plot with transparent points; regression only if justified |
| Show model architecture or control flow | Vector diagram/flowchart, not a statistical chart |
| Show spatial/robotics results | Map, trajectory, occupancy grid, coordinate frame, scale, and sensor/model context |

Avoid bar charts for continuous distributions when raw points or interval plots communicate more. If bars are used, start the quantitative axis at zero unless there is a clearly explained reason not to.

## 4. Statistical integrity

Read `references/statistical-rules.md` before plotting inferential results.

- State what error bars/bands represent: SD, SE, CI, quantiles, or another quantity.
- Never label an interval simply as "error" without defining it.
- Use confidence intervals and effect sizes where appropriate; do not rely on p-values alone.
- Display exact sample sizes and the true unit of replication.
- For paired experiments, preserve pairing in the visualization and analysis.
- For repeated runs/seeds, distinguish within-run variation from between-seed variation.
- For multiple comparisons, disclose the correction method and which family of tests it covers.
- Do not treat timesteps, vehicles, or repeated measurements from the same run as independent replicates.
- If a test's assumptions or sample size make inference fragile, say so.
- Do not infer statistical significance from error-bar overlap.

When a statistical annotation is requested, derive it from the supplied data or existing analysis outputs. Do not calculate inferential statistics from plotted summary means alone.

## 5. Visual design defaults

Read `references/visual-style.md` and `references/figure-checklist.md`.

Default to:

- Matplotlib for final static figures; Seaborn only as a helper for statistical plot construction.
- White or transparent background, restrained gridlines, clear hierarchy, and consistent typography.
- A colorblind-aware palette with redundant encodings (marker shape, line style, or labels) so color is not the only distinction.
- Consistent colors for the same method/condition across every figure in the paper.
- Descriptive axis labels with units, e.g. `Total waiting time (veh·s)`.
- Direct labels when they improve comprehension without clutter.
- Legible text at the final printed size, not merely on a large monitor.
- No unnecessary borders, shadows, 3D effects, gradients, or decorative icons.

Do not use color to imply ranking or magnitude unless the scale is meaningful and has a labeled colorbar. Do not use red/green as the only way to distinguish categories.

## 6. Engineering and simulation conventions

For engineering, control, robotics, and simulation results:

- Include physical units and coordinate conventions wherever relevant.
- Distinguish simulation time from wall-clock time.
- Distinguish commanded, measured, estimated, and reference signals.
- For control plots, show setpoint/reference, response, control input, and disturbance only when relevant; do not overload one panel.
- For robotics plots, identify coordinate frames, axis directions, scale, map resolution, and whether trajectories are ground truth, odometry, or estimates.
- For simulation studies, document simulator/version, scenario, seeds, episode count, and aggregation level in the caption or methods.
- For learning curves, make clear whether the x-axis is episodes, environment steps, or wall-clock time.
- For RL, distinguish reward from task-performance metrics. A higher reward does not automatically mean better real-world performance.
- When comparing algorithms, use the same evaluation scenarios and disclose any differences in training budget or hyperparameters.

## 7. Multi-panel figures

Use panels only when they support a single coherent comparison.

- Use consistent x/y scales across panels when direct comparison is intended.
- If scales differ, make the difference explicit and explain why.
- Use panel labels `(a)`, `(b)`, `(c)` consistently.
- Share legends where possible; avoid repeating identical legends in every panel.
- Keep units and labels visible.
- Do not combine metrics with different units on a single axis.
- Avoid cramped subplot layouts. Prefer fewer, larger panels over many unreadable ones.

## 8. Logarithmic axes

Use a logarithmic axis only when the data span orders of magnitude or the multiplicative scale is scientifically meaningful.

- Label the axis clearly (for example, `Total waiting time (veh·s, log scale)`).
- Never apply a log transform to zero or negative values without an explicit, justified treatment.
- Do not hide important differences among small values.
- When comparing log-scale and linear-scale panels, state this in the caption.
- Consider a separate panel or inset if the log scale makes the practical difference hard to interpret.

## 9. Implementation workflow

1. Inspect project and data.
2. Summarize the experimental design and proposed figure(s) before coding if there is ambiguity.
3. Implement plotting in a dedicated script or notebook section; avoid embedding all logic in a single opaque cell.
4. Use `scripts/publication_style.py` as a starting point, adapting only when journal/conference requirements demand it.
5. Separate data transformation from rendering.
6. Add assertions for required columns, units, and expected groups.
7. Set random seeds for any jitter/bootstrap/resampling used for visualization.
8. Save editable vector output and a high-resolution raster copy.
9. Reopen/inspect the exported files at their intended final size.
10. Audit labels, units, legend, caption, statistical claims, and consistency with the source data.

Recommended project layout:

```text
project/
├── data/
│   ├── raw/
│   └── processed/
├── analysis/
│   └── figures/
│       ├── make_figures.py
│       └── publication_style.py
├── figures/
│   ├── editable/   # PDF/SVG
│   └── final/      # PNG/TIFF as required
└── paper/
```

Do not move, overwrite, or delete source data. Write generated outputs to a dedicated figures directory.

## 10. Export requirements

Unless the user specifies a journal template:

- Save vector output as PDF and/or SVG.
- Save PNG at 300 dpi minimum; use 600 dpi for line art if the publisher requests it.
- Use tight bounding boxes without clipping labels.
- Embed fonts where supported; avoid relying on unusual system fonts.
- Keep text editable in vector output when possible.
- Use descriptive filenames, e.g. `fig03_waiting_time_comparison.pdf`.
- Record the plotting script and data source alongside outputs.
- Follow the target journal's exact column width, font, resolution, and file-format requirements when known. Do not claim compliance with a journal's rules unless verified.

## 11. How to respond to the user

When completing a figure task, report briefly:

- What figure(s) were created and what question each answers.
- Which data file and columns were used.
- The statistical unit and uncertainty definition.
- Any exclusions, transformations, log scales, or caveats.
- Exact output paths and formats.
- Any remaining decision that needs user input.

If the data do not support the requested claim, explain that clearly and propose a more defensible visualization.

## 12. Project-specific context: traffic-signal SARSA study

When working in the user's traffic-control research project, use these as contextual clues, **not as hard-coded assumptions**. Verify the current data and manuscript before each analysis.

The manuscript compares centralized control (one agent controlling two intersections) with decentralized control (two independent agents sharing the neighboring signal phase), using SUMO, `sumo-rl`, and TraCI. It studies three reward formulations: traffic pressure, waiting-time difference (ΔW), and a weighted combination.

Important design cautions from that study:

- The direct architecture comparison is paired by route; do not plot or test it as if route observations were unrelated.
- The study reports ten test routes and five training seeds for the RL methods. Verify the actual CSV schema and whether each plotted row is a route, seed-route result, or aggregate.
- Primary outcome: system total waiting time, reported in veh·s. Secondary outcomes include maximum stopped vehicles, mean stopped vehicles, mean waiting time per vehicle (s), and mean speed (m/s).
- The manuscript uses paired Wilcoxon tests, Holm correction, effect size (rank-biserial), and 95% confidence intervals. Reuse those outputs only after verifying they correspond to the current data/version.
- Pressure-reward runs can enter network saturation. Treat these as a substantive negative result; do not hide them by truncating axes or silently removing them.
- Some waiting-time panels use logarithmic scales. Make the scale explicit and check zero/negative values before applying it.
- The manuscript distinguishes performance metrics from reward values. Do not substitute reward curves for traffic-performance metrics.
- The study's own limitations include the two-intersection network, synthetic demand pattern, and five training seeds. Do not generalize beyond the tested setting.

A previous manuscript version reported a 13.04% reduction in total system waiting time for decentralized vs centralized control under ΔW (290.49 vs 334.06 veh·s; paired Wilcoxon p=0.001953; Holm-adjusted p=0.0293), but no detected primary-metric difference under the combined reward (332.18 vs 334.06 veh·s; p=0.9219; Holm-adjusted p=1). Treat these values as manuscript-version reference only; always recalculate from the current raw data before making a new figure or claim.

## 13. Completion checklist

Before calling a figure finished, verify every item in `references/figure-checklist.md`. If any critical item fails, fix it or explicitly disclose the limitation.
