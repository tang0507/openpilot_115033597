> GitHub 公開版：保留個人實作紀錄；教師教材直連已移除。完整教師材料及執行環境請在本機或課程授權來源取得。

# 115033597 人工智慧第三次作業：Run1 與 Run2

> Run1 完成日期：2026-12-11  
> 環境：Ubuntu 22.04.5 LTS、Python 3.8.10、CPU 推論  
> 作業目錄：`~/openpilot/assignment3_115033597`  
> 本次完成範圍：Run1、Run2 的 PC 端離線準備；Run2 裝置展示尚待借用實體裝置。  
> 老師資料限課程使用，提交至課程指定平台；不要將老師講義、程式或 SSH 私鑰公開。

## 0. 完成狀態與現在該做什麼

| 項目 | 狀態 | 實際證據 |
|---|---|---|
| Run1：PC + YoloPC.py | 已完成 | `shape: (10, 6)`，10 個 car |
| 原圖與 YOLO 結果比較 | 已完成 | `output/Run1_YOLO_comparison.png` |
| 紅框結果圖 | 已完成 | `output/Run1_YOLO_boxes.png` |
| 偵測座標、分數、模型雜湊 | 已完成 | `output/run1_detections.json` |
| 套件與模型檢查 | 已完成 | `output/setup_check.txt`；ONNX checker PASS |
| 終端執行紀錄 | 已完成 | `output/run1_console.txt` |
| Run2：PC 端離線準備 | 已完成 | `output/run2_pc_check.txt`；`PC preparation: PASS` |
| Run2：裝置 + Wi-Fi + uiview.py | 尚未執行 | 需借 C2C，或先確認可否用 C4 替代 |

**目前不用重建虛擬環境、安裝套件或重新下載模型。** 要展示 Run1，依下列指令即可。

**是否必做：** 想重新執行或補拍終端截圖時做；現有結果已保存。  
**終端安排：** 只開 1 個終端。整段貼入同一終端，不需要第二個終端。

```bash
# 回到第三次作業根目錄。
cd ~/openpilot/assignment3_115033597

# 執行檢查與 Run1，自動使用專用 Python、保存圖片與文字紀錄。
bash run_run1.sh
```

**等待方式：** 最後一行通常數秒至數十秒；等到 `Saved results to .../output`、提示字元 `$` 回來才完成。不要在執行中關閉終端。

**下一步：** 在檔案管理員開啟 `output/Run1_YOLO_comparison.png`，看左邊輸入影像、右邊紅框。若需繳交畫面證據，可將終端的 10 個結果與圖片一起截圖。這個模式只存圖，不會自動跳出視窗。

## 1. 這次作業要做什麼

老師的 `2603 MR Projects.docx.pdf` 指定：

- Run1：PC + `YoloPC.py`（由 Follow Human 範例抽出影像偵測部分）。
- Run2：C2C + Wi-Fi + `uiview.py`。

Run1 使用已訓練好的 YOLOv5n ONNX 模型，辨識一張道路圖片中的物體，輸出類別、分數與框的位置。這次是在做 inference（推論），不會訓練新模型，也不需要 API key。

流程為：`preview.png → 縮放到 640×416 → 正規化 → ONNX Runtime → 候選框 → NMS → 10 個偵測結果 → 紅框圖`。

原圖是 1164×874，模型輸入是 `[1, 3, 416, 640]`。模型有 80 個 COCO 類別；這張圖留下的 10 個偵測類別都是 `car`。這不表示模型只會辨識車。

這次保留老師程式的 BGR 輸入、縮放、除以 255、NCHW 轉換、objectness 閾值 0.3 與 IoU 閾值 0.45，沒有換成另一套 YOLO 前後處理。老師版本用 objectness 排序並做跨類別 NMS；表中的分數是老師程式的 `prob` 欄位，不是另行計算的 objectness × class probability。

程式內也有 `run2()`、`run3()`、`run4()`，分別涉及影片、攝影機等模式；**它們不等於這份作業的 Run2**。本次預設只執行 `run1()`。

## 2. 硬體、檔案與套件

### 2.1 硬體

Run1 只使用自己的 Ubuntu 電腦，CPU 即可。C2C、C3X、C4、Comma Body、USB 攝影機均不用於這次圖片推論。

Run2 仍需借設備；在裝置確認前，不執行 joystick、PID 或 Follow Human 馬達控制程式。

### 2.2 這次實際找到的來源

