> GitHub 公開版：保留個人實作紀錄；教師教材直連已移除。完整教師材料及執行環境請在本機或課程授權來源取得。

# 115033597 人工智慧第二次作業：Step 5–6 與 AI Agent

> 完成日期：2026-11-22  
> Ubuntu：22.04  
> 作業主目錄：`~/openpilot/assignment2_115033597`  
> 注意：老師講義標示 **Do Not Distribute / Make Public**，因此不要把老師的 PDF、程式、資料或本作業資料夾上傳到公開 GitHub。

## 0. 完成狀態

| 項目 | 狀態 | 證據 |
|---|---|---|
| Step 5：產生三份 ground truth `outSC.h5` | 已完成 | `full_data/*/outSC.h5` 共 3 份 |
| Step 5：以 2/20/10/60 參數訓練 B6 | 已完成 | `ModelB6/saved_model/B6.keras` |
| 最佳 validation 權重 | 已完成 | `ModelB6/saved_model/B6BW.hdf5` |
| Loss、maxae、learning-rate 圖 | 已完成 | `ModelB6/output/B6Loss.png` |
| Step 6：影片模擬驗證 | 已完成 | `ModelB6/output/B6Sim.png` |
| Ytrue/Ypred 2383 維比較 | 已完成 | `ModelB6/output/B6Y.png` |
| Agno/Gemini 套件與程式 | 已完成 | `check_setup.py` 可通過套件檢查 |
| 自己的新功能（Do New） | 已完成線上工具呼叫與離線測試 | `assignment_agent.py` 已呼叫 `inspect_step56_artifacts` 並確認所有產物 |
| Gemini 線上回答 | 已完成 | `gemini-3.5-flash-lite` 成功輸出 chatbot／AI agent 比較表 |

Gemini API key 只在執行時輸入環境變數，未寫入程式、筆記或作業資料夾。`gemini-3.8-flash` 曾遇到服務端 503 high demand，因此完成展示時依官方仍支援的模型清單暫時使用 `gemini-3.5-flash-lite`。

### 0.1 目前已完成後，現在只要做什麼

目前**不必重跑安裝、smoke test 或 60-epoch 訓練**。那些指令保留在筆記中，是讓老師檢查與日後重現用。現在只需要在同一個 Agent 終端逐行執行：

```bash
# 1. 進入作業目錄。
cd ~/openpilot/assignment2_115033597

# 2. 啟用 Agent 環境；終端提示字首應出現 (.venv-agent)。
source .venv-agent/bin/activate

# 3. 避免 ROS 的 PYTHONPATH 污染這個虛擬環境。
unset PYTHONPATH

# 4. 離線檢查所有 Step 5–6 產物，不會使用 API key 或額度。
python assignment_agent.py --offline
```

第 4 行執行後要等待數秒，直到終端提示字元重新出現。確認所有核心項目為 `exists: true`，且兩個 count 都是 3，截圖後即可整理提交檔。**不要接著重跑第 3、4 節的訓練。**

## 1. 老師這次要求什麼

這份作業其實有兩個獨立部分。只有第一部分是在「訓練模型」：用
`supercombo079.keras` 當 teacher，先替道路影像產生 2383 維的
pseudo-label，再讓較小的 Model B6 模仿 teacher 的 path、左右車道線、
前車與其他輸出。第二部分不是訓練 Gemini，而是透過 Gemini API 與 Agno
把既有大型語言模型、提示詞及工具組成 AI Agent，最後再加入自己的
Do New 工具。

### 1.1 Step 5：Train Model

老師的流程是：

```text
serverB6.py → [Xins, Ytrue] → train_modelB6.py → modelB6.py
                                              ↓
                         custom loss + optimizer → B6.keras
```

- `yuv.h5`：由影片轉成的模型輸入。
- `supercombo079.keras`：老師提供的 teacher model。
- `outSC.h5`：teacher model 對每個 frame 推論出的 ground truth。
- `modelB6.py`：要訓練的 student model。
- 任務包含 path prediction、左右車道線與前車等輸出。
- `Ytrue` 與 `Ypred` 都是 2383 維，由 12 組輸出串接而成。
- 訓練／驗證透過兩個 ZMQ data server（port 5557、5558）供應資料。
- 主要超參數：`BATCH_SIZE`、`STEPS`、`STEPSv`、`EPOCHS`、learning rate。

老師講義的正式參數為：

```text
BATCH_SIZE = 2
STEPS = 20
STEPSv = 10
EPOCHS = 60
```

應產生：

- `B6.keras`：第 60 epoch 結束後的完整模型。
- `B6BW.hdf5`：validation loss 最佳時的權重。
- `B6Loss.png`：train/validation loss、maxae 與 learning rate 曲線。
- `B6Y.png`：Ytrue 與 Ypred 的比較。

### 1.2 Step 6：Verify Model

用 `simulatorB6.py` 把訓練模型套到影片，疊出 path、left lane、right lane，並產生 `B6Sim.png`。講義提到可測：

- `dataB6` 的美國 `video.hevc`。
- `dataC` 的台灣 `fcamera.hevc`。

