#!/usr/bin/env python3
"""Create tiny HDF5 subsets for a fast, non-destructive pipeline test."""

from __future__ import annotations

from pathlib import Path

import h5py


def main() -> None:
    source_root = Path.home() / "dataB6"
    target_root = Path(__file__).resolve().parent / "smoke_data"
    source_files = sorted(source_root.glob("*/yuv.h5"))
    if len(source_files) < 3:
        raise SystemExit(f"Expected 3 yuv.h5 files under {source_root}")

    for source in source_files[:3]:
        target = target_root / source.parent.name / "yuv.h5"
        target.parent.mkdir(parents=True, exist_ok=True)
        with h5py.File(source, "r") as src, h5py.File(target, "w") as dst:
            dst.create_dataset("X", data=src["X"][:5])
        print(f"created {target} with 5 frames")


if __name__ == "__main__":
    main()