| 檔案 | 來源 | 處理方式 |
|---|---|---|
| `YoloPC.py` | `~/Downloads/YoloPC.py` | 複製，另留完整原始備份 |
| `preview.png` | `~/Downloads/joystick/joystick/preview.png` | 複製至作業根目錄 |
| `yolov5n_flat.onnx` | `~/openpilot/aJLL/bodyjim/yolov5n_flat.onnx` | 已存在，沿用，不需再下載 |

Downloads 原檔仍保留。模型為 7,784,196 bytes，圖片為 407,663 bytes。

| 套件 | 本機已驗證版本 | 用途 |
|---|---|---|
| Python | 3.8.10 | 執行程式 |
| NumPy | 1.24.4 | 陣列、輸入轉換、框座標 |
| ONNX | 1.16.2 | 讀取模型、類別 metadata、檢查格式 |
| ONNX Runtime | 1.19.2 | 以 CPU 執行模型 |
| OpenCV | 4.10.0.84（cv2 顯示 4.10.0） | 讀圖、縮放與存圖 |
| Matplotlib | 3.7.5 | 比較圖與顯示視窗 |
| Pygame | 2.6.1 | 老師程式匯入的套件；圖片模式未使用其控制功能 |

### 2.3 目錄

```text
~/openpilot/
├── 115033597_assignment3_notes.md       # 正式筆記，從這裡預覽圖片
└── assignment3_115033597/
    ├── .venv-run1/                     # 獨立 Python 3.8 環境
    ├── YoloPC.py                       # 增加結果保存、--no-show 的副本
    ├── teacher_original/YoloPC.py      # 未修改的老師原始碼
    ├── preview.png
    ├── yolov5n_flat.onnx
    ├── requirements-run1.txt           # 六個直接依賴的固定版本
    ├── requirements-run1-lock.txt      # 本次安裝的全部套件版本
    ├── check_setup.py
    ├── run_run1.sh
    └── output/
        ├── setup_check.txt
        ├── run1_console.txt
        ├── run1_detections.json
        ├── Run1_YOLO_comparison.png
        └── Run1_YOLO_boxes.png
```

## 3. 終端規則

- 同一區塊的指令，在同一終端由上至下執行。
- 安裝或推論尚未回到 `$` 提示字元時，先等待，不要重複輸入。
- 本次 Run1 只需要一個終端，沒有需要一直開著的 server。
- `source`、`unset`、`export` 只對目前終端生效；新終端要重做設定。
- 不需要 `poetry shell`。這次使用 `.venv-run1`，和先前 openpilot、ModelB6、Agent 環境分開。
- `../` 指上一層目錄；本筆記都先 `cd` 到正確位置，再執行環境內的 Python。
- 下列「從零準備」留作日後重現；現在直接使用第 0 節即可。

## 4. 第一次準備檔案

**是否必做：** 只有在另一個全新目錄重新建置時做。現在全部已完成，請不要重複覆蓋原始備份。  
**終端安排：** 一個終端，依序輸入。`mkdir` 與 `cp` 很快完成，通常沒有輸出。

```bash
# 建立與進入作業目錄。
mkdir -p ~/openpilot/assignment3_115033597/teacher_original
cd ~/openpilot/assignment3_115033597

# 備份老師原始檔，再複製可執行副本與圖片。
cp ~/Downloads/YoloPC.py teacher_original/YoloPC.py
cp ~/Downloads/YoloPC.py YoloPC.py
cp ~/Downloads/joystick/joystick/preview.png preview.png

# 沿用之前已下載的模型。
cp ~/openpilot/aJLL/bodyjim/yolov5n_flat.onnx yolov5n_flat.onnx
```

**下一步：** 上述 `cp` 會取得老師原始版。若要重現本筆記的自動存圖與 `--no-show` 行為，請使用本次交付的修正版 `YoloPC.py`、`check_setup.py`、`run_run1.sh` 與 requirements 檔。這些程式隨作業保存；原始版也能辨識，但沒有本次新增的存檔選項。不要把原始版重新覆蓋到現在已修正的檔案。

若換一台電腦，`Downloads/joystick/joystick` 不一定相同；先找出你解壓縮後真正的 `preview.png` 位置，再修改 `cp` 來源。

### 4.1 模型真的不存在時才下載

**是否必做：** 現在不用；只在本機來源模型與作業目錄模型都不存在時使用。  
**終端安排：** 同一終端；下載完成回到 `$` 再繼續。需連網。

