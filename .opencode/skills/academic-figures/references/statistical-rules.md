# Statistical visualization rules

## Identify the experimental unit

The experimental unit is the independently assigned or sampled unit that supports inference. It may be a participant, physical specimen, route, simulation seed, episode, or robot trial. Do not assume every row is an independent replicate.

Examples:
- 10 routes evaluated under both methods: route is a paired unit.
- 5 seeds × 10 routes: clarify whether seed-route combinations are independent, nested, or repeated across methods.
- 10,000 simulation timesteps from one run: these are not 10,000 independent experimental replicates.

## Paired designs

When each case is evaluated under two or more methods:
- Preserve matching identifiers.
- Prefer connected points or a paired slope plot.
- Plot the distribution of within-pair differences when the comparison is central.
- Report the number of complete pairs and how missing pairs were handled.
- Use a paired test/model consistent with the design.

Do not use independent-group boxplots as the only representation of a paired experiment.

## Uncertainty

Use the interval that answers the question:
- SD: spread of observations.
- SE: precision of an estimated mean; not descriptive spread.
- CI: uncertainty interval for a parameter/estimate under a stated method.
- Quantiles: distributional range.
- Bootstrap interval: disclose resampling unit and procedure.

Never switch between SD, SE, and CI without changing the label/caption.

## Multiple comparisons

- Define the family of hypotheses being corrected.
- Name the correction (e.g. Holm).
- Distinguish raw p-values from adjusted p-values.
- Do not visually mark unadjusted p-values as definitive when the analysis plan requires correction.
- If annotations clutter the figure, put exact inferential results in a companion table/caption rather than omitting the correction.

## Effect sizes and practical significance

- Report effect sizes with direction and units when possible.
- Explain the reference group for percentages.
- A statistically detectable difference may be practically negligible; a large estimate may be uncertain.
- Do not rank methods solely by p-value.
- Avoid the phrase "no difference" when the result is non-significant; say "no evidence of a difference was detected" unless equivalence was tested.

## Outliers and failed runs

- Show outliers unless there is a documented, pre-specified reason to exclude them.
- Investigate extreme values as possible meaningful behavior, sensor faults, data errors, or failed simulations.
- Keep a record of all exclusions and rerun criteria.
- Do not clip saturation/failure values to make a plot look cleaner.
- If a log axis is used, explicitly handle zeros and negatives; do not silently drop them.

## Learning curves and repeated measures

- Plot independent training seeds individually when practical.
- If using a summary band, state exactly how it was computed.
- Do not calculate uncertainty across timesteps as if timesteps were independent runs.
- Consider median and quantile bands for skewed learning outcomes.
- Separate training performance from held-out evaluation performance.

## Reporting

For every inferential figure, retain:
- Sample size and experimental unit.
- Test/model name.
- Effect size and interval where available.
- Raw and adjusted p-values where relevant.
- Any multiple-testing correction.
- Any deviations from the analysis plan.
