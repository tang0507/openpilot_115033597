# openpilot_115033597

學號 115033597 的人工智慧課程個人實作紀錄，使用 Ubuntu 22.04。
這是筆記與成果 repo，不是 comma.ai 官方 openpilot 的 fork，也不是完整可直接部署的 openpilot checkout。

## 作業進度

| 作業 | 內容 | 狀態 | 筆記 |
|---|---|---|---|
| 作業 1 | Ubuntu、VS Code、openpilot v0.9.1、UI 與 Replay | 已完成 | [安裝與 Replay](115033597_notes.md) |
| 作業 2 | Model B6 訓練與驗證、Agno/Gemini、自訂作業稽核 Agent | 已完成 | [Step 5–6 與 Agent](115033597_assignment2_notes.md) |
| 作業 3 Run1 | PC 上的 YOLOv5n 道路物件辨識 | 已完成，偵測 10 個 car | [Run1、Run2 筆記](115033597_assignment3_notes.md) |
| 作業 3 Run2 | Wi-Fi/SSH 登入裝置並執行 uiview | PC 端準備完成；裝置端未執行 | [筆記第 12 節](115033597_assignment3_notes.md#12-run2已完成-pc-端離線準備) |

## 實際結果

### Model B6

![訓練曲線](assignment2_115033597/ModelB6/output/B6Loss.png)

![最佳權重模擬](assignment2_115033597/ModelB6/output/B6SimBest.png)

### Run1 YOLO

![Run1 YOLO 比較](assignment3_115033597/output/Run1_YOLO_comparison.png)

模型：YOLOv5n ONNX；環境：Python 3.8.10、ONNX Runtime 1.19.2、CPU。
實際輸出 `shape: (10, 6)`，第一個 car 分數 0.846264，座標 [534,183] 到 [640,224]。

## 公開內容與本機內容

公開：自己的操作筆記、實作結果圖、執行文字紀錄，以及新增的檢查／執行輔助程式。
筆記中的路徑記錄原本電腦的 `~/openpilot`，不是這個 repo 的 clone 路徑。

不公開：教師講義、教師原始及修改衍生程式、模型權重、原始影像資料、虛擬環境、SSH 私鑰與 API key。
教師 Google Drive／Google 文件直連從公開版筆記移除，本機完整筆記仍保留。

因此，clone 後可以閱讀結果與輔助程式，**不能僅靠這個 repo 就完整執行課程實驗**。
例如 `run_run1.sh` 還需要課程授權的 `YoloPC.py`、`preview.png` 和模型；ModelB6 的訓練腳本還需要模型程式與資料。
先由課程授權來源取得所需材料，再對照筆記建立獨立虛擬環境。

Run2 的離線檢查依賴自己電腦上的課程 key 與本機 uiview 備份，公開 repo 刻意不附這些檔案。
`run2_device_info.sh` 需在借到裝置後指定實際使用者與 IP；只讀取資訊，不啟停程序或修改參數。

## 相關官方專案

- [commaai/openpilot](https://github.com/commaai/openpilot)
- [commaai/bodyjim](https://github.com/commaai/bodyjim)
- [ONNX Runtime](https://onnxruntime.ai/)
- [Agno](https://github.com/agno-agi/agno)

以上專案、課程教材與模型各自適用原授權。本 repo 不宣稱擁有第三方教材或模型，也不提供其公開下載鏡像。