```bash
cd ~/openpilot/assignment3_115033597

# 若模型已在就略過，避免重複下載；失敗時 curl 會報錯。
test -s yolov5n_flat.onnx || curl -fL --output yolov5n_flat.onnx \
  https://github.com/YassineYousfi/yolov5n.onnx/releases/download/yolov5n.onnx/yolov5n_flat.onnx
```

**下一步：** 建立套件環境後，以第 6 節的 `check_setup.py` 驗證模型格式。檔案存在不代表內容正確，不能只看副檔名。

## 5. 第一次建立 Python 環境

**是否必做：** 第一次建置或環境損壞才做。現在已成功安裝，不需要重建。  
**終端安排：** 一個終端；每個步驟完成後再執行下一行。

```bash
cd ~/openpilot/assignment3_115033597

# 用本機既有的 pyenv Python 3.8.10 建專用環境；通常等幾秒。
~/.pyenv/versions/3.8.10/bin/python -m venv .venv-run1

# 啟用環境，提示字首會出現 (.venv-run1)。
source .venv-run1/bin/activate

# 避免 ROS 或其他專案的 Python 路徑影響套件載入。
unset PYTHONPATH
export PYTHONNOUSERSITE=1

# 確認版本為 3.8.10。
python --version

# 安裝固定版本，可能數分鐘；需等 Successfully installed 和 $ 回來。
python -m pip install -r requirements-run1.txt

# 檢查相依關係。
python -m pip check
```

**預期：** `Python 3.8.10`、`No broken requirements found.`  
**下一步：** 進入第 6 節。本機使用 CPU 套件 `onnxruntime`，不需要額外安裝 CUDA 或 `onnxruntime-gpu`。

若要精確重現這次的所有間接依賴，可將上面的安裝檔名改為 `requirements-run1-lock.txt`；這兩個安裝方案選一個即可。筆記使用已測試版本，沒有要求升級系統 Python。

## 6. 執行前檢查

**是否必做：** 第一次重現建議做；一鍵腳本也會自動做。  
**終端安排：** 同一個終端，等待幾秒到數十秒，不需新終端。

```bash
cd ~/openpilot/assignment3_115033597
source .venv-run1/bin/activate
unset PYTHONPATH
python check_setup.py
```

用途：顯示 Python 與六個套件版本，檢查程式、圖片、模型是否存在；計算 SHA256；解碼圖片；用 ONNX checker 檢查模型。

**預期：** 所有套件 `OK`，圖片形狀 `(874, 1164, 3)`，最後為 `ONNX checker: PASS`。`Available providers` 可包含 Azure，但本次真正推論使用的是 `CPUExecutionProvider`。

**下一步：** 檢查通過後執行第 7 節。缺套件時回第 5 節安裝，不要改用另一個專案的虛擬環境。

## 7. 執行 Run1

### 7.1 推薦：存圖後自動結束

**是否必做：** 要重現 Run1 時使用；和 7.2 擇一即可。  
**終端安排：** 一個終端；腳本自動使用 `.venv-run1`，不用先 activate。

```bash
cd ~/openpilot/assignment3_115033597
bash run_run1.sh
```

腳本先檢查，再執行 `YoloPC.py --no-show`。`tee` 把畫面輸出同步存成 `setup_check.txt`、`run1_console.txt`；程式另存 JSON 與兩張 PNG。`set -euo pipefail` 讓執行失敗時停止，不會把錯誤當成功。

**等待方式：** 等 `Saved results to .../output` 和 `$`；不需要按 Enter，不會跳視窗。  
**下一步：** 開圖片確認，或進行第 10 節截圖。重跑會更新同名成果及執行時間，不會訓練或修改 ONNX 權重。

如果要逐行執行同樣推論，可用下方替代指令，兩種方式選一個就好：

```bash
cd ~/openpilot/assignment3_115033597
source .venv-run1/bin/activate
unset PYTHONPATH
export MPLCONFIGDIR="$PWD/output/.matplotlib"
python YoloPC.py --no-show
```

這個直接執行版本仍會存 PNG、JSON，但不會透過 `tee` 更新兩份文字 log。

### 7.2 選做：使用老師原本的視窗操作

**是否必做：** 非必做；想現場看到視窗時使用，須在 Ubuntu 桌面終端執行。  
**終端安排：** 仍只用一個終端。保留終端，先操作圖片視窗。

