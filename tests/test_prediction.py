import pandas as pd

from fdi_toolkit import predict_ic_direction, validate_predictive_power


def test_predict_ic_direction_uses_lagged_signal():
    dates = pd.bdate_range("2022-01-01", periods=12)
    rows = []
    for factor, base in [("a", 10), ("b", 50), ("c", 90), ("d", 70), ("e", 30)]:
        for i, date in enumerate(dates):
            rows.append({"date": date, "factor": factor, "horizon": 20, "fdi_slow": base + i})
    out = predict_ic_direction(pd.DataFrame(rows))
    first_date = out["date"].min()
    assert out.loc[out["date"] == first_date, "fdi_slow_lag1"].isna().all()
    assert "ic_direction_signal" in out.columns
    assert out["top_quintile_signal"].sum() > 0


def test_validate_predictive_power_returns_expected_tables():
    dates = pd.bdate_range("2022-01-01", periods=80)
    rows = []
    for idx, factor in enumerate(["a", "b", "c", "d", "e", "f"]):
        for i, date in enumerate(dates):
            fdi = 20 + idx * 10 + i * 0.01
            ic = -0.01 + idx * 0.004
            rows.append({"date": date, "factor": factor, "horizon": 20, "fdi_slow": fdi, "ic": ic})
    result = validate_predictive_power(pd.DataFrame(rows), horizon=10)
    assert {"panel", "quintiles", "spread", "regression"} == set(result)
    assert not result["quintiles"].empty
    assert result["regression"].loc[0, "n"] > 0