本次正式執行先使用 `dataB6/...--37/video.hevc`，已成功輸出模擬圖。

### 1.3 AI Agent

老師要求：

1. 安裝 Agno 與 Google Gemini 相關套件。
2. 取得 Gemini API key，執行 `agent.py`。
3. 閱讀 *AI Agents in 5 Levels of Difficulty*。
4. **Do New**：做一個不是單純照抄範例的新功能；有新內容才符合 A 等級要求。

## 2. 目錄與環境設計

本作業刻意使用兩個互不污染的虛擬環境：

```text
~/openpilot/assignment2_115033597/
├── .venv-modelb6/          # Python 3.8、TensorFlow 2.13.1 CPU
├── .venv-agent/            # Python 3.10、Agno 3.2.1、Gemini
├── ModelB6/                # 老師程式的修正版副本與產物
├── full_data/              # yuv.h5 唯讀連結及本次 outSC.h5
├── teacher_original/       # Downloads/agent.py 原始備份
├── agent.py                # 可選五種模式的整理版
├── assignment_agent.py     # 本作業的 Do New
├── run_modelb6_smoke.sh    # 小資料功能驗證
└── run_modelb6_full.sh     # 正式 60-epoch 訓練
```

不要在 openpilot 的 Poetry Python 3.8、ROS `.venv` 或其他專案環境裡安裝 Agno/TensorFlow；這會造成版本互相污染。

### 2.1 看懂本筆記的「終端、等待、下一步」規則

- 同一個程式碼區塊內的指令，原則上在**同一個終端由上往下逐行執行**。
- 一般指令要等到 `tang-ron-hui@goodok:...$` 提示字元重新出現，才輸入下一行。
- `pip install`、模型訓練與 Agent 回答期間沒有提示字元，代表仍在執行；不要重複輸入，也不要關閉終端。
- `serverB6.py` 是例外：它會持續提供資料，本來就不會自動回到提示字元。第 4.2 節會明確要求另開終端。
- `source .../activate`、`export ...`、`unset ...` 只影響**目前這個終端**。新開終端後必須重新設定。
- `Ctrl+C` 用來停止正在前景執行的 server 或程式；不要在正常訓練／安裝中隨便按。
- 第 4.1 節「一鍵方式」與第 4.2 節「老師三終端方式」是**二選一**，不可同時執行，否則 5557/5558 port 會衝突。

重現流程的選擇：

| 目的 | 執行順序 | 終端數量 |
|---|---|---|
| 一般從零重現 | 3.1 → 3.2 → 3.3（建議）→ 4.1 | 1 個 |
| 老師要求展示三終端 | 3.1 → 3.2 → 4.2；不要跑 4.1 | 3 個 server/train 終端 |
| 只展示已完成結果 | 0.1、4.3、9、10、13 | 1 個為主 |

## 3. 從零建立 Step 5–6 環境

### 3.1 確認資料

**是否必做：** 從零重現時必做；目前資料已確認過，不必再跑。  
**終端安排：** 使用 1 個終端，兩行依序執行；每行幾秒內結束，要等提示字元回來再執行下一行。

```bash
# 找出 dataB6 下所有 yuv.h5，確認三段訓練資料存在。
find ~/dataB6 -maxdepth 2 -name yuv.h5 -printf '%p\n'

# 顯示 teacher model 的檔名與大小，確認檔案存在且不是 0 bytes。
ls -lh ~/openpilot/aJLL/ModelB6/saved_model/supercombo079.keras
```

第一個指令應列出 `--32`、`--33`、`--37` 三份 `yuv.h5`；第二個指令應看到 teacher model。

**下一步：** 兩項都存在才進入 3.2。若少檔案，先停止，不要訓練；應重新確認 `dataB6` 解壓位置或 teacher model 是否下載完整。

講義 Q&A 說明已提供 `yuv.h5`，因此不必再跑 `hevc2yuvh5.py`。

### 3.2 建立 Python 3.8 虛擬環境

**是否必做：** 只有第一次安裝或虛擬環境損壞時才做；目前 `.venv-modelb6` 已安裝完成，不要為了展示重建。  
**終端安排：** 全部在同一個終端逐行執行。`pip install` 可能需要數分鐘，必須等提示字元回來才能繼續。

```bash
# 進入作業根目錄，後續相對路徑才會正確。
cd ~/openpilot/assignment2_115033597

# 用指定的 Python 3.8.10 建立只給 ModelB6 使用的環境。
~/.pyenv/versions/3.8.10/bin/python -m venv .venv-modelb6

# 啟用環境；成功後終端前方會出現 (.venv-modelb6)。
source .venv-modelb6/bin/activate

# 移除 ROS 注入的 Python 搜尋路徑，避免載到其他專案套件。
unset PYTHONPATH

# 確認目前真的使用 Python 3.8.10。
python --version

# 更新 pip，但限制在仍支援 Python 3.8 的版本；要等安裝完成。
python -m pip install --upgrade 'pip<25'

# 安裝 TensorFlow CPU、h5py、OpenCV、ZMQ 等固定版本；要等完成。
python -m pip install -r requirements-modelb6.txt

# 檢查套件相依是否完整。
python -m pip check

# 離開 ModelB6 虛擬環境，終端前方的環境名稱會消失。
deactivate
```