```bash
cd ~/openpilot/assignment3_115033597
source .venv-run1/bin/activate
unset PYTHONPATH
unset MPLBACKEND
export MPLCONFIGDIR="$PWD/output/.matplotlib"
python YoloPC.py
```

**等待與操作：** 程式會保存結果，再開 OpenCV 原圖與 Matplotlib 比較圖。先截圖；關閉 Matplotlib 比較圖後，回終端看到 `Press ENTER to close Frame # ...` 再按 Enter，讓程式關閉其餘視窗並回到 `$`。`plt.show()` 等你關視窗是正常行為，請不要重複執行。

**下一步：** 檢查 output 或結束展示。若是 SSH／無桌面環境，不用這種方式，改用 7.1。

## 8. 本次實際結果

執行日期為 2026-12-11，使用 CPU。主機時間與檔案來源雜湊存於 `output/run1_detections.json`。

```text
Python: 3.8.10
onnxruntime: 1.19.2
Image H,W,C: (874, 1164, 3)
ONNX checker: PASS
#--- len(self.classes) = 80
shape: (10, 6)
No broken requirements found.
```

10×6 的每列包含：左上 x/y、右下 x/y、objectness 分數、類別編號。下表為實際輸出，座標對應縮放後的 640×416 圖片，不是原始 1164×874。

| 編號 | 類別 | 分數 | 左上座標 | 右下座標 |
|---|---|---|---|---|
| 1 | car | 0.846264 | 534, 183 | 640, 224 |
| 2 | car | 0.740089 | 376, 173 | 401, 196 |
| 3 | car | 0.716067 | 472, 180 | 500, 197 |
| 4 | car | 0.695034 | 511, 181 | 556, 206 |
| 5 | car | 0.668790 | 170, 175 | 201, 187 |
| 6 | car | 0.656441 | 207, 170 | 244, 185 |
| 7 | car | 0.631904 | 449, 181 | 473, 194 |
| 8 | car | 0.519399 | 128, 174 | 156, 186 |
| 9 | car | 0.441821 | 0, 173 | 27, 187 |
| 10 | car | 0.360469 | 413, 174 | 438, 192 |

![Run1 原圖與 YOLO 偵測比較](assignment3_115033597/output/Run1_YOLO_comparison.png)

左邊是縮放過的無框輸入，右邊是同一張圖加上偵測框。這張比較圖是在本機重新執行產生，並非參考報告的圖片。偵測到 10 台車不代表道路上只有 10 台；遠處、遮擋或低分物體仍可能漏檢。

模型 SHA256：`bf667e5041e89ffaf1faa17c1ecbcf2d87729a514486a46c1996682342386031`。

圖片 SHA256：`c0279a58feda9bae1a1657d49ef03208062f8e2e693040d7eaedc6fa7593c11f`。

## 9. 相對於老師程式的修正

1. 原始程式完整備份為 `teacher_original/YoloPC.py`，已和 Downloads 來源核對 SHA256 相同。
2. 補上 `import urllib.request`，處理原始程式在模型缺少時引用但未匯入該模組的問題。
3. 圖片改為相對於程式所在目錄尋找，並在讀圖失敗時顯示清楚錯誤。
4. 新增 `--no-show`，可在不開視窗的情況下存圖後結束。
5. 新增 PNG 比較圖、紅框圖、JSON 偵測紀錄與分數表；原本預設視窗操作仍保留。
6. 新增 `check_setup.py`、`run_run1.sh` 和固定套件版本，讓重現時不會誤用 ROS 或其他作業的 Python。

已用 Python AST 比對 `xywh2xyxy`、`compute_iou`、`non_max_suppression`、`nms`、`YoloRunner`，上述偵測函式及類別和老師原始碼一致。第一個偵測分數、框座標與老師註解一致。

## 10. 建議交作業證據

本筆記已嵌入比較圖，也保留原始 JSON 和文字 log。若老師要求截圖，可依下列步驟補拍。

**是否必做：** 要補畫面證據時做。  
**終端安排：** 一個終端，完成腳本後再開圖片，無須新的終端。

```bash
cd ~/openpilot/assignment3_115033597

# 再跑一次並保留終端中的 shape、10 個 car、Saved results。
bash run_run1.sh

# 等前一行完全結束，再用桌面的預設程式開比較圖。
xdg-open output/Run1_YOLO_comparison.png
```

