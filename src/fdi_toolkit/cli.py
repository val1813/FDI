from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from .fdi import compute_fdi
from .io import read_panel, write_csv
from .prediction import predict_ic_direction, validate_predictive_power


def cmd_compute_fdi(args: argparse.Namespace) -> None:
    df = read_panel(args.input)
    out = compute_fdi(
        df,
        calibration_end=args.calibration_end,
        fast_span=args.fast_span,
        slow_span=args.slow_span,
    )
    write_csv(out, args.output)
    print(f"Wrote FDI panel: {args.output} rows={len(out)}")


def cmd_predict_ic_direction(args: argparse.Namespace) -> None:
    df = read_panel(args.input)
    out = predict_ic_direction(df, signal_col=args.signal_col)
    keep = [
        col
        for col in [
            "date",
            "factor",
            "horizon",
            "fdi",
            "fdi_slow",
            f"{args.signal_col}_lag1",
            f"{args.signal_col}_signal_z",
            "fdi_slow_quintile",
            "positive_ic_direction",
            "ic_direction_signal",
        ]
        if col in out.columns
    ]
    write_csv(out[keep], args.output)
    print(f"Wrote IC direction signals: {args.output} rows={len(out)}")


def cmd_validate_predictive_power(args: argparse.Namespace) -> None:
    df = read_panel(args.input)
    result = validate_predictive_power(
        df,
        ic_col=args.ic_col,
        horizon=args.horizon,
        signal_col=args.signal_col,
    )
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, table in result.items():
        if isinstance(table, pd.DataFrame):
            table.to_csv(out_dir / f"{name}.csv", index=False)
    print(f"Wrote validation outputs to: {out_dir}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fdi-toolkit",
        description="Compute Factor Deployability Index and validate FDI slow-line IC direction signals.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("compute-fdi", help="Compute FDI, fast line, slow line and buckets.")
    p.add_argument("--input", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--calibration-end", required=True)
    p.add_argument("--fast-span", type=int, default=20)
    p.add_argument("--slow-span", type=int, default=60)
    p.set_defaults(func=cmd_compute_fdi)

    p = sub.add_parser("predict-ic-direction", help="Create no-lookahead FDI slow-line direction signals.")
    p.add_argument("--input", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--signal-col", default="fdi_slow")
    p.set_defaults(func=cmd_predict_ic_direction)

    p = sub.add_parser("validate-predictive-power", help="Validate future IC separation by FDI slow-line.")
    p.add_argument("--input", required=True)
    p.add_argument("--output-dir", required=True)
    p.add_argument("--horizon", type=int, default=20)
    p.add_argument("--signal-col", default="fdi_slow")
    p.add_argument("--ic-col", default="ic")
    p.set_defaults(func=cmd_validate_predictive_power)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
