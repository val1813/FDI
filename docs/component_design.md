# Component Design

FDI requires four stress-oriented component inputs. The toolkit does not impose
one universal proxy because implementation depends on the market, data vendor
and factor universe.

## Required Orientation

All components must be stress variables:

```text
higher value = weaker deployability
lower value  = stronger deployability
```

If a proxy is a health variable, reverse its sign before passing it to
`compute_fdi`.

## Component Interpretation

| Component | Intended Stress Concept | Example Proxy Families |
|---|---|---|
| `signal_breakdown` | The factor's return mapping is deteriorating. | Falling IC, unstable spread, higher residual failure rate. |
| `execution_blocked` | The signal cannot transfer cleanly into trades. | Fill shortfall, transfer decay, suspension/limit-hit pressure. |
| `cost_capacity` | Trading the factor is becoming too costly or crowded. | Turnover cost, liquidity pressure, capacity stress, comomentum/crowding. |
| `opportunity_breadth` | The factor has fewer usable names or narrower spread opportunity. | Effective breadth, cross-sectional dispersion, eligible-stock count. |

## Practical Calibration

1. Build raw proxies using only information available at date `t`.
2. Orient every proxy as stress.
3. Winsorize or standardize raw proxies before this toolkit if your vendor data
   have extreme outliers.
4. Choose a calibration period that ends before your validation sample.
5. Validate FDI slow-line separation on future IC using a no-lookahead design.

## What The Toolkit Does Not Do

The toolkit does not infer component proxies from stock-level raw data. That
step is deliberately left to the user because vendor fields, trading rules and
capacity definitions differ across markets.