應看到 `Python 3.8.10` 與 `No broken requirements found`。

使用 `tensorflow-cpu==2.13.1` 是因為老師 Q&A 對 PC/CUDA 問題建議使用 CPU 版，也能避免本機 CUDA 版本與舊 Keras 模型不相容。

**下一步：** 看見 `Python 3.8.10` 與 `No broken requirements found` 後，可進入 3.3 做 smoke test。若只是查看已完成成果，可直接跳到 4.3。

### 3.3 先做 smoke test

**是否必做：** 第一次重現時建議；現在已成功跑過，不必重跑。  
**終端安排：** 只用 1 個終端。執行腳本後留在該終端等待，看到 `Smoke test complete` 並重新出現提示字元才算完成。期間不要另外啟動 5557/5558 server。

```bash
# 回到作業根目錄。
cd ~/openpilot/assignment2_115033597

# 用每段 5 frames、1 epoch 驗證整條管線；不等於正式成果。
bash run_modelb6_smoke.sh
```

這只取每段 5 frames、訓練 1 epoch，用來確認：

```text
yuv.h5 → outSC.h5 → ZMQ server → 訓練 → B6.keras → simulator
```

Smoke test 是功能檢查，不能冒充正式 60-epoch 結果。

**下一步：** smoke test 成功後，選擇 4.1 一鍵正式訓練，或 4.2 老師三終端方式；二者不可同時跑。

## 4. 正式執行 Step 5–6

### 4.1 一個指令完成（建議重現方式）

**是否必做：** 正式重現時做一次；本作業已完成，不要為了截圖再次訓練。  
**終端安排：** 只用 1 個終端。腳本會自己在背景啟動兩個 server，不要再開第 4.2 節的 server。執行後等待約數分鐘，直到顯示 `Full run complete` 並回到提示字元。

```bash
# 進入作業根目錄。
cd ~/openpilot/assignment2_115033597

# 自動準備資料、啟動兩個 server、訓練 60 epochs 並產生驗證圖。
bash run_modelb6_full.sh
```

腳本會：

1. 在 `full_data` 建立三個原始 `yuv.h5` 的唯讀 symbolic link，不複製 2.8 GB 大檔。
2. 由 `supercombo079.keras` 產生三份 `outSC.h5`。
3. 啟動 train server 5557 與 validation server 5558。
4. 使用 `BATCH_SIZE=2, STEPS=20, STEPSv=10, EPOCHS=60` 訓練。
5. 產生 `B6Loss.png`、`B6Sim.png`、`B6Y.png`。
6. 把最佳權重另存成 `B6Best.keras` 並產生最佳權重比較圖。

**執行時不要做的事：** 不要關閉終端、不要按 `Ctrl+C`、不要同時跑 4.2。若看見 epoch 持續增加就是正常。  
**下一步：** 完成後可到 4.3 單獨重畫結果，或直接到第 7 節處理 Agent。

### 4.2 老師講義的三終端方式

**是否必做：** 只在老師要求現場展示三個 terminal 時使用；和 4.1 二選一。  
**終端安排：** 準備資料可在任一終端完成；之後必須使用終端 1、2、3。終端 1、2 的 server 會一直運行，這是正常現象。

若老師要求現場展示三個 terminal，先執行一次：

```bash
# 準備 full_data：連結三份 yuv.h5；若 outSC.h5 已存在就沿用。
cd ~/openpilot/assignment2_115033597
.venv-modelb6/bin/python prepare_full_data.py
```

等待 `linked ...` 或 `kept ...` 顯示完並回到提示字元後，再開始三終端流程。

以下「共同設定」要在三個 terminal 各貼一次：

```bash
cd ~/openpilot/assignment2_115033597/ModelB6
export PYTHONPATH="$HOME/openpilot"
export CUDA_VISIBLE_DEVICES=-1
export TF_CPP_MIN_LOG_LEVEL=2
export B6_DATA_ROOT="$HOME/openpilot/assignment2_115033597/full_data"
export B6_BATCH_SIZE=2
export B6_STEPS=20
export B6_STEPS_VAL=10
export B6_EPOCHS=60
export B6_OSCG_MAX_FRAMES=0
```

這些 `export` 只設定目前終端，所以不能只在終端 1 貼一次。每個終端貼完會立刻回到提示字元；接著執行該終端專屬命令。

終端 1（training data server）：

```bash
# 即使新終端原本位於其他資料夾，也先回到 ModelB6，避免相對路徑錯誤。
cd ~/openpilot/assignment2_115033597/ModelB6
~/openpilot/assignment2_115033597/.venv-modelb6/bin/python serverB6.py --port 5557
```

**執行後：** 畫面會停在 server／資料訊息且不回提示字元。不要等它結束，也不要關閉它；此時另開「新終端 2」。

終端 2（validation data server）：

