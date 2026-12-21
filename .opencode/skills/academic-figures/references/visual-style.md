# Visual style guide

## Design hierarchy

1. The research question should be apparent from the figure and caption.
2. The data should dominate the visual design.
3. Labels and units should be readable at final publication size.
4. Supporting elements (grid, legend, annotations) should be visually quieter than the data.

## Color and accessibility

- Use a restrained, colorblind-aware palette. A practical default is a blue/orange pair, supplemented with neutral gray.
- Keep the same method-to-color mapping across all figures in one manuscript.
- Pair color with marker shape or line style.
- Check grayscale readability if the publisher may print in grayscale.
- Avoid rainbow/jet maps for continuous data. Prefer perceptually ordered maps such as viridis or cividis.
- Use diverging maps only when there is a meaningful central reference value.
- Sequential maps should have monotonic perceptual lightness.

## Typography and layout

- Use a consistent sans-serif or journal-prescribed font.
- Avoid font sizes that become unreadable after two-column scaling.
- Use math notation consistently (ΔW, subscripts, Greek symbols).
- Keep axis labels concise and include units.
- Use a consistent number format and decimal precision across related figures.
- Prefer direct annotations for a small number of series; use legends for larger groups.
- Place legends outside dense data regions when practical.

## Lines, points, and uncertainty

- Use line widths and marker sizes that survive rasterization.
- Do not obscure individual observations with opaque markers; use jitter/transparency when appropriate.
- If jitter is used, set a seed and keep the jitter small enough not to imply meaningful x variation.
- State whether a band represents SD, SE, CI, quantiles, or min/max.
- Do not use shaded bands without defining them in the legend or caption.

## Grid and axes

- Use subtle major gridlines; avoid dense minor grids unless they help read values.
- Avoid unnecessary top/right spines.
- Start bar-chart quantitative axes at zero unless a justified exception is clearly stated.
- Do not truncate axes to exaggerate small differences.
- Use scientific notation only when it improves clarity.
- Keep comparable panels on the same scale unless the purpose requires otherwise.

## Captions

A strong caption identifies:
- What is plotted.
- The conditions/methods compared.
- The experimental unit and sample size.
- What points, lines, boxes, and intervals represent.
- Any transformations or log scales.
- The scenario or evaluation split, if relevant.

The caption should be understandable without requiring the reader to search the main text for basic definitions.
