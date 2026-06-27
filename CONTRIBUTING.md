# Contributing

Contributions should preserve the toolkit's core design constraints:

- no proprietary market data in the repository;
- no hard-coded local paths;
- no empirical claims without reproducible validation outputs;
- no lookahead in signal construction;
- market-specific component proxies should be documented clearly.

By contributing, you agree that your contribution is provided under the
repository license, currently Business Source License 1.1.

Before opening a pull request, run:

```powershell
python -m pytest
```