```bash
cd ~/openpilot/assignment2_115033597/ModelB6
~/openpilot/assignment2_115033597/.venv-modelb6/bin/python serverB6.py --port 5558 --validation
```

**執行後：** 同樣保持運行，不會回提示字元。另開「新終端 3」。

終端 3（訓練）：

```bash
cd ~/openpilot/assignment2_115033597/ModelB6
~/openpilot/assignment2_115033597/.venv-modelb6/bin/python train_modelB6.py --port 5557 --port_val 5558
```

**執行後：** 留在終端 3 等待 60 epochs 完成；看見訓練時間並回到提示字元後，訓練才結束。最後回到終端 1 與終端 2，各按一次 `Ctrl+C` 停止 server。

這三條對應老師講義的：

```bash
python serverB6.py --port 5557
python serverB6.py --port 5558 --validation
python train_modelB6.py --port 5557 --port_val 5558
```

上面三條是**老師原指令對照，不要再重複執行**。差別只是本筆記用虛擬環境 Python 的完整路徑，避免叫到錯誤的 Python 3.10/ROS 環境。

**下一步：** 關閉兩個 server 後，可在單一終端執行 4.3 驗證圖，或前往第 7 節。

### 4.3 單獨重跑驗證圖

**是否必做：** 非必做；只有要重新產圖或現場展示時才執行。它會覆寫同名輸出圖，但不會重新訓練。  
**終端安排：** 只用 1 個終端，由上到下逐行執行；每個 Python 指令都要等提示字元回來再執行下一個。

```bash
cd ~/openpilot/assignment2_115033597/ModelB6
export PYTHONPATH="$HOME/openpilot"
export CUDA_VISIBLE_DEVICES=-1
export MPLBACKEND=Agg
export B6_NO_PROMPT=1

../.venv-modelb6/bin/python simulatorB6.py
../.venv-modelb6/bin/python test_predictions.py
```

前四個 `export` 是設定 openpilot 模組路徑、強制 CPU、使用無 GUI 繪圖，以及關閉互動式 Enter 等待。`simulatorB6.py` 產生 `B6Sim.png`；`test_predictions.py` 產生 `B6Y.png`。

最佳 validation 權重版本：

```bash
../.venv-modelb6/bin/python export_best_model.py
B6_MODEL_FILE=saved_model/B6Best.keras \
B6_SIM_OUTPUT=output/B6SimBest.png \
../.venv-modelb6/bin/python simulatorB6.py

B6_MODEL_FILE=saved_model/B6Best.keras \
B6_Y_OUTPUT=output/B6YBest.png \
../.venv-modelb6/bin/python test_predictions.py
```

