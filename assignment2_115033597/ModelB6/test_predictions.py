#!/usr/bin/env python3
"""Teacher Step 5 test 2: compare Ytrue and Ypred and save B6Y.png."""

from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")

import matplotlib.pyplot as plt
from tensorflow.keras.models import load_model

from datagenB6 import datagen_test


def main() -> None:
    project_dir = Path(__file__).resolve().parent.parent
    data_dir = (
        project_dir / "full_data" / "UHD--2018-08-02--08-34-47--37"
    )
    camera_file = data_dir / "yuv.h5"
    teacher_outputs = data_dir / "outSC.h5"
    model_file = Path(os.getenv("B6_MODEL_FILE", "saved_model/B6.keras"))
    output_file = Path(os.getenv("B6_Y_OUTPUT", "output/B6Y.png"))

    for required in (camera_file, teacher_outputs, model_file):
        if not required.is_file():
            raise SystemExit(f"Missing required file: {required}")

    model = load_model(model_file, compile=False)
    inputs, y_true = datagen_test(1, str(camera_file), str(teacher_outputs))
    y_pred = model.predict(inputs, verbose=0)

    fig, axes = plt.subplots(2, 1, figsize=(10, 7), constrained_layout=True)
    axes[0].plot(y_true[0], label="Ytrue")
    axes[0].plot(y_pred[0], label="Ypred")
    axes[0].set_title("All 2383 outputs")
    axes[0].legend()
    axes[1].plot(y_true[0, :385], label="Ytrue")
    axes[1].plot(y_pred[0, :385], label="Ypred")
    axes[1].set_title("Path outputs 0:385")
    axes[1].legend()
    output_file.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_file, dpi=150)
    print(f"saved {output_file.resolve()}")


if __name__ == "__main__":
    main()
