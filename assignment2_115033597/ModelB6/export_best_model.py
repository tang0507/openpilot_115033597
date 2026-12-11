#!/usr/bin/env python3
"""Export the best-validation checkpoint as a standalone Keras model."""

from pathlib import Path

from modelB6 import get_model


def main() -> None:
    weights = Path("saved_model/B6BW.hdf5")
    output = Path("saved_model/B6Best.keras")
    if not weights.is_file():
        raise SystemExit(f"Missing best weights: {weights}")
    model = get_model()
    model.load_weights(weights)
    model.save(output)
    print(f"saved {output.resolve()}")


if __name__ == "__main__":
    main()