`export_best_model.py` 把最佳權重匯出成 `B6Best.keras`；後兩組跨行指令分別產生 `B6SimBest.png` 與 `B6YBest.png`。反斜線 `\` 表示下一行仍屬同一條指令，可整段貼上。每組完成並回到提示字元後才貼下一組。

**下一步：** 確認圖片存在後前往第 7 節。若只要交作業，直接使用現有圖片即可，不必重跑。

## 5. 本次實際執行結果與分析

正式參數：`BATCH_SIZE=2`、`STEPS=20`、`STEPSv=10`、`EPOCHS=60`。

以下數字已在 2026-11-22 以目前最後一次完整 60-epoch 訓練的
`ModelB6/output/B6LossT.txt` 重新核對：

- 訓練時間：`00:02:41.82`。
- 全部 epochs 中最低 train loss：`0.1493`。
- 全部 epochs 中最低 validation loss：`0.2152`。
- 最低 train maxae：`6.2852`。
- 最低 validation maxae：`6.8302`。

以上四個 minimum 是各欄位分別取最小值，不代表它們一定發生在同一個 epoch。

![正式 60-epoch loss](assignment2_115033597/ModelB6/output/B6Loss.png)

曲線不是平滑下降：中後段曾多次大幅震盪，最後 epoch 的 train loss 為
`11.2623`、validation loss 為 `138.4588`，所以「最後模型」不等於
「最佳模型」。本作業保留：

- `B6.keras`：老師原流程要求的最後 epoch 完整模型。
- `B6BW.hdf5`：以 `val_loss` 判斷的最佳權重。
- `B6Best.keras`：把最佳權重匯出的可直接載入模型。

最後 epoch 模型的模擬結果：

![B6 simulation](assignment2_115033597/ModelB6/output/B6Sim.png)

最佳 validation 權重的模擬結果：

![B6 best simulation](assignment2_115033597/ModelB6/output/B6SimBest.png)

最佳權重的 Ytrue/Ypred 比較：

![B6 best Y comparison](assignment2_115033597/ModelB6/output/B6YBest.png)

觀察：最佳權重是依最低 validation loss 選出，較能代表本次訓練中泛化
表現最好的一個 checkpoint；但 Ytrue/Ypred 仍有部分區段與尖峰誤差，疊圖
中的 path／lane 也不完全平滑。這表示小資料集容易不穩定或過擬合，不能
只看 training loss，也不能把本次課堂模型視為可直接裝車的系統。

`B6Best.keras`、`B6SimBest.png` 與 `B6YBest.png` 已於 2026-11-22
從目前最新的 `B6BW.hdf5` 重新輸出，因此三者對應同一份最佳 validation
權重，不是先前訓練留下的舊圖。

### 5.1 提交前實際驗證紀錄

以下不是預期結果範例，而是在本機重新執行後取得的實際結果。API key
刻意不永久保存，因此新終端顯示 `NOT SET` 是安全設計，不代表套件未安裝。

```text
Ubuntu 22.04.5 LTS
ModelB6 Python: 3.8.10
Agent Python: 3.10.12
agno: OK
google.genai: OK
ddgs: OK
yfinance: OK
Agent pip check: No broken requirements found.
ModelB6 pip check: No broken requirements found.
```

離線稽核重新執行結果：

```text
teacher_model: exists = true
trained_model: exists = true
best_weights: exists = true
loss_plot: exists = true
simulation_plot: exists = true
prediction_plot: exists = true
yuv_h5_count: 3
outSC_h5_count: 3
```

這一節可以作為文字版、可重現的提交證據。若老師要求畫面證據，再依第
13 節執行相同指令截圖，不需要重新訓練。

## 6. 程式修正與理由

老師原始資料保留在原位置；本作業只修改副本。主要修正：

1. 把 `/home/jinn/...` 改成 `$HOME`、環境變數或相對路徑。
2. 第一次訓練時不再強制載入尚不存在的 `B6BW.hdf5`；只有加 `--resume` 才續訓。
3. checkpoint 改以 `val_loss` 儲存最佳權重，而不是只看 training loss。
4. 修正多段影片錯用最後一個 `outSC.h5` 的問題。
5. 修正每個 batch 一直取 `oSCX[0]`、`oSCX[1]`，沒有跟 yuv frame 一起前進的索引問題。
6. 加入可由環境變數控制的 smoke/full 參數，不必每次手改程式。
7. 移除 headless 模式不支援的強制 `cv2.waitKey()`，並確實輸出 `B6Sim.png`。
8. 新增 `test_predictions.py` 與 `export_best_model.py`。

這些是讓 Ubuntu 22.04、本機路徑與無 GUI 自動執行可重現的相容修正，沒有改變老師的模型架構或 2383 維輸出定義。

## 7. 安裝 Agno 與 Gemini Agent 環境

老師範例使用 `python3.11`；Ubuntu 22.04 內建 Python 3.10。本作業實測固定版本 `agno==3.2.1` 可在 Python 3.10.12 正常載入，因此不需要為了版本號去改系統 Python。

**是否必做：** 第一次安裝才做；目前 `.venv-agent` 已完成且驗證成功，不必重建。  
**終端安排：** 使用 1 個終端，逐行執行。兩個 `pip install` 要等下載／安裝完成並回到提示字元。完成後保持這個終端開啟，直接接第 8 節。

```bash
# 進入作業根目錄。
cd ~/openpilot/assignment2_115033597

# 建立 Agent 專用的 Python 3.10 虛擬環境。
python3 -m venv .venv-agent

# 啟用環境；提示字首應出現 (.venv-agent)。
source .venv-agent/bin/activate

# ROS 可能把自己的套件路徑帶進 venv；先移除可避免假性 dependency conflict。
unset PYTHONPATH

# 檢查 Python 版本。
python --version

# 更新 Agent 環境內的 pip；等待安裝完成。
python -m pip install --upgrade pip

# 安裝固定版本的 Agno、Google GenAI、搜尋與金融工具；等待完成。
python -m pip install -r requirements-agent.txt

# 確認沒有套件相依錯誤。
python -m pip check

# 檢查四個主要模組與 API key 狀態；此時 key 顯示 NOT SET 也正常。
python check_setup.py
```

應看到：

```text
Python: 3.10.12
agno: OK
google.genai: OK
ddgs: OK
yfinance: OK
```

套件用途：

- `agno`：建立 Agent、定義 instructions、模型與 tools，並協調工具呼叫。
- `google-genai`：讓 Agno 呼叫 Gemini 模型。
- `ddgs`：提供 DuckDuckGo 網頁搜尋工具。
- `yfinance`：提供股票價格、公司資訊與新聞工具。
- `python-dotenv`：需要時可讀 `.env`；本作業不放真正金鑰進版控。

**下一步：** 套件都顯示 OK 後，不要關閉這個終端，直接執行 8.1。若關閉或另開終端，要重新 `source` 與 `unset PYTHONPATH`。

## 8. Gemini API key 的用途與安全設定

API key 用來讓 Google 確認是哪個專案呼叫 Gemini，並套用該專案的 quota／計費與權限。它等同憑證，不是程式碼的一部分。

取得網址：<https://aistudio.google.com/app/api-keys>  
官方說明：<https://ai.google.dev/gemini-api/docs/api-key>

官方支援 `GEMINI_API_KEY` 或 `GOOGLE_API_KEY`；兩者同時存在時 `GOOGLE_API_KEY` 優先。本作業統一使用 `GOOGLE_API_KEY`。

### 8.1 建議：只在目前終端暫時設定

**是否必做：** 每次新開終端且要呼叫 Gemini 時做一次；離線檢查不需要。  
**終端安排：** 使用第 7 節已啟用 `.venv-agent` 的同一個終端。不要另開終端，否則 key 不會自動帶過去。

```bash
# 確保位於作業目錄並啟用正確環境。
cd ~/openpilot/assignment2_115033597
source .venv-agent/bin/activate
unset PYTHONPATH