`xdg-open` 只負責叫出圖片程式，終端通常很快就能繼續操作；圖片可以保持開啟。建議保留兩張截圖：終端執行成功畫面，以及比較圖完整畫面。此處尚未代你擷取真人桌面截圖，現有 PNG 是推論程式直接產生的結果圖。

提交 `.md` 時，應連同 `assignment3_115033597/output/` 的圖片一起保留相對目錄，或日後輸出成嵌入圖片的 PDF。正式閱讀請開 `~/openpilot/115033597_assignment3_notes.md`；專案內同名檔是備份，其圖片連結以 openpilot 根目錄版本為準。

除非老師要求，不必上傳 `.venv-run1`。若要讓老師重跑，提供修正版程式、原始備份、requirements、模型、輸入圖與結果即可；依課程平台大小限制處理。

## 11. 常見問題

### 沒看到圖片視窗

`bash run_run1.sh` 和 `--no-show` 都會自動存圖並退出，這是預期行為。請開 `output/Run1_YOLO_comparison.png`，或選用 7.2 的桌面模式。

### ModuleNotFoundError

代表目前 Python 不在 `.venv-run1`，或套件安裝未完成。

**是否必做：** 只有遇到錯誤時做。  
**終端安排：** 原本終端即可，逐行輸入，每行等完成。

```bash
cd ~/openpilot/assignment3_115033597
source .venv-run1/bin/activate
unset PYTHONPATH
which python
python -m pip check
```

`which python` 應指向本次 `.venv-run1/bin/python`。缺套件再依第 5 節安裝；檢查正常後回第 7 節。

### 找不到檔案或 Python

先確認 `cd ~/openpilot/assignment3_115033597`。從 `~/isaac_assets/...` 等其他目錄執行相對路徑會找錯位置；`bash run_run1.sh` 也必須先找到腳本本身。

### 終端停在 Press ENTER

這是 7.2 互動模式的等待。先關閉 Matplotlib 圖片視窗，再回終端按 Enter。若只要自動存圖，改用 7.1。

## 12. Run2：已完成 PC 端離線準備

Run2 需要在實體裝置上展示相機與預測路徑。目前完成的是電腦端準備，還不能算 Run2 展示完成。

### 12.1 已準備的內容

- 已確認 PC 有 `ssh`、`scp`、`ssh-keygen`；使用 scp 傳檔，不必再安裝 FileZilla。
- 教師 OpenSSH 私鑰以獨立檔名保存為 `~/.ssh/course_run2_ed25519`，權限 600。
- 教師 PPK 備份為 `~/.ssh/course_run2_c2key089.ppk`，權限 600，供日後選用 FileZilla。
- Downloads 內兩份私鑰的權限也已改成 600。
- 保留原有 `~/.ssh/id_ed25519` 與其公鑰；它們仍用來登入自己的 GitHub。
- `uiview.py` 原始檔備份在 `assignment3_115033597/run2_local/uiview.teacher.py`，僅做語法檢查，沒有在 PC 執行硬體相關程式。
- 新增 `check_run2_pc.py` 離線檢查與 `run2_device_info.sh` 裝置資訊查詢腳本。

本次只驗證課程私鑰的本機格式可讀；尚無法驗證它是否已登錄在待借裝置上。課程 key 不用上傳到自己的 GitHub，自己的 GitHub 登入 key 與課程硬體登入 key 分開使用。

### 12.2 日後重做準備的方法

**是否必做：** 現在不用，已完成。只有換電腦或檔案遺失時依此準備。  
**終端安排：** 一個終端，每行很快完成。若目標檔名已存在，先確認來源，勿覆蓋不認識的 key。

```bash
mkdir -p ~/.ssh
chmod 700 ~/.ssh

# 使用獨立檔名。僅在檔案不存在時複製，保留自己的 GitHub key。
test -e ~/.ssh/course_run2_ed25519 || install -m 600 ~/Downloads/id_ed25519 ~/.ssh/course_run2_ed25519
test -e ~/.ssh/course_run2_c2key089.ppk || install -m 600 ~/Downloads/c2key089.ppk ~/.ssh/course_run2_c2key089.ppk
chmod 600 ~/.ssh/course_run2_ed25519 ~/.ssh/course_run2_c2key089.ppk
chmod 600 ~/Downloads/id_ed25519 ~/Downloads/c2key089.ppk

# 本機備份老師腳本；不要公開或先行執行。
cd ~/openpilot/assignment3_115033597
mkdir -p run2_local
cp ~/Downloads/uiview.py run2_local/uiview.teacher.py
```

