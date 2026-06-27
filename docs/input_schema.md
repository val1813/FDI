# Input Schema

The toolkit expects a long factor-date panel. Each row is one factor on one
date for one forecast horizon.

## Required Columns

| Column | Type | Description |
|---|---:|---|
| `date` | date | Trading date. |
| `factor` | string | Factor identifier. |
| `horizon` | integer | Horizon label, for example 20. |
| `signal_breakdown` | float | Stress proxy for signal mapping deterioration. |
| `execution_blocked` | float | Stress proxy for transfer/execution blockage. |
| `cost_capacity` | float | Stress proxy for cost, liquidity, or capacity pressure. |
| `opportunity_breadth` | float | Stress proxy for narrowing opportunity breadth. |

The four component columns should be oriented as stress variables: higher
values mean weaker deployability. If a raw proxy is naturally a health variable,
multiply it by `-1` or otherwise transform it before passing it to the toolkit.

## Optional Columns

| Column | Type | Description |
|---|---:|---|
| `ic` | float | Realized same-day factor IC. Required for future-IC validation. |
| `spread_top_bottom` | float | Realized factor spread. Optional for user extensions. |
| `family` | string | Factor family label. Preserved if present. |

## Calibration

`compute_fdi` uses all observations with `date <= calibration_end` to estimate
the stress mean and standard deviation within each factor-horizon group. Choose
this date before the validation sample if you want a true holdout design.
