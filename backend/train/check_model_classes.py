"""Check a trusted checkpoint for compatibility with Declutter's class catalog."""

import argparse
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_CHECKPOINT = HERE.parent / "models" / "best.pt"


def expected_classes():
    with (HERE / "classes.csv").open(newline="") as stream:
        return {row["class"] for row in csv.DictReader(stream)}


def class_difference(names, expected):
    actual = set(names.values() if isinstance(names, dict) else names)
    return sorted(expected - actual), sorted(actual - expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path, nargs="?", default=DEFAULT_CHECKPOINT)
    args = parser.parse_args()
    if not args.checkpoint.is_file():
        parser.error(f"Checkpoint does not exist: {args.checkpoint}")

    from ultralytics import YOLO

    expected = expected_classes()
    missing, extra = class_difference(YOLO(args.checkpoint).names, expected)
    if missing or extra:
        raise SystemExit(f"Model class mismatch: missing={missing}, extra={extra}")
    print(f"Checkpoint covers all {len(expected)} expected classes.")


if __name__ == "__main__":
    main()