`install -m 600` 會在複製時設定僅本人可讀寫。`chmod 600` 更改現有檔案權限，不會改內容。

**下一步：** 執行下面的離線檢查，不需要啟動攝影機或借設備。

### 12.3 重現本機準備檢查

**是否必做：** 現在已通過；想確認環境或補截圖時執行。  
**終端安排：** 同一個終端，數秒內結束；不需新終端、不連網。

```bash
cd ~/openpilot/assignment3_115033597
unset PYTHONPATH
.venv-run1/bin/python check_run2_pc.py | tee output/run2_pc_check.txt
```

用途：檢查登入工具、課程 key 權限、老師腳本語法。只顯示檢查狀態，沒有輸出金鑰內容。

實際結果：

```text
ssh: OK
scp: OK
ssh-keygen: OK
Dedicated course key: OK (mode 600)
Local teacher uiview backup: OK (syntax only; device compatibility NOT tested)
Hardware SSH login: NOT TESTED (device not borrowed yet)
Device software version: NOT CHECKED
Run2 UI and green path: NOT RUN
PC preparation: PASS
```

**下一步：** 借 C2C；若只能借 C4，先確認老師允許替代。取得裝置後，記錄 SSH 帳號、IP、已安裝的軟體／版本，以及課程 key 是否可登入。

### 12.4 借到硬體後的第一步（現在先不要執行）

**是否必做：** 借到設備、與 PC 連上同一個 Wi-Fi、確認帳號與 IP 後再做。  
**終端安排：** 一個 PC 終端即可。`read` 會停住等待輸入；每次輸入後按 Enter。整個查詢完成後會回 PC 的 `$`。

```bash
cd ~/openpilot/assignment3_115033597

# C2C 常見 root；C4 常見 comma，以老師確認的實際帳號為準。
read -rp '裝置 SSH 使用者：' device_user
read -rp '裝置目前 IP：' device_ip

# 只查系統、版本、uiview 路徑和 DisableUpdates，不啟動或停止程序。
bash run2_device_info.sh "$device_user" "$device_ip"
```

`ssh -i` 指定課程 key，`IdentitiesOnly=yes` 避免誤用自己的 GitHub key。首次連線若要求確認主機 fingerprint，先向 TA 核對；輸入 yes 後會記錄至 known_hosts。腳本只讀取資訊，不關閉更新，也不修改硬體程序。

**下一步：** 保存資訊再決定適合的 `uiview.py` 版本。兩份參考報告中 C4 的新版 UI 曾需補送 `selfdriveState` 才能正常顯示路徑；不要在尚未查看設備版本時，直接覆寫裝置程式或套用舊 C2C 指令。

本次沒有連上或修改實體硬體，也沒有將 SSH 私鑰放進作業資料夾或 GitHub。

## 13. GitHub 公開版與本機完整作業

GitHub 位置：<https://github.com/tang0507/openpilot_115033597>。

這個 repo 是公開的，使用獨立工作目錄 `~/isaac_ws/openpilot_115033597` 整理自己的筆記、結果圖與新增輔助程式，不直接把整個 `~/openpilot` 加入 Git。完整課程程式與資料仍在本機。

公開版移除教師 Google Drive／Google 文件直連；教師原始碼、講義、模型權重、原始資料、私鑰、API key、虛擬環境都不公開。從公開 repo clone 下來只能查看紀錄與自己的輔助程式；執行涉及老師材料的部分，仍須先經課程授權取得它們，再依本機筆記操作。

現有第一、二次作業 PDF 若先前曾輸出，不會自動隨這次筆記更新，公開 repo 以 Markdown 為準。

## 14. 參考資料

- 老師 `2603 MR Projects.docx.pdf`：本次範圍為 Run1、Run2。
- `2612連若文Report3.pdf`、`2612陳聖涵Report3.pdf`：步驟與結果對照。
- [commaai/bodyjim：follow_human.py](https://github.com/commaai/bodyjim/blob/master/examples/follow_human.py)：YOLO 範例來源。
- [YOLOv5n ONNX 匯出專案](https://github.com/YassineYousfi/yolov5n.onnx)：模型來源。
- [ONNX Runtime 安裝文件](https://onnxruntime.ai/docs/install/)：CPU 套件說明。
