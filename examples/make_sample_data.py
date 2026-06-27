from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


def main() -> None:
    rng = np.random.default_rng(20260627)
    dates = pd.bdate_range("2020-01-01", "2023-12-29")
    factors = [f"factor_{i:02d}" for i in range(1, 9)]
    rows = []
    for i, factor in enumerate(factors):
        health = 0.0
        factor_quality = (i - 3.5) / 8.0
        for date in dates:
            health = 0.96 * health + rng.normal(0.0, 0.18) + factor_quality * 0.015
            stress_base = -health
            signal_breakdown = stress_base + rng.normal(0.0, 0.35)
            execution_blocked = 0.65 * stress_base + rng.normal(0.0, 0.45)
            cost_capacity = 0.50 * stress_base + rng.normal(0.0, 0.50)
            opportunity_breadth = 0.35 * stress_base + rng.normal(0.0, 0.55)
            future_health_proxy = health + factor_quality
            ic = 0.0035 * future_health_proxy + rng.normal(0.0, 0.025)
            rows.append(
                {
                    "date": date.date().isoformat(),
                    "factor": factor,
                    "horizon": 20,
                    "family": "synthetic",
                    "signal_breakdown": signal_breakdown,
                    "execution_blocked": execution_blocked,
                    "cost_capacity": cost_capacity,
                    "opportunity_breadth": opportunity_breadth,
                    "ic": ic,
                }
            )
    out = pd.DataFrame(rows)
    path = Path(__file__).resolve().parent / "sample_factor_panel.csv"
    out.to_csv(path, index=False)
    print(f"Wrote {path} rows={len(out)}")


if __name__ == "__main__":
    main()
