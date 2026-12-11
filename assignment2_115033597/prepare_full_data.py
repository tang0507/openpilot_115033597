#!/usr/bin/env python3
"""Link the three large yuv.h5 inputs into the isolated assignment folder."""

from __future__ import annotations

from pathlib import Path


def main() -> None:
    source_root = Path.home() / "dataB6"
    target_root = Path(__file__).resolve().parent / "full_data"
    source_files = sorted(source_root.glob("*/yuv.h5"))
    if len(source_files) < 3:
        raise SystemExit(f"Expected 3 yuv.h5 files under {source_root}")

    for source in source_files[:3]:
        target = target_root / source.parent.name / "yuv.h5"
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.is_symlink() and target.resolve() == source.resolve():
            print(f"kept {target} -> {source}")
            continue
        if target.exists() or target.is_symlink():
            raise SystemExit(f"Refusing to replace existing path: {target}")
        target.symlink_to(source)
        print(f"linked {target} -> {source}")


if __name__ == "__main__":
    main()
