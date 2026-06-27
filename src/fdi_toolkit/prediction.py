from __future__ import annotations

from math import erfc, sqrt
from typing import Sequence

import numpy as np
import pandas as pd

from .fdi import require_columns


def normal_pvalue_from_t(t_stat: float) -> float:
    if not np.isfinite(t_stat):
        return np.nan
    return float(erfc(abs(t_stat) / sqrt(2.0)))


def future_mean(s: pd.Series, horizon: int) -> pd.Series:
    """Forward-looking average that excludes today's value."""

    return s.shift(-1).iloc[::-1].rolling(horizon, min_periods=horizon).mean().iloc[::-1]


def zscore_by_date(df: pd.DataFrame, col: str, out_col: str) -> pd.DataFrame:
    out = df.copy()
    mean = out.groupby("date")[col].transform("mean")
    std = out.groupby("date")[col].transform("std").replace(0, np.nan)
    out[out_col] = ((out[col] - mean) / std).replace([np.inf, -np.inf], np.nan)
    return out


def _assign_quintile_by_date(s: pd.Series) -> pd.Series:
    if s.nunique(dropna=True) < 5:
        return pd.Series(np.nan, index=s.index)
    return np.ceil(s.rank(method="first", pct=True) * 5.0).clip(1, 5)


def predict_ic_direction(
    df: pd.DataFrame,
    signal_col: str = "fdi_slow",
    group_col: str = "factor",
    lag_days: int = 1,
) -> pd.DataFrame:
    """Create no-lookahead FDI slow-line IC direction state signals.

    The output is a cross-sectional state signal, not a guaranteed forecast.
    ``positive_ic_direction`` means the factor's lagged FDI slow line is above
    the same-date cross-sectional mean.
    """

    require_columns(df, ["date", group_col, signal_col])
    out = df.copy()
    out["date"] = pd.to_datetime(out["date"])
    out = out.sort_values([group_col, "date"]).reset_index(drop=True)
    out[f"{signal_col}_lag{lag_days}"] = out.groupby(group_col, sort=False)[signal_col].shift(lag_days)
    lag_col = f"{signal_col}_lag{lag_days}"
    z_col = f"{signal_col}_signal_z"
    out = zscore_by_date(out, lag_col, z_col)
    out["fdi_slow_quintile"] = out.groupby("date")[z_col].transform(_assign_quintile_by_date)
    out["positive_ic_direction"] = out[z_col] > 0.0
    out["top_quintile_signal"] = out["fdi_slow_quintile"] == 5
    out["bottom_quintile_signal"] = out["fdi_slow_quintile"] == 1
    out["ic_direction_signal"] = np.select(
        [out["top_quintile_signal"], out["bottom_quintile_signal"], out["positive_ic_direction"]],
        ["top_fdi_slow", "bottom_fdi_slow", "above_cross_section_mean"],
        default="neutral_or_below_mean",
    )
    return out


def _ols(y: np.ndarray, x: np.ndarray) -> dict[str, float]:
    ok = np.isfinite(y) & np.isfinite(x).all(axis=1)
    y = y[ok]
    x = x[ok]
    if len(y) <= x.shape[1] + 2:
        return {"n": int(len(y)), "beta": np.nan, "t": np.nan, "p": np.nan}
    xtx_inv = np.linalg.pinv(x.T @ x)
    beta = xtx_inv @ (x.T @ y)
    resid = y - x @ beta
    dof = max(len(y) - x.shape[1], 1)
    sigma2 = float((resid @ resid) / dof)
    cov = sigma2 * xtx_inv
    se = np.sqrt(np.maximum(np.diag(cov), 0.0))
    t = float(beta[1] / se[1]) if len(beta) > 1 and se[1] > 0 else np.nan
    return {
        "n": int(len(y)),
        "beta": float(beta[1]) if len(beta) > 1 else np.nan,
        "t": t,
        "p": normal_pvalue_from_t(t),
    }


def validate_predictive_power(
    df: pd.DataFrame,
    ic_col: str = "ic",
    horizon: int = 20,
    signal_col: str = "fdi_slow",
    group_col: str = "factor",
    date_col: str = "date",
) -> dict[str, pd.DataFrame]:
    """Validate whether FDI slow-line separates future IC in user data.

    Returns:
      - panel: input plus lagged signal and future IC target
      - quintiles: average future IC by same-date FDI slow quintile
      - spread: Q5-Q1 date-level spread summary
      - regression: simple pooled predictive regression summary

    This validator is intentionally lightweight. For publication inference,
    users should add their preferred fixed effects and standard errors.
    """

    require_columns(df, [date_col, group_col, signal_col, ic_col])
    panel = df.copy().rename(columns={date_col: "date", group_col: "factor"})
    panel["date"] = pd.to_datetime(panel["date"])
    panel = panel.sort_values(["factor", "date"]).reset_index(drop=True)
    panel[f"future_ic{horizon}"] = panel.groupby("factor", sort=False)[ic_col].transform(
        lambda s: future_mean(s, horizon)
    )
    panel = predict_ic_direction(panel, signal_col=signal_col, group_col="factor", lag_days=1)
    target_col = f"future_ic{horizon}"
    z_col = f"{signal_col}_signal_z"

    use = panel.dropna(subset=[target_col, z_col, "fdi_slow_quintile"]).copy()
    quintiles = (
        use.groupby("fdi_slow_quintile", as_index=False)
        .agg(
            n=(target_col, "size"),
            n_dates=("date", "nunique"),
            mean_future_ic=(target_col, "mean"),
            median_future_ic=(target_col, "median"),
        )
        .sort_values("fdi_slow_quintile")
    )
    wide = use.pivot_table(index="date", columns="fdi_slow_quintile", values=target_col, aggfunc="mean")
    if 5 in wide.columns and 1 in wide.columns:
        diff = (wide[5] - wide[1]).dropna()
        spread = pd.DataFrame(
            [
                {
                    "horizon": horizon,
                    "n_dates": int(diff.shape[0]),
                    "q5_minus_q1_mean": float(diff.mean()) if len(diff) else np.nan,
                    "q5_minus_q1_t": float(diff.mean() / (diff.std(ddof=1) / np.sqrt(len(diff))))
                    if len(diff) > 1 and diff.std(ddof=1) > 0
                    else np.nan,
                }
            ]
        )
        spread["q5_minus_q1_p"] = spread["q5_minus_q1_t"].map(normal_pvalue_from_t)
    else:
        spread = pd.DataFrame([{"horizon": horizon, "n_dates": 0, "q5_minus_q1_mean": np.nan}])

    reg_use = use.dropna(subset=[target_col, z_col])
    x = np.column_stack([np.ones(len(reg_use)), reg_use[z_col].to_numpy(dtype=float)])
    regression = pd.DataFrame([{"target": target_col, "signal": z_col, **_ols(reg_use[target_col].to_numpy(dtype=float), x)}])
    return {"panel": panel, "quintiles": quintiles, "spread": spread, "regression": regression}
