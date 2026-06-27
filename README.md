# FDI Toolkit

FDI Toolkit is a small source-available implementation of the Factor Deployability
Index workflow. It lets researchers and practitioners:

- compute FDI from four user-supplied factor stress components;
- create FDI fast/slow lines and deployability buckets;
- convert the lagged FDI slow line into a no-lookahead factor state signal;
- validate whether the FDI slow line separates future IC in their own data.

The package does not ship proprietary A-share data and does not claim universal
predictive validity. Users must supply their own factor-date panel, recalibrate
component proxies and validate out of sample.

## License

This project is licensed under the Business Source License 1.1 (`BUSL-1.1`).
Non-production use is permitted. Limited production use is permitted for
internal research, academic research, educational use, non-commercial use and
evaluation. Commercial production use in investment management, trading,
portfolio construction, risk management, hosted services, or products/services
offered to third parties requires a separate commercial license. On 2030-06-27,
this release converts to the MIT License.

## Installation

```powershell
cd fdi_open_source_toolkit
python -m pip install -e .[dev]
```

## Input Data

Minimal required columns:

```text
date
factor
horizon
signal_breakdown
execution_blocked
cost_capacity
opportunity_breadth
```

For predictive validation, add:

```text
ic
```

See [docs/input_schema.md](docs/input_schema.md) for details.

## Command Line Usage

Generate the synthetic example data:

```powershell
python examples/make_sample_data.py
```

Compute FDI:

```powershell
fdi-toolkit compute-fdi `
  --input examples/sample_factor_panel.csv `
  --output output/fdi_panel.csv `
  --calibration-end 2021-12-31
```

Create no-lookahead IC direction signals:

```powershell
fdi-toolkit predict-ic-direction `
  --input output/fdi_panel.csv `
  --output output/ic_direction_signals.csv
```

Validate future IC separation:

```powershell
fdi-toolkit validate-predictive-power `
  --input output/fdi_panel.csv `
  --output-dir output/validation `
  --horizon 20
```

Verify archived file integrity:

```powershell
python scripts/verify_manifest.py
```

## Python API

```python
import pandas as pd
from fdi_toolkit import compute_fdi, predict_ic_direction, validate_predictive_power

df = pd.read_csv("examples/sample_factor_panel.csv", parse_dates=["date"])
fdi_panel = compute_fdi(df, calibration_end="2021-12-31")
signals = predict_ic_direction(fdi_panel)
validation = validate_predictive_power(fdi_panel, horizon=20)
```

## Method Summary

FDI starts from four stress components:

```text
signal_breakdown
execution_blocked
cost_capacity
opportunity_breadth
```

The default baseline weights are:

```text
signal_breakdown    2.22
execution_blocked   1.65
cost_capacity       1.54
opportunity_breadth 1.00
```

The raw stress score is standardized within each factor-horizon group using
calibration-period mean and standard deviation. FDI is then:

```text
FDI = 100 * (1 - Phi(stress_z))
```

High FDI means lower estimated deployability stress. The slow line is an EWMA
of FDI, with default span 60 trading days. The prediction workflow uses the
lagged slow line, cross-sectionally standardized by date, to avoid lookahead.

## Interpretation Boundaries

This package outputs state signals and validation tables. It does not guarantee
future positive IC or portfolio returns. The strongest defensible use is:

> "In this user-supplied factor universe, does lagged FDI slow-line rank factors
> in a way that separates future IC out of sample?"

For publication-grade inference, add the fixed effects, clustered standard
errors and market-specific robustness tests required by your application.
