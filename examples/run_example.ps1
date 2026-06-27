$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

python examples/make_sample_data.py
fdi-toolkit compute-fdi `
  --input examples/sample_factor_panel.csv `
  --output output/fdi_panel.csv `
  --calibration-end 2021-12-31
fdi-toolkit predict-ic-direction `
  --input output/fdi_panel.csv `
  --output output/ic_direction_signals.csv
fdi-toolkit validate-predictive-power `
  --input output/fdi_panel.csv `
  --output-dir output/validation `
  --horizon 20
