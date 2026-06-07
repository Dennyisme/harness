# AI Coding Agent Harness 專案報告

## 一、專案做了什麼

這個專案是一個最小可運作的 AI Coding Agent Harness，目標是示範 AI agent 如何自動修復一個簡單的 Python bug，並用測試驗證修復結果。

它不是只把錯誤丟給 LLM，而是建立一個完整的工程流程：

- 讀取目標程式碼
- 執行 pytest 測試
- 分析測試失敗輸出
- 建立給 LLM 的修復上下文
- 取得修正後的程式碼
- 寫回目標檔案
- 重新執行測試驗證
- 失敗時可重試
- 記錄每一步執行過程
- 產生 Markdown 修復報告

換句話說，這個專案展示的是「AI agent 周邊系統」的設計，而不是單純 prompt engineering。

## 二、專案修復的範例 bug

目標專案放在 `target_project/`。

原始 bug 範例是：

```python
def add(a: int, b: int) -> int:
    return a - b
```

測試期待的是：

```python
assert add(2, 3) == 5
```

所以一開始測試會失敗，因為 `add(2, 3)` 會得到 `-1`，不是 `5`。

Agent 執行後會將程式修正成：

```python
def add(a: int, b: int) -> int:
    return a + b
```

修正後再次執行 pytest，測試會通過。

## 三、專案架構

```text
agent/
  main.py             Agent 主迴圈，控制測試、修復、重試與報告
  planner.py          LLM 規劃器，沒有 API key 時使用 mock mode
  context_builder.py  建立給 LLM 的上下文
  verifier.py         判斷測試是否通過
  logger.py           產生 JSONL trace log 與 Markdown 報告

tools/
  file_tools.py       UTF-8 檔案讀寫工具
  test_tools.py       使用 subprocess 執行 pytest
  patch_tools.py      將修正後的完整程式碼寫回檔案

target_project/
  calculator.py       被修復的範例程式
  test_calculator.py  驗證 calculator.py 的 pytest 測試

tests/
  test_harness.py     測試 harness 本身的工具函式

reports/
  trace_log.jsonl     每一步執行紀錄
  fix_report.md       Agent 修復結果報告
```

## 四、主要功能說明

### 1. Agent 主流程

`agent/main.py` 負責整個自動修復流程。

流程如下：

1. 執行 `target_project` 的 pytest。
2. 如果測試已通過，直接結束。
3. 如果測試失敗，讀取 `calculator.py`。
4. 將任務描述、目前程式碼、pytest stdout、pytest stderr 組成 context。
5. 呼叫 planner 取得修正後的完整 Python 程式碼。
6. 將修正後程式碼寫回 `calculator.py`。
7. 再次執行 pytest。
8. 如果通過就產生報告並結束。
9. 如果失敗，最多重試 `MAX_STEPS = 3` 次。

### 2. Mock LLM 模式

`agent/planner.py` 支援 mock mode。

如果環境中沒有設定 `OPENAI_API_KEY`，專案不會呼叫網路 API，而是直接回傳固定修復版本：

```python
def add(a: int, b: int) -> int:
    return a + b
```

這讓專案在沒有 API key 的情況下也可以完整展示 agent harness 的流程。

### 3. OpenAI API 預留模式

如果有設定 `OPENAI_API_KEY`，`planner.py` 會嘗試使用 OpenAI API。

API key 使用環境變數讀取，沒有硬編碼在專案裡，符合安全要求。

## 五、做了哪些測試

本專案有兩種測試。

### 1. Harness 單元測試

測試檔案：

```text
tests/test_harness.py
```

測試內容包含：

- `read_file` 可以正確讀取 UTF-8 檔案
- `write_file` 可以正確寫入 UTF-8 檔案
- `run_pytest` 會回傳包含 `returncode`、`stdout`、`stderr` 的 dictionary
- `is_test_passed` 在 `returncode == 0` 時回傳 `True`
- `is_test_passed` 在 `returncode != 0` 時回傳 `False`

