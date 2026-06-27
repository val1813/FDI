# Methodology

## FDI Construction

Let `c_{k,f,h,t}` denote stress component `k` for factor `f`, horizon `h` and
date `t`. The default raw stress score is:

```text
S_raw = sum_k w_k c_{k,f,h,t} / sqrt(sum_k w_k^2)
```

Default weights:

```text
signal_breakdown    2.22
execution_blocked   1.65
cost_capacity       1.54
opportunity_breadth 1.00
```

Within each factor-horizon group, `S_raw` is standardized using calibration
sample statistics:

```text
stress_z = (S_raw - mean_calibration(S_raw)) / sd_calibration(S_raw)
FDI = 100 * (1 - Phi(stress_z))
```

High FDI means low stress and high estimated deployability.

## Slow-Line IC Direction Signal

The package creates a no-lookahead slow-line signal:

```text
fdi_slow_lag1 = fdi_slow shifted by one date within factor
fdi_slow_signal_z = same-date cross-sectional z-score of fdi_slow_lag1
```

The simplest direction signal is:

```text
positive_ic_direction = fdi_slow_signal_z > 0
```

The top-quintile signal uses same-date ranks:

```text
top_quintile_signal = fdi_slow_signal_z in highest 20% on that date
```

## Validation

For an IC series `ic_{f,t}`, the future target is:

```text
future_ic_H = mean(ic_{f,t+1}, ..., ic_{f,t+H})
```

The built-in validator reports:

- future IC by FDI slow-line quintile;
- Q5 minus Q1 date-level spread;
- a lightweight pooled regression of future IC on `fdi_slow_signal_z`.

This is an implementation validator, not a complete econometric inference
engine. For papers or production research, add factor/date fixed effects,
clustered or Driscoll-Kraay standard errors and market-specific placebo tests.