# 終端會停在 Gemini API key: 等待輸入。貼上 key 後按 Enter；畫面不顯示字元是正常的。
read -rsp 'Gemini API key: ' GOOGLE_API_KEY

# 因為上一行隱藏輸入，補印一個換行讓畫面整齊。
echo

# 把剛輸入的 shell 變數匯出，讓 Python/Agno 可以讀取。
export GOOGLE_API_KEY

# 只顯示 SET/NOT SET，不會印出真正 key。
python check_setup.py
```

`read -s` 不會把金鑰顯示在畫面，也不會把金鑰本身寫進 shell history。

看到 `Gemini API key: SET via GOOGLE_API_KEY` 才算成功。**下一步：** 保持同一個終端，直接執行第 9 或第 10 節。關閉終端後暫時 key 會消失，下次依本節重設即可。

安全展示是否設定成功，不要印出金鑰：

```bash
if [ -n "${GOOGLE_API_KEY:-}" ]; then
  echo 'GOOGLE_API_KEY is SET'
else
  echo 'GOOGLE_API_KEY is NOT SET'
fi
```

這段會立即結束並回到提示字元；只用於截圖證明 key 已設定。執行後仍在同一終端繼續第 9 節。

不要執行 `echo $GOOGLE_API_KEY`，不要把真正金鑰寫進 `.py`、`.md`、截圖或 Git。如果金鑰意外公開，立即到 AI Studio 撤銷並重建。

### 8.2 老師講義的 `.bashrc` 方法

老師建議把 `export GOOGLE_API_KEY=...` 放入 `.bashrc`，重開終端後仍有效；但它會以明文保存在家目錄。若確實需要：

**是否必做：** 不必做，而且不建議用於交作業；8.1 已足夠。  
**終端安排：** `nano` 會在目前終端開啟文字編輯器，不是當機。編輯完成後按 `Ctrl+O`、Enter 儲存，再按 `Ctrl+X` 離開，才會回到提示字元。

```bash
nano ~/.bashrc
```

在最下方自行加入（不要把真正內容貼進作業）：

```bash
export GOOGLE_API_KEY='你的私人金鑰'
```

這一行是要在 nano 內加入的內容，**不是把範例文字直接當作 key 執行**，也不可出現在提交截圖。

再執行：

```bash
chmod 600 ~/.bashrc
source ~/.bashrc
```

`chmod` 限制 `.bashrc` 只有本人能讀寫；`source` 讓修改在同一終端立即生效。兩行依序執行，皆應很快回到提示字元。下一步執行 `python check_setup.py`，再進入第 9 節。

個人電腦仍建議優先使用 8.1 的暫時方法。

## 9. 執行老師的 Agent 範例

本作業的 `teacher_original/agent.py` 是 Downloads 原檔備份；整理後的 `agent.py` 不會一啟動就固定執行某一題，而是可選模式：

**是否必做：** 至少成功執行一種模式；本作業已用 `simple` 完成。其餘模式是選做，不需要全部跑。  
**終端安排：** 使用已設定 key 的同一個 `.venv-agent` 終端。環境設定三行只做一次；五個 Agent 指令若要測試，必須一次執行一行、等待回答完成並回到提示字元，再執行下一行。不要五行一次全部貼上。

```bash
# 這三行只設定一次環境。
cd ~/openpilot/assignment2_115033597
source .venv-agent/bin/activate
unset PYTHONPATH