執行指令：

```bash
python -m pytest
```

實際驗證結果：

```text
5 passed
```

### 2. Agent 修復流程測試

執行指令：

```bash
python -m agent.main
```

測試流程：

1. Agent 先執行 `target_project` 的 pytest。
2. 初始測試失敗，因為 `add` 函式邏輯錯誤。
3. Agent 讀取失敗程式碼與 pytest 輸出。
4. Agent 建立 context 並呼叫 planner。
5. planner 回傳修正後的 `add` 函式。
6. Agent 寫回 `calculator.py`。
7. Agent 再次執行 pytest。
8. 最終測試通過。

實際驗證結果：

```text
Repair completed: all tests passed.
```

## 六、產出的紀錄與報告

Agent 執行後會產生兩個重要檔案。

另外，程式執行時也會直接在 terminal 顯示目前進度，讓使用者看到 agent 是怎麼一步一步找出問題並解決的。

執行時會看到類似以下流程：

```text
=== Step 0 - Run Initial Tests ===
Running pytest against target_project to reproduce the bug...
Problem found: E       assert -1 == 5 ...
Agent diagnosis: the failing assertion tells us the current function returns the wrong numeric result...

=== Step 1 - Build Context ===
Reading the target source file and combining it with pytest output...

=== Step 1 - Ask Planner ===
Asking the planner for a corrected full version of the Python file...
Planner proposed change: line 2: return a - b -> return a + b

=== Step 1 - Apply Fix ===
Writing the planner output back to the target file...

=== Step 1 - Verify Fix ===
Re-running pytest to check whether the proposed fix actually works...
Verification result: Tests passed after applying the fix.
```

這樣展示時不會只有最後的成功訊息，而是可以看見：

- agent 先用測試重現錯誤
- 從 pytest output 找出失敗 assertion
- 判斷問題可能在目標 source code
- 讀取目前程式碼
- 建立 LLM context
- 取得修正後程式碼
- 比較修正前後差異
- 寫回檔案
- 用 pytest 驗證修復是否成功

### 1. JSONL Trace Log

檔案位置：

```text
reports/trace_log.jsonl
```

這個檔案會記錄每一步的執行狀態，例如：

- timestamp
- step number
- action name
- pytest return code
- tests passed or failed
- summary

這讓整個修復流程可以被追蹤，不只是看到最後結果。

### 2. Markdown Fix Report

檔案位置：

```text
reports/fix_report.md
```

這份報告包含：

- 任務說明
- 初始測試結果
- 執行過的修復動作
- 最終測試結果
- 結論

目前報告顯示：初始測試失敗，Agent 套用修正後，最終所有測試通過。

## 七、目前完成狀態

目前專案已完成以下項目：

- 建立完整專案結構
- 實作 agent repair loop
- 實作檔案讀寫工具
- 實作 pytest 執行工具
- 實作 context builder
- 實作 mock LLM planner
- 預留 OpenAI API 模式
- 實作測試通過判斷
- 實作 JSONL trace logging
- 實作 Markdown report generation
- 撰寫 README
- 撰寫 harness 單元測試
- 實際執行測試並確認通過
- 實際執行 agent demo 並確認可以修復 calculator bug

## 八、為什麼這個專案有價值

這個專案雖然小，但它完整展示了 AI coding agent 的核心工程能力：

- Agent loop design
- Tool calling architecture
- Context construction
- Test-based verification
- Retry control
- Execution trace logging
- Markdown report generation

面試或展示時，可以用這個專案說明：AI agent 不只是呼叫模型，而是需要一套可觀測、可驗證、可重試的工程系統。

## 九、結論

這個專案已經是一個可本機執行的 AI Coding Agent Harness prototype。

它可以從一個 failing pytest case 開始，自動讀取程式、建立修復 context、套用修正、重新驗證，最後產生 log 和 report。

最終結果是：sample calculator bug 已成功修復，並且測試已通過。
