from __future__ import annotations

from dataclasses import dataclass
from math import erf, sqrt
from typing import Mapping, Sequence

import numpy as np
import pandas as pd


COMPONENT_COLUMNS = (
    "signal_breakdown",
    "execution_blocked",
    "cost_capacity",
    "opportunity_breadth",
)

BASELINE_WEIGHTS = {
    "signal_breakdown": 2.22,
    "execution_blocked": 1.65,
    "cost_capacity": 1.54,
    "opportunity_breadth": 1.00,
}

BUCKET_LABELS = ("suspend", "resize", "watch", "deployable")


@dataclass(frozen=True)
class FDIConfig:
    """Configuration for Factor Deployability Index construction."""

    calibration_end: str | pd.Timestamp
    weights: Mapping[str, float] | None = None
    fast_span: int = 20
    slow_span: int = 60
    group_cols: Sequence[str] = ("factor", "horizon")


def normal_cdf(x: pd.Series | np.ndarray) -> np.ndarray:
    arr = np.asarray(x, dtype=float)
    vec_erf = np.vectorize(erf)
    return 0.5 * (1.0 + vec_erf(arr / sqrt(2.0)))


def require_columns(df: pd.DataFrame, columns: Sequence[str]) -> None:
    missing = [col for col in columns if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")


def weighted_stress(
    df: pd.DataFrame,
    weights: Mapping[str, float] | None = None,
    component_cols: Sequence[str] = COMPONENT_COLUMNS,
) -> pd.Series:
    """Compute normalized weighted stress from raw component columns.

    Higher stress means weaker deployability. FDI later maps stress into
    a 0-100 health score, so high FDI means low stress.
    """

    weights = dict(BASELINE_WEIGHTS if weights is None else weights)
    require_columns(df, component_cols)
    denom = sqrt(sum(float(weights[col]) ** 2 for col in component_cols))
    if denom <= 0:
        raise ValueError("At least one component weight must be non-zero.")
    stress = pd.Series(0.0, index=df.index, dtype=float)
    for col in component_cols:
        stress = stress + float(weights[col]) * pd.to_numeric(df[col], errors="coerce").fillna(0.0)
    return stress / denom


def add_fdi_lines(
    df: pd.DataFrame,
    fast_span: int = 20,
    slow_span: int = 60,
    group_cols: Sequence[str] = ("factor", "horizon"),
) -> pd.DataFrame:
    """Add EWMA fast/slow FDI lines and histogram."""

    require_columns(df, [*group_cols, "date", "fdi"])
    out = df.sort_values([*group_cols, "date"]).copy()
    groups = out.groupby(list(group_cols), sort=False)
    fast_col = f"fdi_fast_{fast_span}"
    slow_col = f"fdi_slow_{slow_span}"
    out[fast_col] = groups["fdi"].transform(
        lambda x: x.ewm(span=fast_span, adjust=False, min_periods=max(2, fast_span // 4)).mean()
    )
    out[slow_col] = groups["fdi"].transform(
        lambda x: x.ewm(span=slow_span, adjust=False, min_periods=max(3, slow_span // 4)).mean()
    )
    out["fdi_fast"] = out[fast_col]
    out["fdi_slow"] = out[slow_col]
    out["fdi_hist"] = out["fdi_fast"] - out["fdi_slow"]
    return out


def assign_fdi_bucket(df: pd.DataFrame, source_col: str = "fdi") -> pd.DataFrame:
    """Assign operational FDI state buckets."""

    require_columns(df, [source_col])
    out = df.copy()
    out["fdi_bucket"] = pd.cut(
        out[source_col],
        bins=[-np.inf, 20.0, 40.0, 70.0, np.inf],
        labels=BUCKET_LABELS,
        right=False,
    )
    return out


def compute_fdi(
    df: pd.DataFrame,
    calibration_end: str | pd.Timestamp,
    weights: Mapping[str, float] | None = None,
    fast_span: int = 20,
    slow_span: int = 60,
    group_cols: Sequence[str] = ("factor", "horizon"),
) -> pd.DataFrame:
    """Compute FDI from user-supplied component panel.

    Required columns are date, factor, horizon and the four component columns.
    Calibration mean/std are estimated only through ``calibration_end`` within
    each factor-horizon group.
    """

    required = ["date", *group_cols, *COMPONENT_COLUMNS]
    require_columns(df, required)
    out = df.copy()
    out["date"] = pd.to_datetime(out["date"])
    if "horizon" in out.columns:
        out["horizon"] = out["horizon"].astype(int)

    out["fdi_stress_raw"] = weighted_stress(out, weights=weights)
    calibration_end = pd.Timestamp(calibration_end)
    cal = out.loc[out["date"] <= calibration_end, [*group_cols, "fdi_stress_raw"]].copy()
    if cal.empty:
        raise ValueError("Calibration sample is empty. Check calibration_end and date column.")

    stats = (
        cal.groupby(list(group_cols), dropna=False)["fdi_stress_raw"]
        .agg(["mean", "std"])
        .rename(columns={"mean": "stress_cal_mean", "std": "stress_cal_std"})
        .reset_index()
    )
    out = out.merge(stats, on=list(group_cols), how="left")
    out["stress_cal_std"] = out["stress_cal_std"].replace(0, np.nan)
    out["fdi_stress_z"] = (
        (out["fdi_stress_raw"] - out["stress_cal_mean"]) / out["stress_cal_std"]
    ).replace([np.inf, -np.inf], np.nan)
    out["fdi_stress_z"] = out["fdi_stress_z"].fillna(0.0)
    out["fdi"] = 100.0 * (1.0 - normal_cdf(out["fdi_stress_z"]))
    out = add_fdi_lines(out, fast_span=fast_span, slow_span=slow_span, group_cols=group_cols)
    out = assign_fdi_bucket(out)
    return out
