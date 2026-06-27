from __future__ import annotations

import csv
import hashlib
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    manifest = root / "MANIFEST_SHA256.csv"
    if not manifest.exists():
        raise SystemExit("MANIFEST_SHA256.csv not found")
    failures = []
    with manifest.open("r", newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            rel = row["path"].replace("\\", "/")
            expected = row["sha256"].lower()
            actual = sha256(root.joinpath(*rel.split("/"))).lower()
            if actual != expected:
                failures.append((rel, expected, actual))
    if failures:
        for rel, expected, actual in failures:
            print(f"FAIL {rel}: expected={expected} actual={actual}")
        raise SystemExit(1)
    print("Manifest verification passed.")


if __name__ == "__main__":
    main()
