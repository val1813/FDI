import numpy as np
import pandas as pd

from fdi_toolkit import compute_fdi


def test_compute_fdi_orientation_and_columns():
    dates = pd.bdate_range("2021-01-01", periods=90)
    rows = []
    for factor, level in [("healthy", -1.0), ("stressed", 1.0)]:
        for date in dates:
            rows.append(
                {
                    "date": date,
                    "factor": factor,
                    "horizon": 20,
                    "signal_breakdown": level,
                    "execution_blocked": level,
                    "cost_capacity": level,
                    "opportunity_breadth": level,
                }
            )
    df = pd.DataFrame(rows)
    out = compute_fdi(df, calibration_end="2021-03-15")
    assert {"fdi", "fdi_slow", "fdi_fast", "fdi_bucket", "fdi_stress_z"}.issubset(out.columns)
    assert np.isfinite(out["fdi"]).all()
    assert out["fdi"].between(0, 100).all()


def test_high_stress_maps_to_lower_fdi_after_calibration_shift():
    dates = pd.bdate_range("2021-01-01", periods=120)
    rows = []
    for i, date in enumerate(dates):
        stress = 0.05 * np.sin(i / 3.0) if i < 80 else 2.0
        rows.append(
            {
                "date": date,
                "factor": "factor_a",
                "horizon": 20,
                "signal_breakdown": stress,
                "execution_blocked": stress,
                "cost_capacity": stress,
                "opportunity_breadth": stress,
            }
        )
    out = compute_fdi(pd.DataFrame(rows), calibration_end=dates[79])
    assert out.loc[out["date"] > dates[79], "fdi"].mean() < 10.0
