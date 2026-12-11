#!/usr/bin/env python3
"""Non-secret preflight checks for the AI Agent assignment."""

from __future__ import annotations

import importlib.util
import os
import sys


def main() -> int:
    modules = ("agno", "google.genai", "ddgs", "yfinance")
    print(f"Python: {sys.version.split()[0]}")
    ok = True
    for module in modules:
        found = importlib.util.find_spec(module) is not None
        print(f"{module}: {'OK' if found else 'MISSING'}")
        ok &= found

    key_name = next(
        (name for name in ("GOOGLE_API_KEY", "GEMINI_API_KEY") if os.getenv(name)),
        None,
    )
    print(f"Gemini API key: {'SET via ' + key_name if key_name else 'NOT SET'}")
    if not key_name:
        print("Set the key in the current terminal before running an online agent.")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