# 以下五行是五選一或選擇性測試；每次只輸入一行並等待回答完成。
python agent.py simple
python agent.py search
python agent.py finance
python agent.py reasoning
python agent.py image
```

各指令通常需數秒到數十秒。看見 `Response` 並重新出現提示字元才完成。若顯示 503，依第 12 節的替代模型方式重試；不要重新安裝套件。

也可自訂問題：

```bash
python agent.py simple --prompt '請用繁體中文解釋 AI agent 與 chatbot 的差異'
```

這是 `simple` 的自訂題目範例，與上面的預設題目二選一即可。等待回答後截圖，接著進入第 10 節。

五種模式：

| 模式 | 功能 | 使用的工具 |
|---|---|---|
| `simple` | 一般 Gemini 問答 | 無外部工具 |
| `search` | 搜尋網頁後回答 | DuckDuckGo |
| `finance` | 股票與公司資訊 | yfinance |
| `reasoning` | 分解問題與規劃 | Agno ReasoningTools |
| `image` | 描述 `dataB6` 道路預覽圖 | Gemini 影像能力 |

AI 回答具有隨機性，而且搜尋、股價會隨時間變化；展示時應保留執行日期，不能把 Agent 回答當成未查證事實。

老師 2025 年的原始範例使用 `gemini-2.5-flash`，但 Google 已不再讓新的 API 專案使用該模型。本作業保留 `teacher_original/agent.py` 作為原始紀錄；可執行的 `agent.py` 與 `assignment_agent.py` 已依 API 回覆及官方模型文件改用目前穩定的 `gemini-3.8-flash`。這是服務端模型生命週期變更，不是 Ubuntu 22.04 或 API key 錯誤。

## 10. Do New：Openpilot 作業稽核 Agent

我新增的 `assignment_agent.py` 不是照抄老師的旅遊／股票問題。它有一個自訂本機工具 `inspect_step56_artifacts()`，會實際檢查：

- 三份 `yuv.h5` 與 `outSC.h5` 是否齊全。
- `B6.keras`、`B6BW.hdf5` 是否存在。
- `B6Loss.png`、`B6Sim.png`、`B6Y.png` 是否存在。
- 不把老師的範例圖誤報成自己的執行成果。

不用 API key 的離線檢查：

**離線模式是否必做：** 建議做，因為結果穩定且不受 Google 503 影響。  
**終端安排：** 只用 1 個終端；四行依序執行，最後一行等待數秒。它不需要 API key，也不需要另開終端。

```bash
cd ~/openpilot/assignment2_115033597
source .venv-agent/bin/activate
unset PYTHONPATH
python assignment_agent.py --offline
```

看到所有核心 `exists: true`、`yuv_h5_count: 3`、`outSC_h5_count: 3` 後截圖。提示字元回來後才算完成。

實際離線稽核執行結果如下。畫面證明 teacher model、訓練模型、最佳權重與
三張主要結果圖都存在，而且 `yuv.h5`、`outSC.h5` 各有 3 份：

![assignment_agent 離線稽核成功](assignment2_115033597/evidence/assignment_agent_offline.png)

設定 API key 後，讓 Gemini 呼叫工具並整理成繁體中文 Markdown 報告：

```bash
python assignment_agent.py
```

**線上模式終端安排：** 必須在第 8.1 節設定 key 的同一個終端執行；等待 `Tool Calls` 與 `Response` 完成。若遇到 503，可稍後重試或使用第 12 節的 `GEMINI_MODEL=gemini-3.5-flash-lite` 指令。不要因為 503 另開終端或重裝環境。

**下一步：** 線上或離線稽核完成後，不需再訓練；直接前往第 13 節整理截圖。

這個新功能展示了「Agent 不只聊天，而是先呼叫工具取得真實狀態，再根據證據回答」。

## 11. 五層 Agent Framework 摘要

閱讀連結：<https://medium.com/data-science-collective/ai-agents-in-5-levels-of-difficulty-with-full-code-implementation-15d794becfb8>

| Level | 核心概念 | 本作業對應 |
|---|---|---|
| 1 | Tools + Instructions | search、finance、影像與本機檢查工具 |
| 2 | Knowledge + Memory | 本作業未建立持久知識庫／session memory |
| 3 | Long-term Memory + Reasoning | 有 ReasoningTools，但沒有 long-term memory，所以只算部分展示 |
| 4 | Multi-agent Teams | 本作業未建立多 Agent team |
| 5 | Agentic Systems | 本作業未部署成 API／完整服務 |

因此不可誇大說本作業已完成 Level 5。老師的 `agent.py` 與本作業主要屬 Level 1，加入 reasoning 後碰到 Level 3 的推理部分；若未加入長期記憶，仍不是完整 Level 3。

Agno GitHub：<https://github.com/agno-agi/agno>

## 12. 常見錯誤

### `Current Python version ... is not allowed`

進錯 openpilot Poetry 或其他 `.venv`。先：

**終端安排：** 在發生錯誤的同一個終端逐行執行；每行會立即完成，不必另開終端。

```bash
deactivate 2>/dev/null || true
cd ~/openpilot/assignment2_115033597
source .venv-agent/bin/activate       # Agent
# 或 source .venv-modelb6/bin/activate # Step 5–6
```

第一行嘗試離開錯誤環境；第二行回作業目錄；第三行與第四行只選符合工作的一個環境啟用。下一步執行 `python --version` 確認版本，再重跑原本失敗的指令。

### `GOOGLE_API_KEY ... NOT SET`

依第 8.1 節在同一個終端設定；新開終端不會繼承暫時金鑰。

### `403`、quota、billing 或 rate limit

這是 Google 專案權限／額度，不是 Python 安裝錯誤。到 AI Studio 確認 API key 所屬 project 與 quota。

### `404 ... gemini-2.5-flash is no longer available to new users`

老師舊程式指定的模型已不對新專案開放。確認執行的是本作業修正版，模型應為：

```bash
# 只搜尋程式中的模型名稱，不會修改檔案；一秒內應完成。
grep -n 'gemini-3.8-flash' agent.py assignment_agent.py
```

在作業根目錄的任一終端執行即可，不需新終端。看到兩個修正版檔案使用 3.8 後，回到已設定 key 的 Agent 終端再執行 Agent。不要修改 `teacher_original/agent.py`；它是老師原始版本的備份與差異證據。

### `503 UNAVAILABLE ... high demand`

這代表 Gemini 3.8 服務暫時過載，不是 key 或安裝錯誤。可以稍後重試，或暫時改用 Google 官方仍列出的輕量 Flash 模型：

**終端安排：** 在已啟用 `.venv-agent` 且 key 顯示 SET 的同一個終端，一次執行一行；每行等待回答完成後才執行下一行。

```bash
GEMINI_MODEL=gemini-3.5-flash-lite python agent.py simple
GEMINI_MODEL=gemini-3.5-flash-lite python assignment_agent.py
```

程式預設仍是 `gemini-3.8-flash`；`GEMINI_MODEL` 只影響該次指令，不會改動原始碼。若替代模型也回 503，停止重複嘗試，保留離線檢查結果並稍後再試。

### `Address already in use`（5557/5558）

已有舊 server 未關閉。找出程序：

**終端安排：** 可另開一個臨時終端執行，因為原 server 終端可能仍被占用；這個查詢指令會立即結束。

```bash
ss -ltnp | grep -E ':5557|:5558'
```

查到 5557/5558 後，回到對應的原 server 終端按 `Ctrl+C`，等待提示字元出現，再重跑 4.1 或 4.2；不要兩者同時跑，也不要隨意殺掉不認識的系統程序。

### 第一次訓練找不到 `B6BW.hdf5`

第一次不要加 `--resume`。只有已存在最佳權重且要續訓時才用：

**終端安排：** `--resume` 不是獨立指令。必須先依 4.2 在終端 1、2 啟動兩個 server，再在終端 3 執行並等待訓練完成。

```bash
cd ~/openpilot/assignment2_115033597/ModelB6
~/openpilot/assignment2_115033597/.venv-modelb6/bin/python train_modelB6.py --port 5557 --port_val 5558 --resume
```

若只是展示既有結果，不要續訓，因為可能改變目前模型與輸出。

### ROS 套件造成 pip check 假性衝突

在目前虛擬環境的同一個終端依序執行；兩行都會很快完成：

```bash
unset PYTHONPATH
python -m pip check
```

`unset` 只清除目前終端的 ROS Python 路徑；`pip check` 應顯示 `No broken requirements found`。完成後回到原本工作，不用另開終端。

## 13. 建議截圖

以下是不會重新訓練的可用截圖。使用 1 個終端，一次執行一行並等輸出完成：

```bash
# 顯示 Ubuntu 版本後會立即結束，截圖時保留 Ubuntu 22.04 資訊。
lsb_release -a

