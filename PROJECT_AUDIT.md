# Project Audit

This directory is designed as a source-available implementation package, not as a
paper replication archive.

## Included

- Source code for FDI construction.
- Source code for no-lookahead FDI slow-line IC direction signals.
- Source code for lightweight predictive validation.
- Synthetic sample data generator.
- Unit tests for core behavior.
- Documentation for input schema and methodology.

## Excluded

- Proprietary or licensed market data.
- Manuscript files, cover letters and submission metadata.
- Private local absolute paths.
- Empirical claims that require the paper's private research panel.

## Claims Made By This Toolkit

The toolkit can compute FDI and test whether FDI slow-line separates future IC
in a user-supplied factor universe.

## Claims Not Made By This Toolkit

- It does not guarantee future positive IC.
- It does not guarantee portfolio profitability.
- It does not establish causality.
- It does not replace market-specific calibration of component proxies.

## Reproducibility Notes

The example data are synthetic and exist only to verify software behavior.
Empirical conclusions require external user data and an explicit holdout design.
