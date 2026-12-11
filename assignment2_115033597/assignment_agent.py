#!/usr/bin/env python3
"""Original assignment extension: audit Step 5-6 artifacts with an Agno agent.

The Gemini key is read only from GOOGLE_API_KEY or GEMINI_API_KEY. This program
never prints or stores the key.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.reasoning import ReasoningTools


PROJECT_DIR = Path(__file__).resolve().parent
DEFAULT_MODEL_DIR = PROJECT_DIR / "ModelB6"


def inspect_step56_artifacts(model_dir: str = str(DEFAULT_MODEL_DIR)) -> str:
    """Inspect local Step 5-6 inputs and outputs without modifying them."""
    root = Path(model_dir).expanduser().resolve()
    project_data_root = root.parent / "full_data"
    data_root = project_data_root if project_data_root.is_dir() else Path.home() / "dataB6"
    expected = {
        "teacher_model": root / "saved_model" / "supercombo079.keras",
        "trained_model": root / "saved_model" / "B6.keras",
        "best_weights": root / "saved_model" / "B6BW.hdf5",
        "loss_plot": root / "output" / "B6Loss.png",
        "simulation_plot": root / "output" / "B6Sim.png",
        "prediction_plot": root / "output" / "B6Y.png",
    }
    segments = sorted(data_root.glob("*/yuv.h5"))
    out_sc = sorted(data_root.glob("*/outSC.h5"))
    result = {
        "model_directory": str(root),
        "artifacts": {
            name: {"path": str(path), "exists": path.is_file()}
            for name, path in expected.items()
        },
        "dataB6": {
            "yuv_h5_count": len(segments),
            "outSC_h5_count": len(out_sc),
            "segments": [str(path.parent.name) for path in segments],
        },
    }
    return json.dumps(result, ensure_ascii=False, indent=2)


def require_api_key() -> None:
    if not (os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")):
        raise SystemExit(
            "尚未設定 Gemini API key。請先執行：\n"
            "  export GOOGLE_API_KEY='你的金鑰'\n"
            "請勿把真正金鑰貼進程式、筆記、截圖或 Git。"
        )


def build_agent() -> Agent:
    return Agent(
        name="Openpilot Assignment Auditor",
        model=Gemini(id=os.getenv("GEMINI_MODEL", "gemini-3.8-flash")),
        tools=[
            inspect_step56_artifacts,
            ReasoningTools(add_instructions=True),
        ],
        instructions=[
            "你是人工智慧課程作業助教。",
            "先呼叫 inspect_step56_artifacts，依真實檔案判斷 Step 5-6 進度。",
            "使用繁體中文，輸出 Markdown 表格：項目、狀態、證據、下一步。",
            "不可把講義範例輸出誤稱為學生自行執行的結果。",
            "不可要求、回傳或儲存 API key。",
        ],
        markdown=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="用 Agno + Gemini 檢查 openpilot Step 5-6 作業進度"
    )
    parser.add_argument(
        "--model-dir",
        default=str(DEFAULT_MODEL_DIR),
        help="ModelB6 目錄（預設：本作業資料夾內的 ModelB6）",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="只執行本機檔案檢查，不連線 Gemini、不需 API key",
    )
    args = parser.parse_args()

    if args.offline:
        print(inspect_step56_artifacts(args.model_dir))
        return

    require_api_key()
    prompt = (
        "請檢查 Step 5-6 作業目前是否完整。"
        f" ModelB6 目錄是：{Path(args.model_dir).expanduser().resolve()}。"
        "請指出缺少的產物與可直接執行的下一步，但不要猜測不存在的結果。"
    )
    build_agent().print_response(prompt, stream=True)


if __name__ == "__main__":
    main()