# 顯示兩套環境的 Python 版本；不需要先 activate。
~/openpilot/assignment2_115033597/.venv-modelb6/bin/python --version
~/openpilot/assignment2_115033597/.venv-agent/bin/python --version

# 進入作業目錄並啟用 Agent 環境。
cd ~/openpilot/assignment2_115033597
source .venv-agent/bin/activate
unset PYTHONPATH

# 檢查套件狀態；新終端的 key 顯示 NOT SET 也正常。
python check_setup.py

# 穩定的離線提交檢查；等待數秒，所有核心項目應為 true。
python assignment_agent.py --offline
```

若是新終端，`check_setup.py` 顯示 key `NOT SET` 很正常；只有要補拍線上 Agent 回答時，才依 8.1 在**同一個終端**重新輸入 key。離線檢查與 Python 版本截圖不需要 key。

1. `lsb_release -a`：Ubuntu 22.04。
2. `.venv-modelb6/bin/python --version`：Python 3.8.10。
3. `.venv-agent/bin/python --version`：Python 3.10.12。
4. `python check_setup.py`：Agno/Gemini 相關套件都是 OK。若要證明線上
   Agent，另在已暫時輸入 key 的同一終端截到 `SET`，但不可顯示內容。
5. `B6Loss.png`：60 epochs 曲線。
6. `B6Sim.png` 與 `B6SimBest.png`：最後模型與最佳權重比較。
7. `B6YBest.png`：Ytrue/Ypred 比較。
8. `python agent.py simple` 或 `image` 的 Gemini 回答。
9. `python assignment_agent.py` 的 Markdown 稽核表，證明 Do New。

其中第 5～7 項已直接嵌入本筆記。第 1～4 項的實際文字結果也已記錄在
第 5.1 節。真正仍需人工保留的畫面只有第 8 項，以及老師若要求畫面證據
時的第 9 項；因為 API key 不應寫入檔案，不能在筆記中自動重播線上回答。

最後用以下指令做提交前檢查：

```bash
cd ~/openpilot/assignment2_115033597
source .venv-agent/bin/activate
unset PYTHONPATH
python assignment_agent.py --offline
```

這四行和上面的最後四行用途相同，是方便複製的簡短版，不需要重複執行。全部在同一個終端依序執行；最後一行等提示字元回來再截圖。所有核心項目應顯示 `exists: true`，`yuv_h5_count` 與 `outSC_h5_count` 都應為 3。
